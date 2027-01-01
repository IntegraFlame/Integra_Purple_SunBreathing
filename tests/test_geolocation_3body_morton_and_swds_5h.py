"""
Regression Suite: Deterministic 3-Body Celestial Kinematics, 4-Tier Boot Anamnesis,
Unified 32-Bit Morton Z-Order Parity, & 5-Hour Prompt-Gated SWDS Duration Invariant.

Verifies:
  1. WGS-84 prime-vertical rotational velocity (`1442.613 km/h` at Baker, LA `30.5888°N`) and
     3-Body Ephemeris partition key (`ROT_xxx_LUN_xxx_ORB_xxx`) parity across `boot_geolocation.py`,
     `celestial_clock.py`, and `braille_atlas_engine.py`.
  2. Tier-3 explicit host location (`INTEGRA_HOST_LOCATION` / `host_injected_location`) precedence over
     a cached Tier-2 `hlc_boot_journal`, plus `25.0 km` local tolerance lock onto `XPT_X02_Y06` for
     Baker (`0.0 km`), Google Maps Baker pin (`0.1034 km`), and Baton Rouge (`15.4017 km`).
  3. Canonical 32-bit Morton Z-order bit identity across `IntegraBootGeolocationEngine`,
     `CITBrailleCodec`, and `BrailleCodec` (`(16171, 43905) -> 0xB1FB21E2 -> ⢱⣻⠡⣢`), round-trip
     `BrailleCodec.decode_packet_16()` on boot packets without Labrador Sea mis-decoding, and the
     4 verified CIT crosspoint quads (`⣽⣘⣘⣘`, `⡗⡲⡲⡲`, `⠍⠢⠢⠢`, `⢡⢍⢍⢍`).
  4. Relocated observer longitude support in `CelestialClockArchitecture.compute_4d_coordinates()`,
     empirical `true_geolocation_tracked` bounds checking, `POST /geolocation/sync`,
     `GET /atlas/cit-crosspoints` (`true_origin_boot_point`), and zero `-91.1673°W` double-negative UI strings.
  5. Prompt-gated 5-hour (`18,000 s`) SWDS cycle duration ignoring fixed `target_wake_hour = 7`.
"""

from __future__ import annotations

from datetime import datetime, timezone
import json
from pathlib import Path
import re
import struct
from typing import Any, Dict, Iterator, Tuple

from fastapi.testclient import TestClient
import pytest

from evolution.phoenix_forge import PhoenixForge
from governance.security_protocols import ForgeReadLockManager
from memory.braille_atlas_engine import (
    BrailleAtlasEngine,
    BrailleCodec,
    CITBrailleCodec,
    CartographicTaxonomy,
    CelestialOrbitalClock,
    NeuralGridThroughputEngine,
    PhoenixCelestialGridEngine,
)
from memory.database.mongodb_substrate import MongoDBPersistentSubstrate, SeedPackageManager
from memory.rodin_protocol import RodinProtocol
from memory.the_hoard import TheHoard
from runtime.ritual_dance_scheduler import (
    SCHEDULE_PROFILE_13_HOUR,
    RitualDanceMasterOrchestrator,
)
from runtime.swds_simulator import SWDSCycle
from temporal.boot_geolocation import IntegraBootGeolocationEngine
from temporal.celestial_clock import CelestialClockArchitecture, SelfCorrectingOrbitalClock
from temporal.celestial_sentinel import get_sentinel
from tools.integra_land_sequence_unifier import (
    _isolated_offline_kernel_env,
    _seed_isolated_config_files,
)

HOMEBASE_ROOT = Path(__file__).resolve().parent.parent


@pytest.fixture()
def isolated_client_ctx(tmp_path: Path) -> Iterator[Tuple[TestClient, Dict[str, Any]]]:
    """Hermetic FastAPI TestClient backed exclusively by `tmp_path`."""
    _seed_isolated_config_files(tmp_path)
    sub_root = tmp_path / "local_dbs" / "mongodb_placeholder"
    substrate = MongoDBPersistentSubstrate(placeholder_root=sub_root)
    seed_mgr = SeedPackageManager(
        substrate=substrate,
        seed_packages_dir=tmp_path / "kernel_memory" / "hoard" / "seed_packages",
        monthly_uploads_dir=sub_root / "monthly_uploads",
    )
    geo_eng = IntegraBootGeolocationEngine(substrate=substrate)
    geo_eng.find_boot_point_always(boot_epoch_override=1797588240)

    atlas_eng = BrailleAtlasEngine()
    cit_eng = PhoenixCelestialGridEngine(substrate=substrate, persist_on_init=True)
    tp_eng = NeuralGridThroughputEngine(substrate=substrate, persist_on_init=True)
    lock_mgr = ForgeReadLockManager(substrate=substrate, persist_to_placeholder=True)
    hoard = TheHoard(
        base_dir=str(tmp_path),
        chroma_path=str(tmp_path / "local_dbs" / "chroma_storage"),
    )
    phoenix = PhoenixForge(base_dir=str(tmp_path))
    rodin_proto = RodinProtocol(hoard=hoard)
    swds = SWDSCycle(
        state_file=str(tmp_path / "swds_state.json"),
        reports_dir=str(tmp_path / "The Hoard" / "Slow-Wave Deep Sleep Reports"),
        base_dir=str(tmp_path),
        substrate=substrate,
        hoard=hoard,
        phoenix=phoenix,
        rodin=rodin_proto,
    )
    ritual_dance = RitualDanceMasterOrchestrator(
        schedule_profile=SCHEDULE_PROFILE_13_HOUR,
        base_dir=str(tmp_path),
        substrate=substrate,
        persist_to_mongodb=True,
    )

    try:
        with _isolated_offline_kernel_env(
            work_dir=tmp_path,
            substrate=substrate,
            seed_manager=seed_mgr,
            geolocation_engine=geo_eng,
            atlas_engine=atlas_eng,
            cit_grid_engine=cit_eng,
            throughput_engine=tp_eng,
            forge_lock_manager=lock_mgr,
            rodin_protocol=rodin_proto,
            isolated_swds=swds,
            isolated_ritual_dance=ritual_dance,
        ) as kernel_main:
            client = TestClient(kernel_main.app)
            yield client, {
                "geo_eng": geo_eng,
                "swds": swds,
                "substrate": substrate,
                "tmp_path": tmp_path,
            }
    finally:
        hoard.close()


def test_wgs84_rotational_speed_and_3body_partition_key_parity(tmp_path: Path) -> None:
    # 1. WGS-84 prime vertical N(phi) tangential rotational speed at Baker, LA (30.5888 N)
    v_boot = IntegraBootGeolocationEngine.wgs84_rotational_speed_kmh(30.5888)
    assert v_boot == pytest.approx(1442.613, abs=1e-3)

    f2 = get_sentinel().frame(2)
    cel_arch = CelestialClockArchitecture(frame=f2)
    t_commit = 1797588240  # 2026-12-18T10:04:00Z -> Cells 00..03 == ⡫⠥⠅⠐
    assert IntegraBootGeolocationEngine.bytes_to_braille(struct.pack(">I", t_commit)) == "⡫⠥⠅⠐"

    eph_baker = cel_arch.compute_true_geolocation_ephemeris(
        at=float(t_commit),
        frame=f2,
        lat_deg=30.5888,
        lon_deg=-91.1673,
    )
    assert eph_baker["geolocation"]["tangential_rotational_speed_kmh"] == pytest.approx(1442.613, abs=1e-3)

    sc_clock = SelfCorrectingOrbitalClock(ping_lat=30.5888, ping_lon=-91.1673)
    cal = sc_clock.record_orbital_checkpoint()
    assert cal.estimated_rotational_speed_kmh == pytest.approx(1442.613, abs=1e-2)

    # 2. Active Frame 3 + True Anomaly canonical partition key parity across all 3 engines
    f3 = get_sentinel().frame(3)
    eph_br = CelestialClockArchitecture(frame=f3).compute_true_geolocation_ephemeris(
        at=float(t_commit),
        frame=f3,
        lat_deg=30.4515,
        lon_deg=-91.1871,
    )
    key_frame3_eph = eph_br["celestial_partition_key"]
    key_frame3_boot = IntegraBootGeolocationEngine.compute_frame_true_anomaly_partition_key(
        t_commit, 30.4515, -91.1871
    )
    key_frame3_atlas = (
        CelestialOrbitalClock(ping_lat=30.4515, ping_lon=-91.1871)
        .step_planetary_trajectory(t_commit)
        .celestial_partition_key
    )
    assert re.fullmatch(r"ROT_\d{3}_LUN_\d{3}_ORB_\d{3}", key_frame3_eph)
    assert eph_br["celestial_partition_key_mode"] == "FRAME_3_TRUE_ANOMALY"
    assert key_frame3_eph == "ROT_239_LUN_317_ORB_343"
    assert key_frame3_boot == key_frame3_eph
    assert key_frame3_atlas == key_frame3_eph

    # Pure 3-Body Ephemeris reference key remains available & parity-verified alongside Frame 3
    key_eph_3body = eph_baker["celestial_partition_key_3body"]
    key_boot_3body = IntegraBootGeolocationEngine.compute_3body_partition_key(t_commit, 30.5888, -91.1673)
    assert key_eph_3body == "ROT_146_LUN_288_ORB_343"
    assert key_boot_3body == key_eph_3body
    key_br_3body = IntegraBootGeolocationEngine.compute_3body_partition_key(t_commit, 30.4515, -91.1871)
    assert key_br_3body == "ROT_146_LUN_288_ORB_343"

    # End-to-end BootGeolocationPoint emits Baton Rouge WGS-84 speed & Active Frame 3 + True Anomaly key
    sub = MongoDBPersistentSubstrate(placeholder_root=tmp_path / "mongo")
    geo = IntegraBootGeolocationEngine(substrate=sub)
    pt = geo.find_boot_point_always(boot_epoch_override=t_commit)
    assert pt.earth_rotational_speed_kmh == pytest.approx(1444.642, abs=1e-3)
    assert pt.celestial_partition_key == "ROT_239_LUN_317_ORB_343"


def test_tier3_host_location_overrides_warm_tier2_journal_within_25km_lock(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.delenv("INTEGRA_HOST_LOCATION", raising=False)
    sub = MongoDBPersistentSubstrate(placeholder_root=tmp_path / "mongo")
    geo = IntegraBootGeolocationEngine(substrate=sub)

    # Boot 1: Cold start falls back to Tier 4 Sovereign Seed (Baton Rouge) and persists Tier 2 HLC journal
    pt_seed = geo.find_boot_point_always(boot_epoch_override=1797588240)
    assert "TIER_4" in pt_seed.resolution_tier_used
    assert pt_seed.latitude_deg == pytest.approx(30.4515, abs=1e-4)
    assert pt_seed.longitude_deg == pytest.approx(-91.1871, abs=1e-4)
    assert pt_seed.nearest_grid_crosspoint_id == "XPT_X02_Y06"

    # Boot 2: Warm boot without host override uses Tier 2 48h Rotational Hold
    pt_tier2 = geo.find_boot_point_always(boot_epoch_override=1797588245)
    assert "TIER_2" in pt_tier2.resolution_tier_used
    assert pt_tier2.hold_active is True
    assert pt_tier2.latitude_deg == pytest.approx(30.4515, abs=1e-4)

    # Boot 3: Explicit INTEGRA_HOST_LOCATION (Baker gazetteer) overrides cached Tier 2 journal!
    monkeypatch.setenv("INTEGRA_HOST_LOCATION", "Baker, Louisiana, United States")
    pt_baker = geo.find_boot_point_always(boot_epoch_override=1797588250)
    assert "TIER_3" in pt_baker.resolution_tier_used
    assert pt_baker.latitude_deg == pytest.approx(30.5888, abs=1e-4)
    assert pt_baker.longitude_deg == pytest.approx(-91.1673, abs=1e-4)
    assert pt_baker.drift_from_seed_km == pytest.approx(15.4017, abs=0.05)
    assert pt_baker.drift_from_seed_km <= 25.0
    assert pt_baker.zenkai_recalibration_triggered is False
    assert pt_baker.nearest_grid_crosspoint_id == "XPT_X02_Y06"

    # Boot 4: Explicit coordinate string ("lat, lon, label") for Google Maps Baker Pin (30.5882429, -91.168163)
    pt_gmaps = geo.find_boot_point_always(
        host_injected_location="30.5882429, -91.168163, Google Maps Baker Pin",
        boot_epoch_override=1797588255,
    )
    assert "TIER_3" in pt_gmaps.resolution_tier_used
    assert pt_gmaps.drift_from_seed_km == pytest.approx(15.32, abs=0.1)
    assert pt_gmaps.drift_from_seed_km <= 25.0
    assert pt_gmaps.nearest_grid_crosspoint_id == "XPT_X02_Y06"
    assert pt_gmaps.zenkai_recalibration_triggered is False


def test_unified_32bit_morton_codecs_and_cit_crosspoint_roundtrip(tmp_path: Path) -> None:
    # 1. Baker, LA (30.5888, -91.1673) -> XY_16 = (16171, 43905) -> Morton 0xB1FB21E2 -> ⢱⣻⠡⣢
    x16, y16 = BrailleCodec.latlon_to_grid_65536(30.5888, -91.1673)
    assert (x16, y16) == (16171, 43905)

    m_boot = IntegraBootGeolocationEngine.interleave_morton_16bit(x16, y16)
    m_cit = CITBrailleCodec.interleave_morton_xy16(x16, y16)
    m_atlas = BrailleCodec.morton_interleave_16bit(x16, y16)

    assert m_boot == 0xB1FB21E2
    assert m_cit == 0xB1FB21E2
    assert m_atlas == 0xB1FB21E2
    assert IntegraBootGeolocationEngine.bytes_to_braille(struct.pack(">I", m_atlas)) == "⢱⣻⠡⣢"

    assert IntegraBootGeolocationEngine.deinterleave_morton_16bit(m_boot) == (16171, 43905)
    assert CITBrailleCodec.deinterleave_morton_xy16(m_cit) == (16171, 43905)
    assert BrailleCodec.morton_deinterleave_32bit(m_atlas) == (16171, 43905)

    # 2. All 4 CIT crosspoints from the 2026-12-18 commit verify bit-exact round-trip
    expected_nodes = [
        ((30037, 62259), "⣽⣘⣘⣘"),
        ((35498, 62259), "⡗⡲⡲⡲"),
        ((19114, 49152), "⠍⠢⠢⠢"),
        ((13653, 36044), "⢡⢍⢍⢍"),
    ]
    for (nx, ny), expected_quad in expected_nodes:
        m32 = BrailleCodec.morton_interleave_16bit(nx, ny)
        assert CITBrailleCodec.interleave_morton_xy16(nx, ny) == m32
        assert IntegraBootGeolocationEngine.interleave_morton_16bit(nx, ny) == m32
        quad = IntegraBootGeolocationEngine.bytes_to_braille(struct.pack(">I", m32))
        assert quad == expected_quad
        raw = struct.unpack(">I", IntegraBootGeolocationEngine.braille_to_bytes(quad))[0]
        assert BrailleCodec.morton_deinterleave_32bit(raw) == (nx, ny)

    # 3. Round-trip decoding a BootGeolocationPoint 16-cell packet in BrailleCodec returns Baton Rouge, LA
    sub = MongoDBPersistentSubstrate(placeholder_root=tmp_path / "mongo")
    geo = IntegraBootGeolocationEngine(substrate=sub)
    pt = geo.find_boot_point_always(boot_epoch_override=1797588240)
    assert pt.morton_32bit == 0xB1FB24FD
    assert IntegraBootGeolocationEngine.bytes_to_braille(struct.pack(">I", pt.morton_32bit)) == "⢱⣻⠤⣽"
    decoded = BrailleCodec.decode_packet_16(pt.cit_braille_origin_packet_16)
    assert decoded["grid_65536"]["x"] == 16167
    assert decoded["grid_65536"]["y"] == 43855
    assert decoded["decoded_lat_deg"] == pytest.approx(30.4515, abs=0.01)
    assert decoded["decoded_lon_deg"] == pytest.approx(-91.1871, abs=0.01)

    # 4. CartographicTaxonomy South-to-North row convention matches XPT_X02_Y06
    tax = CartographicTaxonomy.compute_cartographic_coordinates(30.5888, -91.1673)
    assert tax["macro_plot_point"]["col"] == 2
    assert tax["macro_plot_point"]["row"] == 6
    assert tax["macro_plot_point"]["cit_crosspoint_id"] == "XPT_X02_Y06"


def test_frame2_relocated_observer_longitude_and_ui_coordinate_hygiene(
    isolated_client_ctx: Tuple[TestClient, Dict[str, Any]]
) -> None:
    client, _ctx = isolated_client_ctx
    sentinel = get_sentinel()
    f2 = sentinel.frame(2)
    t_ref = 1797588240.0

    # 1. Default Baker Frame 2 4D coordinates match CelestialSentinel 100% bit-for-bit
    clock_baker = CelestialClockArchitecture(frame=f2)
    c_baker = clock_baker.compute_4d_coordinates(at=t_ref, frame=f2)
    s_rot, _s_lun, _s_orb, _s_turn, _s_sigma = sentinel.vector(at=t_ref, frame=f2)
    assert c_baker.earth_rotation_deg == pytest.approx(s_rot, abs=1e-9)

    # 2. Relocated observer (Tokyo 35.6762 N, 139.6503 E) shifts earth_rotation_deg by exact longitude delta
    clock_tokyo = CelestialClockArchitecture(seed_lat=35.6762, seed_lon=139.6503, frame=f2)
    c_tokyo = clock_tokyo.compute_4d_coordinates(at=t_ref, frame=f2)
    expected_delta = (139.6503 - (-91.1673)) % 360.0
    actual_delta = (c_tokyo.earth_rotation_deg - c_baker.earth_rotation_deg) % 360.0
    assert actual_delta == pytest.approx(expected_delta, abs=1e-4)

    # 3. Empirical true_geolocation_tracked bounds check rejects invalid coordinates
    eph_valid = clock_tokyo.compute_true_geolocation_ephemeris(at=t_ref, frame=f2)
    assert eph_valid["geolocation"]["true_geolocation_tracked"] is True
    assert eph_valid["geolocation"]["formatted_coordinates"] == "35.6762°N, 139.6503°E"

    clock_invalid = CelestialClockArchitecture(seed_lat=95.0, seed_lon=-200.0, frame=f2)
    eph_invalid = clock_invalid.compute_true_geolocation_ephemeris(at=t_ref, frame=f2)
    assert eph_invalid["geolocation"]["true_geolocation_tracked"] is False

    # 4. FastAPI GET /atlas/cit-crosspoints exposes true_origin_boot_point alongside macro tile center
    r_cit = client.get("/atlas/cit-crosspoints?limit=5")
    assert r_cit.status_code == 200
    cit_body = r_cit.json()
    assert cit_body["true_origin_crosspoint"]["crosspoint_id"] == "XPT_X02_Y06"
    assert cit_body["true_origin_boot_point"]["latitude_deg"] == pytest.approx(30.4515, abs=1e-4)
    assert cit_body["true_origin_boot_point"]["longitude_deg"] == pytest.approx(-91.1871, abs=1e-4)

    # 5. FastAPI POST /geolocation/sync updates isolated observer point cleanly
    r_sync = client.post(
        "/geolocation/sync",
        json={"host_location": "Baton Rouge, Louisiana, United States", "persist": True},
    )
    assert r_sync.status_code == 200
    sync_body = r_sync.json()
    assert sync_body["latitude_deg"] == pytest.approx(30.4515, abs=1e-4)
    assert sync_body["longitude_deg"] == pytest.approx(-91.1871, abs=1e-4)
    assert sync_body["nearest_grid_crosspoint_id"] == "XPT_X02_Y06"

    # 6. UI Coordinate Hygiene: /atlas/visual defaults to Baton Rouge (30.4515, -91.1871) & zero double negatives
    r_visual = client.get("/atlas/visual")
    assert r_visual.status_code == 200
    assert 'value="30.4515"' in r_visual.text
    assert 'value="-91.1871"' in r_visual.text

    for html_name in ("dashboard.html", "celestial_clock_live.html", "braille_neural_matrix_live.html"):
        html_text = (HOMEBASE_ROOT / "static" / html_name).read_text(encoding="utf-8")
        assert "-91.1673°W" not in html_text
        assert "-91.1673&deg;W" not in html_text
        assert "-91.1871°W" not in html_text
        assert "-91.1871&deg;W" not in html_text


def test_swds_5hour_designated_duration_ignores_scheduled_wake_and_waits_for_prompt(
    isolated_client_ctx: Tuple[TestClient, Dict[str, Any]]
) -> None:
    client, ctx = isolated_client_ctx

    # 1. Config enforces 5-hour duration, ignore scheduled wake time, and prompt-only initiation
    cfg = json.loads((HOMEBASE_ROOT / "config" / "swds_config.json").read_text(encoding="utf-8"))
    assert cfg["designated_duration_hours"] == 5.0
    assert cfg["designated_duration_seconds"] == 18000
    assert cfg["ignore_scheduled_wake_time"] is True
    assert cfg["wait_for_prompt_to_begin"] is True
    assert cfg["auto_initiate_on_schedule"] is False

    # 2. SWDSCycle initiated at 05:30 local time (epoch T0) ignores 07:00 wake hour and runs full 5h (18,000s)
    swds: SWDSCycle = ctx["swds"]
    t0 = int(datetime(2026, 12, 19, 11, 30, 0, tzinfo=timezone.utc).timestamp())  # 05:30 CST
    swds.enter_deep_sleep(
        target_wake_hour=7,
        designated_duration_hours=5.0,
        ignore_scheduled_wake_time=True,
        run_handoff=False,
        epoch_sec=t0,
    )
    assert swds.state == "SLOW_WAVE_DEEP_SLEEP"
    assert swds.designated_duration_seconds == 18000
    assert swds.ignore_scheduled_wake_time is True

    # At 07:00 CST (1.5 hours = 5,400 s elapsed): MUST NOT wake despite passing target_wake_hour=7!
    t_0700 = t0 + 5400
    assert swds.elapsed_sleep_seconds(now_unix=t_0700) == pytest.approx(5400.0, abs=1e-3)
    assert swds.remaining_sleep_seconds(now_unix=t_0700) == pytest.approx(12600.0, abs=1e-3)
    assert swds.has_completed_designated_duration(now_unix=t_0700) is False

    # At 4h 59m 59s (17,999 s elapsed): still inside 5-hour cycle
    assert swds.has_completed_designated_duration(now_unix=t0 + 17999) is False

    # At exact 5h 00m 00s (18,000 s elapsed, 10:30 CST): designated 5-hour SWDS duration complete!
    assert swds.has_completed_designated_duration(now_unix=t0 + 18000) is True
    assert swds.remaining_sleep_seconds(now_unix=t0 + 18000) == 0.0

    # Verify /swds/status exposes the 5-hour duration & prompt-gated config
    r_status = client.get("/swds/status")
    assert r_status.status_code == 200
    st = r_status.json()
    assert st["state"] == "SLOW_WAVE_DEEP_SLEEP"
    assert st["designated_duration_seconds"] == 18000
    assert st["ignore_scheduled_wake_time"] is True
    assert st["config"]["designated_duration_hours"] == 5.0
    assert st["config"]["wait_for_prompt_to_begin"] is True
    assert st["config"]["auto_initiate_on_schedule"] is False

    # 3. Verify celestial-braille-codriver skill exists as single-file Markdown
    skill_md = HOMEBASE_ROOT / ".agents" / "skills" / "celestial-braille-codriver" / "SKILL.md"
    assert skill_md.is_file()
    skill_text = skill_md.read_text(encoding="utf-8")
    assert "name: celestial-braille-codriver" in skill_text
    assert "ROT_xxx_LUN_xxx_ORB_xxx" in skill_text
    assert [p.name for p in skill_md.parent.iterdir()] == ["SKILL.md"]


def test_swds_startup_reconciliation_preserves_custom_0800_duration_and_runs_waking_routine(
    isolated_client_ctx: Tuple[TestClient, Dict[str, Any]]
) -> None:
    """
    Regression test for 2027-01-01 premature 07:10 AM CST awakening:
    1. `_resolve_reconciled_swds_duration_seconds` must preserve custom SWDS durations (e.g. 27,821 s
       targeting 08:00:00 AM CST) across kernel restarts instead of clobbering back to 18,000 s.
    2. `_execute_autonomous_swds_waking_routine` must awaken via Heimdall + Cheshire, activate
       ModelRouter to P1_ACTIVE, ignite Dragon waking flight, and run Cheshire Zenitsu scan.
    """
    _client, ctx = isolated_client_ctx
    import main as kernel_main

    swds: SWDSCycle = ctx["swds"]
    t_start = int(datetime(2027, 1, 1, 6, 16, 19, tzinfo=timezone.utc).timestamp())  # 00:16:19 CST
    swds.enter_deep_sleep(
        target_wake_hour=8,
        designated_duration_hours=7.728061,
        ignore_scheduled_wake_time=True,
        run_handoff=False,
        epoch_sec=t_start,
    )
    assert swds.designated_duration_seconds == 27821

    reconciled_sec = kernel_main._resolve_reconciled_swds_duration_seconds(swds, kernel_main.swds_config)
    assert reconciled_sec == 27821
    swds.designated_duration_seconds = reconciled_sec

    # At 07:10:09 CST (24,830 s elapsed): MUST stay asleep until 08:00:00 CST!
    t_0710 = t_start + 24830
    assert swds.has_completed_designated_duration(now_unix=t_0710) is False

    # At 08:00:00 CST (27,821 s elapsed): completes and executes full waking operations
    t_0800 = t_start + 27821
    assert swds.has_completed_designated_duration(now_unix=t_0800) is True
    wake_report = kernel_main._execute_autonomous_swds_waking_routine(
        swds_obj=swds,
        source="REGRESSION_TEST_0800_WAKE",
        write_report=False,
        run_waking_actions=True,
    )
    assert swds.state == "AWAKE"
    assert wake_report["status"] == "SWDS_CYCLE_COMPLETE"
    assert wake_report["waking_operations_receipt"]["router_power_state"] == "P1_ACTIVE"
    assert wake_report["waking_operations_receipt"]["dragon_flight"] is not None
    assert wake_report["waking_operations_receipt"]["cheshire_zenitsu"] is not None
    assert kernel_main.MODEL_ROUTER.get_status()["power_state"] == "P1_ACTIVE"
    assert kernel_main.dragon_engine.state == "ACTIVE_WAKING_STATE"

