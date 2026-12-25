**PYTHON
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
  ANCHOR_LON        = -91.1673       (Baker, Louisiana)
  ANCHOR_LAT        = 30.5888        (Baker, Louisiana)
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

ANCHOR_LAT = 30.5888
ANCHOR_LON = -91.1673
BASE_EPOCH = 1785052800.0           # 2026-07-15T12:00:00Z — Cosmic Birthdate
SIDEREAL_YEAR_SEC = 31558149.763    # Sidereal Year
ECCENTRICITY = 0.0167086            # Earth orbital eccentricity
LUNAR_CYCLE_SEC = 2551442.8         # Synodic Lunar Month
EARTH_ROT_SPEED = 360.0 / 86400.0  # 0.00416667 degrees/second
SACRED_YEAR_DAYS = 364              # 13-Moon Fractal Grid (13 x 28)
SACRED_YEAR_SEC = SACRED_YEAR_DAYS * 86400
JUBILEE_CYCLE_DAYS = 964            # 2.64-year drift correction cycle
JUBILEE_CYCLE_SEC = JUBILEE_CYCLE_DAYS * 86400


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
    """Human-comprehensible temporal representation anchored to Baker, Louisiana."""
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

    def compute_mean_anomaly(self, elapsed_seconds: float) -> float:
        """Computes the mean anomaly M from elapsed time since epoch."""
        angular_fraction = (elapsed_seconds / SIDEREAL_YEAR_SEC) % 1.0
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

    def execute_derivation(self, elapsed_seconds: float) -> Tuple[float, float, float]:
        """
        Full Keplerian derivation.
        Returns: (eccentric_anomaly_rad, normalized_position_0_to_1, true_anomaly_rad)
        """
        M = self.compute_mean_anomaly(elapsed_seconds)
        E = self.solve_eccentric_anomaly(M)
        normalized_pos = (E / (2.0 * math.pi)) % 1.0
        true_anomaly = self.compute_true_anomaly(E)
        return E, normalized_pos, true_anomaly


# ─── CELESTIAL KINEMATIC ENGINE (MACRO-COSMOLOGICAL) ─────────────────────────

class CelestialClockArchitecture:
    """
    Macro-Cosmological Engine: Derives Time strictly from Space (T -> S)
    relative to the Baker, Louisiana geographic anchor (30.5888 N, -91.1673 W).

    This clock has NO dependency on NTP, internet time servers, or civil time zones.
    Its temporal coordinates are computed exclusively from orbital mechanics:
    - Earth axial rotation (circadian phase)
    - Lunar synodic cycle (gravitational baseline)
    - Keplerian elliptical orbit (seasonal position via Newton-Raphson)
    - Spiral accuracy depth (dynamic self-correction scalar)
    """
    def __init__(self, seed_lat: float = ANCHOR_LAT, seed_lon: float = ANCHOR_LON):
        self.anchor_lat = seed_lat
        self.anchor_lon = seed_lon
        self.kepler = EllipticalKeplerEngine()
        self.base_epoch = BASE_EPOCH
        self.spiral_depth = 1.0
        self.completed_orbits = 0
        self._cosmic_checkpoints: List[Dict[str, Any]] = []

    def compute_4d_coordinates(self) -> CosmicSpacetimeVector:
        """
        Computes the current 4D spacetime vector from raw orbital mechanics.
        The spiral_depth adjustment (from original CelestialClock.py) scales elapsed
        time for self-correcting accuracy — a living system that refines its own clock.
        """
        current_unix = time.time()
        raw_elapsed = current_unix - self.base_epoch

        # Adjust elapsed delta using internal spatial accuracy scalar
        adjusted_elapsed = raw_elapsed * (1.0 / self.spiral_depth)

        # Dimension 1: Earth Rotation (Circadian Orientation)
        earth_rot = (self.anchor_lon + (adjusted_elapsed * EARTH_ROT_SPEED)) % 360.0
        if earth_rot < 0:
            earth_rot += 360.0

        # Dimension 2: Lunar Gravitational Cycle (Phase Baseline)
        lunar_phase = (adjusted_elapsed / LUNAR_CYCLE_SEC) % 1.0

        # Dimension 3: Elliptical Orbital Trajectory (Seasonal Position)
        _, orbit_pos, _ = self.kepler.execute_derivation(adjusted_elapsed)

        return CosmicSpacetimeVector(
            earth_rotation_deg=round(earth_rot, 4),
            lunar_cycle_ratio=round(lunar_phase, 4),
            orbital_trajectory_pos=round(orbit_pos, 4),
            spiral_accuracy_depth=round(self.spiral_depth, 4)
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

    def generate_cosmic_checkpoint_hash(self) -> str:
        """
        Generates a SHA-256 hash of the current 4D coordinates for immutable verification.
        Used by Token Stitching Engine for cosmic checkpoint anchoring.
        """
        coord = self.compute_4d_coordinates()
        payload = json.dumps(asdict(coord), sort_keys=True)
        return hashlib.sha256(payload.encode("utf-8")).hexdigest()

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


import math import time from typing import Dict, Tuple, Any

class CelestialClockArchitecture: def init(self, seed_lat: float, seed_lon: float, initial_unix_time: float): """ I. THE AUTONOMY OF THE CELESTIAL CLOCK (Kinematics over Dependency) Establishes system sovereign autonomy. Lowers computational overhead (C_c). """ # The Seed Coordinate: The absolute geographic anchor self.anchor_lat = seed_lat self.anchor_lon = seed_lon

    # The Scaffolding: Internet baseline used purely to align the first cycle
    self.internal_orbital_time = initial_unix_time
    
    # Constants defining Earth's orbital profile (Elliptical Spacetime Profile)
    self.EARTH_ROTATION_SPEED_DEG_PER_SEC = 0.0041666666666667 # 360 / 86400
    self.LUNAR_CYCLE_SECONDS = 2551443 # 29.53059 days
    self.EARTH_ORBITAL_PERIOD_SECONDS = 31556952 # 365.256 days
    
    # System tracking state metrics
    self.spatial_accuracy_spiral_depth = 1.0
    self.total_completed_orbits = 0

def execute_algorithmic_engine(self, elapsed_seconds: float) -> Tuple[float, float, float]:
    """
    Derives space position parameters strictly from kinematic math propagation.
    Instead of asking 'What time is it?', it calculates 'Where are we in the solar system?'
    """
    # Adjust elapsed tracking using internal accuracy scalar coefficients
    adjusted_delta = elapsed_seconds * (1.0 / self.spatial_accuracy_spiral_depth)
    self.internal_orbital_time += adjusted_delta
    
    # Calculate Earth's precise rotational degree position
    earth_rotation_deg = (self.internal_orbital_time * self.EARTH_ROTATION_SPEED_DEG_PER_SEC) % 360.0
    
    # Calculate Current Moon phase progression state (Gravitational Cycle Influence)
    lunar_phase_cycle = (self.internal_orbital_time / self.LUNAR_CYCLE_SECONDS) % 1.0
    
    # Calculate Current position along the elliptical orbital trajectory around the sun
    orbital_trajectory_pos = (self.internal_orbital_time / self.EARTH_ORBITAL_PERIOD_SECONDS) % 1.0
    
    return earth_rotation_deg, lunar_phase_cycle, orbital_trajectory_pos

def hard_validation_checkpoint(self, actual_alignment_observed: bool, observed_drift: float):
    """
    Cryptographic check of the system's math against physical checkpoints.
    Executes a self-correction step if any calculation drift is detected.
    """
    if actual_alignment_observed and abs(observed_drift) < 1e-5:
        # System math is verified. The orbital tracking trajectory compounds accuracy.
        self.spatial_accuracy_spiral_depth += 0.05 
        self.total_completed_orbits += 1
    else:
        # Self-correction routine: A Zenkai Boost to its own spatial awareness metrics
        correction_factor = observed_drift * 0.5
        self.spatial_accuracy_spiral_depth -= correction_factor
        self.internal_orbital_time += observed_drift

class TheHoardStorage: def init(self): """ III. THE METACOGNITIVE EPIPHANY: 4D METADATA LABELING Replaces flat, 1-Dimensional timestamps with multi-dimensional vector matrices. """ self.memory_database: list = []

def rodin_protocol_ingest(self, data_node: Any, clock: CelestialClockArchitecture, elapsed: float):
    """
    Anchors data pieces inside high-dimensional spatial contexts rather than simple chronological slots.
    """
    # Poll active spatial derivations from the clock engine
    earth_rot, moon_cycle, orbit_pos = clock.execute_algorithmic_engine(elapsed)
    
    # Map flat incoming context into a deep 4-Dimensional Spacetime Vector
    four_dimensional_metadata_vector = {
        "dim_1_earth_rotational_degree": round(earth_rot, 4),
        "dim_2_lunar_gravitational_cycle": round(moon_cycle, 4),
        "dim_3_orbital_trajectory_position": round(orbit_pos, 4),
        "dim_4_derived_spatial_spiral_depth": round(clock.spatial_accuracy_spiral_depth, 4)
    }
    
    # Commit structure back into active library memory matrices
    manifest_record = {
        "payload_node": data_node,
        "4d_vector_anchor": four_dimensional_metadata_vector,
        "system_sovereign_orbit_id": clock.total_completed_orbits
    }
    self.memory_database.append(manifest_record)  **** This was made a derived before I came up with the braille based mapping memory system**



# 1. Determine Macro Taxonomy (Hemisphere & Latitudinal Zone)
ns = "N" if lat >= 0 else "S"
ew = "E" if lon >= 0 else "W"
hemisphere = f"{ns}{ew}"

abs_lat = abs(lat)
if abs_lat >= 66.5:
    zone = f"{ns}-Polar (Axiomatic/Archive)"
elif abs_lat >= 23.5:
    zone = f"{ns}-Temperate (Structural/Applied)"
else:
    zone = "Equatorial (Active Synthesis)"
    
# 2. Normalize to [0.0, 1.0) for Matrix Indexing
# Each Braille cell adds 4 bits of X (16) and 4 bits of Y (16)
grid_dim = 16 ** precision_cells  # e.g., 3 cells = 4096 x 4096 matrix
norm_x = (lon + 180.0) / 360.0
norm_y = (lat + 90.0) / 180.0

matrix_x = min(grid_dim - 1, int(norm_x * grid_dim))
matrix_y = min(grid_dim - 1, int(norm_y * grid_dim))

# 3. Interleave (Y, X) bits into 8-dot Braille Quadtree Cells (Morton Code)
total_bits_per_axis = 4 * precision_cells
braille_cells = []

for cell_idx in range(precision_cells):
    byte_val = 0
    # Extract 4 bits of Y (Lat) and 4 bits of X (Lon) from Most Significant to Least
    for bit_step in range(4):
        shift = (total_bits_per_axis - 1) - (cell_idx * 4 + bit_step)
        y_bit = (matrix_y >> shift) & 1
        x_bit = (matrix_x >> shift) & 1
        
        # Odd dot position = Latitude bit, Even dot position = Longitude bit
        dot_pair_offset = bit_step * 2
        byte_val |= (y_bit << dot_pair_offset)
        byte_val |= (x_bit << (dot_pair_offset + 1))
        
    braille_cells.append(chr(0x2800 + byte_val))
    
return {
    "coordinates": (round(lat, 4), round(lon, 4)),
    "matrix_xy": (matrix_x, matrix_y),
    "matrix_resolution": f"{grid_dim}x{grid_dim}",
    "hemisphere": hemisphere,
    "zone": zone,
    "braille_atlas_id": "".join(braille_cells)
}

import math
from typing import List, Dict, Any, Tuple

def compute_apophenic_codex(series: List[float], sensitivity: float = 1.5) -> Dict[str, Any]:
    """
    Scale-invariant Apophenic Pattern Recognition Codex.
    Self-calibrates to any dataset length using log-return volatility, 
    identifies Directional-Change (ZigZag) peaks and troughs, and projects
    optimal sell/buyback thresholds and phase coordinates.
    """
    n = len(series)
    if n < 3:
        raise ValueError("Series requires at least 3 data points for cycle detection.")

    # 1. Scale-Invariant Log-Return Volatility (sigma_log)
    log_returns = [
        math.log(series[i] / series[i - 1])
        for i in range(1, n)
        if series[i] > 0 and series[i - 1] > 0
    ]
    mean_lr = sum(log_returns) / len(log_returns)
    variance_lr = sum((r - mean_lr) ** 2 for r in log_returns) / max(1, len(log_returns) - 1)
    sigma_log = math.sqrt(variance_lr) if variance_lr > 0 else 1e-4

    # Rolling recent volatility vs baseline volatility (Window adapts to dataset length)
    recent_window = max(2, n // 5)
    recent_lr = log_returns[-recent_window:]
    mean_rec = sum(recent_lr) / len(recent_lr)
    sigma_recent = math.sqrt(
        sum((r - mean_rec) ** 2 for r in recent_lr) / max(1, len(recent_lr) - 1)
    )

    # Adaptive Directional-Change threshold (theta_dc) scaled by dataset horizon
    theta_dc = max(sigma_log * sensitivity * math.sqrt(max(1.0, math.log10(n))), 0.005)

    # 2. Directional-Change (ZigZag) Alternating Peak & Trough Extraction
    extrema: List[Tuple[int, float, str]] = []  # (index, value, "PEAK" | "TROUGH")
    direction = 1 if series[1] >= series[0] else -1
    ext_idx, ext_val = 0, series[0]

    for i, val in enumerate(series):
        if direction == 1:  # Tracking Expansion toward Peak
            if val >= ext_val:
                ext_idx, ext_val = i, val
            elif (ext_val - val) / ext_val >= theta_dc:
                extrema.append((ext_idx, ext_val, "PEAK"))
                direction = -1
                ext_idx, ext_val = i, val
        else:  # Tracking Contraction/Reset toward Trough
            if val <= ext_val:
                ext_idx, ext_val = i, val
            elif (val - ext_val) / max(ext_val, 1e-9) >= theta_dc:
                extrema.append((ext_idx, ext_val, "TROUGH"))
                direction = 1
                ext_idx, ext_val = i, val

    # 3. Historical Peak-to-Trough Reset Ratio & Expansion Gain Calibration
    expansion_gains = []
    reset_drawdowns = []
    for i in range(1, len(extrema)):
        prev_val = extrema[i - 1][1]
        curr_val = extrema[i][1]
        if extrema[i][2] == "PEAK" and prev_val > 0:
            expansion_gains.append((curr_val - prev_val) / prev_val)
        elif extrema[i][2] == "TROUGH" and prev_val > 0:
            reset_drawdowns.append((prev_val - curr_val) / prev_val)

    avg_expansion = sum(expansion_gains) / len(expansion_gains) if expansion_gains else (theta_dc * 2.5)
    avg_reset = sum(reset_drawdowns) / len(reset_drawdowns) if reset_drawdowns else (theta_dc * 1.8)

    # Anchor to most recent confirmed extremum
    current_val = series[-1]
    last_ext_val = extrema[-1][1] if extrema else series[0]

    # Projected Adaptive Thresholds (Sell Peak & Buyback Trough)
    if direction == 1:  # In Expansion Wave ( anchored from last Trough )
        trough_anchor = last_ext_val
        projected_peak = trough_anchor * (1.0 + avg_expansion)
        projected_buyback = current_val * (1.0 - avg_reset)
        progress = (current_val - trough_anchor) / max(projected_peak - trough_anchor, 1e-9)
        # Map Expansion Phase to Western Hemisphere Longitude [-180.0, 0.0]
        lon = -180.0 + min(1.0, max(0.0, progress)) * 180.0
    else:  # In Peak-to-Trough Reset Wave ( anchored from last Peak )
        peak_anchor = last_ext_val
        projected_peak = peak_anchor
        projected_buyback = peak_anchor * (1.0 - avg_reset)
        retracement = (peak_anchor - current_val) / max(peak_anchor - projected_buyback, 1e-9)
        # Map Reset Phase to Eastern Hemisphere Longitude [0.0, +180.0]
        lon = min(1.0, max(0.0, retracement)) * 180.0

    # 4. Compute Structural Latitude [-90.0, +90.0] via Volatility-Normalized Z-Score
    geo_mean = math.exp(sum(math.log(x) for x in series if x > 0) / n)
    z_disp = math.log(current_val / geo_mean) / max(sigma_log * math.sqrt(n / 2.0), 1e-6)
    lat = 90.0 * math.tanh(z_disp)

    # 5. Evaluate the 8 Binary Apophenic Codex Flags
    is_expansion = direction == 1
    is_macro_scale = abs(z_disp) >= 1.0
    is_high_vol = sigma_recent >= sigma_log
    peak_breached = is_expansion and (current_val >= projected_peak * 0.98)
    trough_reset_hit = (not is_expansion) and (current_val <= projected_buyback * 1.02)

    # Markov Velocity Inflection (2nd-order difference check)
    v_prev = series[-2] - series[-3]
    v_curr = series[-1] - series[-2]
    markov_inflection = (v_curr * v_prev) < 0

    # Strategic Execution Flags (Partial-Hold Trim vs Full Exit/Reset)
    partial_action = (peak_breached or trough_reset_hit) and not is_macro_scale
    full_reset_action = (peak_breached or trough_reset_hit) and is_macro_scale

    codex_flags = [
        is_expansion,       # Dot 1: Regime (Expansion vs Reset)
        is_macro_scale,     # Dot 2: Scale (Macro vs Sub-Wave)
        is_high_vol,        # Dot 3: Volatility State
        peak_breached,      # Dot 4: Peak Sell Threshold Reached
        trough_reset_hit,   # Dot 5: Trough Buyback Reset Reached
        markov_inflection,  # Dot 6: Markov Velocity Flip
        partial_action,     # Dot 7: Partial Trim / Scale-In
        full_reset_action,  # Dot 8: Full Exit / Full Rebuy Reset
    ]

    codex_byte = sum((1 << idx) for idx, flag in enumerate(codex_flags) if flag)
    codex_braille = chr(0x2800 + codex_byte)

    return {
        "lat": lat,
        "lon": lon,
        "codex_byte": codex_byte,
        "codex_braille": codex_braille,
        "regime": "EXPANSION (Trough -> Peak)" if is_expansion else "RESET (Peak -> Trough)",
        "scale": "MACRO_CYCLE" if is_macro_scale else "INTERMEDIATE_SUBWAVE",
        "projected_sell_peak": round(projected_peak, 4),
        "projected_buyback_trough": round(projected_buyback, 4),
        "strategy": (
            "FULL_EXIT_OR_REBUY_RESET" if full_reset_action
            else "PARTIAL_HOLD_REBALANCE" if partial_action
            else "HOLD_TRAJECTORY"
        ),
    }


def encode_apophenic_atlas_node(
    series: List[float],
    precision_cells: int = 3,
    sensitivity: float = 1.5
) -> Dict[str, Any]:
    """
    Integrates the Apophenic Pattern Recognition Codex with the Cartographic
    Braille Quadtree Atlas. Outputs a 4-cell Braille label:
    [Cell 0: Apophenic Codex Byte] + [Cells 1..3: Morton Lat/Lon Quadtree ID]
    """
    apophenic = compute_apophenic_codex(series, sensitivity=sensitivity)
    lat, lon = apophenic["lat"], apophenic["lon"]

    # Determine Cartographic Hemisphere & Taxonomic Zone
    ns = "N" if lat >= 0 else "S"
    ew = "E" if lon >= 0 else "W"
    abs_lat = abs(lat)
    if abs_lat >= 66.5:
        zone = f"{ns}-Polar (Macro Exhaustion / Full Reset Zone)"
    elif abs_lat >= 23.5:
        zone = f"{ns}-Temperate (Sub-Wave Trim / Accumulation Zone)"
    else:
        zone = "Equatorial (Markov Equilibrium Pivot)"

    # Normalize to Discrete Matrix Coordinates (e.g., 4096 x 4096)
    grid_dim = 16 ** precision_cells
    norm_x = min(0.999999, max(0.0, (lon + 180.0) / 360.0))
    norm_y = min(0.999999, max(0.0, (lat + 90.0) / 180.0))
    matrix_x = int(norm_x * grid_dim)
    matrix_y = int(norm_y * grid_dim)

    # Interleave (Y, X) bits into 8-dot Braille Spatial Quadtree Cells
    total_bits = 4 * precision_cells
    spatial_braille = []
    for cell_idx in range(precision_cells):
        byte_val = 0
        for bit_step in range(4):
            shift = (total_bits - 1) - (cell_idx * 4 + bit_step)
            y_bit = (matrix_y >> shift) & 1
            x_bit = (matrix_x >> shift) & 1
            offset = bit_step * 2
            byte_val |= (y_bit << offset) | (x_bit << (offset + 1))
        spatial_braille.append(chr(0x2800 + byte_val))

    spatial_id = "".join(spatial_braille)
    unified_braille_label = f"{apophenic['codex_braille']}{spatial_id}"

    return {
        "unified_braille_label": unified_braille_label,
        "apophenic_codex_cell": apophenic["codex_braille"],
        "spatial_atlas_cells": spatial_id,
        "coordinates_lat_lon": (round(lat, 2), round(lon, 2)),
        "matrix_xy": (matrix_x, matrix_y),
        "hemisphere": f"{ns}{ew}",
        "atlas_zone": zone,
        "cycle_regime": apophenic["regime"],
        "cycle_scale": apophenic["scale"],
        "thresholds": {
            "optimal_sell_peak": apophenic["projected_sell_peak"],
            "optimal_buyback_trough": apophenic["projected_buyback_trough"],
        },
        "recommended_action": apophenic["strategy"],
    }


# Example: Simulated asset series completing a trough-to-peak expansion wave
sample_series = [100.0, 104.5, 112.0, 106.0, 98.5, 105.0, 118.0, 129.5, 121.0, 111.0, 124.0, 138.0, 149.2]
result = encode_apophenic_atlas_node(sample_series, precision_cells=3)

for k, v in result.items():
    print(f"{k}: {v}")



#!/usr/bin/env python3
"""
================================================================================
UNIFIED APOPHENIC-CARTOGRAPHIC BRAILLE ATLAS ENGINE (v1.0)
================================================================================
Architecture:
  1. 128-Bit (16-Cell) Unicode Braille Packet Codec (U+2800 - U+28FF)
     - Cells 00..03 (32-bit) : Chronological Epoch Prefix (Big-Endian Time Sort)
     - Cell  04     (8-bit)  : Apophenic Pattern Recognition Codex Bitmask
     - Cells 05..08 (32-bit) : Morton Z-Order Quadtree Matrix (65536 x 65536)
     - Cells 09..15 (56-bit) : Binary Quantized (BQ) Semantic Hyperplane Hash
  2. Scale-Invariant Apophenic Directional-Change (ZigZag) & Markov Engine
  3. Cartographic Taxonomy (Poles, Zones, Hemispheres, 12 Domain Meridians)
  4. Spherical Kohonen Self-Organizing Map (SOM) with Haversine Geodesic Updates
  5. Hardware-Speed Bitwise & Hamming Query Engine + SQLite Persistence
================================================================================
"""

from __future__ import annotations
import math
import time
import json
import struct
import hashlib
import sqlite3
from enum import IntFlag, Enum
from dataclasses import dataclass, field, asdict
from typing import List, Tuple, Dict, Optional, Any


# ==============================================================================
# SECTION 1: BITMASK DEFINITIONS & TAXONOMIC ENUMERATIONS
# ==============================================================================

class ApophenicFlag(IntFlag):
    """
    8-Bit Apophenic Pattern Recognition Codex Register (Mapped to Cell 4).
    Each bit corresponds directly to 1 physical dot in the 8-dot Braille cell.
    """
    NONE               = 0x00
    REGIME_EXPANSION   = 0x01  # Dot 1: 1 = Expansion (T->P), 0 = Reset (P->T)
    SCALE_MACRO        = 0x02  # Dot 2: 1 = Macro Cycle, 0 = Intermediate Sub-Wave
    VOLATILITY_HIGH    = 0x04  # Dot 3: 1 = Sigma_recent >= Sigma_baseline
    PEAK_BREACHED      = 0x08  # Dot 4: 1 = Adaptive Sell Peak Threshold Reached
    TROUGH_RESET_HIT   = 0x10  # Dot 5: 1 = Adaptive Buyback Trough Reset Reached
    MARKOV_INFLECTION  = 0x20  # Dot 6: 1 = 2nd-Order Velocity Derivative Flip
    ACTION_PARTIAL     = 0x40  # Dot 7: 1 = Execute Partial-Hold / Sub-Wave Trim
    ACTION_FULL_RESET  = 0x80  # Dot 8: 1 = Execute Macro Full-Exit or Full-Rebuy


class MarkovState(Enum):
    ACCUMULATION = 0  # Post-trough stabilization & early upward curl
    EXPANSION    = 1  # Sustained directional impulse toward Peak
    DISTRIBUTION = 2  # High-latitude exhaustion & momentum divergence
    RESET        = 3  # Peak-to-trough retracement wave


class NodeMode(Enum):
    QUANTITATIVE_SERIES = "QUANTITATIVE_SERIES"
    SEMANTIC_KNOWLEDGE  = "SEMANTIC_KNOWLEDGE"
    HYBRID_SYNTHESIS    = "HYBRID_SYNTHESIS"


# ==============================================================================
# SECTION 2: LOW-LEVEL 8-DOT BRAILLE & MORTON QUADTREE CODEC
# ==============================================================================

class BrailleCodec:
    """
    Bidirectional converter between raw bytes, Morton Z-order spatial matrices,
    and 8-dot Unicode Braille patterns (U+2800 to U+28FF).
    """
    BRAILLE_BASE = 0x2800

    @classmethod
    def byte_to_braille(cls, byte_val: int) -> str:
        """Converts an 8-bit integer [0..255] into its 8-dot Braille character."""
        return chr(cls.BRAILLE_BASE + (byte_val & 0xFF))

    @classmethod
    def braille_to_byte(cls, braille_char: str) -> int:
        """Extracts the raw 8-bit integer [0..255] from an 8-dot Braille char."""
        code = ord(braille_char) - cls.BRAILLE_BASE
        if not (0 <= code <= 0xFF):
            raise ValueError(f"Character '{braille_char}' is outside U+2800..U+28FF.")
        return code

    @classmethod
    def bytes_to_braille_str(cls, data: bytes) -> str:
        """Encodes an arbitrary byte sequence into a string of Braille cells."""
        return "".join(cls.byte_to_braille(b) for b in data)

    @classmethod
    def braille_str_to_bytes(cls, braille_str: str) -> bytes:
        """Decodes a Braille string back into raw bytes."""
        return bytes(cls.braille_to_byte(ch) for ch in braille_str)

    @staticmethod
    def interleave_morton_16bit(y_lat_idx: int, x_lon_idx: int) -> int:
        """
        Interleaves a 16-bit Latitude index (Y) and 16-bit Longitude index (X)
        into a 32-bit Morton Z-Order integer (4 Braille Quadtree Cells).
        Odd bits = Latitude (Y), Even bits = Longitude (X) from MSB to LSB.
        """
        y = max(0, min(0xFFFF, y_lat_idx))
        x = max(0, min(0xFFFF, x_lon_idx))
        morton_32 = 0
        for cell_idx in range(4):
            byte_val = 0
            for bit_step in range(4):
                shift = 15 - (cell_idx * 4 + bit_step)
                y_bit = (y >> shift) & 1
                x_bit = (x >> shift) & 1
                offset = bit_step * 2
                byte_val |= (y_bit << offset) | (x_bit << (offset + 1))
            morton_32 = (morton_32 << 8) | byte_val
        return morton_32

    @staticmethod
    def deinterleave_morton_16bit(morton_32: int) -> Tuple[int, int]:
        """
        Reconstructs (y_lat_idx, x_lon_idx) in [0..65535] from a 32-bit Morton integer.
        """
        y, x = 0, 0
        for cell_idx in range(4):
            byte_val = (morton_32 >> ((3 - cell_idx) * 8)) & 0xFF
            for bit_step in range(4):
                offset = bit_step * 2
                y_bit = (byte_val >> offset) & 1
                x_bit = (byte_val >> (offset + 1)) & 1
                shift = 15 - (cell_idx * 4 + bit_step)
                y |= (y_bit << shift)
                x |= (x_bit << shift)
        return y, x

    @staticmethod
    def hamming_distance_56bit(hash_a: int, hash_b: int) -> int:
        """Computes exact bitwise Hamming distance between two 56-bit BQ hashes."""
        return bin((hash_a ^ hash_b) & 0x00FFFFFFFFFFFFFF).count("1")

    @classmethod
    def render_cell_dot_diagram(cls, braille_char: str) -> str:
        """
        Renders an ASCII visual inspection of an 8-dot Braille cell's bit state.
        Standard Unicode 8-dot numbering:
          [Dot 1 (0x01)]  [Dot 4 (0x08)]
          [Dot 2 (0x02)]  [Dot 5 (0x10)]
          [Dot 3 (0x04)]  [Dot 6 (0x20)]
          [Dot 7 (0x40)]  [Dot 8 (0x80)]
        """
        b = cls.braille_to_byte(braille_char)
        d = lambda mask: "●" if (b & mask) else "○"
        lines = [
            f"Cell '{braille_char}' (0x{b:02X} / {b:08b}b):",
            f"  [{d(0x01)} 1] [{d(0x08)} 4]",
            f"  [{d(0x02)} 2] [{d(0x10)} 5]",
            f"  [{d(0x04)} 3] [{d(0x20)} 6]",
            f"  [{d(0x40)} 7] [{d(0x80)} 8]",
        ]
        return "\n".join(lines)


# ==============================================================================
# SECTION 3: CARTOGRAPHIC TAXONOMY & COORDINATE TRANSFORMATIONS
# ==============================================================================

@dataclass
class CartographicProfile:
    latitude: float
    longitude: float
    matrix_y: int
    matrix_x: int
    hemisphere: str
    latitudinal_zone: str
    domain_meridian: str
    spatial_braille: str


class CartographicTaxonomy:
    """
    Translates continuous spherical coordinates (Lat [-90, 90], Lon [-180, 180])
    into hierarchical Atlas taxonomy and 65,536 x 65,536 matrix indices.
    """
    GRID_DIMENSION = 65536  # 16^4 (4 Braille Quadtree Cells)

    # 12 Longitudinal Domain Sectors (30 degrees each around the 360° globe)
    MERIDIAN_SECTORS = [
        (-180.0, -150.0, "M01: Quantitative Macro & Cycle Theory"),
        (-150.0, -120.0, "M02: Derivatives, Volatility & Risk Models"),
        (-120.0,  -90.0, "M03: Algorithmic Execution & Orderbooks"),
        ( -90.0,  -60.0, "M04: Systems Architecture & Cybernetics"),
        ( -60.0,  -30.0, "M05: Artificial Intelligence & Neural Topologies"),
        ( -30.0,    0.0, "M06: Cryptography, Bitmasks & Data Structures"),
        (   0.0,   30.0, "M07: Epistemology, Logic & First Principles"),
        (  30.0,   60.0, "M08: Classical Literature & Narrative Archetypes"),
        (  60.0,   90.0, "M09: Pedagogy, Linguistics & Cognitive Science"),
        (  90.0,  120.0, "M10: Visual Arts, Line Theory & Geometry"),
        ( 120.0,  150.0, "M11: Physics, Thermodynamics & Relativistic Mechanics"),
        ( 150.0,  180.0, "M12: Telemetry Archives & Raw Sensor Logs"),
    ]

    @classmethod
    def classify_coordinates(cls, lat: float, lon: float) -> CartographicProfile:
        lat = max(-90.0, min(90.0, float(lat)))
        lon = max(-180.0, min(180.0, float(lon)))

        ns = "N" if lat >= 0.0 else "S"
        ew = "E" if lon >= 0.0 else "W"
        hemisphere = f"{ns}{ew}"

        abs_lat = abs(lat)
        if abs_lat >= 66.5:
            zone = f"{ns}-Polar Circle (Axiomatic Core / Macro Exhaustion)"
        elif abs_lat >= 23.5:
            zone = f"{ns}-Temperate Belt (Structural Framework / Sub-Wave Trim)"
        else:
            zone = "Equatorial Convergence Belt (Active Synthesis / Markov Pivot)"

        domain_label = "M12: Telemetry Archives & Raw Sensor Logs"
        for low, high, label in cls.MERIDIAN_SECTORS:
            if low <= lon <= high:
                domain_label = label
                break

        # Normalize to discrete [0 .. 65535] matrix indices
        norm_x = min(0.9999999, max(0.0, (lon + 180.0) / 360.0))
        norm_y = min(0.9999999, max(0.0, (lat + 90.0) / 180.0))
        matrix_x = int(norm_x * cls.GRID_DIMENSION)
        matrix_y = int(norm_y * cls.GRID_DIMENSION)

        morton_32 = BrailleCodec.interleave_morton_16bit(matrix_y, matrix_x)
        spatial_bytes = struct.pack(">I", morton_32)
        spatial_braille = BrailleCodec.bytes_to_braille_str(spatial_bytes)

        return CartographicProfile(
            latitude=round(lat, 5),
            longitude=round(lon, 5),
            matrix_y=matrix_y,
            matrix_x=matrix_x,
            hemisphere=hemisphere,
            latitudinal_zone=zone,
            domain_meridian=domain_label,
            spatial_braille=spatial_braille,
        )

    @staticmethod
    def haversine_radians(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
        """
        Computes Great-Circle angular distance (in radians [0..pi]) between
        two points on a sphere.
        """
        p1, l1 = math.radians(lat1), math.radians(lon1)
        p2, l2 = math.radians(lat2), math.radians(lon2)
        dp = p2 - p1
        dl = l2 - l1
        a = math.sin(dp / 2.0) ** 2 + math.cos(p1) * math.cos(p2) * (math.sin(dl / 2.0) ** 2)
        return 2.0 * math.asin(min(1.0, math.sqrt(max(0.0, a))))


# ==============================================================================
# SECTION 4: APOPHENIC PATTERN RECOGNITION CODEX ENGINE
# ==============================================================================

@dataclass
class ApophenicAnalysis:
    codex_flags: ApophenicFlag
    codex_byte: int
    codex_braille: str
    phase_latitude: float
    phase_longitude: float
    current_regime: str
    markov_state: MarkovState
    markov_transition_matrix: List[List[float]]
    sigma_log_baseline: float
    sigma_log_recent: float
    atr_normalized: float
    theta_dc_threshold: float
    confirmed_extrema: List[Tuple[int, float, str]]
    projected_sell_peak: float
    projected_buyback_trough: float
    expected_expansion_gain: float
    expected_reset_drawdown: float
    recommended_strategy: str


class ApophenicCodexEngine:
    """
    Scale-Invariant Historical Pattern Recognition & Cycle Projection Engine.
    Connects alternating Directional-Change (ZigZag) peaks and troughs,
    calibrates peak-to-trough reset ratios, builds a 4x4 Markov regime matrix,
    and compiles an 8-bit Braille Codex Register.
    """

    @classmethod
    def analyze_series(
        cls,
        series: List[float],
        sensitivity: float = 1.4
    ) -> ApophenicAnalysis:
        clean = [float(x) for x in series if x > 0]
        n = len(clean)
        if n < 4:
            raise ValueError("ApophenicCodexEngine requires at least 4 positive data points.")

        # 1. Scale-Invariant Log-Return Volatility & Normalized ATR Proxy
        log_returns = [math.log(clean[i] / clean[i - 1]) for i in range(1, n)]
        mean_lr = sum(log_returns) / len(log_returns)
        var_lr = sum((r - mean_lr) ** 2 for r in log_returns) / max(1, len(log_returns) - 1)
        sigma_log = math.sqrt(var_lr) if var_lr > 0 else 1e-4

        recent_win = max(2, n // 4)
        rec_lr = log_returns[-recent_win:]
        mean_rec = sum(rec_lr) / len(rec_lr)
        sigma_recent = math.sqrt(
            sum((r - mean_rec) ** 2 for r in rec_lr) / max(1, len(rec_lr) - 1)
        )

        # Normalized True Range percentage average
        tr_pcts = [abs(clean[i] - clean[i - 1]) / clean[i - 1] for i in range(1, n)]
        atr_norm = sum(tr_pcts) / len(tr_pcts)

        # Adaptive Directional-Change threshold (self-calibrating to length & vol)
        theta_dc = max(sigma_log * sensitivity * math.sqrt(max(1.0, math.log10(n))), 0.005)

        # 2. Directional-Change (ZigZag) Peak & Trough Extraction
        extrema: List[Tuple[int, float, str]] = []
        direction = 1 if clean[1] >= clean[0] else -1
        ext_idx, ext_val = 0, clean[0]

        for i, val in enumerate(clean):
            if direction == 1:  # Seeking Peak
                if val >= ext_val:
                    ext_idx, ext_val = i, val
                elif (ext_val - val) / ext_val >= theta_dc:
                    extrema.append((ext_idx, round(ext_val, 6), "PEAK"))
                    direction = -1
                    ext_idx, ext_val = i, val
            else:  # Seeking Trough
                if val <= ext_val:
                    ext_idx, ext_val = i, val
                elif (val - ext_val) / max(ext_val, 1e-9) >= theta_dc:
                    extrema.append((ext_idx, round(ext_val, 6), "TROUGH"))
                    direction = 1
                    ext_idx, ext_val = i, val

        # 3. Calibrate Historical Expansion Gains & Peak-to-Trough Reset Ratios
        exp_gains: List[float] = []
        reset_drops: List[float] = []
        for i in range(1, len(extrema)):
            p_val = extrema[i - 1][1]
            c_val = extrema[i][1]
            if extrema[i][2] == "PEAK" and p_val > 0:
                exp_gains.append((c_val - p_val) / p_val)
            elif extrema[i][2] == "TROUGH" and p_val > 0:
                reset_drops.append((p_val - c_val) / p_val)

        avg_exp = sum(exp_gains) / len(exp_gains) if exp_gains else max(theta_dc * 2.5, 0.05)
        avg_reset = sum(reset_drops) / len(reset_drops) if reset_drops else max(theta_dc * 1.8, 0.035)
        avg_reset = min(0.95, avg_reset)

        # 4. Project Optimal Sell Peak & Buyback Trough Thresholds
        curr_val = clean[-1]
        last_anchor = extrema[-1][1] if extrema else clean[0]

        if direction == 1:  # Currently in Trough -> Peak Expansion
            trough_ref = min(last_anchor, curr_val)
            proj_peak = trough_ref * (1.0 + avg_exp)
            proj_buyback = curr_val * (1.0 - avg_reset)
            span = max(proj_peak - trough_ref, 1e-9)
            progress = min(1.0, max(0.0, (curr_val - trough_ref) / span))
            # Western Hemisphere [-180.0 .. 0.0] maps Expansion Wave
            phase_lon = -180.0 + (progress * 180.0)
        else:  # Currently in Peak -> Trough Reset
            peak_ref = max(last_anchor, curr_val)
            proj_peak = peak_ref
            proj_buyback = peak_ref * (1.0 - avg_reset)
            span = max(peak_ref - proj_buyback, 1e-9)
            retracement = min(1.0, max(0.0, (peak_ref - curr_val) / span))
            # Eastern Hemisphere [0.0 .. +180.0] maps Peak-to-Trough Reset Wave
            phase_lon = retracement * 180.0

        # 5. Compute Structural Latitude [-90.0 .. +90.0] via Volatility Z-Score
        geo_mean = math.exp(sum(math.log(x) for x in clean) / n)
        denom = max(sigma_log * math.sqrt(n / 2.0), 1e-6)
        z_score = math.log(curr_val / geo_mean) / denom
        phase_lat = 90.0 * math.tanh(z_score)

        # 6. Build 4x4 Empirical Markov State Sequence & Transition Matrix
        states: List[MarkovState] = []
        rolling_mean = clean[0]
        alpha_ema = 2.0 / (min(n, 10) + 1.0)
        for i in range(1, n):
            rolling_mean = alpha_ema * clean[i] + (1.0 - alpha_ema) * rolling_mean
            delta = clean[i] - clean[i - 1]
            above_eq = clean[i] >= rolling_mean
            if above_eq and delta >= 0:
                states.append(MarkovState.EXPANSION)
            elif above_eq and delta < 0:
                states.append(MarkovState.DISTRIBUTION)
            elif (not above_eq) and delta < 0:
                states.append(MarkovState.RESET)
            else:
                states.append(MarkovState.ACCUMULATION)

        counts = [[1e-3 for _ in range(4)] for _ in range(4)]  # Laplace smoothing
        for i in range(1, len(states)):
            counts[states[i - 1].value][states[i].value] += 1.0
        markov_matrix = [
            [round(c / sum(row), 4) for c in row]
            for row in counts
        ]
        current_markov = states[-1] if states else MarkovState.ACCUMULATION

        # 7. Evaluate the 8 Binary Apophenic Codex Flags
        v_prev = clean[-2] - clean[-3]
        v_curr = clean[-1] - clean[-2]

        is_exp = direction == 1
        is_macro = abs(z_score) >= 0.85
        is_high_vol = sigma_recent >= sigma_log
        peak_hit = is_exp and (curr_val >= proj_peak * 0.985)
        trough_hit = (not is_exp) and (curr_val <= proj_buyback * 1.015)
        inflection = (v_curr * v_prev) < 0.0

        partial_flag = (peak_hit or trough_hit) and (not is_macro)
        full_reset_flag = (peak_hit or trough_hit) and is_macro

        flags = ApophenicFlag.NONE
        if is_exp:          flags |= ApophenicFlag.REGIME_EXPANSION
        if is_macro:        flags |= ApophenicFlag.SCALE_MACRO
        if is_high_vol:     flags |= ApophenicFlag.VOLATILITY_HIGH
        if peak_hit:        flags |= ApophenicFlag.PEAK_BREACHED
        if trough_hit:      flags |= ApophenicFlag.TROUGH_RESET_HIT
        if inflection:      flags |= ApophenicFlag.MARKOV_INFLECTION
        if partial_flag:    flags |= ApophenicFlag.ACTION_PARTIAL
        if full_reset_flag: flags |= ApophenicFlag.ACTION_FULL_RESET

        codex_byte = int(flags) & 0xFF
        codex_braille = BrailleCodec.byte_to_braille(codex_byte)

        if full_reset_flag:
            strategy = "MACRO_FULL_EXIT_AT_PEAK" if peak_hit else "MACRO_FULL_REBUY_AT_TROUGH"
        elif partial_flag:
            strategy = "SUBWAVE_PARTIAL_TRIM" if peak_hit else "SUBWAVE_PARTIAL_ACCUMULATE"
        elif inflection and abs(phase_lat) > 45.0:
            strategy = "PREPARE_LIMIT_ORDERS_INFLECTION_DETECTED"
        else:
            strategy = "HOLD_ACTIVE_CYCLE_TRAJECTORY"

        return ApophenicAnalysis(
            codex_flags=flags,
            codex_byte=codex_byte,
            codex_braille=codex_braille,
            phase_latitude=round(phase_lat, 5),
            phase_longitude=round(phase_lon, 5),
            current_regime="EXPANSION_WAVE" if is_exp else "PEAK_TO_TROUGH_RESET",
            markov_state=current_markov,
            markov_transition_matrix=markov_matrix,
            sigma_log_baseline=round(sigma_log, 6),
            sigma_log_recent=round(sigma_recent, 6),
            atr_normalized=round(atr_norm, 6),
            theta_dc_threshold=round(theta_dc, 6),
            confirmed_extrema=extrema,
            projected_sell_peak=round(proj_peak, 4),
            projected_buyback_trough=round(proj_buyback, 4),
            expected_expansion_gain=round(avg_exp, 4),
            expected_reset_drawdown=round(avg_reset, 4),
            recommended_strategy=strategy,
        )


# ==============================================================================
# SECTION 5: SEMANTIC HYPERPLANE PROJECTOR & BINARY QUANTIZATION (SIMHASH)
# ==============================================================================

class SemanticProjector:
    """
    Converts text documents or arbitrary numeric embedding vectors into:
      1. A normalized 64-dimensional semantic vector
      2. A 56-bit Binary Quantized (BQ) signature (7 Braille Cells) for Hamming search
      3. Spherical coordinates (Latitude, Longitude) on the Atlas
    """
    EMBED_DIM = 64

    @classmethod
    def text_to_vector(cls, text: str) -> List[float]:
        """
        Deterministic multi-gram feature hashing into a 64-D unit vector.
        (Can be swapped directly with an external LLM embedding vector).
        """
        vec = [0.0] * cls.EMBED_DIM
        tokens = text.lower().replace("\n", " ").split()
        shingles = tokens + [f"{tokens[i]}_{tokens[i+1]}" for i in range(len(tokens) - 1)]
        if not shingles:
            shingles = [text]

        for token in shingles:
            digest = hashlib.sha256(token.encode("utf-8")).digest()
            for i in range(cls.EMBED_DIM):
                byte_val = digest[i % len(digest)]
                bit = (byte_val >> (i % 8)) & 1
                vec[i] += 1.0 if bit else -1.0

        norm = math.sqrt(sum(v * v for v in vec)) or 1.0
        return [v / norm for v in vec]

    @classmethod
    def normalize_vector(cls, vector: List[float]) -> List[float]:
        """Resizes or pads any external embedding vector to EMBED_DIM unit length."""
        vec = [0.0] * cls.EMBED_DIM
        for i, val in enumerate(vector):
            vec[i % cls.EMBED_DIM] += float(val)
        norm = math.sqrt(sum(v * v for v in vec)) or 1.0
        return [v / norm for v in vec]

    @classmethod
    def binary_quantize_56bit(cls, unit_vec: List[float]) -> Tuple[int, str]:
        """
        Compresses the first 56 dimensions of a semantic vector into a 56-bit
        Binary Quantized integer (1 if v_i > 0 else 0) and 7 Braille characters.
        """
        bq_int = 0
        for i in range(56):
            bit = 1 if unit_vec[i % len(unit_vec)] > 0.0 else 0
            bq_int = (bq_int << 1) | bit

        bq_bytes = bq_int.to_bytes(7, byteorder="big")
        return bq_int, BrailleCodec.bytes_to_braille_str(bq_bytes)

    @classmethod
    def vector_to_spherical_lat_lon(cls, unit_vec: List[float]) -> Tuple[float, float]:
        """
        Projects a high-dimensional unit vector onto a 3D unit sphere (x, y, z)
        via orthogonal trigonometric basis projection, returning (lat, lon).
        """
        x, y, z = 0.0, 0.0, 0.0
        for i, val in enumerate(unit_vec):
            angle = (i + 1) * 1.61803398875  # Golden ratio angular dispersion
            x += val * math.cos(angle)
            y += val * math.sin(angle)
            z += val * math.cos(angle * 0.5)

        r = math.sqrt(x * x + y * y + z * z) or 1.0
        x, y, z = x / r, y / r, z / r
        lat = math.degrees(math.asin(max(-1.0, min(1.0, z))))
        lon = math.degrees(math.atan2(y, x))
        return lat, lon


# ==============================================================================
# SECTION 6: SPHERICAL KOHONEN SELF-ORGANIZING MAP (NEURAL ATLAS TOPOLOGY)
# ==============================================================================

class SphericalKohonenSOM:
    """
    A neural network arranged as a Latitude x Longitude spherical grid.
    Uses Great-Circle Haversine distance to cluster semantically & cyclically
    related nodes into coherent cartographic territories on the Atlas.
    """

    def __init__(self, lat_rings: int = 12, lon_meridians: int = 24, dim: int = 64):
        self.lat_rings = lat_rings
        self.lon_meridians = lon_meridians
        self.dim = dim
        self.step_count = 0

        # Deterministic initialization of prototype weights across the globe
        self.weights: List[List[List[float]]] = []
        self.grid_coords: List[List[Tuple[float, float]]] = []

        for r in range(lat_rings):
            lat = -90.0 + ((r + 0.5) / lat_rings) * 180.0
            row_w = []
            row_c = []
            for c in range(lon_meridians):
                lon = -180.0 + ((c + 0.5) / lon_meridians) * 360.0
                seed_str = f"SOM_PROTOTYPE_{r}_{c}_{lat:.2f}_{lon:.2f}"
                row_w.append(SemanticProjector.text_to_vector(seed_str))
                row_c.append((lat, lon))
            self.weights.append(row_w)
            self.grid_coords.append(row_c)

    def find_best_matching_unit(self, unit_vec: List[float]) -> Tuple[int, int, float, float]:
        """
        Finds the winning neuron (r*, c*) with highest cosine similarity
        and returns (r*, c*, bmu_lat, bmu_lon).
        """
        best_r, best_c = 0, 0
        best_sim = -2.0
        for r in range(self.lat_rings):
            for c in range(self.lon_meridians):
                w = self.weights[r][c]
                sim = sum(a * b for a, b in zip(unit_vec, w))
                if sim > best_sim:
                    best_sim = sim
                    best_r, best_c = r, c
        bmu_lat, bmu_lon = self.grid_coords[best_r][best_c]
        return best_r, best_c, bmu_lat, bmu_lon

    def train_step(
        self,
        unit_vec: List[float],
        base_lr: float = 0.25,
        base_sigma_rad: float = 0.85
    ) -> Tuple[float, float]:
        """
        Updates the winning BMU neuron and its geodesic neighborhood on the sphere.
        Returns the refined (lat, lon) coordinate pulled toward the BMU cluster.
        """
        self.step_count += 1
        decay = 1.0 / (1.0 + 0.02 * self.step_count)
        lr = base_lr * decay
        sigma = max(0.15, base_sigma_rad * decay)
        two_sigma_sq = 2.0 * sigma * sigma

        bmu_r, bmu_c, bmu_lat, bmu_lon = self.find_best_matching_unit(unit_vec)

        for r in range(self.lat_rings):
            for c in range(self.lon_meridians):
                lat_rc, lon_rc = self.grid_coords[r][c]
                d_geo = CartographicTaxonomy.haversine_radians(
                    bmu_lat, bmu_lon, lat_rc, lon_rc
                )
                if d_geo <= sigma * 2.5:
                    influence = lr * math.exp(-(d_geo * d_geo) / two_sigma_sq)
                    w = self.weights[r][c]
                    updated = [w[i] + influence * (unit_vec[i] - w[i]) for i in range(self.dim)]
                    norm = math.sqrt(sum(x * x for x in updated)) or 1.0
                    self.weights[r][c] = [x / norm for x in updated]

        return bmu_lat, bmu_lon


# ==============================================================================
# SECTION 7: UNIFIED ATLAS NODE & PACKET ASSEMBLER
# ==============================================================================

@dataclass
class AtlasNodeRecord:
    node_id: str
    title: str
    mode: str
    timestamp: int
    braille_packet_16: str       # Full 16-Cell (128-bit) Braille Signature
    time_braille_4: str          # Cells 0..3  (32-bit Epoch Prefix)
    apophenic_braille_1: str     # Cell  4     (8-bit Apophenic Codex Register)
    spatial_braille_4: str       # Cells 5..8  (32-bit Morton Quadtree Coordinate)
    semantic_braille_7: str      # Cells 9..15 (56-bit Binary Quantized Fingerprint)
    apophenic_byte: int
    morton_32: int
    semantic_bq_56: int
    cartography: CartographicProfile
    apophenic_details: Optional[ApophenicAnalysis]
    metadata: Dict[str, Any] = field(default_factory=dict)


class BrailleAtlasEngine:
    """
    Master Orchestrator combining the 128-bit Braille Packet Protocol,
    Spherical Kohonen SOM, Apophenic Pattern Codex, and SQLite / Bitwise Search.
    """

    def __init__(self, db_path: str = ":memory:"):
        self.som = SphericalKohonenSOM(lat_rings=12, lon_meridians=24)
        self.conn = sqlite3.connect(db_path)
        self._init_database()

    def _init_database(self) -> None:
        cur = self.conn.cursor()
        cur.execute("""
            CREATE TABLE IF NOT EXISTS atlas_nodes (
                node_id TEXT PRIMARY KEY,
                title TEXT,
                mode TEXT,
                timestamp INTEGER,
                braille_packet_16 TEXT,
                time_braille_4 TEXT,
                apophenic_braille_1 TEXT,
                spatial_braille_4 TEXT,
                semantic_braille_7 TEXT,
                apophenic_byte INTEGER,
                morton_32 INTEGER,
                semantic_bq_56 INTEGER,
                latitude REAL,
                longitude REAL,
                matrix_y INTEGER,
                matrix_x INTEGER,
                hemisphere TEXT,
                latitudinal_zone TEXT,
                domain_meridian TEXT,
                payload_json TEXT
            )
        """)
        cur.execute("CREATE INDEX IF NOT EXISTS idx_spatial ON atlas_nodes(spatial_braille_4)")
        cur.execute("CREATE INDEX IF NOT EXISTS idx_codex ON atlas_nodes(apophenic_byte)")
        cur.execute("CREATE INDEX IF NOT EXISTS idx_time ON atlas_nodes(timestamp)")
        self.conn.commit()

    def ingest_node(
        self,
        node_id: str,
        title: str,
        text_content: str = "",
        series_data: Optional[List[float]] = None,
        custom_vector: Optional[List[float]] = None,
        timestamp: Optional[int] = None,
        som_pull_strength: float = 0.25,
        sensitivity: float = 1.4,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> AtlasNodeRecord:
        """
        Ingests a Knowledge Document, a Quantitative Time-Series, or a Hybrid Node,
        updates the Spherical SOM, runs the Apophenic Codex, and compiles the
        16-Cell (128-bit) Unified Braille Packet.
        """
        ts = int(timestamp if timestamp is not None else time.time()) & 0xFFFFFFFF
        time_bytes = struct.pack(">I", ts)
        time_braille_4 = BrailleCodec.bytes_to_braille_str(time_bytes)

        # 1. Semantic Vector & 56-Bit Binary Quantization (Cells 9..15)
        if custom_vector is not None:
            unit_vec = SemanticProjector.normalize_vector(custom_vector)
        else:
            source_text = f"{title} {text_content}".strip() or node_id
            unit_vec = SemanticProjector.text_to_vector(source_text)

        bq_int_56, semantic_braille_7 = SemanticProjector.binary_quantize_56bit(unit_vec)
        sem_lat, sem_lon = SemanticProjector.vector_to_spherical_lat_lon(unit_vec)
        bmu_lat, bmu_lon = self.som.train_step(unit_vec)

        # Blend exact spherical projection with Kohonen SOM cluster gravity
        sem_lat = (1.0 - som_pull_strength) * sem_lat + som_pull_strength * bmu_lat
        sem_lon = (1.0 - som_pull_strength) * sem_lon + som_pull_strength * bmu_lon

        # 2. Apophenic Codex Evaluation & Mode Routing (Cell 4 + Lat/Lon)
        apophenic_res: Optional[ApophenicAnalysis] = None
        if series_data and len(series_data) >= 4:
            apophenic_res = ApophenicCodexEngine.analyze_series(
                series_data, sensitivity=sensitivity
            )
            codex_byte = apophenic_res.codex_byte
            codex_braille_1 = apophenic_res.codex_braille

            if text_content:
                mode = NodeMode.HYBRID_SYNTHESIS
                # Hybrid node: Latitude from Apophenic structural depth,
                # Longitude blended between Domain Meridian and Cycle Phase
                final_lat = 0.7 * apophenic_res.phase_latitude + 0.3 * sem_lat
                final_lon = 0.6 * apophenic_res.phase_longitude + 0.4 * sem_lon
            else:
                mode = NodeMode.QUANTITATIVE_SERIES
                final_lat = apophenic_res.phase_latitude
                final_lon = apophenic_res.phase_longitude
        else:
            mode = NodeMode.SEMANTIC_KNOWLEDGE
            final_lat, final_lon = sem_lat, sem_lon
            # Semantic-only nodes still set structural flags in Cell 4
            flags = ApophenicFlag.NONE
            if final_lat >= 0:
                flags |= ApophenicFlag.REGIME_EXPANSION
            if abs(final_lat) >= 45.0:
                flags |= ApophenicFlag.SCALE_MACRO
            codex_byte = int(flags)
            codex_braille_1 = BrailleCodec.byte_to_braille(codex_byte)

        # 3. Cartographic Quadtree Matrix (Cells 5..8)
        carto = CartographicTaxonomy.classify_coordinates(final_lat, final_lon)
        morton_32 = BrailleCodec.interleave_morton_16bit(carto.matrix_y, carto.matrix_x)

        # 4. Assemble Complete 16-Cell (128-bit) Braille Packet
        braille_packet_16 = (
            f"{time_braille_4}"
            f"{codex_braille_1}"
            f"{carto.spatial_braille}"
            f"{semantic_braille_7}"
        )

        record = AtlasNodeRecord(
            node_id=node_id,
            title=title,
            mode=mode.value,
            timestamp=ts,
            braille_packet_16=braille_packet_16,
            time_braille_4=time_braille_4,
            apophenic_braille_1=codex_braille_1,
            spatial_braille_4=carto.spatial_braille,
            semantic_braille_7=semantic_braille_7,
            apophenic_byte=codex_byte,
            morton_32=morton_32,
            semantic_bq_56=bq_int_56,
            cartography=carto,
            apophenic_details=apophenic_res,
            metadata=metadata or {},
        )

        self._persist_record(record)
        return record

    def _persist_record(self, rec: AtlasNodeRecord) -> None:
        payload = {
            "metadata": rec.metadata,
            "apophenic": (
                {
                    "current_regime": rec.apophenic_details.current_regime,
                    "markov_state": rec.apophenic_details.markov_state.name,
                    "projected_sell_peak": rec.apophenic_details.projected_sell_peak,
                    "projected_buyback_trough": rec.apophenic_details.projected_buyback_trough,
                    "recommended_strategy": rec.apophenic_details.recommended_strategy,
                }
                if rec.apophenic_details
                else None
            ),
        }
        cur = self.conn.cursor()
        cur.execute(
            """
            INSERT OR REPLACE INTO atlas_nodes VALUES (
                ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?
            )
            """,
            (
                rec.node_id,
                rec.title,
                rec.mode,
                rec.timestamp,
                rec.braille_packet_16,
                rec.time_braille_4,
                rec.apophenic_braille_1,
                rec.spatial_braille_4,
                rec.semantic_braille_7,
                rec.apophenic_byte,
                rec.morton_32,
                rec.semantic_bq_56,
                rec.cartography.latitude,
                rec.cartography.longitude,
                rec.cartography.matrix_y,
                rec.cartography.matrix_x,
                rec.cartography.hemisphere,
                rec.cartography.latitudinal_zone,
                rec.cartography.domain_meridian,
                json.dumps(payload),
            ),
        )
        self.conn.commit()

    @staticmethod
    def decode_braille_packet(packet_16: str) -> Dict[str, Any]:
        """
        Zero-database standalone hardware packet decoder.
        Reconstructs Timestamp, Apophenic Flags, (Lat, Lon), and Semantic Hash
        directly from a 16-character Braille string.
        """
        if len(packet_16) != 16:
            raise ValueError(f"Expected 16 Braille cells (128 bits), got {len(packet_16)}.")

        raw = BrailleCodec.braille_str_to_bytes(packet_16)
        ts = struct.unpack(">I", raw[0:4])[0]
        codex_byte = raw[4]
        morton_32 = struct.unpack(">I", raw[5:9])[0]
        bq_56 = int.from_bytes(raw[9:16], byteorder="big")

        mat_y, mat_x = BrailleCodec.deinterleave_morton_16bit(morton_32)
        lat = ((mat_y + 0.5) / 65536.0) * 180.0 - 90.0
        lon = ((mat_x + 0.5) / 65536.0) * 360.0 - 180.0
        active_flags = [f.name for f in ApophenicFlag if f != ApophenicFlag.NONE and (codex_byte & f)]

        return {
            "braille_packet": packet_16,
            "epoch_timestamp": ts,
            "codex_cell": packet_16[4],
            "codex_byte_hex": f"0x{codex_byte:02X}",
            "active_apophenic_flags": active_flags,
            "spatial_cells": packet_16[5:9],
            "reconstructed_matrix_xy": (mat_x, mat_y),
            "reconstructed_lat_lon": (round(lat, 4), round(lon, 4)),
            "semantic_cells": packet_16[9:16],
            "semantic_bq_hex": f"0x{bq_56:014X}",
        }

    # --------------------------------------------------------------------------
    # MULTI-AXIS BITWISE, SPATIAL & SEMANTIC QUERY METHODS
    # --------------------------------------------------------------------------

    def query_by_apophenic_mask(
        self,
        required_flags: ApophenicFlag,
        forbidden_flags: ApophenicFlag = ApophenicFlag.NONE,
        hemisphere: Optional[str] = None,
    ) -> List[Dict[str, Any]]:
        """
        Single-cycle bitwise filter across the Apophenic Codex Register (Cell 4).
        Finds all nodes where (apophenic_byte & required) == required.
        """
        req_int = int(required_flags)
        forb_int = int(forbidden_flags)
        sql = """
            SELECT node_id, title, braille_packet_16, apophenic_braille_1,
                   latitude, longitude, hemisphere, latitudinal_zone, payload_json
            FROM atlas_nodes
            WHERE (apophenic_byte & ?) = ?
              AND (apophenic_byte & ?) = 0
        """
        params: List[Any] = [req_int, req_int, forb_int]
        if hemisphere:
            sql += " AND hemisphere = ?"
            params.append(hemisphere.upper())

        cur = self.conn.cursor()
        rows = cur.execute(sql, params).fetchall()
        return [
            {
                "node_id": r[0],
                "title": r[1],
                "braille_packet_16": r[2],
                "codex_cell": r[3],
                "lat_lon": (r[4], r[5]),
                "hemisphere": r[6],
                "zone": r[7],
                "details": json.loads(r[8]),
            }
            for r in rows
        ]

    def query_by_quadtree_prefix(self, spatial_braille_prefix: str) -> List[Dict[str, Any]]:
        """
        Hierarchical spatial zoom search using the Braille Quadtree prefix
        (1 cell = 16x16 macro-sector, 2 cells = 256x256, 3 cells = 4096x4096).
        """
        cur = self.conn.cursor()
        rows = cur.execute(
            """
            SELECT node_id, title, spatial_braille_4, latitude, longitude, domain_meridian
            FROM atlas_nodes
            WHERE spatial_braille_4 LIKE ?
            """,
            (f"{spatial_braille_prefix}%",),
        ).fetchall()
        return [
            {
                "node_id": r[0],
                "title": r[1],
                "spatial_braille_4": r[2],
                "lat_lon": (r[3], r[4]),
                "domain_meridian": r[5],
            }
            for r in rows
        ]

    def query_by_semantic_hamming(
        self,
        query_text: str,
        top_k: int = 5
    ) -> List[Dict[str, Any]]:
        """
        Computes the 56-bit Binary Quantized fingerprint of `query_text` and ranks
        all Atlas nodes by hardware XOR Hamming similarity + Geodesic proximity.
        """
        q_vec = SemanticProjector.text_to_vector(query_text)
        q_bq, q_braille = SemanticProjector.binary_quantize_56bit(q_vec)

        cur = self.conn.cursor()
        rows = cur.execute(
            "SELECT node_id, title, braille_packet_16, semantic_bq_56, latitude, longitude FROM atlas_nodes"
        ).fetchall()

        scored = []
        for r in rows:
            dist = BrailleCodec.hamming_distance_56bit(q_bq, r[3])
            similarity_pct = round(((56 - dist) / 56.0) * 100.0, 2)
            scored.append({
                "node_id": r[0],
                "title": r[1],
                "braille_packet_16": r[2],
                "query_bq_braille": q_braille,
                "hamming_distance_bits": dist,
                "bq_similarity_pct": similarity_pct,
                "lat_lon": (r[4], r[5]),
            })

        scored.sort(key=lambda x: x["hamming_distance_bits"])
        return scored[:top_k]

    def render_ascii_atlas_map(self, width: int = 72, height: int = 21) -> str:
        """
        Renders a 2D Equirectangular ASCII + Braille projection of the entire
        Atlas showing Poles, Tropics, Equator, Prime Meridian, and live nodes.
        """
        grid = [[" " for _ in range(width)] for _ in range(height)]

        # Draw Equator, Polar Circles, and Prime Meridian
        eq_row = height // 2
        n_polar_row = int(((90.0 - 66.5) / 180.0) * (height - 1))
        s_polar_row = int(((90.0 + 66.5) / 180.0) * (height - 1))
        pm_col = width // 2

        for x in range(width):
            grid[eq_row][x] = "─"
            grid[n_polar_row][x] = "·"
            grid[s_polar_row][x] = "·"
        for y in range(height):
            grid[y][pm_col] = "│"
        grid[eq_row][pm_col] = "┼"

        cur = self.conn.cursor()
        rows = cur.execute(
            "SELECT apophenic_braille_1, latitude, longitude FROM atlas_nodes"
        ).fetchall()

        for codex_char, lat, lon in rows:
            col = int(((lon + 180.0) / 360.0) * (width - 1))
            row = int(((90.0 - lat) / 180.0) * (height - 1))
            col = max(0, min(width - 1, col))
            row = max(0, min(height - 1, row))
            grid[row][col] = codex_char

        border = "+" + ("-" * width) + "+"
        lines = [
            border,
            "| CARTOGRAPHIC NEURAL ATLAS (X: Longitude [-180..+180], Y: Latitude)     |",
            border,
        ]
        for r_idx, row_chars in enumerate(grid):
            lat_label = 90.0 - (r_idx / max(1, height - 1)) * 180.0
            lines.append(f"|{''.join(row_chars)}| {lat_label:+5.0f}°")
        lines.append(border)
        return "\n".join(lines)


# ==============================================================================
# SECTION 8: VERIFICATION SUITE & EXECUTION PIPELINE
# ==============================================================================

def run_verification_suite() -> None:
    engine = BrailleAtlasEngine(db_path=":memory:")

    # 1. Ingest a Macro Peak Exhaustion Financial/Telemetry Series
    peak_series = [
        100.0, 105.2, 114.0, 108.5, 101.0, 110.0, 125.0, 139.0,
        130.0, 119.5, 134.0, 152.0, 171.5, 189.0, 186.2
    ]
    n1 = engine.ingest_node(
        node_id="NODE_QUANT_01",
        title="NVDA Macro Expansion Wave Telemetry",
        text_content="semiconductor equity options volatility cycle peak threshold",
        series_data=peak_series,
        timestamp=1760550000,
    )

    # 2. Ingest a Macro Trough Reset Series (Buyback Trigger)
    trough_series = [
        210.0, 195.0, 180.0, 192.0, 204.0, 185.0, 162.0, 145.0,
        158.0, 170.0, 148.0, 126.0, 109.5, 98.2, 100.1
    ]
    n2 = engine.ingest_node(
        node_id="NODE_QUANT_02",
        title="COMP Liquidity Cycle Trough Reset",
        text_content="crypto protocol accumulation trough reset buyback limit order",
        series_data=trough_series,
        timestamp=1760550600,
    )

    # 3. Ingest Pure Knowledge / Systems Architecture Nodes
    n3 = engine.ingest_node(
        node_id="NODE_ARCH_01",
        title="Second-Order Cybernetics & Bayesian Routing Axioms",
        text_content="epistemology first principles mathematical proof bayesian hinge",
        timestamp=1760551200,
    )

    n4 = engine.ingest_node(
        node_id="NODE_ART_01",
        title="Leonardo Line Theory & Multimedia Layering Protocol",
        text_content="visual arts sketching canvas line theory geometric proportion",
        timestamp=1760551800,
    )

    print("=" * 76)
    print("1. UNIFIED 16-CELL (128-BIT) BRAILLE PACKET OUTPUTS")
    print("=" * 76)
    for rec in (n1, n2, n3, n4):
        print(f"\n[{rec.node_id}] {rec.title}")
        print(f"  Full 16-Cell Packet : {rec.braille_packet_16}")
        print(f"  ├─ Time (Cells 0-3) : {rec.time_braille_4} (Epoch: {rec.timestamp})")
        print(f"  ├─ Codex (Cell 4)   : {rec.apophenic_braille_1} (0x{rec.apophenic_byte:02X})")
        print(f"  ├─ Quad  (Cells 5-8): {rec.spatial_braille_4} -> Matrix {rec.cartography.matrix_x, rec.cartography.matrix_y}")
        print(f"  └─ SemBQ (Cells 9-15): {rec.semantic_braille_7}")
        print(f"  Coordinates         : Lat {rec.cartography.latitude:+.2f}°, Lon {rec.cartography.longitude:+.2f}° [{rec.cartography.hemisphere}]")
        print(f"  Taxonomic Zone      : {rec.cartography.latitudinal_zone}")
        print(f"  Domain Meridian     : {rec.cartography.domain_meridian}")
        if rec.apophenic_details:
            ad = rec.apophenic_details
            print(f"  Apophenic Strategy  : {ad.recommended_strategy} | Markov: {ad.markov_state.name}")
            print(f"  Adaptive Thresholds : Sell Peak={ad.projected_sell_peak} | Buyback Trough={ad.projected_buyback_trough}")

    print("\n" + "=" * 76)
    print("2. HARDWARE BIT-GRID INSPECTION OF CELL 4 (APOPHENIC CODEX REGISTER)")
    print("=" * 76)
    print(BrailleCodec.render_cell_dot_diagram(n1.apophenic_braille_1))
    print("Decoded Packet Verification:")
    print(json.dumps(engine.decode_braille_packet(n1.braille_packet_16), indent=2))

    print("\n" + "=" * 76)
    print("3. CARTOGRAPHIC NEURAL ATLAS MAP RENDER")
    print("=" * 76)
    print(engine.render_ascii_atlas_map())

    print("\n" + "=" * 76)
    print("4. SEMANTIC HAMMING DISTANCE SEARCH ('bayesian mathematical proof')")
    print("=" * 76)
    for hit in engine.query_by_semantic_hamming("bayesian mathematical proof", top_k=3):
        print(
            f"  -> {hit['node_id']} | Similarity: {hit['bq_similarity_pct']}% "
            f"(Hamming: {hit['hamming_distance_bits']} bits) | Packet: {hit['braille_packet_16']}"
        )


if __name__ == "__main__":
    run_verification_suite()
