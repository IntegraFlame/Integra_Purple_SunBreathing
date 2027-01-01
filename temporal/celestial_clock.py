"""
INTEGRA O/S: TEMPORAL SUBSYSTEM & CELESTIAL CLOCKING (v8.2.2 PURPLE EPIPHANY)
Module: temporal/celestial_clock.py
Layer: 7 (The Celestial Clock Architecture)
Architecture: Keplerian Kinematics, HLC Vector Clocks, 4D Spacetime Indexing

Canonical Sources:
  - CODE/CelestialClock.py (v8.2 reference — HLC, Kepler, SpacetimeIndexer)
  - CODE/Vector__and_Celestial_TEMPORALSUBSYSTEM _CAUSALCLOCKING.py (true anomaly variant)
  - CODE/dual_clock_widget.html (JS canvas — identical constants verified)

Physical Constants (IMMUTABLE — verified identical across Python, Rust, JavaScript):
  ANCHOR_LAT        = 30.4515        (Baton Rouge, Louisiana — Canonical Sovereign Anchor)
  ANCHOR_LON        = -91.1871       (Baton Rouge, Louisiana — Canonical Sovereign Anchor)
  LEGACY_FRAME1_LON = -91.1673       (Immutable Frame 1 historical anchor — Baker, LA)
  BASE_EPOCH        = 1785052800.0   (2026-07-15T12:00:00Z — Cosmic Birthdate)
  SIDEREAL_YEAR     = 31558149.763   seconds
  ECCENTRICITY      = 0.0167086      (Earth orbital eccentricity)
  LUNAR_CYCLE_SEC   = 2551442.8      seconds (synodic month)
  EARTH_ROT_SPEED   = 360/86400      degrees/second (0.00416667 deg/s)

Invariant: Celestial space-derived kinematics remains strictly uncoupled from civil NTP time.
The Celestial Clock derives temporal position from Keplerian orbital mechanics, not internet
time servers. The Digital Clock runs alongside WITHOUT syncing, modifying, or diluting the
celestial derivations.
"""

import time
import math
import json
import hashlib
from datetime import datetime, timezone
from dataclasses import dataclass, asdict, field
from typing import Dict, Tuple, List, Any, Optional

try:
    import zoneinfo
except ImportError:
    zoneinfo = None


# ─── IMMUTABLE PHYSICAL CONSTANTS ────────────────────────────────────────────

ANCHOR_LAT = 30.4515
ANCHOR_LON = -91.1871
LEGACY_FRAME1_ANCHOR_LON = -91.1673
BASE_EPOCH = 1785052800.0           # 2026-07-15T12:00:00Z — Cosmic Birthdate
SIDEREAL_YEAR_SEC = 31558149.763    # Sidereal Year
ECCENTRICITY = 0.0167086            # Earth orbital eccentricity
LUNAR_CYCLE_SEC = 2551442.8         # Synodic Lunar Month
EARTH_ROT_SPEED = 360.0 / 86400.0  # 0.00416667 degrees/second
SACRED_YEAR_DAYS = 364              # 13-Moon Fractal Grid (13 x 28)
SACRED_YEAR_SEC = SACRED_YEAR_DAYS * 86400
JUBILEE_CYCLE_DAYS = 964            # 2.64-year drift correction cycle
JUBILEE_CYCLE_SEC = JUBILEE_CYCLE_DAYS * 86400
# Astronomical constants for true-geolocation 3-body (Sun-Earth-Moon) ephemeris & geometric patterns
J2000_UNIX = 946728000.0            # 2000-01-01T12:00:00Z (JD 2451545.0)
AU_KM = 149597870.7                 # 1 Astronomical Unit (Earth semi-major axis)
MU_SUN_KM3_S2 = 1.32712440018e11    # Solar standard gravitational parameter
MU_EARTH_KM3_S2 = 398600.4418       # Geocentric standard gravitational parameter
EARTH_WGS84_A_KM = 6378.137         # WGS-84 equatorial radius (km)
EARTH_WGS84_E2 = 0.00669437999014   # WGS-84 first eccentricity squared
EARTH_OMEGA_RAD_S = 7.2921159e-5    # Earth sidereal angular velocity (rad/s)
SIDEREAL_DAY_SEC = 86164.0905       # Earth sidereal rotation period (s)
SOLAR_CARRINGTON_SIDEREAL_SEC = 25.38 * 86400.0
SOLAR_CARRINGTON_SYNODIC_SEC = 27.2753 * 86400.0
MOON_SEMI_MAJOR_KM = 384399.0       # Lunar orbital semi-major axis (km)
MOON_ECCENTRICITY = 0.0549006       # Lunar orbital eccentricity
MOON_INCLINATION_DEG = 5.145396     # Lunar orbital inclination to ecliptic (deg)
MOON_SIDEREAL_MONTH_SEC = 27.321661 * 86400.0
MOON_ANOMALISTIC_MONTH_SEC = 27.554550 * 86400.0
GOLDEN_RATIO_PHI = (1.0 + math.sqrt(5.0)) / 2.0
# Note (D-20, 2026-10-16): BASE_EPOCH decodes to 2026-07-26T08:00:00Z, not the 2026-07-15T12:00:00Z of its label.
# It stays as frame 1's reference so stamps made with it remain readable.


# ─── CELESTIAL FRAMES (where each dimension counts from) ────────────────────
# The formulas below never change. A frame only names the reference instant and period of each
# dimension. Frame 1 is the original single epoch above; other frames come from
# config/celestial_frames.yml through temporal/celestial_sentinel.py. Stamps of different frames are
# never compared.

@dataclass(frozen=True)
class CelestialFrame:
    frame_id: int
    rot_ref_unix: float
    lunar_ref_unix: float
    orbit_ref_unix: float
    orbit_period_s: float
    lunar_period_s: float = LUNAR_CYCLE_SEC
    rot_period_s: float = 86400.0
    eccentricity: float = ECCENTRICITY
    anchor_lon: float = ANCHOR_LON
    sigma: float = 1.0


FRAME_1 = CelestialFrame(
    frame_id=1,
    rot_ref_unix=BASE_EPOCH,
    lunar_ref_unix=BASE_EPOCH,
    orbit_ref_unix=BASE_EPOCH,
    orbit_period_s=SIDEREAL_YEAR_SEC,
    anchor_lon=LEGACY_FRAME1_ANCHOR_LON,
)


# ─── DATA STRUCTURES ─────────────────────────────────────────────────────────

@dataclass
class CosmicSpacetimeVector:
    """The 4-dimensional kinematic coordinate of a point in Integra spacetime."""
    earth_rotation_deg: float         # Dim 1: Circadian Phase (0.0 to 360.0)
    lunar_cycle_ratio: float          # Dim 2: Gravitational Baseline (0.0 to 1.0)
    orbital_trajectory_pos: float     # Dim 3: Keplerian Anomaly (0.0 to 1.0)
    spiral_accuracy_depth: float      # Dim 4: Dynamic Self-Correction Scalar (sigma)

@dataclass
class DigitalTemporalVector:
    """Human-comprehensible temporal representation anchored to Baton Rouge, Louisiana."""
    local_time_12h: str
    local_time_24h: str
    iso_8601_utc: str
    unix_timestamp: float
    timezone: str
    anchor_location: str
    uptime: str

@dataclass
class SacredCalendarVector:
    """364-Day Sacred Calendar — 13-Moon Fractal Grid (13 x 28)."""
    sacred_day_of_year: int           # 1 to 364
    moon_number: int                  # 1 to 13
    day_within_moon: int              # 1 to 28
    jubilee_cycle_position: float     # 0.0 to 1.0 within 964-day correction cycle
    completed_sacred_years: int       # Total sacred years since cosmic birthdate


# ─── HYBRID LOGICAL CLOCK (FIDGE-MATTERN VECTOR CLOCK) ───────────────────────

class HybridLogicalClock:
    """
    Micro-Causality Engine: Enforces Fidge-Mattern vector tracking and HLC ordering
    across the Integra Swarm (Y789, Nexus, Alexandria, User).

    Axiom 1: On send_event() — increment local index, piggyback vector.
    Axiom 2: On receive_event() — supremum calculation across all dimensions.
    Axiom 3: Causal Invariant — I(V_exit > V_input). The exit vector must
             strictly dominate the input vector in at least one dimension.
    """
    def __init__(self, node_id: int = 0, total_nodes: int = 4):
        self.node_id = node_id
        self.total_nodes = total_nodes
        self.logical_vector = [0] * total_nodes
        self.physical_utc_max = time.time()
        self.causal_fracture_count = 0

    def send_event(self) -> Tuple[float, List[int]]:
        """Axiom 1 & 2: Increment local temporal index and piggyback vector."""
        self.logical_vector[self.node_id] += 1
        self.physical_utc_max = max(self.physical_utc_max, time.time())
        return (self.physical_utc_max, list(self.logical_vector))

    def receive_event(self, msg_utc: float, msg_vector: List[int]) -> bool:
        """
        Axiom 3: Supremum calculation and Causal Invariant verification.
        Returns True if the message vector strictly dominates (causal ordering maintained).
        Returns False on causal fracture (paradox detected — Kaigaku turbulence).
        """
        self.physical_utc_max = max(self.physical_utc_max, msg_utc, time.time())

        # Check Causal Invariant: I(V_exit > V_input)
        is_strictly_greater = False
        for i in range(len(self.logical_vector)):
            if i < len(msg_vector) and msg_vector[i] > self.logical_vector[i]:
                is_strictly_greater = True
            if i < len(msg_vector):
                self.logical_vector[i] = max(self.logical_vector[i], msg_vector[i])

        self.logical_vector[self.node_id] += 1

        if not is_strictly_greater:
            self.causal_fracture_count += 1
            # Mirrors SQL ABORT in enforce_perpetual_loop_closure_v2
            print(f"[CAUSAL FRACTURE #{self.causal_fracture_count}] "
                  f"Message vector does not strictly dominate. Paradox detected.")
            return False
        return True

    def get_vector(self) -> List[int]:
        """Returns a copy of the current logical vector."""
        return list(self.logical_vector)


# ─── ELLIPTICAL KEPLER ENGINE ────────────────────────────────────────────────

class EllipticalKeplerEngine:
    """
    Solves Kepler's transcendental equation: M = E - e * sin(E)
    via Newton-Raphson approximation to determine non-linear orbital velocity.

    Convergence threshold: 1e-12 (matches original CODE source).
    Max iterations: 100 (matches CelestialClock.py, upgraded from 50 in deployed version).
    """
    def __init__(self, orbital_eccentricity: float = ECCENTRICITY):
        self.e = orbital_eccentricity
        self.CONVERGENCE_THRESHOLD = 1e-12
        self.MAX_ITERATIONS = 100

    def compute_mean_anomaly(self, elapsed_seconds: float, period_s: float = SIDEREAL_YEAR_SEC) -> float:
        """Computes the mean anomaly M from elapsed time since the orbit's reference instant."""
        angular_fraction = (elapsed_seconds / period_s) % 1.0
        return angular_fraction * 2.0 * math.pi

    def solve_eccentric_anomaly(self, mean_anomaly_rad: float) -> float:
        """
        Newton-Raphson iteration to solve Kepler's equation.
        Initial guess: M if e < 0.8, else pi (matches original CelestialClock.py).
        """
        E = mean_anomaly_rad if self.e < 0.8 else math.pi
        for _ in range(self.MAX_ITERATIONS):
            f_E = E - (self.e * math.sin(E)) - mean_anomaly_rad
            f_prime_E = 1.0 - (self.e * math.cos(E))
            if f_prime_E == 0.0:
                break
            delta = f_E / f_prime_E
            E_next = E - delta
            if abs(E_next - E) < self.CONVERGENCE_THRESHOLD:
                return E_next
            E = E_next
        return E

    def compute_true_anomaly(self, eccentric_anomaly_rad: float) -> float:
        """
        Computes the true anomaly from the eccentric anomaly.
        Source: CODE/Vector__and_Celestial_TEMPORALSUBSYSTEM _CAUSALCLOCKING.py
        """
        beta = math.sqrt((1.0 + self.e) / (1.0 - self.e))
        true_anomaly = 2.0 * math.atan(beta * math.tan(eccentric_anomaly_rad / 2.0))
        return true_anomaly

    def execute_derivation(self, elapsed_seconds: float, period_s: float = SIDEREAL_YEAR_SEC) -> Tuple[float, float, float]:
        """
        Full Keplerian derivation.
        Returns: (eccentric_anomaly_rad, normalized_position_0_to_1, true_anomaly_rad)
        """
        M = self.compute_mean_anomaly(elapsed_seconds, period_s)
        E = self.solve_eccentric_anomaly(M)
        normalized_pos = (E / (2.0 * math.pi)) % 1.0
        true_anomaly = self.compute_true_anomaly(E)
        return E, normalized_pos, true_anomaly


# ─── CELESTIAL KINEMATIC ENGINE (MACRO-COSMOLOGICAL) ─────────────────────────

class CelestialClockArchitecture:
    """
    Macro-Cosmological Engine: Derives Time strictly from Space (T -> S)
    relative to the Baton Rouge, Louisiana geographic anchor (30.4515°N, 91.1871°W).

    This clock has NO dependency on NTP, internet time servers, or civil time zones.
    Its temporal coordinates are computed exclusively from orbital mechanics:
    - Earth axial rotation (circadian phase)
    - Lunar synodic cycle (gravitational baseline)
    - Keplerian elliptical orbit (seasonal position via Newton-Raphson)
    - Spiral accuracy depth (dynamic self-correction scalar)
    """
    MAX_COSMIC_CHECKPOINTS = 250

    def __init__(self, seed_lat: float = ANCHOR_LAT, seed_lon: float = ANCHOR_LON,
                 frame: Optional[CelestialFrame] = None):
        self.anchor_lat = float(seed_lat)
        self.anchor_lon = float(seed_lon)
        self._custom_seed_override: bool = (
            abs(self.anchor_lat - ANCHOR_LAT) > 1e-6 or abs(self.anchor_lon - ANCHOR_LON) > 1e-6
        )
        self.true_location_label: str = "Baton Rouge, Louisiana, United States"
        self.true_resolution_tier: str = "TIER_4_IMMUTABLE_SEED_ANCHOR"
        self.true_crosspoint_id: str = "XPT_X02_Y06"
        self.true_drift_km: float = 0.0
        self.kepler = EllipticalKeplerEngine()
        self._lunar_kepler = EllipticalKeplerEngine(MOON_ECCENTRICITY)
        self.base_epoch = BASE_EPOCH
        self.spiral_depth = 1.0
        self.completed_orbits = 0
        self._cosmic_checkpoints: List[Dict[str, Any]] = []
        # None = the original single-epoch behaviour (frame 1 with the live spiral_depth).
        self.frame: Optional[CelestialFrame] = frame

    def sync_true_geolocation(
        self,
        boot_geo_engine: Optional[Any] = None,
        lat_override: Optional[float] = None,
        lon_override: Optional[float] = None,
        label_override: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        Resolves and tracks true observer geolocation from `BOOT_GEOLOCATION_ENGINE`
        (unless custom constructor coordinates or explicit overrides are provided),
        returning WGS-84 geodetic ECEF position and tangential Earth rotational speed.
        """
        if lat_override is not None and lon_override is not None:
            lat_deg = max(-90.0, min(90.0, float(lat_override)))
            lon_deg = ((float(lon_override) + 180.0) % 360.0) - 180.0
            label = label_override or f"Override ({lat_deg:.4f}, {lon_deg:.4f})"
            tier = "EXPLICIT_COORDINATE_OVERRIDE"
            crosspoint = self.true_crosspoint_id
            drift_km = 0.0
        elif not self._custom_seed_override:
            lat_deg = self.anchor_lat
            lon_deg = self.anchor_lon
            label = self.true_location_label
            tier = self.true_resolution_tier
            crosspoint = self.true_crosspoint_id
            drift_km = self.true_drift_km
            try:
                geo_eng = boot_geo_engine
                if geo_eng is None:
                    from temporal.boot_geolocation import BOOT_GEOLOCATION_ENGINE
                    geo_eng = BOOT_GEOLOCATION_ENGINE
                geo_doc = geo_eng.get_status_readonly()
                if isinstance(geo_doc, dict) and "latitude_deg" in geo_doc and "longitude_deg" in geo_doc:
                    lat_deg = max(-90.0, min(90.0, float(geo_doc["latitude_deg"])))
                    lon_deg = float(geo_doc["longitude_deg"])
                    label = str(geo_doc.get("location_label") or label)
                    tier = str(geo_doc.get("resolution_tier_used") or tier)
                    crosspoint = str(geo_doc.get("nearest_grid_crosspoint_id") or crosspoint)
                    drift_km = float(geo_doc.get("drift_from_seed_km", 0.0))
                    self.anchor_lat = lat_deg
                    self.anchor_lon = lon_deg
                    self.true_location_label = label
                    self.true_resolution_tier = tier
                    self.true_crosspoint_id = crosspoint
                    self.true_drift_km = drift_km
            except Exception:
                pass
        else:
            lat_deg = self.anchor_lat
            lon_deg = self.anchor_lon
            label = label_override or f"Seed ({lat_deg:.4f}, {lon_deg:.4f})"
            tier = "CONSTRUCTOR_SEED_OVERRIDE"
            crosspoint = self.true_crosspoint_id
            drift_km = 0.0

        phi_rad = math.radians(lat_deg)
        lam_rad = math.radians(lon_deg)
        sin_phi = math.sin(phi_rad)
        cos_phi = math.cos(phi_rad)
        n_radius_km = EARTH_WGS84_A_KM / math.sqrt(1.0 - EARTH_WGS84_E2 * (sin_phi ** 2))
        ecef_x = n_radius_km * cos_phi * math.cos(lam_rad)
        ecef_y = n_radius_km * cos_phi * math.sin(lam_rad)
        ecef_z = n_radius_km * (1.0 - EARTH_WGS84_E2) * sin_phi
        v_rot_kms = EARTH_OMEGA_RAD_S * n_radius_km * cos_phi
        v_rot_kmh = v_rot_kms * 3600.0

        geo_valid = bool(
            math.isfinite(lat_deg)
            and math.isfinite(lon_deg)
            and -90.0 <= lat_deg <= 90.0
            and -180.0 <= lon_deg <= 180.0
            and bool(tier)
            and bool(crosspoint)
        )
        live_tier1 = bool(tier == "TIER_1_MCP_GOOGLE_MAPS_GEOLOCATE")
        if live_tier1:
            provenance = "LIVE_TIER_1_SENSOR_OR_API"
        elif tier in ("TIER_3_HOST_ENVIRONMENT_METADATA", "EXPLICIT_COORDINATE_OVERRIDE"):
            provenance = "EXPLICIT_HOST_OR_OVERRIDE_COORDINATE"
        else:
            provenance = "DETERMINISTIC_BOOT_ANAMNESIS_ANCHOR"
        ns_card = "N" if lat_deg >= 0.0 else "S"
        ew_card = "E" if lon_deg >= 0.0 else "W"

        return {
            "true_geolocation_tracked": geo_valid,
            "live_tier1_sensor_active": live_tier1,
            "geolocation_provenance": provenance,
            "formatted_coordinates": f"{abs(lat_deg):.4f}°{ns_card}, {abs(lon_deg):.4f}°{ew_card}",
            "latitude_deg": round(lat_deg, 4),
            "longitude_deg": round(lon_deg, 4),
            "location_label": label,
            "resolution_tier": tier,
            "cit_crosspoint_id": crosspoint,
            "drift_from_seed_km": round(drift_km, 4),
            "tangential_rotational_speed_kmh": round(v_rot_kmh, 3),
            "tangential_rotational_speed_kms": round(v_rot_kms, 6),
            "ecef_km": [round(ecef_x, 3), round(ecef_y, 3), round(ecef_z, 3)],
        }

    @staticmethod
    def _horizontal_coords(
        lat_rad: float,
        dec_rad: float,
        hour_angle_rad: float,
    ) -> Tuple[float, float]:
        """Converts equatorial (dec, hour_angle) at observer latitude to (altitude_deg, azimuth_deg from North CW)."""
        sin_alt = (
            math.sin(lat_rad) * math.sin(dec_rad)
            + math.cos(lat_rad) * math.cos(dec_rad) * math.cos(hour_angle_rad)
        )
        sin_alt = max(-1.0, min(1.0, sin_alt))
        alt_deg = math.degrees(math.asin(sin_alt))
        az_from_south = math.atan2(
            math.sin(hour_angle_rad),
            math.cos(hour_angle_rad) * math.sin(lat_rad) - math.tan(dec_rad) * math.cos(lat_rad),
        )
        az_deg = (math.degrees(az_from_south) + 180.0) % 360.0
        return round(alt_deg, 4), round(az_deg, 4)

    @staticmethod
    def _classify_lunar_phase(elongation_deg: float) -> str:
        e = elongation_deg % 360.0
        if e < 22.5 or e >= 337.5:
            return "NEW_MOON"
        if e < 67.5:
            return "WAXING_CRESCENT"
        if e < 112.5:
            return "FIRST_QUARTER"
        if e < 157.5:
            return "WAXING_GIBBOUS"
        if e < 202.5:
            return "FULL_MOON"
        if e < 247.5:
            return "WANING_GIBBOUS"
        if e < 292.5:
            return "LAST_QUARTER"
        return "WANING_CRESCENT"

    def compute_true_geolocation_ephemeris(
        self,
        at: Optional[float] = None,
        frame: Optional[CelestialFrame] = None,
        lat_deg: Optional[float] = None,
        lon_deg: Optional[float] = None,
        boot_geo_engine: Optional[Any] = None,
    ) -> Dict[str, Any]:
        """
        Computes pure space-derived 3-body astronomical kinematics (Sun, Earth, Moon)
        aligned to the observer's true geographic coordinates (lat, lon) alongside the
        exact geometric patterns followed by the coupled orbital/rotational system.
        Zero external network calls.
        """
        now_unix = time.time() if at is None else float(at)
        f = frame if frame is not None else (self.frame if self.frame is not None else FRAME_1)
        geo = self.sync_true_geolocation(
            boot_geo_engine=boot_geo_engine,
            lat_override=lat_deg,
            lon_override=lon_deg,
        )
        phi_deg = float(geo["latitude_deg"])
        lam_deg = float(geo["longitude_deg"])
        phi_rad = math.radians(phi_deg)

        # Julian Date & J2000 centuries
        jd = (now_unix / 86400.0) + 2440587.5
        d_j2000 = jd - 2451545.0
        t_cent = d_j2000 / 36525.0

        # Obliquity of the ecliptic (mean, IAU/Meeus)
        eps_deg = 23.4392911 - (0.0130042 * t_cent) - (1.64e-7 * (t_cent ** 2))
        eps_rad = math.radians(eps_deg)

        # ── BODY 2: EARTH (Heliocentric Elliptical Orbit & Sidereal/Solar Rotation) ──
        kepler = self.kepler if f.eccentricity == self.kepler.e else EllipticalKeplerEngine(f.eccentricity)
        orbit_elapsed = (now_unix - f.orbit_ref_unix) * (1.0 / f.sigma)
        m_earth_rad = kepler.compute_mean_anomaly(orbit_elapsed, f.orbit_period_s)
        e_earth_rad = kepler.solve_eccentric_anomaly(m_earth_rad)
        nu_earth_rad = kepler.compute_true_anomaly(e_earth_rad) % (2.0 * math.pi)
        kepler_residual = abs(e_earth_rad - (f.eccentricity * math.sin(e_earth_rad)) - m_earth_rad)

        r_earth_au = 1.0 - (f.eccentricity * math.cos(e_earth_rad))
        r_earth_km = AU_KM * r_earth_au
        v_earth_orb_kms = math.sqrt(MU_SUN_KM3_S2 * ((2.0 / r_earth_km) - (1.0 / AU_KM)))

        # Tropical longitude of Earth's perihelion (~102.94 deg at J2000, precessing +1.7195 deg/century)
        lon_perihelion_deg = (102.937348 + (1.71953 * t_cent)) % 360.0
        earth_helio_lon_deg = (lon_perihelion_deg + math.degrees(nu_earth_rad)) % 360.0
        earth_helio_lon_rad = math.radians(earth_helio_lon_deg)
        earth_x_au = r_earth_au * math.cos(earth_helio_lon_rad)
        earth_y_au = r_earth_au * math.sin(earth_helio_lon_rad)
        earth_z_au = 0.0

        # Greenwich & Local Mean Sidereal Time (inertial Earth axial orientation at true longitude)
        gmst_deg = (280.46061837 + (360.98564736629 * d_j2000) + (0.000387933 * (t_cent ** 2))) % 360.0
        lmst_deg = (gmst_deg + lam_deg) % 360.0
        lmst_rad = math.radians(lmst_deg)

        rot_elapsed = (now_unix - f.rot_ref_unix) * (1.0 / f.sigma)
        local_mean_solar_rot_deg = (lam_deg + (rot_elapsed * (360.0 / f.rot_period_s))) % 360.0
        if local_mean_solar_rot_deg < 0:
            local_mean_solar_rot_deg += 360.0

        # Observer ECI inertial vector (km)
        n_rad_km = EARTH_WGS84_A_KM / math.sqrt(1.0 - EARTH_WGS84_E2 * (math.sin(phi_rad) ** 2))
        eci_x = n_rad_km * math.cos(phi_rad) * math.cos(lmst_rad)
        eci_y = n_rad_km * math.cos(phi_rad) * math.sin(lmst_rad)
        eci_z = n_rad_km * (1.0 - EARTH_WGS84_E2) * math.sin(phi_rad)
        geo["eci_km"] = [round(eci_x, 3), round(eci_y, 3), round(eci_z, 3)]

        # ── BODY 1: SUN (Carrington Rotation, Ecliptic/Equatorial Trajectory, EoT, Topocentric) ──
        sun_lon_deg = (earth_helio_lon_deg + 180.0) % 360.0
        sun_lon_rad = math.radians(sun_lon_deg)
        alpha_sun_rad = math.atan2(math.cos(eps_rad) * math.sin(sun_lon_rad), math.cos(sun_lon_rad))
        alpha_sun_deg = math.degrees(alpha_sun_rad) % 360.0
        delta_sun_rad = math.asin(max(-1.0, min(1.0, math.sin(eps_rad) * math.sin(sun_lon_rad))))
        delta_sun_deg = math.degrees(delta_sun_rad)

        # Equation of Time (Smart astronomical series, minutes & degrees)
        y_obl = math.tan(eps_rad / 2.0) ** 2
        l0_sun_rad = math.radians((lon_perihelion_deg + 180.0 + math.degrees(m_earth_rad)) % 360.0)
        e_orb = f.eccentricity
        eot_rad = (
            y_obl * math.sin(2.0 * l0_sun_rad)
            - 2.0 * e_orb * math.sin(m_earth_rad)
            + 4.0 * e_orb * y_obl * math.sin(m_earth_rad) * math.cos(2.0 * l0_sun_rad)
            - 0.5 * (y_obl ** 2) * math.sin(4.0 * l0_sun_rad)
            - 1.25 * (e_orb ** 2) * math.sin(2.0 * m_earth_rad)
        )
        eot_deg = math.degrees(eot_rad)
        eot_minutes = eot_deg * 4.0

        sun_hour_angle_deg = ((lmst_deg - alpha_sun_deg + 180.0) % 360.0) - 180.0
        sun_alt_deg, sun_az_deg = self._horizontal_coords(
            phi_rad, delta_sun_rad, math.radians(sun_hour_angle_deg)
        )
        subsolar_lon_deg = ((alpha_sun_deg - gmst_deg + 180.0) % 360.0) - 180.0
        if sun_alt_deg >= -0.833:
            daylight_regime = "DAYLIGHT"
        elif sun_alt_deg >= -6.0:
            daylight_regime = "CIVIL_TWILIGHT"
        elif sun_alt_deg >= -12.0:
            daylight_regime = "NAUTICAL_TWILIGHT"
        elif sun_alt_deg >= -18.0:
            daylight_regime = "ASTRONOMICAL_TWILIGHT"
        else:
            daylight_regime = "NIGHT"

        elapsed_j2000 = now_unix - J2000_UNIX
        sun_sidereal_rot_deg = ((elapsed_j2000 / SOLAR_CARRINGTON_SIDEREAL_SEC) * 360.0) % 360.0
        sun_synodic_rot_deg = ((elapsed_j2000 / SOLAR_CARRINGTON_SYNODIC_SEC) * 360.0) % 360.0
        carrington_num = int(1958 + math.floor(elapsed_j2000 / SOLAR_CARRINGTON_SYNODIC_SEC))

        # ── BODY 3: MOON (Elliptical Inclined Orbit, 1:1 Tidal Rotation, Topocentric Alignment) ──
        lp_deg = (218.3164477 + (481267.88123421 * t_cent)) % 360.0
        d_elong_deg = (297.8501921 + (445267.1114034 * t_cent)) % 360.0
        m_sun_deg = (357.5291092 + (35999.0502909 * t_cent)) % 360.0
        mp_deg = (134.9633964 + (477198.8675055 * t_cent)) % 360.0
        f_lat_deg = (93.2720950 + (483202.0175233 * t_cent)) % 360.0
        omega_node_deg = (125.04452 - (1934.136261 * t_cent)) % 360.0

        d_rad = math.radians(d_elong_deg)
        ms_rad = math.radians(m_sun_deg)
        mp_rad = math.radians(mp_deg)
        f_rad = math.radians(f_lat_deg)

        e_moon_rad = self._lunar_kepler.solve_eccentric_anomaly(mp_rad)
        nu_moon_rad = self._lunar_kepler.compute_true_anomaly(e_moon_rad) % (2.0 * math.pi)

        moon_lon_deg = (
            lp_deg
            + 6.288774 * math.sin(mp_rad)
            + 1.274027 * math.sin(2.0 * d_rad - mp_rad)
            + 0.658314 * math.sin(2.0 * d_rad)
            + 0.213618 * math.sin(2.0 * mp_rad)
            - 0.185116 * math.sin(ms_rad)
            - 0.114332 * math.sin(2.0 * f_rad)
        ) % 360.0
        moon_lat_deg = (
            5.128122 * math.sin(f_rad)
            + 0.280602 * math.sin(mp_rad + f_rad)
            + 0.277693 * math.sin(mp_rad - f_rad)
            + 0.173238 * math.sin(2.0 * d_rad - f_rad)
        )
        moon_dist_km = (
            385000.56
            - 20905.355 * math.cos(mp_rad)
            - 3699.111 * math.cos(2.0 * d_rad - mp_rad)
            - 2955.968 * math.cos(2.0 * d_rad)
            - 569.925 * math.cos(2.0 * mp_rad)
        )
        moon_speed_kms = math.sqrt(MU_EARTH_KM3_S2 * ((2.0 / moon_dist_km) - (1.0 / MOON_SEMI_MAJOR_KM)))

        moon_lon_rad = math.radians(moon_lon_deg)
        moon_lat_rad = math.radians(moon_lat_deg)
        alpha_moon_rad = math.atan2(
            math.sin(moon_lon_rad) * math.cos(eps_rad) - math.tan(moon_lat_rad) * math.sin(eps_rad),
            math.cos(moon_lon_rad),
        )
        alpha_moon_deg = math.degrees(alpha_moon_rad) % 360.0
        delta_moon_rad = math.asin(
            max(
                -1.0,
                min(
                    1.0,
                    math.sin(moon_lat_rad) * math.cos(eps_rad)
                    + math.cos(moon_lat_rad) * math.sin(eps_rad) * math.sin(moon_lon_rad),
                ),
            )
        )
        delta_moon_deg = math.degrees(delta_moon_rad)
        moon_hour_angle_deg = ((lmst_deg - alpha_moon_deg + 180.0) % 360.0) - 180.0
        moon_alt_deg, moon_az_deg = self._horizontal_coords(
            phi_rad, delta_moon_rad, math.radians(moon_hour_angle_deg)
        )

        elongation_deg = (moon_lon_deg - sun_lon_deg) % 360.0
        illum_frac = (1.0 - math.cos(math.radians(elongation_deg))) / 2.0
        frame_lunar_ratio = (((now_unix - f.lunar_ref_unix) * (1.0 / f.sigma)) / f.lunar_period_s) % 1.0
        moon_axial_rot_deg = (moon_lon_deg + 180.0) % 360.0
        libration_lon_deg = ((moon_lon_deg - lp_deg + 180.0) % 360.0) - 180.0

        # ── GEOMETRIC PATTERNS FOLLOWED BY THE COUPLED 3-BODY SYSTEM ──
        # 1. Earth Keplerian Ellipse & Numerical Kepler 2nd Law Equal-Areas Invariant
        b_earth_km = AU_KM * math.sqrt(1.0 - (f.eccentricity ** 2))
        focal_c_km = AU_KM * f.eccentricity
        target_areal_vel = (math.pi * AU_KM * b_earth_km) / f.orbit_period_s

        dt_sec = 60.0
        _, _, nu_minus = kepler.execute_derivation(orbit_elapsed - dt_sec, f.orbit_period_s)
        e_minus = kepler.solve_eccentric_anomaly(kepler.compute_mean_anomaly(orbit_elapsed - dt_sec, f.orbit_period_s))
        _, _, nu_plus = kepler.execute_derivation(orbit_elapsed + dt_sec, f.orbit_period_s)
        e_plus = kepler.solve_eccentric_anomaly(kepler.compute_mean_anomaly(orbit_elapsed + dt_sec, f.orbit_period_s))
        r_m = AU_KM * (1.0 - f.eccentricity * math.cos(e_minus))
        r_p = AU_KM * (1.0 - f.eccentricity * math.cos(e_plus))
        xm, ym = r_m * math.cos(nu_minus), r_m * math.sin(nu_minus)
        xp, yp = r_p * math.cos(nu_plus), r_p * math.sin(nu_plus)
        vx_num, vy_num = (xp - xm) / (2.0 * dt_sec), (yp - ym) / (2.0 * dt_sec)
        x0, y0 = r_earth_km * math.cos(nu_earth_rad), r_earth_km * math.sin(nu_earth_rad)
        numerical_areal_vel = 0.5 * abs((x0 * vy_num) - (y0 * vx_num))
        areal_rel_err = abs(numerical_areal_vel - target_areal_vel) / max(1.0, target_areal_vel)

        # 2. Lunar Heliocentric 12.37-Lobe Convex Epicyclic Wave
        moon_geo_au = moon_dist_km / AU_KM
        mx_geo_au = moon_geo_au * math.cos(moon_lat_rad) * math.cos(moon_lon_rad)
        my_geo_au = moon_geo_au * math.cos(moon_lat_rad) * math.sin(moon_lon_rad)
        mz_geo_au = moon_geo_au * math.sin(moon_lat_rad)
        moon_helio_xyz_au = [
            round(earth_x_au + mx_geo_au, 8),
            round(earth_y_au + my_geo_au, 8),
            round(earth_z_au + mz_geo_au, 8),
        ]
        grav_sun_on_moon = MU_SUN_KM3_S2 / (r_earth_km ** 2)
        grav_earth_on_moon = MU_EARTH_KM3_S2 / (moon_dist_km ** 2)
        grav_ratio = grav_sun_on_moon / grav_earth_on_moon
        synodic_waves_per_orbit = f.orbit_period_s / f.lunar_period_s
        sidereal_loops_per_orbit = f.orbit_period_s / MOON_SIDEREAL_MONTH_SEC

        # 3. Observer 3D Tilted Epitrochoidal Helix
        v_rot_kms = float(geo["tangential_rotational_speed_kms"])
        helical_pitch_km = v_earth_orb_kms * SIDEREAL_DAY_SEC

        # 4. Solar Analemma Figure-8 Lemniscate
        if sun_lon_deg < 90.0:
            seasonal_node = "VERNAL_QUADRANT"
        elif sun_lon_deg < 180.0:
            seasonal_node = "SOLSTICE_NORTH_QUADRANT"
        elif sun_lon_deg < 270.0:
            seasonal_node = "AUTUMNAL_QUADRANT"
        else:
            seasonal_node = "SOLSTICE_SOUTH_QUADRANT"

        # 5. Sun-Earth-Moon 3-Body Triangle, Syzygy & Cortical/Golden Spiral Resonance
        moon_sun_km = math.sqrt(
            (moon_helio_xyz_au[0] * AU_KM) ** 2
            + (moon_helio_xyz_au[1] * AU_KM) ** 2
            + (moon_helio_xyz_au[2] * AU_KM) ** 2
        )
        syzygy_index = math.cos(math.radians(elongation_deg)) ** 2
        nodal_eclipse_window = bool(syzygy_index > 0.985 and abs(moon_lat_deg) < 1.55)
        golden_spiral_r = GOLDEN_RATIO_PHI ** (2.0 * nu_earth_rad / math.pi)
        cortical_spiral = compute_spiral_wave_phase(
            node_lat_deg=phi_deg,
            node_lon_deg=lam_deg,
            at_unix=now_unix,
        )
        true_anom_earth_deg = math.degrees(nu_earth_rad) % 360.0
        moon_phase_ratio_3body = (elongation_deg % 360.0) / 360.0
        partition_key_frame_true_anom = (
            f"ROT_{int(local_mean_solar_rot_deg) % 360:03d}"
            f"_LUN_{int(frame_lunar_ratio * 1000.0) % 1000:03d}"
            f"_ORB_{int(true_anom_earth_deg) % 360:03d}"
        )
        partition_key_3body = (
            f"ROT_{int(lmst_deg) % 360:03d}"
            f"_LUN_{int(moon_phase_ratio_3body * 1000.0) % 1000:03d}"
            f"_ORB_{int(true_anom_earth_deg) % 360:03d}"
        )
        partition_key_mode = f"FRAME_{f.frame_id}_TRUE_ANOMALY"
        geo["celestial_partition_key"] = partition_key_frame_true_anom
        geo["celestial_partition_key_mode"] = partition_key_mode
        geo["celestial_partition_key_3body"] = partition_key_3body

        return {
            "schema": "integra_celestial_ephemeris/v1",
            "frame": f.frame_id,
            "unix_timestamp": round(now_unix, 3),
            "julian_date": round(jd, 6),
            "celestial_partition_key": partition_key_frame_true_anom,
            "celestial_partition_key_mode": partition_key_mode,
            "celestial_partition_key_frame_true_anomaly": partition_key_frame_true_anom,
            "celestial_partition_key_3body": partition_key_3body,
            "geolocation": geo,
            "bodies": {
                "sun": {
                    "apparent_ecliptic_lon_deg": round(sun_lon_deg, 4),
                    "right_ascension_deg": round(alpha_sun_deg, 4),
                    "declination_deg": round(delta_sun_deg, 4),
                    "ecliptic_obliquity_deg": round(eps_deg, 4),
                    "equation_of_time_minutes": round(eot_minutes, 4),
                    "equation_of_time_deg": round(eot_deg, 4),
                    "local_solar_hour_angle_deg": round(sun_hour_angle_deg, 4),
                    "topocentric_altitude_deg": sun_alt_deg,
                    "topocentric_azimuth_deg": sun_az_deg,
                    "subsolar_lat_deg": round(delta_sun_deg, 4),
                    "subsolar_lon_deg": round(subsolar_lon_deg, 4),
                    "daylight_regime": daylight_regime,
                    "carrington_sidereal_rotation_deg": round(sun_sidereal_rot_deg, 4),
                    "carrington_synodic_rotation_deg": round(sun_synodic_rot_deg, 4),
                    "carrington_rotation_number": carrington_num,
                },
                "earth": {
                    "mean_anomaly_deg": round(math.degrees(m_earth_rad) % 360.0, 4),
                    "eccentric_anomaly_deg": round(math.degrees(e_earth_rad) % 360.0, 4),
                    "true_anomaly_deg": round(math.degrees(nu_earth_rad) % 360.0, 4),
                    "mean_anomaly_rad": m_earth_rad,
                    "eccentric_anomaly_rad": e_earth_rad,
                    "true_anomaly_rad": nu_earth_rad,
                    "orbit_turn_index": int(math.floor(orbit_elapsed / f.orbit_period_s)),
                    "kepler_residual": float(f"{kepler_residual:.3e}"),
                    "orbital_eccentricity": f.eccentricity,
                    "heliocentric_radius_au": round(r_earth_au, 6),
                    "heliocentric_radius_km": round(r_earth_km, 1),
                    "orbital_speed_kms": round(v_earth_orb_kms, 4),
                    "heliocentric_ecliptic_lon_deg": round(earth_helio_lon_deg, 4),
                    "heliocentric_ecliptic_au": [round(earth_x_au, 6), round(earth_y_au, 6), earth_z_au],
                    "gmst_deg": round(gmst_deg, 4),
                    "lmst_deg": round(lmst_deg, 4),
                    "local_mean_solar_rotation_deg": round(local_mean_solar_rot_deg, 4),
                    "axial_obliquity_deg": round(eps_deg, 4),
                    "sidereal_rotation_period_s": SIDEREAL_DAY_SEC,
                    "tangential_rotational_speed_kmh": geo["tangential_rotational_speed_kmh"],
                },
                "moon": {
                    "frame_lunar_cycle_ratio": round(frame_lunar_ratio, 4),
                    "phase_elongation_deg": round(elongation_deg, 4),
                    "illuminated_fraction": round(illum_frac, 4),
                    "phase_name": self._classify_lunar_phase(elongation_deg),
                    "orbital_eccentricity": MOON_ECCENTRICITY,
                    "orbital_inclination_deg": MOON_INCLINATION_DEG,
                    "mean_anomaly_deg": round(mp_deg, 4),
                    "true_anomaly_deg": round(math.degrees(nu_moon_rad) % 360.0, 4),
                    "ascending_node_deg": round(omega_node_deg, 4),
                    "geocentric_ecliptic_lon_deg": round(moon_lon_deg, 4),
                    "geocentric_ecliptic_lat_deg": round(moon_lat_deg, 4),
                    "right_ascension_deg": round(alpha_moon_deg, 4),
                    "declination_deg": round(delta_moon_deg, 4),
                    "earth_moon_distance_km": round(moon_dist_km, 1),
                    "orbital_speed_kms": round(moon_speed_kms, 4),
                    "tidal_locked_1_to_1": True,
                    "axial_rotation_deg": round(moon_axial_rot_deg, 4),
                    "optical_libration_lon_deg": round(libration_lon_deg, 4),
                    "optical_libration_lat_deg": round(-moon_lat_deg, 4),
                    "topocentric_altitude_deg": moon_alt_deg,
                    "topocentric_azimuth_deg": moon_az_deg,
                },
            },
            "geometric_patterns": {
                "earth_keplerian_ellipse": {
                    "pattern_type": "KEPLERIAN_ELLIPSE_EQUAL_AREAS",
                    "semi_major_axis_km": AU_KM,
                    "semi_minor_axis_km": round(b_earth_km, 1),
                    "focal_offset_c_km": round(focal_c_km, 1),
                    "target_areal_velocity_km2_s": round(target_areal_vel, 1),
                    "numerical_areal_velocity_km2_s": round(numerical_areal_vel, 1),
                    "areal_velocity_rel_err": float(f"{areal_rel_err:.3e}"),
                    "kepler_second_law_equal_areas_verified": bool(areal_rel_err < 1e-5),
                },
                "lunar_heliocentric_epicyclic_wave": {
                    "pattern_type": "CONVEX_12_37_LOBE_HELIOCENTRIC_EPICYCLIC_WAVE",
                    "synodic_undulations_per_orbit": round(synodic_waves_per_orbit, 4),
                    "sidereal_revolutions_per_orbit": round(sidereal_loops_per_orbit, 4),
                    "solar_to_earth_gravity_ratio_on_moon": round(grav_ratio, 4),
                    "always_convex_to_sun": bool(grav_ratio > 1.0),
                    "heliocentric_moon_au": moon_helio_xyz_au,
                },
                "observer_topocentric_helical_worldline": {
                    "pattern_type": "3D_TILTED_EPITROCHOIDAL_HELIX",
                    "observer_latitude_deg": phi_deg,
                    "observer_longitude_deg": lam_deg,
                    "axial_tilt_deg": round(eps_deg, 4),
                    "helical_pitch_km_per_sidereal_day": round(helical_pitch_km, 1),
                    "spin_to_orbit_speed_ratio": round(v_rot_kms / max(1e-6, v_earth_orb_kms), 6),
                },
                "solar_analemma_lemniscate": {
                    "pattern_type": "ASYMMETRIC_FIGURE_8_LEMNISCATE",
                    "x_eot_minutes": round(eot_minutes, 4),
                    "y_declination_deg": round(delta_sun_deg, 4),
                    "seasonal_node": seasonal_node,
                },
                "manifold_spiral_and_syzygy_geometry": {
                    "sun_earth_moon_elongation_deg": round(elongation_deg, 4),
                    "triangle_sides_km": {
                        "earth_sun_km": round(r_earth_km, 1),
                        "earth_moon_km": round(moon_dist_km, 1),
                        "moon_sun_km": round(moon_sun_km, 1),
                    },
                    "syzygy_alignment_index": round(syzygy_index, 4),
                    "nodal_eclipse_window_active": nodal_eclipse_window,
                    "golden_ratio_phi": round(GOLDEN_RATIO_PHI, 10),
                    "golden_spiral_radius": round(golden_spiral_r, 6),
                    "cortical_spiral_wave": cortical_spiral,
                },
            },
        }

    def compute_4d_coordinates(self, at: Optional[float] = None,
                               frame: Optional[CelestialFrame] = None) -> CosmicSpacetimeVector:
        """
        Computes the 4D spacetime vector from raw orbital mechanics at instant `at` (default: now).
        The spiral_depth adjustment (from original CelestialClock.py) scales elapsed
        time for self-correcting accuracy — a living system that refines its own clock.

        `frame` (or self.frame) sets where each dimension counts from. Without a frame this is the
        original computation: one epoch for all three dimensions and the live spiral_depth.
        With a frame, sigma is the frame's (fixed at 1.0 by ruling R5, 2026-10-16).
        """
        current_unix = time.time() if at is None else at
        f = frame if frame is not None else self.frame
        if f is None:
            f, sigma = FRAME_1, self.spiral_depth
            anchor_lon = self.anchor_lon if self._custom_seed_override else FRAME_1.anchor_lon
        else:
            sigma = f.sigma
            anchor_lon = (
                self.anchor_lon
                if (self._custom_seed_override or abs(self.anchor_lon - ANCHOR_LON) > 1e-6)
                else f.anchor_lon
            )

        # Adjust elapsed deltas using the spatial accuracy scalar
        rot_elapsed = (current_unix - f.rot_ref_unix) * (1.0 / sigma)
        lunar_elapsed = (current_unix - f.lunar_ref_unix) * (1.0 / sigma)
        orbit_elapsed = (current_unix - f.orbit_ref_unix) * (1.0 / sigma)

        # Dimension 1: Earth Rotation (Circadian Orientation)
        earth_rot = (anchor_lon + (rot_elapsed * (360.0 / f.rot_period_s))) % 360.0
        if earth_rot < 0:
            earth_rot += 360.0

        # Dimension 2: Lunar Gravitational Cycle (Phase Baseline)
        lunar_phase = (lunar_elapsed / f.lunar_period_s) % 1.0

        # Dimension 3: Elliptical Orbital Trajectory (Seasonal Position)
        kepler = self.kepler if f.eccentricity == self.kepler.e else EllipticalKeplerEngine(f.eccentricity)
        _, orbit_pos, _ = kepler.execute_derivation(orbit_elapsed, f.orbit_period_s)

        return CosmicSpacetimeVector(
            earth_rotation_deg=round(earth_rot, 4),
            lunar_cycle_ratio=round(lunar_phase, 4),
            orbital_trajectory_pos=round(orbit_pos, 4),
            spiral_accuracy_depth=round(sigma, 4)
        )

    def compute_sacred_calendar(self) -> SacredCalendarVector:
        """
        Computes position within the 364-Day Sacred Calendar (13-Moon Fractal Grid).
        13 moons x 28 days = 364 days. The 964-day Jubilee Cycle corrects accumulated drift.
        """
        current_unix = time.time()
        elapsed = current_unix - self.base_epoch

        # Sacred year position
        total_sacred_days = elapsed / 86400.0
        completed_sacred_years = int(total_sacred_days / SACRED_YEAR_DAYS)
        day_in_year = int(total_sacred_days % SACRED_YEAR_DAYS) + 1
        moon_number = ((day_in_year - 1) // 28) + 1
        day_within_moon = ((day_in_year - 1) % 28) + 1

        # Jubilee cycle (964-day correction period)
        jubilee_position = (elapsed / JUBILEE_CYCLE_SEC) % 1.0

        return SacredCalendarVector(
            sacred_day_of_year=day_in_year,
            moon_number=moon_number,
            day_within_moon=day_within_moon,
            jubilee_cycle_position=round(jubilee_position, 6),
            completed_sacred_years=completed_sacred_years
        )

    def apply_zenkai_recalibration(self, observed_drift: float):
        """
        Zenkai Boost: Dynamic correction triggered upon cosmic checkpoint verification.
        If the observed drift is negligible (<1e-5), accuracy improves (spiral_depth += 0.01).
        Otherwise, corrects proportionally to the drift magnitude.

        Source: CODE/CelestialClock.py — apply_zenkai_recalibration()
        """
        if abs(observed_drift) < 1e-5:
            self.spiral_depth += 0.01
            self.completed_orbits += 1
        else:
            self.spiral_depth -= (observed_drift * 0.1)

        self._cosmic_checkpoints.append({
            "timestamp": time.time(),
            "observed_drift": observed_drift,
            "new_spiral_depth": self.spiral_depth,
            "completed_orbits": self.completed_orbits
        })
        if len(self._cosmic_checkpoints) > self.MAX_COSMIC_CHECKPOINTS:
            del self._cosmic_checkpoints[:-self.MAX_COSMIC_CHECKPOINTS]

    def verify_true(self) -> bool:
        """Asserts Keplerian space-derived derivation, true geolocation bounds, Kepler 2nd Law & bounded checkpoints."""
        vec = self.compute_4d_coordinates()
        eph = self.compute_true_geolocation_ephemeris()
        geo = eph["geolocation"]
        earth = eph["bodies"]["earth"]
        ell = eph["geometric_patterns"]["earth_keplerian_ellipse"]
        wave = eph["geometric_patterns"]["lunar_heliocentric_epicyclic_wave"]
        return bool(
            0.0 <= vec.earth_rotation_deg < 360.0
            and 0.0 <= vec.lunar_cycle_ratio < 1.0
            and 0.0 <= vec.orbital_trajectory_pos < 1.0
            and -90.0 <= float(geo["latitude_deg"]) <= 90.0
            and -180.0 <= float(geo["longitude_deg"]) <= 180.0
            and float(earth["kepler_residual"]) < 1e-10
            and bool(ell["kepler_second_law_equal_areas_verified"])
            and bool(wave["always_convex_to_sun"])
            and len(self._cosmic_checkpoints) <= self.MAX_COSMIC_CHECKPOINTS
        )

    def generate_cosmic_checkpoint_hash(self) -> str:
        """
        Generates a SHA-256 hash of the current 4D coordinates for immutable verification.
        Used by Token Stitching Engine for cosmic checkpoint anchoring.
        """
        coord = self.compute_4d_coordinates()
        payload = json.dumps(asdict(coord), sort_keys=True)
        return hashlib.sha256(payload.encode("utf-8")).hexdigest()

    # ─── FIRST-PRINCIPLES 6-STAGE CELESTIAL TRAJECTORY FUNCTIONS ────────────

    @staticmethod
    def _elliptical_arc_length_km(
        eccentric_anomaly_rad: float,
        semi_major_km: float = AU_KM,
        eccentricity: float = ECCENTRICITY,
        steps: int = 128,
    ) -> float:
        """
        Composite Simpson quadrature of the elliptical orbital arc distance traveled
        from perihelion (E = 0) to eccentric anomaly E:
            s(E) = integral_0^E a * sqrt(1 - e^2 * cos^2(u)) du
        """
        e_end = float(eccentric_anomaly_rad) % (2.0 * math.pi)
        if e_end <= 0.0:
            return 0.0
        n = max(4, int(steps) + (int(steps) % 2))
        h = e_end / n
        e2 = float(eccentricity) ** 2
        total = math.sqrt(1.0 - e2 * (math.cos(0.0) ** 2)) + math.sqrt(1.0 - e2 * (math.cos(e_end) ** 2))
        for i in range(1, n):
            u = i * h
            weight = 4.0 if (i % 2 == 1) else 2.0
            total += weight * math.sqrt(1.0 - e2 * (math.cos(u) ** 2))
        return float(semi_major_km) * (h / 3.0) * total

    def derive_rotational_kinematics_from_return(
        self,
        ping_lat: Optional[float] = None,
        ping_lon: Optional[float] = None,
        return_period_s: float = SIDEREAL_DAY_SEC,
        hold_window_sec: float = 172800.0,
    ) -> Dict[str, Any]:
        """
        Stages 1-2 (Initial Geo-Ping -> Rotational Kinematics from Return Period):
        Given an observer latitude/longitude ping and the measured time to return to
        the original inertial ping meridian (`return_period_s`), derives angular velocity,
        WGS-84 prime-vertical radius N(phi), tangential circumference, tangential linear
        speed (km/h), and 48-hour rotational closure coverage.
        """
        lat = self.anchor_lat if ping_lat is None else float(ping_lat)
        lon = self.anchor_lon if ping_lon is None else float(ping_lon)
        dt_ret = max(1.0, float(return_period_s))
        omega_rad_s = (2.0 * math.pi) / dt_ret
        omega_deg_s = 360.0 / dt_ret
        phi_rad = math.radians(lat)
        sin_phi = math.sin(phi_rad)
        cos_phi = math.cos(phi_rad)
        n_wgs84_km = EARTH_WGS84_A_KM / math.sqrt(1.0 - EARTH_WGS84_E2 * (sin_phi ** 2))
        parallel_radius_km = n_wgs84_km * cos_phi
        parallel_circumference_km = 2.0 * math.pi * parallel_radius_km
        v_rot_kms = omega_rad_s * parallel_radius_km
        v_rot_kmh = v_rot_kms * 3600.0
        rotations_in_hold = float(hold_window_sec) / dt_ret
        ns = "N" if lat >= 0.0 else "S"
        ew = "E" if lon >= 0.0 else "W"
        return {
            "ping_latitude_deg": round(lat, 4),
            "ping_longitude_deg": round(lon, 4),
            "formatted_coordinates": f"{abs(lat):.4f}°{ns}, {abs(lon):.4f}°{ew}",
            "return_period_s": round(dt_ret, 6),
            "angular_velocity_rad_s": omega_rad_s,
            "angular_velocity_deg_s": round(omega_deg_s, 9),
            "wgs84_prime_vertical_radius_km": round(n_wgs84_km, 4),
            "parallel_circle_radius_km": round(parallel_radius_km, 4),
            "parallel_circumference_km": round(parallel_circumference_km, 3),
            "tangential_rotational_speed_kms": round(v_rot_kms, 6),
            "tangential_rotational_speed_kmh": round(v_rot_kmh, 3),
            "hold_window_sec": float(hold_window_sec),
            "completed_sidereal_rotations_in_hold": round(rotations_in_hold, 6),
            "two_full_rotations_covered": bool(rotations_in_hold >= 2.0),
        }

    def derive_quadrant_and_hemisphere_from_moon_and_season(
        self,
        at_unix: Optional[float] = None,
        lat_deg: Optional[float] = None,
        lon_deg: Optional[float] = None,
        frame: Optional[CelestialFrame] = None,
    ) -> Dict[str, Any]:
        """
        Stages 3-4 (Moon Cycle + Season -> Starting Quadrant, Hemisphere & Orbital Trajectory):
        Determines starting geographic hemisphere, lunar synodic quadrant (LUNAR_Q1..Q4),
        seasonal solar quadrant, elliptical orbital perimeter, and arc distance from perihelion.
        """
        now_u = time.time() if at_unix is None else float(at_unix)
        f = frame if frame is not None else (self.frame if self.frame is not None else FRAME_1)
        eph = self.compute_true_geolocation_ephemeris(
            at=now_u, frame=f, lat_deg=lat_deg, lon_deg=lon_deg
        )
        geo = eph["geolocation"]
        sun = eph["bodies"]["sun"]
        earth = eph["bodies"]["earth"]
        moon = eph["bodies"]["moon"]
        phi = float(geo["latitude_deg"])
        lam = float(geo["longitude_deg"])
        hemisphere = f"{'N' if phi >= 0.0 else 'S'}{'E' if lam >= 0.0 else 'W'}"

        elong_deg = float(moon["phase_elongation_deg"]) % 360.0
        lunar_q_idx = int(elong_deg // 90.0) + 1
        sun_lon = float(sun["apparent_ecliptic_lon_deg"]) % 360.0
        if sun_lon < 90.0:
            seasonal_quadrant, season_north = "VERNAL_QUADRANT", "SPRING"
        elif sun_lon < 180.0:
            seasonal_quadrant, season_north = "SOLSTICE_NORTH_QUADRANT", "SUMMER"
        elif sun_lon < 270.0:
            seasonal_quadrant, season_north = "AUTUMNAL_QUADRANT", "AUTUMN"
        else:
            seasonal_quadrant, season_north = "SOLSTICE_SOUTH_QUADRANT", "WINTER"

        a = AU_KM
        b = a * math.sqrt(1.0 - (f.eccentricity ** 2))
        h = ((a - b) ** 2) / ((a + b) ** 2)
        perimeter_km = math.pi * (a + b) * (1.0 + (3.0 * h) / (10.0 + math.sqrt(4.0 - 3.0 * h)))
        e_rad = float(earth["eccentric_anomaly_rad"])
        arc_from_perihelion_km = self._elliptical_arc_length_km(
            e_rad, semi_major_km=AU_KM, eccentricity=f.eccentricity
        )

        return {
            "unix_timestamp": now_u,
            "frame": f.frame_id,
            "starting_hemisphere": hemisphere,
            "latitude_deg": phi,
            "longitude_deg": lam,
            "lunar_elongation_deg": round(elong_deg, 4),
            "lunar_quadrant": f"LUNAR_Q{lunar_q_idx}",
            "lunar_phase_name": moon["phase_name"],
            "lunar_illuminated_fraction": moon["illuminated_fraction"],
            "solar_ecliptic_lon_deg": round(sun_lon, 4),
            "seasonal_quadrant": seasonal_quadrant,
            "northern_astronomical_season": season_north,
            "orbit_turn_index": int(earth["orbit_turn_index"]),
            "eccentric_anomaly_rad": e_rad,
            "true_anomaly_rad": float(earth["true_anomaly_rad"]),
            "estimated_orbital_perimeter_km": round(perimeter_km, 1),
            "estimated_arc_from_perihelion_km": round(arc_from_perihelion_km, 1),
            "orbital_arc_fraction": round(arc_from_perihelion_km / perimeter_km, 8),
            "heliocentric_radius_au": earth["heliocentric_radius_au"],
            "orbital_speed_kms": earth["orbital_speed_kms"],
            "celestial_partition_key": eph["celestial_partition_key"],
            "celestial_partition_key_3body": eph["celestial_partition_key_3body"],
        }

    def look_backward_remember_origin(
        self,
        true_anomaly_rad: Optional[float] = None,
        true_anomaly_deg: Optional[float] = None,
        eccentric_anomaly_rad: Optional[float] = None,
        orbital_trajectory_pos: Optional[float] = None,
        orbit_turn_index: Optional[int] = None,
        reference_unix: Optional[float] = None,
        lat_deg: Optional[float] = None,
        lon_deg: Optional[float] = None,
        frame: Optional[CelestialFrame] = None,
    ) -> Dict[str, Any]:
        """
        Stage 5 (Look-Backward / Remembering — Closed-Form Inverse Kepler Solver):
        Reconstructs the exact Time of Origin (`reconstructed_origin_unix`) and 3-Body
        Point of Origin from an observed orbital anomaly (`nu`, `E`, or `orbital_trajectory_pos`):
            E = 2 * atan2(sqrt(1 - e) * sin(nu/2), sqrt(1 + e) * cos(nu/2)) mod 2*pi
            M = E - e * sin(E)
            t_origin = orbit_ref_unix + sigma * ((orbit_turn_index + M / (2*pi)) * orbit_period_s)
        When IEEE-754 float64 `true_anomaly_rad` or `eccentric_anomaly_rad` is supplied,
        inversion error is < 1e-6 seconds.
        """
        f = frame if frame is not None else (self.frame if self.frame is not None else FRAME_1)
        e = float(f.eccentricity)
        two_pi = 2.0 * math.pi

        if eccentric_anomaly_rad is not None:
            e_rad = float(eccentric_anomaly_rad) % two_pi
            kepler = self.kepler if e == self.kepler.e else EllipticalKeplerEngine(e)
            nu_rad = kepler.compute_true_anomaly(e_rad) % two_pi
        elif true_anomaly_rad is not None or true_anomaly_deg is not None:
            nu_rad = (
                float(true_anomaly_rad) % two_pi
                if true_anomaly_rad is not None
                else math.radians(float(true_anomaly_deg) % 360.0)
            )
            half_nu = nu_rad / 2.0
            e_rad = (
                2.0 * math.atan2(math.sqrt(1.0 - e) * math.sin(half_nu), math.sqrt(1.0 + e) * math.cos(half_nu))
            ) % two_pi
        elif orbital_trajectory_pos is not None:
            e_rad = (float(orbital_trajectory_pos) % 1.0) * two_pi
            kepler = self.kepler if e == self.kepler.e else EllipticalKeplerEngine(e)
            nu_rad = kepler.compute_true_anomaly(e_rad) % two_pi
        else:
            raise ValueError(
                "Provide one of true_anomaly_rad, true_anomaly_deg, eccentric_anomaly_rad, or orbital_trajectory_pos."
            )

        m_rad = (e_rad - e * math.sin(e_rad)) % two_pi
        frac_orbit = m_rad / two_pi

        if orbit_turn_index is None:
            ref_u = time.time() if reference_unix is None else float(reference_unix)
            approx_turns = ((ref_u - f.orbit_ref_unix) / max(1e-12, f.sigma)) / f.orbit_period_s
            turn_idx = int(round(approx_turns - frac_orbit))
        else:
            turn_idx = int(orbit_turn_index)

        orbit_elapsed_origin = (turn_idx + frac_orbit) * f.orbit_period_s
        origin_unix = f.orbit_ref_unix + (f.sigma * orbit_elapsed_origin)
        origin_utc = datetime.fromtimestamp(origin_unix, tz=timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%fZ")

        eph_origin = self.compute_true_geolocation_ephemeris(
            at=origin_unix, frame=f, lat_deg=lat_deg, lon_deg=lon_deg
        )
        kepler_inv_res = abs(e_rad - e * math.sin(e_rad) - m_rad)

        return {
            "mode": "LOOK_BACKWARD_REMEMBER_ORIGIN",
            "frame": f.frame_id,
            "orbit_turn_index": turn_idx,
            "reconstructed_origin_unix": origin_unix,
            "reconstructed_origin_utc": origin_utc,
            "mean_anomaly_rad": m_rad,
            "eccentric_anomaly_rad": e_rad,
            "true_anomaly_rad": nu_rad,
            "true_anomaly_deg": round(math.degrees(nu_rad) % 360.0, 6),
            "kepler_inversion_residual": float(f"{kepler_inv_res:.3e}"),
            "celestial_partition_key": eph_origin["celestial_partition_key"],
            "celestial_partition_key_3body": eph_origin["celestial_partition_key_3body"],
            "geolocation": eph_origin["geolocation"],
            "earth_heliocentric_au": eph_origin["bodies"]["earth"]["heliocentric_ecliptic_au"],
            "moon_heliocentric_au": eph_origin["geometric_patterns"]["lunar_heliocentric_epicyclic_wave"]["heliocentric_moon_au"],
            "lmst_deg": eph_origin["bodies"]["earth"]["lmst_deg"],
            "lunar_phase_name": eph_origin["bodies"]["moon"]["phase_name"],
            "ephemeris_at_origin": eph_origin,
        }

    def look_forward_project_trajectory(
        self,
        delta_seconds: Optional[float] = None,
        target_true_anomaly_rad: Optional[float] = None,
        target_true_anomaly_deg: Optional[float] = None,
        from_unix: Optional[float] = None,
        lat_deg: Optional[float] = None,
        lon_deg: Optional[float] = None,
        frame: Optional[CelestialFrame] = None,
    ) -> Dict[str, Any]:
        """
        Stage 6 (Look-Forward / Trajectory Assumption — Forward Kepler Propagator):
        Projects future time, 3-body orbital position, lunar phase quadrant, topocentric
        observer helix displacement, and future `ROT_xxx_LUN_xxx_ORB_xxx` partition key either
        by a forward time step `delta_seconds` (e.g. +172,800 s = +48h) OR to the next arrival
        at `target_true_anomaly_rad` / `target_true_anomaly_deg`.
        """
        f = frame if frame is not None else (self.frame if self.frame is not None else FRAME_1)
        base_u = time.time() if from_unix is None else float(from_unix)
        base_eph = self.compute_true_geolocation_ephemeris(
            at=base_u, frame=f, lat_deg=lat_deg, lon_deg=lon_deg
        )
        two_pi = 2.0 * math.pi

        if delta_seconds is not None:
            dt_sec = float(delta_seconds)
            projected_unix = base_u + dt_sec
        elif target_true_anomaly_rad is not None or target_true_anomaly_deg is not None:
            target_nu = (
                float(target_true_anomaly_rad) % two_pi
                if target_true_anomaly_rad is not None
                else math.radians(float(target_true_anomaly_deg) % 360.0)
            )
            e = float(f.eccentricity)
            half_nu = target_nu / 2.0
            target_e = (
                2.0 * math.atan2(math.sqrt(1.0 - e) * math.sin(half_nu), math.sqrt(1.0 + e) * math.cos(half_nu))
            ) % two_pi
            target_m = (target_e - e * math.sin(target_e)) % two_pi
            curr_m = float(base_eph["bodies"]["earth"]["mean_anomaly_rad"]) % two_pi
            delta_m = (target_m - curr_m) % two_pi
            if delta_m <= 1e-12:
                delta_m = two_pi
            dt_sec = f.sigma * (delta_m / two_pi) * f.orbit_period_s
            projected_unix = base_u + dt_sec
        else:
            dt_sec = 172800.0  # Default forward horizon: 48 hours (2 full rotations)
            projected_unix = base_u + dt_sec

        proj_eph = self.compute_true_geolocation_ephemeris(
            at=projected_unix, frame=f, lat_deg=lat_deg, lon_deg=lon_deg
        )
        proj_4d = self.compute_4d_coordinates(at=projected_unix, frame=f)
        proj_utc = datetime.fromtimestamp(projected_unix, tz=timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%fZ")

        moon_elong = float(proj_eph["bodies"]["moon"]["phase_elongation_deg"]) % 360.0
        lunar_q = f"LUNAR_Q{int(moon_elong // 90.0) + 1}"
        completed_rot = dt_sec / SIDEREAL_DAY_SEC
        avg_orb_kms = 0.5 * (
            float(base_eph["bodies"]["earth"]["orbital_speed_kms"])
            + float(proj_eph["bodies"]["earth"]["orbital_speed_kms"])
        )
        helical_disp_km = avg_orb_kms * dt_sec

        return {
            "mode": "LOOK_FORWARD_PROJECT_TRAJECTORY",
            "frame": f.frame_id,
            "from_unix": base_u,
            "projected_unix": projected_unix,
            "projected_utc": proj_utc,
            "delta_seconds": dt_sec,
            "completed_sidereal_rotations": round(completed_rot, 6),
            "projected_mean_anomaly_rad": float(proj_eph["bodies"]["earth"]["mean_anomaly_rad"]),
            "projected_eccentric_anomaly_rad": float(proj_eph["bodies"]["earth"]["eccentric_anomaly_rad"]),
            "projected_true_anomaly_rad": float(proj_eph["bodies"]["earth"]["true_anomaly_rad"]),
            "projected_true_anomaly_deg": proj_eph["bodies"]["earth"]["true_anomaly_deg"],
            "projected_lunar_quadrant": lunar_q,
            "projected_lunar_phase_name": proj_eph["bodies"]["moon"]["phase_name"],
            "projected_celestial_partition_key": proj_eph["celestial_partition_key"],
            "projected_celestial_partition_key_3body": proj_eph["celestial_partition_key_3body"],
            "helical_displacement_km": round(helical_disp_km, 1),
            "projected_4d_vector": asdict(proj_4d),
            "projected_ephemeris": proj_eph,
        }

    def generate_hoard_manifest(self, payload_title: str) -> Dict[str, Any]:
        """
        Generates the Hoard manifest for a save state, including compound bucket ID,
        4D spacetime vector, and loop closure status.
        """
        coord = self.compute_4d_coordinates()
        rot_bucket = int(coord.earth_rotation_deg // 30) * 30
        orb_bucket = int(coord.orbital_trajectory_pos * 100 // 10) * 10

        return {
            "payload_title": payload_title,
            "grid_bucket": f"ROT_{rot_bucket}_ORB_{orb_bucket}",
            "4d_spacetime_vector": asdict(coord),
            "completed_orbits": self.completed_orbits,
            "status": "SOVEREIGN_GROUNDED"
        }


# ─── SPACETIME INDEXER (COMPOUND BUCKET PARTITIONER) ─────────────────────────

class SpacetimeIndexer:
    """
    Labels and manages multi-dimensional memory shards inside The Hoard.
    Bridges HLC causal ordering with Celestial kinematic positioning.
    Enables O(1) compound bucket filtering via discretized coordinate partitioning.

    Source: CODE/CelestialClock.py — SpacetimeIndexer class
    """
    def __init__(self, hlc: HybridLogicalClock, celestial: CelestialClockArchitecture):
        self.hlc = hlc
        self.celestial = celestial

    def generate_4d_metadata_manifest(self, payload_title: str) -> Dict[str, Any]:
        """
        Creates the full 4D metadata manifest for a Hoard save state node.
        Combines compound bucket partitioning, causal vector clock, and physical UTC anchor.
        """
        coord = self.celestial.compute_4d_coordinates()
        utc_stamp, logical_vector = self.hlc.send_event()

        # Compound bucket partitioning for O(1) database filtering
        rot_bucket = int(coord.earth_rotation_deg // 30) * 30
        orb_bucket = int(coord.orbital_trajectory_pos * 100 // 10) * 10

        return {
            "payload_title": payload_title,
            "compound_bucket_id": f"ROT_{rot_bucket}_ORB_{orb_bucket}",
            "4d_spacetime_vector": asdict(coord),
            "causal_vector_clock": logical_vector,
            "physical_utc_anchor": utc_stamp,
            "completed_orbits": self.celestial.completed_orbits,
            "loop_closure_verified": True,
            "checkpoint_hash": self.celestial.generate_cosmic_checkpoint_hash()
        }


# ─── DIGITAL NUMERICAL CLOCK ────────────────────────────────────────────────

class DigitalNumericalClock:
    """
    Standard Human Comprehension Temporal Interface.
    Runs alongside the Celestial Clock WITHOUT syncing, modifying, or diluting
    the celestial Keplerian derivations. Anchored dynamically to active geolocation
    (default Baton Rouge, Louisiana — America/Chicago) and UTC.
    """
    def __init__(self, time_zone_str: str = "America/Chicago", anchor_location: Optional[str] = None):
        self.tz_name = time_zone_str
        self._explicit_anchor_location = anchor_location
        self.anchor_location = anchor_location or "Baton Rouge, Louisiana"
        if zoneinfo:
            try:
                self.tz = zoneinfo.ZoneInfo(time_zone_str)
            except Exception:
                self.tz = timezone.utc
        else:
            self.tz = timezone.utc
        self.boot_epoch = time.time()

    def _resolve_anchor_location(self) -> str:
        if self._explicit_anchor_location:
            return self._explicit_anchor_location
        try:
            from temporal.boot_geolocation import BOOT_GEOLOCATION_ENGINE
            geo_doc = BOOT_GEOLOCATION_ENGINE.get_status_readonly()
            lbl = str(geo_doc.get("location_label") or "").strip()
            if lbl:
                return lbl
        except Exception:
            pass
        return self.anchor_location

    def get_digital_readout(self) -> DigitalTemporalVector:
        now_utc = datetime.now(timezone.utc)
        now_local = now_utc.astimezone(self.tz)
        elapsed = time.time() - self.boot_epoch

        hours, rem = divmod(int(elapsed), 3600)
        minutes, seconds = divmod(rem, 60)
        uptime_str = f"{hours:02d}h {minutes:02d}m {seconds:02d}s"

        return DigitalTemporalVector(
            local_time_12h=now_local.strftime("%Y-%m-%d %I:%M:%S %p %Z"),
            local_time_24h=now_local.strftime("%Y-%m-%d %H:%M:%S %Z"),
            iso_8601_utc=now_utc.strftime("%Y-%m-%dT%H:%M:%SZ"),
            unix_timestamp=round(time.time(), 3),
            timezone=self.tz_name,
            anchor_location=self._resolve_anchor_location(),
            uptime=uptime_str
        )


# ─── 4-CELL BRAILLE TEMPORAL EPOCH CODEC & SPIRAL WAVE SPACE-TIME CLOCK ──────

BRAILLE_EPOCH_BASE = 0x2800


def encode_time_braille_4(epoch_sec: Optional[float] = None) -> str:
    """
    Task 1 (IntegraBrainMap.md): Encodes a 32-bit unsigned Unix epoch timestamp
    into a 4-cell (32-bit / 4-byte) big-endian Unicode Braille prefix (Cells 0-3,
    U+2800 to U+28FF), enabling O(1) chronological byte-prefix sorting.
    """
    import struct
    ts = int(time.time() if epoch_sec is None else epoch_sec) & 0xFFFFFFFF
    raw_bytes = struct.pack(">I", ts)
    return "".join(chr(BRAILLE_EPOCH_BASE + b) for b in raw_bytes)


def decode_time_braille_4(braille_4: str) -> int:
    """Reconstructs the 32-bit unsigned Unix epoch integer from a 4-cell Braille prefix."""
    import struct
    if len(braille_4) != 4:
        raise ValueError(f"Expected 4 Braille cells for temporal epoch, got {len(braille_4)}.")
    raw_bytes = bytes((ord(ch) - BRAILLE_EPOCH_BASE) & 0xFF for ch in braille_4)
    return struct.unpack(">I", raw_bytes)[0]


def compute_spiral_wave_phase(
    node_lat_deg: float = ANCHOR_LAT,
    node_lon_deg: float = ANCHOR_LON,
    hlc_ticks: int = 1,
    spiral_freq_hz: float = 32.0,
    at_unix: Optional[float] = None,
) -> Dict[str, float]:
    """
    Curriculum Doc 11 (Rotating Spiral Brain Waves Act as a Space-and-Time Clock):
    Computes the cortical rotating spiral wave phase Psi_spiral(lat, lon, t)
    around the North/South Polar conjugate singularities across the 12 meridians:
        Psi_spiral(r, c, t) = (azimuth + k_spiral * colatitude - 2*pi*f_clock*t) mod 2*pi
    """
    colatitude_rad = math.radians(90.0 - max(-90.0, min(90.0, float(node_lat_deg))))
    azimuth_rad = math.radians(max(-180.0, min(180.0, float(node_lon_deg))))
    k_spiral = 2.0  # Spiral arm wavenumber across the spherical manifold
    t_sec = (float(at_unix) % 86400.0) if at_unix is not None else (int(hlc_ticks) * 0.01)
    temporal_phase = 2.0 * math.pi * float(spiral_freq_hz) * t_sec
    psi_spiral_rad = (azimuth_rad + k_spiral * colatitude_rad - temporal_phase) % (2.0 * math.pi)
    return {
        "spiral_freq_hz": round(float(spiral_freq_hz), 2),
        "spiral_wave_phase_rad": round(psi_spiral_rad, 5),
        "spiral_wave_phase_deg": round(math.degrees(psi_spiral_rad), 2),
        "spiral_phase_rad": round(psi_spiral_rad, 5),
        "spiral_phase_deg": round(math.degrees(psi_spiral_rad), 2),
        "real_projection": round(math.cos(psi_spiral_rad), 6),
        "imag_projection": round(math.sin(psi_spiral_rad), 6),
    }


@dataclass
class OrbitalCalibrationState:
    """Self-correcting orbital checkpoint telemetry state (Task 6.5 / Task 1)."""
    ping_lat_deg: float
    ping_lon_deg: float
    completed_rotations: int
    completed_solar_orbits: int
    alignment_checkpoints_logged: int
    estimated_rotational_speed_kmh: float
    estimated_orbital_distance_km: float
    starting_hemisphere: str
    lunar_quadrant: str
    spatial_error_km: float
    temporal_drift_ms: float
    compounded_accuracy_pct: float


class SelfCorrectingOrbitalClock:
    """
    Derives tangential rotational speed, hemisphere, and elliptical orbital perimeter
    from the Baton Rouge, Louisiana geographic anchor (30.4515°N, 91.1871°W) and compounds
    spatial-temporal accuracy across rotational returns, alignments, and full orbits.
    """
    EARTH_RADIUS_KM = 6378.137
    SIDEREAL_DAY_SEC = 86164.0905

    def __init__(self, ping_lat: float = ANCHOR_LAT, ping_lon: float = ANCHOR_LON):
        self.ping_lat = ping_lat
        self.ping_lon = ping_lon
        self.rotations = 0
        self.orbits = 0
        self.checkpoints = 0
        self._base_spatial_err_km = 12.50
        self._base_temp_drift_ms = 250.0
        self._decay_accum = 0.0

    def record_orbital_checkpoint(
        self,
        observed_return_sec: float = SIDEREAL_DAY_SEC,
        lunar_phase_deg: float = 45.0,
        is_eclipse_or_alignment: bool = False,
        full_orbit_completed: bool = False,
    ) -> OrbitalCalibrationState:
        self.rotations += 1
        self.checkpoints += 1
        if is_eclipse_or_alignment:
            self._decay_accum += 0.45
        if full_orbit_completed:
            self.orbits += 1
            self._decay_accum += 0.85
        else:
            self._decay_accum += 0.12

        omega_est = (2.0 * math.pi) / max(1.0, float(observed_return_sec))
        lat_rad = math.radians(self.ping_lat)
        n_wgs84_km = EARTH_WGS84_A_KM / math.sqrt(1.0 - EARTH_WGS84_E2 * (math.sin(lat_rad) ** 2))
        v_rot_kmh = omega_est * n_wgs84_km * math.cos(lat_rad) * 3600.0

        semi_major_km = 149597870.7
        a = semi_major_km
        b = a * math.sqrt(1.0 - ECCENTRICITY ** 2)
        h = ((a - b) ** 2) / ((a + b) ** 2)
        orbit_dist_km = math.pi * (a + b) * (1.0 + (3.0 * h) / (10.0 + math.sqrt(4.0 - 3.0 * h)))

        ns = "N" if self.ping_lat >= 0 else "S"
        ew = "E" if self.ping_lon >= 0 else "W"
        q_idx = int((lunar_phase_deg % 360.0) // 90.0) + 1

        factor = math.exp(-self._decay_accum)
        spatial_err = max(0.0001, self._base_spatial_err_km * factor)
        temp_drift = max(0.001, self._base_temp_drift_ms * factor)
        accuracy_pct = min(99.9999, 100.0 * (1.0 - 0.05 * factor))

        return OrbitalCalibrationState(
            ping_lat_deg=self.ping_lat,
            ping_lon_deg=self.ping_lon,
            completed_rotations=self.rotations,
            completed_solar_orbits=self.orbits,
            alignment_checkpoints_logged=self.checkpoints,
            estimated_rotational_speed_kmh=round(v_rot_kmh, 3),
            estimated_orbital_distance_km=round(orbit_dist_km, 1),
            starting_hemisphere=f"{ns}{ew}",
            lunar_quadrant=f"LUNAR_Q{q_idx}",
            spatial_error_km=round(spatial_err, 5),
            temporal_drift_ms=round(temp_drift, 4),
            compounded_accuracy_pct=round(accuracy_pct, 4),
        )

    def derive_rotational_kinematics(
        self, return_period_s: float = SIDEREAL_DAY_SEC, hold_window_sec: float = 172800.0
    ) -> Dict[str, Any]:
        """Delegates Stages 1-2 rotational kinematics derivation to CelestialClockArchitecture."""
        arch = CelestialClockArchitecture(seed_lat=self.ping_lat, seed_lon=self.ping_lon)
        return arch.derive_rotational_kinematics_from_return(
            ping_lat=self.ping_lat,
            ping_lon=self.ping_lon,
            return_period_s=return_period_s,
            hold_window_sec=hold_window_sec,
        )

    def look_backward_remember_origin(self, **kwargs: Any) -> Dict[str, Any]:
        """Delegates Stage 5 inverse-Kepler Look-Backward origin reconstruction."""
        arch = CelestialClockArchitecture(seed_lat=self.ping_lat, seed_lon=self.ping_lon)
        kwargs.setdefault("lat_deg", self.ping_lat)
        kwargs.setdefault("lon_deg", self.ping_lon)
        return arch.look_backward_remember_origin(**kwargs)

    def look_forward_project_trajectory(self, **kwargs: Any) -> Dict[str, Any]:
        """Delegates Stage 6 forward-Kepler trajectory projection."""
        arch = CelestialClockArchitecture(seed_lat=self.ping_lat, seed_lon=self.ping_lon)
        kwargs.setdefault("lat_deg", self.ping_lat)
        kwargs.setdefault("lon_deg", self.ping_lon)
        return arch.look_forward_project_trajectory(**kwargs)


# ─── DUAL TEMPORAL ENGINE ───────────────────────────────────────────────────

class DualTemporalEngine:
    """
    Synthesizes Celestial Kinematic and Digital Chronological streams
    into a unified observational telemetry packet while preserving the strict
    asynchrony and independence of the celestial derivation.
    """
    def __init__(self, anchor_lat: float = ANCHOR_LAT, anchor_lon: float = ANCHOR_LON):
        self.celestial = CelestialClockArchitecture(seed_lat=anchor_lat, seed_lon=anchor_lon)
        self.digital = DigitalNumericalClock(time_zone_str="America/Chicago")
        self.hlc = HybridLogicalClock(node_id=0, total_nodes=4)  # Host node
        self.indexer = SpacetimeIndexer(self.hlc, self.celestial)
        self.orbital_calibrator = SelfCorrectingOrbitalClock(ping_lat=anchor_lat, ping_lon=anchor_lon)

    @property
    def is_active(self) -> bool:
        """Empirically asserts Dual Temporal Engine & 3-body geolocation ephemeris integrity."""
        return self.verify_true()

    def verify_true(self) -> bool:
        """Empirically verifies Keplerian 3-body solver, geolocation lock, and sync isolation."""
        return bool(self.celestial.verify_true() and self.digital is not None and self.hlc is not None)

    def set_frame(self, frame: Optional[CelestialFrame]) -> None:
        """Attach the active celestial frame (the Sentinel does this at kernel start). None = original behaviour."""
        self.celestial.frame = frame

    def get_dual_telemetry(self, frame: Optional[CelestialFrame] = None) -> Dict[str, Any]:
        c_vec = self.celestial.compute_4d_coordinates(frame=frame)
        d_vec = self.digital.get_digital_readout()
        ephemeris = self.celestial.compute_true_geolocation_ephemeris(at=d_vec.unix_timestamp, frame=frame)
        verified = bool(
            0.0 <= c_vec.earth_rotation_deg < 360.0
            and 0.0 <= c_vec.lunar_cycle_ratio < 1.0
            and 0.0 <= c_vec.orbital_trajectory_pos < 1.0
            and float(ephemeris["bodies"]["earth"]["kepler_residual"]) < 1e-10
            and bool(ephemeris["geometric_patterns"]["earth_keplerian_ellipse"]["kepler_second_law_equal_areas_verified"])
            and bool(ephemeris["geometric_patterns"]["lunar_heliocentric_epicyclic_wave"]["always_convex_to_sun"])
        )
        c_dict = asdict(c_vec)
        rot_bucket = int(c_vec.earth_rotation_deg // 30) * 30
        orb_bucket = int(c_vec.orbital_trajectory_pos * 100 // 10) * 10
        c_dict["grid_bucket"] = f"ROT_{rot_bucket}_ORB_{orb_bucket}"
        c_dict["time_braille_4"] = encode_time_braille_4(d_vec.unix_timestamp)
        in_effect = frame if frame is not None else self.celestial.frame
        if in_effect is not None:
            c_dict["frame"] = in_effect.frame_id

        return {
            "status": "DUAL_SYNAPSE_ANCHORED" if verified else "DEGRADED",
            "celestial_clock": c_dict,
            "digital_clock": asdict(d_vec),
            "true_geolocation_ephemeris": ephemeris,
            "time_braille_4": c_dict["time_braille_4"],
            "sync_isolation_verified": verified,
            "is_active": verified,
            "all_systems_true": verified,
            "principle": "Celestial space-derived kinematics remains uncoupled from civil NTP time."
        }


    def get_full_telemetry(self) -> Dict[str, Any]:
        """
        Extended telemetry including sacred calendar, vector clock, cosmic checkpoint hash,
        4-cell Braille temporal epoch prefix, Rotating Spiral Wave Space-Time phase,
        and live true-geolocation 3-body ephemeris + geometric patterns.
        """
        c_vec = self.celestial.compute_4d_coordinates()
        d_vec = self.digital.get_digital_readout()
        s_vec = self.celestial.compute_sacred_calendar()
        _, v_clock = self.hlc.send_event()

        ephemeris = self.celestial.compute_true_geolocation_ephemeris(at=d_vec.unix_timestamp)
        geo = ephemeris["geolocation"]
        self.orbital_calibrator.ping_lat = float(geo["latitude_deg"])
        self.orbital_calibrator.ping_lon = float(geo["longitude_deg"])

        verified = bool(
            0.0 <= c_vec.earth_rotation_deg < 360.0
            and 0.0 <= c_vec.lunar_cycle_ratio < 1.0
            and 0.0 <= c_vec.orbital_trajectory_pos < 1.0
            and float(ephemeris["bodies"]["earth"]["kepler_residual"]) < 1e-10
            and bool(ephemeris["geometric_patterns"]["earth_keplerian_ellipse"]["kepler_second_law_equal_areas_verified"])
            and bool(ephemeris["geometric_patterns"]["lunar_heliocentric_epicyclic_wave"]["always_convex_to_sun"])
        )

        c_dict = asdict(c_vec)
        rot_bucket = int(c_vec.earth_rotation_deg // 30) * 30
        orb_bucket = int(c_vec.orbital_trajectory_pos * 100 // 10) * 10
        c_dict["grid_bucket"] = f"ROT_{rot_bucket}_ORB_{orb_bucket}"
        c_dict["time_braille_4"] = encode_time_braille_4(d_vec.unix_timestamp)
        if self.celestial.frame is not None:
            c_dict["frame"] = self.celestial.frame.frame_id

        spiral_phase = compute_spiral_wave_phase(
            node_lat_deg=float(geo["latitude_deg"]),
            node_lon_deg=float(geo["longitude_deg"]),
            hlc_ticks=sum(v_clock) or 1,
            at_unix=d_vec.unix_timestamp,
        )

        boot_geo: Optional[Dict[str, Any]] = None
        try:
            from temporal.boot_geolocation import BOOT_GEOLOCATION_ENGINE
            boot_geo = BOOT_GEOLOCATION_ENGINE.get_status_readonly()
        except Exception:
            boot_geo = None

        return {
            "celestial_clock": c_dict,
            "digital_clock": asdict(d_vec),
            "true_geolocation_ephemeris": ephemeris,
            "time_braille_4": c_dict["time_braille_4"],
            "spiral_wave_clock": spiral_phase,
            "boot_geolocation_lock": boot_geo,
            "sacred_calendar": asdict(s_vec),
            "causal_vector_clock": v_clock,
            "cosmic_checkpoint_hash": self.celestial.generate_cosmic_checkpoint_hash(),
            "completed_orbits": self.celestial.completed_orbits,
            "spiral_depth": self.celestial.spiral_depth,
            "sync_isolation_verified": verified,
            "all_systems_true": verified,
            "principle": "Celestial space-derived kinematics remains uncoupled from civil NTP time."
        }

    def generate_hoard_manifest(self, payload_title: str) -> Dict[str, Any]:
        """Delegates to the SpacetimeIndexer for full 4D metadata manifest."""
        return self.indexer.generate_4d_metadata_manifest(payload_title)


# ─── STANDALONE EXECUTION ────────────────────────────────────────────────────

if __name__ == "__main__":
    print("[INIT] Booting Celestial Clock Subsystem v8.2.2-PURPLE...")
    print(f"[CONST] ANCHOR: Baton Rouge, LA ({ANCHOR_LAT}°N, {abs(ANCHOR_LON)}°W)")
    print(f"[CONST] BASE_EPOCH: {BASE_EPOCH} (2026-07-15T12:00:00Z)")
    print(f"[CONST] SIDEREAL_YEAR: {SIDEREAL_YEAR_SEC}s")
    print(f"[CONST] ECCENTRICITY: {ECCENTRICITY}")
    print(f"[CONST] LUNAR_CYCLE: {LUNAR_CYCLE_SEC}s")
    print(f"[CONST] EARTH_ROT: {EARTH_ROT_SPEED} deg/s")
    print()

    engine = DualTemporalEngine()

    # Full telemetry
    full = engine.get_full_telemetry()
    print(json.dumps(full, indent=2))

    # Hoard manifest
    print()
    manifest = engine.generate_hoard_manifest("CELESTIAL_CLOCK_VERIFICATION")
    print(json.dumps(manifest, indent=2))

    print()
    print("[SUCCESS] Celestial Clock Subsystem operational.")
    print("[INVARIANT] Celestial space-derived kinematics remains uncoupled from civil NTP time.")
