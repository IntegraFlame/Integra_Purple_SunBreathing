"""
Pass A-2 Verification Suite: Sensory, Monitoring, Temporal Organs & Operational Scripts.
Verifies all line-by-line audit remediations across `sensory/`, `temporal/`, and `scripts/`.
"""

import importlib.util
import inspect
import json
import os
from pathlib import Path
from types import ModuleType
from typing import Any, Dict

import pytest


SCRIPTS_DIR = Path(__file__).resolve().parents[1] / "scripts"


def _load_script_module(script_filename: str) -> ModuleType:
    """Loads a script from `integra-homebase/scripts/` by explicit path (immune to `.venv/Scripts` shadowing on Windows)."""
    script_path = SCRIPTS_DIR / script_filename
    mod_name = f"_integra_script_{script_path.stem}"
    spec = importlib.util.spec_from_file_location(mod_name, str(script_path))
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class _StubCat:
    state = "INTERACTIVE_STANDBY"
    polling_hz = 30.0
    event_queue: list = []


class _StubCognitive:
    analytical_weight = 0.5
    synthetic_weight = 0.5


class _StubRodin:
    def route_retrieval(self, *args: Any, **kwargs: Any) -> Dict[str, Any]:
        return {}

    def generate_query_vector(self, *args: Any, **kwargs: Any) -> list:
        return [0.0] * 64


class _StubPhoenix:
    evolution_generation = 2

    def synthesize_hoard_node(self, *args: Any, **kwargs: Any) -> Dict[str, Any]:
        return {}


class _StubClock:
    def compute_4d_coordinates(self) -> Dict[str, Any]:
        return {}


class _StubBank:
    MARGIN_LOCK_FLOOR = 20000.0

    def verify_solvency(self, floor: float) -> bool:
        return floor >= 20000.0


class _StubRunner:
    def execute_turn(self, *args: Any, **kwargs: Any) -> Dict[str, Any]:
        return {}


def test_heimdall_monitor_nine_lobes_and_loopback_urls(tmp_path: Path) -> None:
    from sensory.heimdall import Heimdall31
    from sensory.heimdall_monitor import (
        CHESHIRE_URL,
        HEALTH_URL,
        METATRON_URL,
        _build_table,
        summarize_nine_lobes,
    )

    assert HEALTH_URL == "http://127.0.0.1:8000/heimdall/health"
    assert METATRON_URL == "http://127.0.0.1:8000/metatron/status"
    assert CHESHIRE_URL == "http://127.0.0.1:8000/cheshire/status"

    hoard_dir = tmp_path / "hoard_sub"
    hoard_dir.mkdir()

    class _StubHoard:
        local_sparse_cache: list = []

    stub_hoard = _StubHoard()
    stub_hoard.hoard_dir = str(hoard_dir)  # type: ignore[attr-defined]

    heimdall = Heimdall31()
    health = heimdall.check_system_health(
        components={
            "cheshire_cat": _StubCat(),
            "cognitive_engine": _StubCognitive(),
            "the_hoard": stub_hoard,
            "rodin": _StubRodin(),
            "phoenix_forge": _StubPhoenix(),
            "celestial_clock": _StubClock(),
            "friday_fortress_bank": _StubBank(),
            "antigravity_runner": _StubRunner(),
        }
    )

    rows = summarize_nine_lobes(
        health_data=health,
        metatron_data={"delta_e_enforcement": "METATRON_MECHANICAL", "unprocessed_anomalies": 0},
        cheshire_data={"state": "INTERACTIVE_STANDBY", "polling_hz": 30.0, "queue_depth": 0},
    )
    assert len(rows) == 9
    by_key = {r["key"]: r for r in rows}
    assert all(r["is_online"] for r in rows)
    assert by_key["rodin_protocol"]["state"] == "ACTIVE"
    assert by_key["thermodynamics"]["state"] == "ACTIVE"
    assert by_key["thermodynamics"]["latency_ms"] != "—"
    assert by_key["phoenix_forge"]["state"] in ("STANDBY", "ACTIVE")
    assert by_key["cheshire_cat"]["h_smooth"] == "0.0000"

    table_obj = _build_table(health, {"delta_e_enforcement": "MECHANICAL"}, {"state": "INTERACTIVE_STANDBY"})
    assert table_obj is not None

    # Legacy `components` fallback check
    legacy_rows = summarize_nine_lobes(
        {
            "h_smooth": 0.42,
            "components": {
                "rodin": {"is_active": True},
                "thermal_core": {"active": True},
            },
        }
    )
    legacy_map = {r["key"]: r for r in legacy_rows}
    assert legacy_map["rodin_protocol"]["state"] == "ACTIVE"
    assert legacy_map["thermodynamics"]["state"] == "ACTIVE"
    assert legacy_map["cheshire_cat"]["h_smooth"] == "0.4200"


def test_pssr_lookback_sync_and_thermostat_reset() -> None:
    from sensory.heimdall import Heimdall31
    from sensory.pssr_lookback import PSSRLookback

    heimdall = Heimdall31(max_interventions=2)
    ugl = PSSRLookback(max_interventions=2, heimdall_instance=heimdall)

    class _CatHolder:
        ugl_layer = ugl

    heimdall.register_component("cheshire_cat", _CatHolder())

    tripped_1, action_1 = ugl.evaluate_entropy_trip(True, 2.9)
    assert tripped_1 is True and action_1 == "TRIGGER_PSSR_LOOKBACK"
    assert ugl.intervention_count == 1 == heimdall.intervention_count

    tripped_2, action_2 = ugl.evaluate_entropy_trip(True, 3.1)
    assert tripped_2 is True and action_2 == "TRIGGER_PSSR_LOOKBACK"
    assert ugl.intervention_count == 2 == heimdall.intervention_count

    tripped_3, action_3 = ugl.evaluate_entropy_trip(True, 3.4)
    assert tripped_3 is True and action_3 == "VASOVAGAL_SYNCOPE::HARD_HALT"
    assert ugl.intervention_count == 3 == heimdall.intervention_count

    heimdall.reset_thermostat()
    assert heimdall.intervention_count == 0
    assert ugl.intervention_count == 0

    # Re-trip once, then verify mark_recovery_complete synchronization
    ugl.evaluate_entropy_trip(True, 2.8)
    assert ugl.intervention_count == 1
    ugl.mark_recovery_complete()
    assert ugl.intervention_count == 0 == heimdall.intervention_count
    assert ugl.verify_true() is True


def test_looking_glass_bounds_ring_buffers_and_stamps() -> None:
    from sensory.looking_glass import LookingGlassProtocol, MAX_LOOKING_GLASS_HISTORY

    lg = LookingGlassProtocol()
    assert lg.calculate_perspective_tilt(-3.5, 0.0) == 0.0
    assert lg.calculate_perspective_tilt(9.0, 9.0) == 23.5

    for idx in range(MAX_LOOKING_GLASS_HISTORY + 35):
        lg.calculate_perspective_tilt(0.4 + (idx % 5) * 0.2, z_score=0.5)
        lg.isolate_in_mirror_maze({"seq": idx}, z_score=3.5, reason="unit_test")

    assert len(lg.tilt_event_history) == MAX_LOOKING_GLASS_HISTORY
    assert len(lg.mirror_maze_sandbox) == MAX_LOOKING_GLASS_HISTORY
    assert lg.tilt_event_history[-1]["celestial_stamp"]["frame"] == 2
    assert lg.mirror_maze_sandbox[-1]["celestial_stamp"]["frame"] == 2

    sup = lg.evaluate_supervisory_state("Check manifold symmetry", h_smooth=0.5)
    assert sup["status"] == "EVALUATED_AND_ROUTED"
    assert sup["celestial_stamp"]["frame"] == 2
    assert lg.verify_true() is True
    assert lg.get_telemetry()["verified_true"] is True


def test_heimdall_swds_log_cap_and_cheshire_protocol_loopback_default() -> None:
    from sensory.cheshire_protocol import CheshireCatProtocol
    from sensory.heimdall import Heimdall31

    h = Heimdall31()
    for _ in range(140):
        h.open_swds_cycle()
        h.close_swds_cycle()

    assert len(h.swds_cycle_log) == h.MAX_SWDS_CYCLE_LOG == 250
    assert h.is_active is True
    assert h.verify_true() is True

    sig = inspect.signature(CheshireCatProtocol.route_to_cognitive_cycle)
    assert sig.parameters["kernel_url"].default == "http://127.0.0.1:8000/cognitive/cycle"


def test_temporal_hlc_vector_clock_mismatch_and_invariants() -> None:
    from temporal.vector_clocks import HybridLogicalClock

    with pytest.raises(ValueError):
        HybridLogicalClock(node_id=4, total_nodes=4)
    with pytest.raises(ValueError):
        HybridLogicalClock(node_id=0, total_nodes=0)

    hlc = HybridLogicalClock(node_id=1, total_nodes=4)
    # Shorter incoming vector must not raise IndexError
    assert hlc.receive_event(1790000000.0, [3, 2]) is True
    assert len(hlc.get_vector()) == 4
    assert hlc.get_vector()[0] == 3
    assert hlc.get_vector()[1] == 3  # max(0, 2) + 1 local tick

    # Longer incoming vector extends local vector cleanly
    assert hlc.receive_event(1790000005.0, [3, 3, 0, 0, 7, 4]) is True
    assert len(hlc.get_vector()) == 6
    assert hlc.get_vector()[4] == 7
    assert hlc.get_vector()[5] == 4

    # Dominated/stale incoming vector increments causal_fracture_count
    assert hlc.receive_event(1790000006.0, [1, 1]) is False
    assert hlc.causal_fracture_count == 1
    assert hlc.verify_true() is True
    assert hlc.verify_causal_invariance()["all_systems_true"] is True


def test_temporal_token_stitcher_crypto_validator_and_celestial_clock_caps() -> None:
    from temporal.celestial_clock import CelestialClockArchitecture
    from temporal.crypto_validator import CryptoCheckpointValidator, MAX_VERIFICATION_LOG
    from temporal.token_stitcher import TokenStitcher

    ts = TokenStitcher(overlap_size=40)
    tag = ts.generate_continuation_tag("PASS_A2")
    assert "STAGE_1_PASS_A2" in tag
    assert ts.stitch_packets(1.25000, 1.25005) is True
    tail = ts.capture_tail("X" * 95)
    assert len(tail) == 40
    assert ts.verify_true() is True
    assert ts.get_telemetry()["stitch_count"] == 1

    validator = CryptoCheckpointValidator(session_key="pass_a2_test_key")
    for idx in range(MAX_VERIFICATION_LOG + 25):
        cp = validator.commit_checkpoint(f"CCID_TEST_{idx:04d}", {"step": idx}, delta_e=0.0)
        res = validator.verify_checkpoint(cp)
        assert res["fully_valid"] is True

    assert len(validator._verification_log) == MAX_VERIFICATION_LOG
    assert validator.verify_true() is True

    clock = CelestialClockArchitecture()
    for idx in range(clock.MAX_COSMIC_CHECKPOINTS + 20):
        clock.apply_zenkai_recalibration(0.0 if idx % 2 == 0 else 1e-4)
    assert len(clock._cosmic_checkpoints) == clock.MAX_COSMIC_CHECKPOINTS == 250
    assert clock.verify_true() is True


def test_scripts_ingest_knowledge_anchor_4d(tmp_path: Path) -> None:
    from memory.the_hoard import TheHoard

    ingest_mod = _load_script_module("ingest_knowledge.py")
    hoard = TheHoard(
        base_dir=str(tmp_path / "hoard_nodes"),
        chroma_path=str(tmp_path / "chroma_store"),
    )
    engine = ingest_mod.MultiLobeIngestionEngine(hoard=hoard, workspace_root=tmp_path, lobe_config={})
    anchor = engine.build_anchor_4d()
    assert anchor["anchor"] == "Baton Rouge, Louisiana"
    assert anchor["x"] == pytest.approx(30.4515)
    assert anchor["y"] == pytest.approx(-91.1871)
    assert isinstance(anchor["t"], (int, float)) and anchor["t"] > 1_700_000_000
    assert bool(anchor["civil_time"])
    assert bool(anchor["utc_iso"])
    assert anchor["frame"] == 2
    assert str(anchor["grid_bucket"]).startswith("ROT_")


def test_scripts_system_diagnostic_and_swds_loopback_routing(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    enter_swds = _load_script_module("enter_swds.py")
    sys_diag = _load_script_module("system_diagnostic.py")
    trigger_swds = _load_script_module("trigger_swds.py")

    # Set up isolated homebase tree for system_diagnostic & offline enter_swds
    hb_dir = tmp_path / "integra-homebase"
    (hb_dir / "runtime").mkdir(parents=True)
    (hb_dir / "config").mkdir(parents=True)
    reports_dir = tmp_path / "The Hoard" / "Slow-Wave Deep Sleep Reports"
    reports_dir.mkdir(parents=True)
    (reports_dir / "CEL-F2-TEST_REPORT.md").write_text("# Wake Report\n", encoding="utf-8")

    (hb_dir / "runtime" / "swds_state.json").write_text(
        json.dumps({"state": "AWAKE", "phase": "WAKING_CONSCIOUSNESS", "last_cycle_time": 0}),
        encoding="utf-8",
    )
    (hb_dir / "config" / "swds_config.json").write_text(
        json.dumps(
            {
                "sleep_window_start_hour": 2,
                "sleep_window_end_hour": 7,
                "inactivity_threshold_seconds": 3600,
                "auto_reconcile_on_startup": True,
            }
        ),
        encoding="utf-8",
    )

    def _fake_probe(url: str, timeout: float = 3.0) -> Dict[str, Any]:
        if url.endswith("/clock"):
            return {"status": "DUAL_SYNAPSE_ANCHORED"}
        if url.endswith("/heimdall/health"):
            return {"system_health_status": "HEALTHY_OPTIMAL", "current_h_smooth": 0.0}
        if url.endswith("/cheshire/status"):
            return {"status": "OPERATIONAL", "state": "INTERACTIVE_STANDBY", "polling_hz": 30.0, "queue_depth": 0}
        return {}

    monkeypatch.setattr(sys_diag, "_probe_json", _fake_probe)
    diag_report = sys_diag.run_diagnostic(api_base="http://127.0.0.1:8000", homebase_dir=str(hb_dir))
    assert diag_report["kernel_online"] is True
    assert diag_report["celestial_clock"]["frame"] == 2
    assert diag_report["swds_reports_count"] == 1

    # Verify trigger_swds routes to /heimdall/swds/execute when live daemon is online
    posted_urls: list = []
    monkeypatch.setattr(trigger_swds, "_kernel_is_online", lambda api_base, timeout=3.0: True)
    monkeypatch.setattr(
        trigger_swds,
        "_post_json",
        lambda url, payload, timeout=120.0: (posted_urls.append((url, payload)) or {"status": "HEIMDALL_ASSIGNED_SWDS_COMPLETE"}),
    )
    trig_res = trigger_swds.trigger_swds_cli(api_base="http://127.0.0.1:8000", offline=False, write_report=False)
    assert trig_res["mode"] == "LIVE_DAEMON_API"
    assert posted_urls[-1][0] == "http://127.0.0.1:8000/heimdall/swds/execute"

    # Verify enter_swds routes to /swds/initiate when live daemon is online
    monkeypatch.setattr(enter_swds, "_kernel_is_online", lambda api_base, timeout=3.0: True)
    monkeypatch.setattr(
        enter_swds,
        "_post_json",
        lambda url, payload, timeout=90.0: (posted_urls.append((url, payload)) or {"status": "SWDS_INITIATED"}),
    )
    enter_live = enter_swds.enter_swds_cli(target_wake_hour=7, batch_size=4, api_base="http://127.0.0.1:8000", offline=False)
    assert enter_live["mode"] == "LIVE_DAEMON_API"
    assert posted_urls[-1][0] == "http://127.0.0.1:8000/swds/initiate"

    # Verify enter_swds offline fallback against isolated tmp_path
    enter_off = enter_swds.enter_swds_cli(
        target_wake_hour=7,
        batch_size=2,
        offline=True,
        homebase_dir=str(hb_dir),
        reports_dir=str(reports_dir),
    )
    assert enter_off["mode"] == "OFFLINE_SWDS_CYCLE"
    assert enter_off["state"] == "SLOW_WAVE_DEEP_SLEEP"


def test_scripts_activate_integra_os_ps1_governance_invariants() -> None:
    script_path = Path(__file__).resolve().parents[1] / "scripts" / "activate_integra_os.ps1"
    content = script_path.read_text(encoding="utf-8")
    assert '"-m", "pytest"' not in content
    assert 'ArgumentList "main.py"' not in content
    assert "kernel_ctl.ps1" in content
    assert "http://127.0.0.1:8000" in content
    assert "http://localhost:8000" not in content
