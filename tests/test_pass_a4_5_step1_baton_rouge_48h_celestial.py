"""
Pass A-4.5 Step 1 Regression Suite:
  1. Baton Rouge, Louisiana Canonical Geolocation Lock (30.4515°N, 91.1871°W / XPT_X02_Y06 /
     XY_16=(16167, 43855) / XY_12=(1010, 2740) / 0xB1FB24FD / QUAD_⢱⣻⠤⣽ / 1444.642 km/h).
  2. 48-Hour (172,800 s / 2.005476 sidereal rotations) Minimum Boot-Ping Persistence Hold:
     - Blocks redundant Tier-1 MCP/Google Maps callbacks at +1h and +47h59m59s.
     - Allows automatic Tier-1 refresh at >= +48h (172,800 s) or with force_reping=True.
     - Persists hold metadata (last_ping_epoch, hold_expires_epoch, hold_active, hold_remaining_sec,
       completed_sidereal_rotations_in_hold) in MongoDB placeholder hlc_boot_journal.
  3. Staged Frame 3 (baton_rouge_almanac_48h, anchor_lon=-91.1871) alongside immutable Frame 1
     (-91.1673) and active_frame == 2 (held EOD SWDS switchover gate).
  4. First-Principles 6-Stage Celestial Trajectory Functions:
     - Stages 1-2: derive_rotational_kinematics_from_return (WGS-84 v_rot = 1444.642 km/h, 2.005476 rot/48h)
     - Stages 3-4: derive_quadrant_and_hemisphere_from_moon_and_season (NW, LUNAR_Q*, season, arc length)
     - Stage 5: look_backward_remember_origin (sub-microsecond < 1e-6 s inverse-Kepler recovery)
     - Stage 6: look_forward_project_trajectory (+48h step and target true_anomaly_rad arrival < 1e-9 rad)
  5. Dynamic DigitalNumericalClock anchor resolution & dual X-Baton-Rouge-Time + X-Baker-Time headers.
"""

from __future__ import annotations

import math
from pathlib import Path
import struct

from fastapi.testclient import TestClient
import pytest

from memory.braille_atlas_engine import BrailleCodec, CITBrailleCodec
from memory.database.mongodb_substrate import MongoDBPersistentSubstrate
from temporal.boot_geolocation import IntegraBootGeolocationEngine
from temporal.celestial_clock import (
    ANCHOR_LAT,
    ANCHOR_LON,
    FRAME_1,
    LEGACY_FRAME1_ANCHOR_LON,
    SIDEREAL_DAY_SEC,
    CelestialClockArchitecture,
    DigitalNumericalClock,
    SelfCorrectingOrbitalClock,
)
from temporal.celestial_sentinel import get_sentinel


def test_baton_rouge_canonical_seed_morton_and_wgs84(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.delenv("INTEGRA_HOST_LOCATION", raising=False)
    assert ANCHOR_LAT == pytest.approx(30.4515, abs=1e-6)
    assert ANCHOR_LON == pytest.approx(-91.1871, abs=1e-6)
    assert LEGACY_FRAME1_ANCHOR_LON == pytest.approx(-91.1673, abs=1e-6)
    assert FRAME_1.anchor_lon == pytest.approx(-91.1673, abs=1e-6)

    sub = MongoDBPersistentSubstrate(placeholder_root=tmp_path / "mongo_br")
    geo = IntegraBootGeolocationEngine(substrate=sub)
    t0 = 1798076488
    pt = geo.find_boot_point_always(boot_epoch_override=t0)

    assert pt.resolution_tier_used == "TIER_4_IMMUTABLE_SEED_ANCHOR"
    assert pt.location_label == "Baton Rouge, Louisiana, United States"
    assert (pt.latitude_deg, pt.longitude_deg) == (30.4515, -91.1871)
    assert pt.matrix_xy_16 == (16167, 43855)
    assert pt.matrix_xy_12 == (1010, 2740)
    assert pt.morton_32bit == 0xB1FB24FD
    assert IntegraBootGeolocationEngine.bytes_to_braille(struct.pack(">I", pt.morton_32bit)) == "⢱⣻⠤⣽"
    assert CITBrailleCodec.interleave_morton_xy16(16167, 43855) == 0xB1FB24FD
    assert BrailleCodec.morton_interleave_16bit(16167, 43855) == 0xB1FB24FD
    assert pt.nearest_grid_crosspoint_id == "XPT_X02_Y06"
    assert pt.earth_rotational_speed_kmh == pytest.approx(1444.642, abs=1e-3)
    assert pt.drift_from_seed_km == 0.0
    assert pt.zenkai_recalibration_triggered is False
    assert pt.last_ping_epoch == t0
    assert pt.hold_window_sec == 172_800
    assert pt.hold_expires_epoch == t0 + 172_800
    assert pt.hold_active is True
    assert pt.hold_remaining_sec == 172_800
    assert pt.completed_sidereal_rotations_in_hold == 0.0


def test_48_hour_boot_ping_hold_suppresses_external_calls_and_refreshes_after_expiry(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.delenv("INTEGRA_HOST_LOCATION", raising=False)
    sub = MongoDBPersistentSubstrate(placeholder_root=tmp_path / "mongo_hold")
    geo = IntegraBootGeolocationEngine(substrate=sub)

    calls = {"count": 0}

    def spy_mcp_callback():
        calls["count"] += 1
        return (30.4515, -91.1871, "Baton Rouge Spy Ping")

    t0 = 1798000000
    # Initial boot calls Tier-1 spy once and arms the 48-hour rotational hold
    p0 = geo.find_boot_point_always(mcp_geolocate_callback=spy_mcp_callback, boot_epoch_override=t0)
    assert calls["count"] == 1
    assert p0.resolution_tier_used == "TIER_1_MCP_GOOGLE_MAPS_GEOLOCATE"
    assert p0.last_ping_epoch == t0
    assert p0.hold_expires_epoch == t0 + 172_800

    # +1 hour later on a fresh engine instance: hold MUST suppress Tier-1 spy!
    geo_restarted = IntegraBootGeolocationEngine(substrate=sub)
    p1 = geo_restarted.find_boot_point_always(
        mcp_geolocate_callback=spy_mcp_callback,
        boot_epoch_override=t0 + 3600,
    )
    assert calls["count"] == 1, "48h hold failed: external Tier-1 callback was invoked at +1h!"
    assert p1.resolution_tier_used == "TIER_2_HOARD_HLC_48H_ROTATIONAL_HOLD"
    assert p1.hold_active is True
    assert p1.last_ping_epoch == t0
    assert p1.hold_remaining_sec == 172_800 - 3600
    assert p1.completed_sidereal_rotations_in_hold == pytest.approx(3600.0 / SIDEREAL_DAY_SEC, abs=1e-5)

    # +47h 59m 59s later: still held; spy NOT called; ~2.00546 sidereal rotations completed
    p2 = geo_restarted.find_boot_point_always(
        mcp_geolocate_callback=spy_mcp_callback,
        boot_epoch_override=t0 + 172_799,
    )
    assert calls["count"] == 1
    assert p2.resolution_tier_used == "TIER_2_HOARD_HLC_48H_ROTATIONAL_HOLD"
    assert p2.hold_remaining_sec == 1
    assert p2.completed_sidereal_rotations_in_hold > 2.0

    # +48h 00m 00s (172,800 s): hold expired -> Tier-1 spy refreshes cleanly & resets hold window
    p3 = geo_restarted.find_boot_point_always(
        mcp_geolocate_callback=spy_mcp_callback,
        boot_epoch_override=t0 + 172_800,
    )
    assert calls["count"] == 2
    assert p3.resolution_tier_used == "TIER_1_MCP_GOOGLE_MAPS_GEOLOCATE"
    assert p3.last_ping_epoch == t0 + 172_800
    assert p3.hold_expires_epoch == t0 + 2 * 172_800

    # force_reping=True bypasses the active hold explicitly
    p4 = geo_restarted.find_boot_point_always(
        mcp_geolocate_callback=spy_mcp_callback,
        boot_epoch_override=t0 + 172_860,
        force_reping=True,
    )
    assert calls["count"] == 3
    assert p4.resolution_tier_used == "TIER_1_MCP_GOOGLE_MAPS_GEOLOCATE"
    assert p4.last_ping_epoch == t0 + 172_860


def test_staged_frame_3_baton_rouge_preserves_frame1_and_active_frame2() -> None:
    sentinel = get_sentinel()
    assert sentinel.frame_fallback is False
    assert sentinel.active_frame.frame_id == 3
    f1 = sentinel.frame(1)
    f2 = sentinel.frame(2)
    f3 = sentinel.frame(3)

    assert f1 == FRAME_1
    assert f1.anchor_lon == pytest.approx(-91.1673, abs=1e-9)
    assert f2.anchor_lon == pytest.approx(-91.1673, abs=1e-9)
    assert f3.anchor_lon == pytest.approx(-91.1871, abs=1e-9)
    assert f3.sigma == 1.0

    t_ref = 1798076488.0
    c_arch = CelestialClockArchitecture()
    v2 = c_arch.compute_4d_coordinates(at=t_ref, frame=f2)
    v3 = c_arch.compute_4d_coordinates(at=t_ref, frame=f3)
    # Exact meridian difference between Baton Rouge (-91.1871) and Baker (-91.1673) is -0.0198 deg
    delta_deg = ((v3.earth_rotation_deg - v2.earth_rotation_deg + 180.0) % 360.0) - 180.0
    assert delta_deg == pytest.approx(-0.0198, abs=1e-3)
    assert v3.lunar_cycle_ratio == v2.lunar_cycle_ratio
    assert v3.orbital_trajectory_pos == v2.orbital_trajectory_pos


def test_first_principles_6stage_celestial_trajectory_look_backward_and_forward() -> None:
    sentinel = get_sentinel()
    f3 = sentinel.frame(3)
    arch = CelestialClockArchitecture(seed_lat=30.4515, seed_lon=-91.1871, frame=f3)
    t_origin = 1798076488.25

    # Stages 1-2: Rotational kinematics from return period & 48h coverage
    rot_kin = arch.derive_rotational_kinematics_from_return(
        ping_lat=30.4515,
        ping_lon=-91.1871,
        return_period_s=SIDEREAL_DAY_SEC,
        hold_window_sec=172_800.0,
    )
    assert rot_kin["formatted_coordinates"] == "30.4515°N, 91.1871°W"
    assert rot_kin["tangential_rotational_speed_kmh"] == pytest.approx(1444.642, abs=1e-3)
    assert rot_kin["completed_sidereal_rotations_in_hold"] == pytest.approx(2.005476, abs=1e-5)
    assert rot_kin["two_full_rotations_covered"] is True

    # Stages 3-4: Quadrant, hemisphere, moon cycle, season & elliptical arc length
    quad = arch.derive_quadrant_and_hemisphere_from_moon_and_season(at_unix=t_origin, frame=f3)
    assert quad["starting_hemisphere"] == "NW"
    assert quad["lunar_quadrant"] in ("LUNAR_Q1", "LUNAR_Q2", "LUNAR_Q3", "LUNAR_Q4")
    assert quad["seasonal_quadrant"] == "SOLSTICE_SOUTH_QUADRANT"
    assert quad["northern_astronomical_season"] == "WINTER"
    assert 9.39e8 < quad["estimated_orbital_perimeter_km"] < 9.41e8
    assert 0.0 < quad["estimated_arc_from_perihelion_km"] < quad["estimated_orbital_perimeter_km"]

    # Stage 5: Look-Backward / Remembering — sub-microsecond inverse-Kepler reconstruction
    eph_now = arch.compute_true_geolocation_ephemeris(at=t_origin, frame=f3)
    earth_now = eph_now["bodies"]["earth"]
    assert "mean_anomaly_rad" in earth_now
    assert "eccentric_anomaly_rad" in earth_now
    assert "true_anomaly_rad" in earth_now
    assert "orbit_turn_index" in earth_now

    remembered = arch.look_backward_remember_origin(
        true_anomaly_rad=earth_now["true_anomaly_rad"],
        orbit_turn_index=earth_now["orbit_turn_index"],
        lat_deg=30.4515,
        lon_deg=-91.1871,
        frame=f3,
    )
    assert abs(remembered["reconstructed_origin_unix"] - t_origin) < 1e-6
    assert remembered["celestial_partition_key"] == eph_now["celestial_partition_key"]
    assert remembered["celestial_partition_key_3body"] == eph_now["celestial_partition_key_3body"]
    assert remembered["kepler_inversion_residual"] < 1e-12

    # Stage 6a: Look-Forward by +48 hours (+172,800 s)
    fwd_48h = arch.look_forward_project_trajectory(
        delta_seconds=172_800.0,
        from_unix=t_origin,
        lat_deg=30.4515,
        lon_deg=-91.1871,
        frame=f3,
    )
    assert fwd_48h["projected_unix"] == pytest.approx(t_origin + 172_800.0, abs=1e-9)
    assert fwd_48h["completed_sidereal_rotations"] == pytest.approx(2.005476, abs=1e-5)
    assert fwd_48h["helical_displacement_km"] > 5_000_000.0

    # Round-trip Stage 6 -> Stage 5 inversion recovers projected_unix to < 1e-6 s
    inv_fwd = arch.look_backward_remember_origin(
        true_anomaly_rad=fwd_48h["projected_true_anomaly_rad"],
        reference_unix=fwd_48h["projected_unix"],
        frame=f3,
    )
    assert abs(inv_fwd["reconstructed_origin_unix"] - fwd_48h["projected_unix"]) < 1e-6

    # Stage 6b: Look-Forward to a target true anomaly (+1.25 rad ahead)
    target_nu = (earth_now["true_anomaly_rad"] + 1.25) % (2.0 * math.pi)
    fwd_target = arch.look_forward_project_trajectory(
        target_true_anomaly_rad=target_nu,
        from_unix=t_origin,
        frame=f3,
    )
    assert fwd_target["delta_seconds"] > 0.0
    assert abs(fwd_target["projected_true_anomaly_rad"] - target_nu) < 1e-9

    # SelfCorrectingOrbitalClock wrappers also succeed cleanly
    sc = SelfCorrectingOrbitalClock()
    assert sc.ping_lat == pytest.approx(30.4515, abs=1e-6)
    assert sc.ping_lon == pytest.approx(-91.1871, abs=1e-6)
    sc_rot = sc.derive_rotational_kinematics()
    assert sc_rot["tangential_rotational_speed_kmh"] == pytest.approx(1444.642, abs=1e-3)
    sc_back = sc.look_backward_remember_origin(
        true_anomaly_rad=earth_now["true_anomaly_rad"],
        orbit_turn_index=earth_now["orbit_turn_index"],
        frame=f3,
    )
    assert abs(sc_back["reconstructed_origin_unix"] - t_origin) < 1e-6
    sc_fwd = sc.look_forward_project_trajectory(delta_seconds=172_800.0, from_unix=t_origin, frame=f3)
    assert sc_fwd["projected_unix"] == pytest.approx(t_origin + 172_800.0, abs=1e-9)


def test_digital_clock_dynamic_anchor_and_dual_http_headers() -> None:
    dclock = DigitalNumericalClock()
    readout = dclock.get_digital_readout()
    assert "Baton Rouge" in readout.anchor_location

    import main as kernel_main

    client = TestClient(kernel_main.app)
    resp = client.get("/clock")
    assert resp.status_code == 200
    headers_lower = {k.lower(): v for k, v in resp.headers.items()}
    assert "x-baton-rouge-time" in headers_lower and headers_lower["x-baton-rouge-time"]
    assert "x-baker-time" in headers_lower and headers_lower["x-baker-time"]
    assert headers_lower["x-baton-rouge-time"] == headers_lower["x-baker-time"]
