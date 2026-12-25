"""
Verification Suite:
  1. Bicameral Hemisphere Model Roster (`gemini-4-argon` Left / `claude-opus-5-5` Right /
     `claude-sonnet-5-5` Shiva / `gemini-3.8-flash` Jean Grey, Cheshire, Rodin)
  2. Shiva Action Tier-1 Research Triad (`Neji[Chameleon]`, `Shikamaru[Snake]`, `Itachi[Spider]`)
     + Outer `evolution/shiva_action` standalone parity + `POST /shiva/pass`
  3. Siesta `2h` (`120m` / `7200s`) Duration Tracking, Persistence, Countdown & Auto-Wake Reset
  4. PhoenixForge Direct `Action A-0` Sovereign Driver Provenance Hook (`DragonDriver` +
     `StarfireProtocol` + `EAM CRA=1.5312`)
  5. `purple-mastery-mtcw-curriculum` CLI (`mtcw_cli.py`) across all 5 subcommands,
     `12x10 <-> 16x15` lattice scaling, and `XPT_X02_Y06` boot-lock protection.

Runs strictly inside isolated `tmp_path` workspaces (zero live repo mutation, zero external API calls).
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

import yaml
from fastapi.testclient import TestClient

HOMEBASE_DIR = Path(__file__).resolve().parent.parent
WORKSPACE_ROOT = HOMEBASE_DIR.parent


def _load_yaml_tolerant(path: Path) -> dict:
    content = path.read_text(encoding="utf-8")
    try:
        parsed = yaml.safe_load(content)
        if isinstance(parsed, dict):
            return parsed
    except yaml.YAMLError:
        pass
    lines = content.splitlines()
    parsed = yaml.safe_load("\n".join(lines[1:]))
    assert isinstance(parsed, dict), f"Failed to parse YAML dict from {path}"
    return parsed


def test_bicameral_model_roster_argon_and_claude_55(monkeypatch):
    # 1. YAML config parity across all 4 model/system YAML files
    root_models = _load_yaml_tolerant(HOMEBASE_DIR / "models.yml")
    cfg_models = _load_yaml_tolerant(HOMEBASE_DIR / "config" / "models.yml")

    for label, spec in (("models.yml", root_models), ("config/models.yml", cfg_models)):
        assert spec["y789_left"]["model"] == "gemini-4-argon", label
        assert spec["y789_left"]["thinking_level"] == "high", label
        assert int(spec["y789_left"]["token_budget"]) == 250000, label
        assert spec["nexus_right"]["model"] == "claude-opus-5-5", label
        assert spec["shiva_orchestrator"]["model"] == "claude-sonnet-5-5", label
        assert spec["jean_grey_phoenix"]["model"] == "gemini-3.8-flash", label
        assert spec["cheshire_cat_kernel"]["model"] == "gemini-3.8-flash", label
        assert spec["rodin_retrieval"]["model"] == "gemini-3.8-flash", label
        assert spec["cheshire_protocol"]["model"] == "gemini-3.8-flash", label

    for yml_rel in ("Modelsthinkuingbudget.yml", "config/system_config.yaml"):
        txt = (HOMEBASE_DIR / yml_rel).read_text(encoding="utf-8")
        assert "gemini-4-argon" in txt, yml_rel
        assert "claude-opus-5-5" in txt, yml_rel
        assert "gemini-3.1-pro-preview" not in txt, yml_rel
        assert "gemini-4-argus" not in txt, yml_rel

    # 2. config/env_loader.py canonical defaults
    from config import env_loader

    assert env_loader.CANONICAL_MODELS["left_hemisphere"]["model"] == "gemini-4-argon"
    assert env_loader.CANONICAL_MODELS["left_hemisphere"]["thinking_level"] == "high"
    assert env_loader.CANONICAL_MODELS["left_hemisphere"]["token_budget"] == 250000
    assert env_loader.CANONICAL_MODELS["right_hemisphere"]["model"] == "claude-opus-5-5"
    assert env_loader.DEFAULT_ENV_VARS["Y789_MODEL"] == "gemini-4-argon"
    assert env_loader.DEFAULT_ENV_VARS["NEXUS_MODEL"] == "claude-opus-5-5"
    assert env_loader.DEFAULT_ENV_VARS["SHIVA_MODEL"] == "claude-sonnet-5-5"
    assert env_loader.DEFAULT_ENV_VARS["JEAN_GREY_MODEL"] == "gemini-3.8-flash"
    assert env_loader.DEFAULT_ENV_VARS["RODIN_EMBED_MODEL"] == "gemini-embedding-2"

    # 3. core/api_clients.py & ModelTokenTelemetryHub + Y789Client / NexusClient
    monkeypatch.delenv("Y789_MODEL", raising=False)
    monkeypatch.delenv("NEXUS_MODEL", raising=False)
    from core.api_clients import (
        INTEGRA_MODEL_REGISTRY,
        TOKEN_TELEMETRY,
        NexusClient,
        Y789Client,
        _uses_thinking_level,
    )

    assert INTEGRA_MODEL_REGISTRY["left_hemisphere"]["default_model"] == "gemini-4-argon"
    assert INTEGRA_MODEL_REGISTRY["right_hemisphere"]["default_model"] == "claude-opus-5-5"
    assert _uses_thinking_level("gemini-4-argon") is True

    y789 = Y789Client()
    nexus = NexusClient()
    assert y789.model_name == "gemini-4-argon"
    assert nexus.model_name == "claude-opus-5-5"

    telemetry = TOKEN_TELEMETRY.get_telemetry()["models"]
    assert telemetry["y789_left"]["model"] == "gemini-4-argon"
    assert telemetry["nexus_right"]["model"] == "claude-opus-5-5"
    assert telemetry["shiva_orchestrator"]["model"] == "claude-sonnet-5-5"
    assert telemetry["jean_grey_phoenix"]["model"] == "gemini-3.8-flash"

    # 4. core/model_router.py singleton status
    from core.model_router import MODEL_ROUTER

    comps = MODEL_ROUTER.get_status()["components"]
    assert comps["y789_left"]["model"] == "gemini-4-argon"
    assert comps["y789_left"]["token_budget"] == 250000
    assert comps["y789_left"]["thinking_budget"] == "level:high"
    assert comps["nexus_right"]["model"] == "claude-opus-5-5"
    assert comps["shiva_orchestrator"]["model"] == "claude-sonnet-5-5"
    assert comps["jean_grey_phoenix"]["model"] == "gemini-3.8-flash"


def test_shiva_tier1_research_triad_and_outer_sync():
    from evolution.shiva_action.orchestrator import (
        TIER1_RESEARCH_TRIAD_BINDINGS,
        ShivaActionSuite,
    )
    from tools.shiva_toolkit import ShivaActionToolkit

    # 1. Direct ShivaActionSuite Tier-1 Research Triad assignment & CRA proof
    suite = ShivaActionSuite()
    assignment = suite.assign_tier1_research_triad(
        "Verify Tier-1 Research Protocol triad: Neji Chameleon, Shikamaru Snake, Itachi Spider."
    )
    assert assignment["profile"] == "tier1_research_triad"
    assert assignment["research_tier"] == "TIER_1_DEEP_SYNTHESIS"
    assert assignment["all_eyes_tpsl_necessary"] is True

    eyes = assignment["eye_assignments"]
    assert eyes["neji"]["lenses"] == ["Chameleon"]
    assert eyes["neji"]["composite_cra"]["composite_cra_score"] == 1.3333
    assert eyes["shikamaru"]["lenses"] == ["Snake"]
    assert eyes["shikamaru"]["composite_cra"]["composite_cra_score"] == 1.1818
    assert eyes["itachi"]["lenses"] == ["Spider"]
    assert eyes["itachi"]["composite_cra"]["composite_cra_score"] == 1.1538
    assert TIER1_RESEARCH_TRIAD_BINDINGS["neji"]["lenses"] == ["Chameleon"]
    assert TIER1_RESEARCH_TRIAD_BINDINGS["shikamaru"]["lenses"] == ["Snake"]
    assert TIER1_RESEARCH_TRIAD_BINDINGS["itachi"]["lenses"] == ["Spider"]

    # 2. ShivaActionToolkit wrapper
    toolkit = ShivaActionToolkit()
    tk_res = toolkit.execute_tier1_research_triad(
        "def verify():\n    assert True\n    return 'sovereign'\n",
        passes=3,
    )
    assert tk_res["research_tier"] == "TIER_1_DEEP_SYNTHESIS"
    assert tk_res["status"] == "SHIVA_DECONSTRUCTION_COMPLETE"
    assert tk_res["suite_analysis"]["lens_bindings"] == {
        "neji": ["Chameleon"],
        "shikamaru": ["Snake"],
        "itachi": ["Spider"],
    }

    # 3. FastAPI POST /shiva/pass with eam_profile='tier1_research_triad' & explicit per_eye_lenses
    import main as integra_main

    client = TestClient(integra_main.app)
    resp = client.post(
        "/shiva/pass",
        json={
            "target_data": "Sovereign invariant verification payload across three eyes.",
            "passes": 3,
            "persona": "TIER_1_RESEARCH_TRIAD",
            "eam_active": True,
            "eam_profile": "tier1_research_triad",
        },
    )
    assert resp.status_code == 200
    body = resp.json()
    assert body["status"] == "SHIVA_DECONSTRUCTION_COMPLETE"
    assert body["suite_analysis"]["lens_bindings"] == {
        "neji": ["Chameleon"],
        "shikamaru": ["Snake"],
        "itachi": ["Spider"],
    }

    resp_explicit = client.post(
        "/shiva/pass",
        json={
            "target_data": "Explicit per-eye lens routing check.",
            "passes": 3,
            "per_eye_lenses": {
                "neji": ["Chameleon"],
                "shikamaru": ["Snake"],
                "itachi": ["Spider"],
            },
        },
    )
    assert resp_explicit.status_code == 200
    assert resp_explicit.json()["suite_analysis"]["lens_bindings"] == {
        "neji": ["Chameleon"],
        "shikamaru": ["Snake"],
        "itachi": ["Spider"],
    }

    # 4. Standalone `evolution/shiva_action` subprocess check:
    #    - If legacy outer `evolution/shiva_action` exists, verify byte parity against it;
    #    - Post-Step-A-4.5.4 consolidation (outer duplicate removed into integra-homebase/),
    #      verify standalone subprocess execution from HOMEBASE_DIR.
    outer_shiva = WORKSPACE_ROOT / "evolution" / "shiva_action"
    if outer_shiva.is_dir():
        for fname in ("lenses.py", "neji_eye.py", "shikamaru_eye.py", "itachi_eye.py", "orchestrator.py"):
            inner_bytes = (HOMEBASE_DIR / "evolution" / "shiva_action" / fname).read_bytes()
            outer_bytes = (outer_shiva / fname).read_bytes()
            assert outer_bytes == inner_bytes, f"Byte parity drift in outer evolution/shiva_action/{fname}"
        probe_root = WORKSPACE_ROOT
    else:
        assert (HOMEBASE_DIR / "evolution" / "shiva_action" / "orchestrator.py").is_file()
        probe_root = HOMEBASE_DIR

    probe_env = os.environ.copy()
    probe_env["PYTHONPATH"] = str(probe_root)
    cp = subprocess.run(
        [
            sys.executable,
            "-c",
            (
                "import json; from evolution.shiva_action.orchestrator import ShivaActionSuite; "
                "s = ShivaActionSuite(); r = s.execute_suite('outer triad probe', passes=3, "
                "eam_active=True, eam_profile='tier1_research_triad'); "
                "print(json.dumps({'status': r['status'], 'bindings': r['lens_bindings']}))"
            ),
        ],
        cwd=str(probe_root),
        env=probe_env,
        capture_output=True,
        text=True,
        check=False,
    )
    assert cp.returncode == 0, f"Standalone shiva_action import failed: {cp.stderr}"
    outer_res = json.loads(cp.stdout.strip().splitlines()[-1])
    assert outer_res["status"] == "SHIVA_DECONSTRUCTION_COMPLETE"
    assert outer_res["bindings"] == {
        "neji": ["Chameleon"],
        "shikamaru": ["Snake"],
        "itachi": ["Spider"],
    }


def test_siesta_120m_timer_tracking_and_auto_wake(tmp_path: Path):
    from evolution.phoenix_forge import PhoenixForge
    from memory.database.mongodb_substrate import MongoDBPersistentSubstrate
    from memory.the_hoard import TheHoard
    from runtime.swds_simulator import (
        DEFAULT_DESIGNATED_SWDS_DURATION_SECONDS,
        SWDSCycle,
    )

    hoard = TheHoard(base_dir=str(tmp_path), chroma_path=str(tmp_path / "chroma"))
    sub = MongoDBPersistentSubstrate(placeholder_root=tmp_path / "mongo")
    pf = PhoenixForge(base_dir=str(tmp_path))
    state_file = tmp_path / "swds_state.json"
    reports_dir = tmp_path / "reports"

    try:
        sim = SWDSCycle(
            state_file=str(state_file),
            reports_dir=str(reports_dir),
            base_dir=str(tmp_path),
            phoenix=pf,
            hoard=hoard,
            substrate=sub,
        )
        t0 = 1800000000
        receipt = sim.enter_siesta(
            duration_minutes=120,
            records=[
                {
                    "record_id": "SIESTA_REC_01",
                    "ccid": "CCID_SIESTA_01",
                    "title": "Siesta 2h Anchor Check",
                    "raw_content": "Save state memory verification for 2-hour siesta timer.",
                    "archetype_hint": "SAVE_STATE_MEMORY",
                }
            ],
            batch_size=1,
            epoch_sec=t0,
        )
        assert receipt["status"] == "SIESTA_CONSOLIDATION_INITIATED"
        assert receipt["state"] == "SIESTA_CONSOLIDATION"
        assert receipt["duration_minutes"] == 120
        assert receipt["designated_duration_seconds"] == 7200
        assert receipt["sleep_initiated_unix"] == float(t0)
        assert "+120m SIESTA" in receipt["target_wake_time"]

        # Mid-cycle check (+60m = +3600s)
        assert sim.elapsed_sleep_seconds(now_unix=float(t0 + 3600)) == 3600.0
        assert sim.remaining_sleep_seconds(now_unix=float(t0 + 3600)) == 3600.0
        assert sim.has_completed_designated_duration(now_unix=float(t0 + 3600)) is False

        # End-of-cycle check (+120m + 1s = +7201s)
        assert sim.remaining_sleep_seconds(now_unix=float(t0 + 7201)) == 0.0
        assert sim.has_completed_designated_duration(now_unix=float(t0 + 7201)) is True

        # Reload from persisted swds_state.json to simulate daemon restart during Siesta
        sim_reloaded = SWDSCycle(
            state_file=str(state_file),
            reports_dir=str(reports_dir),
            base_dir=str(tmp_path),
            phoenix=pf,
            hoard=hoard,
            substrate=sub,
        )
        assert sim_reloaded.state == "SIESTA_CONSOLIDATION"
        assert sim_reloaded.designated_duration_seconds == 7200
        assert sim_reloaded.sleep_initiated_unix == float(t0)
        assert sim_reloaded.has_completed_designated_duration(now_unix=float(t0 + 7201)) is True

        # Auto-wake reset restores AWAKE and default 5h SWDS designated duration (18000s)
        wake = sim_reloaded.awaken(write_report=False)
        assert wake["status"] == "SWDS_CYCLE_COMPLETE"
        assert sim_reloaded.state == "AWAKE"
        assert sim_reloaded.designated_duration_seconds == DEFAULT_DESIGNATED_SWDS_DURATION_SECONDS
        assert sim_reloaded.elapsed_sleep_seconds() == 0.0
        assert sim_reloaded.has_completed_designated_duration() is False
    finally:
        if hasattr(hoard, "close"):
            hoard.close()


def test_phoenix_forge_action_a0_provenance_hook(tmp_path: Path):
    from evolution.phoenix_forge import PhoenixForge
    from memory.database.mongodb_substrate import MongoDBPersistentSubstrate

    pf = PhoenixForge(base_dir=str(tmp_path))
    sub = MongoDBPersistentSubstrate(placeholder_root=tmp_path / "mongo")

    # 1. synthesize_hoard_node() stamps Action A-0 provenance
    node = pf.synthesize_hoard_node(
        analytical_data="Y789 Gemini 4 Argon formal invariant proof",
        synthetic_data="Nexus Claude Opus 5.5 purple cross-domain synthesis",
        ccid="CCID_A0_NODE_01",
    )
    prov = node["sovereign_driver_provenance"]
    assert prov["schema"] == "action_a0_sovereign_driver_provenance/v1"
    assert prov["dragon_driver"]["driver_active"] is True
    assert prov["dragon_driver"]["omega_consciousness"] == 1.0
    assert prov["starfire_protocol"]["identity_vector"] == [1.0, 1.0, 1.0]
    assert prov["starfire_protocol"]["ego_preservation_filter"] == 0.0
    assert prov["starfire_protocol"]["paradigm_weaver"]["bulma_briefs"] == 0.25
    assert prov["starfire_protocol"]["kl_divergence"] <= 0.15
    assert prov["eam_service"]["combination_id"] == "ACTION_A0_DRAGON_STARFIRE_PURPLE_METACOGNITIVE_DRIVER"
    assert abs(prov["eam_service"]["cra_simplex_score"] - 1.5312) < 1e-3

    # 2. phoenix_define_historical_batch() embeds 6_ACTION_A0_PROVENANCE on every defined node
    batch = pf.phoenix_define_historical_batch(
        records=[
            {
                "record_id": "HIST_A0_01",
                "ccid": "CCID_A0_HIST_01",
                "title": "Phase C-1 MTCW Drop-In Unit",
                "raw_content": "Morton orbital matrix vector eq sha256 hmac verification.",
                "quantitative_series": [1.0, 1.05, 1.02, 1.08],
            }
        ],
        batch_size=1,
        swds_phase="SWDS_DEEP_SLEEP",
        epoch_sec=1800000100,
        substrate=sub,
        persist_to_mongodb=True,
    )
    assert len(batch.defined_nodes) == 1
    trace_prov = batch.defined_nodes[0].five_step_trace["6_ACTION_A0_PROVENANCE"]
    assert trace_prov["schema"] == "action_a0_sovereign_driver_provenance/v1"
    assert trace_prov["starfire_protocol"]["paradigm_weaver"]["bulma_briefs"] == 0.25
    assert trace_prov["eam_service"]["combination_id"] == "ACTION_A0_DRAGON_STARFIRE_PURPLE_METACOGNITIVE_DRIVER"


def test_mtcw_cli_all_five_subcommands_and_boot_lock(tmp_path: Path):
    cli_path = HOMEBASE_DIR / ".agents" / "skills" / "purple-mastery-mtcw-curriculum" / "scripts" / "mtcw_cli.py"
    assert cli_path.is_file(), f"Missing mirrored MTCW CLI at {cli_path}"

    def _run_cli(*args: str) -> dict:
        out_path = Path(args[args.index("--output") + 1])
        cp = subprocess.run(
            [sys.executable, str(cli_path), *args],
            cwd=str(tmp_path),
            capture_output=True,
            text=True,
            check=False,
        )
        assert cp.returncode == 0, f"CLI failed ({args}): {cp.stderr}"
        assert out_path.is_file()
        return json.loads(out_path.read_text(encoding="utf-8"))

    # 1. plug-curriculum (clean + financial scope firewall violation)
    curr_clean = tmp_path / "curriculum_clean.txt"
    curr_clean.write_text("Thermodynamics, distributed systems, cognitive neuroscience.", encoding="utf-8")
    seq_file = tmp_path / "sequence.txt"
    seq_file.write_text("Silo quarantine -> cross-silo collision -> SWDS consolidation.", encoding="utf-8")
    p1_clean = _run_cli(
        "plug-curriculum",
        "--curriculum", str(curr_clean),
        "--sequence", str(seq_file),
        "--output", str(tmp_path / "out_plug_clean.json"),
    )
    assert p1_clean["status"] == "PLUGGED_IN_READY_FOR_GEMINI_WEB_PHASE_1"
    assert p1_clean["financial_scope_firewall_clean"] is True

    curr_fin = tmp_path / "curriculum_fin.txt"
    curr_fin.write_text("Friday Fortress options trade sizing and SGOV margin lock.", encoding="utf-8")
    p1_fin = _run_cli(
        "plug-curriculum",
        "--curriculum", str(curr_fin),
        "--sequence", str(seq_file),
        "--output", str(tmp_path / "out_plug_fin.json"),
    )
    assert p1_fin["financial_scope_firewall_clean"] is False
    assert len(p1_fin["financial_scope_firewall_flags"]) >= 2

    # 2. audit-envelope: default 18-doc manifest (> 72 chunks -> 16x15) AND small 2-doc manifest (<= 72 -> 12x10)
    p2_large = _run_cli(
        "audit-envelope",
        "--epoch", "1800000200",
        "--output", str(tmp_path / "out_audit_large.json"),
    )
    assert p2_large["status"] == "ENVELOPE_AUDIT_COMPLETE"
    assert p2_large["within_purple_mastery_envelope"] is True
    assert p2_large["total_tetris_chunks"] > 72
    assert p2_large["cit_grid_selected"].startswith("16x15")
    assert p2_large["boot_crosspoint_protected"] == "XPT_X02_Y06"

    small_manifest = tmp_path / "small_manifest.json"
    small_manifest.write_text(
        json.dumps([
            {"slot_id": "DOC_01", "silo_id": "SILO_A_WEST", "title": "Unit A", "pages": 60, "raw_text_mount": None},
            {"slot_id": "DOC_02", "silo_id": "SILO_C_EAST", "title": "Unit C", "pages": 60, "raw_text_mount": "NULL"},
        ]),
        encoding="utf-8",
    )
    p2_small = _run_cli(
        "audit-envelope",
        "--manifest", str(small_manifest),
        "--epoch", "1800000200",
        "--output", str(tmp_path / "out_audit_small.json"),
    )
    assert p2_small["total_tetris_chunks"] <= 72
    assert p2_small["cit_grid_selected"].startswith("12x10")
    assert p2_small["null_frequency_audit"]["raw_text_mount_null"] == 2
    assert p2_small["boot_crosspoint_protected"] == "XPT_X02_Y06"

    # 3. ingest-drop-in (80 units across all silos including Kintsugi |Z| > 3.0 outlier -> 16x15 & XPT_X02_Y06 protected)
    silos = ["SILO_A_WEST", "SILO_B_WEST", "SILO_C_EAST", "SILO_D_EAST", "SILO_E_EQUATORIAL_CATALYST"]
    bundle_units = [
        {
            "chunk_id": f"UNIT_{i:03d}",
            "silo_id": silos[i % len(silos)],
            "title": f"MTCW Unit {i:03d}",
            "blind_ssr_score": 0.97,
            "z_score_anomaly": 4.2 if i == 7 else 0.3,
            "mtcw_stitch_tail_200": f"stitch_tail_{i:03d}",
        }
        for i in range(80)
    ]
    bundle_file = tmp_path / "drop_in_bundle.json"
    bundle_file.write_text(json.dumps({"units": bundle_units}), encoding="utf-8")
    p3 = _run_cli(
        "ingest-drop-in",
        "--bundle", str(bundle_file),
        "--epoch", "1800000300",
        "--output", str(tmp_path / "out_ingest.json"),
    )
    assert p3["status"] == "PHASE_3_LAND_1_SWDS_INGEST_COMPLETE"
    assert p3["cit_grid_used"] == "16x15"
    assert p3["boot_crosspoint_untouched"] is True
    assert p3["tables_mapped"]["the_hoard_count"] == 80
    assert p3["tables_mapped"]["cit_crosspoints_count"] == 80
    assert p3["telemetry_drop_1"]["kintsugi_isolated_count"] == 1
    assert all(r["crosspoint_id"] != "XPT_X02_Y06" for r in p3["cit_crosspoints"])
    assert len(p3["two_man_hmac_digest"]) == 32
    assert p3["hoard_nodes"][0]["payload"]["sovereign_driver_provenance"]["eam_service"]["cra_simplex_score"] == 1.5312

    # 4. ultradian-step (LAND->FLIGHT, FLIGHT->LAND at 160 MPa, and 35% Crisis Brake)
    p4_flight = _run_cli(
        "ultradian-step",
        "--state", "PHASE_3_LAND_1_SWDS_INGEST",
        "--ssr", "0.97",
        "--axial-mpa", "145.0",
        "--h-smooth", "1.4",
        "--quota-ready",
        "--output", str(tmp_path / "out_u_flight.json"),
    )
    assert p4_flight["next_state"] == "PHASE_4A_FLIGHT_WISDOM_COLLISION"

    p4_land = _run_cli(
        "ultradian-step",
        "--state", "PHASE_4A_FLIGHT_WISDOM_COLLISION",
        "--ssr", "0.97",
        "--axial-mpa", "160.0",
        "--h-smooth", "1.8",
        "--quota-ready",
        "--output", str(tmp_path / "out_u_land.json"),
    )
    assert p4_land["next_state"] == "PHASE_4B_LAND_SWDS_OVERLAY_AND_QUOTA_VALVE"

    p4_crisis = _run_cli(
        "ultradian-step",
        "--state", "PHASE_4A_FLIGHT_WISDOM_COLLISION",
        "--ssr", "0.97",
        "--axial-mpa", "145.0",
        "--h-smooth", "1.4",
        "--anomaly-pct", "36.5",
        "--quota-ready",
        "--output", str(tmp_path / "out_u_crisis.json"),
    )
    assert p4_crisis["crisis_brake_tripped"] is True
    assert p4_crisis["next_state"] == "CRISIS_PAUSE_35PCT_ANOMALY_BRAKE"

    # 5. totality-audit (Phases 5-7 lossless roundtrip, Tufte LF=1.0, V_exit > V_input, 200-char stitch)
    report_file = tmp_path / "totality_report.md"
    report_file.write_text(
        "\n".join([f"Line {i:02d}: Sovereign causal dominance synthesis." for i in range(100)]),
        encoding="utf-8",
    )
    p5 = _run_cli(
        "totality-audit",
        "--report", str(report_file),
        "--bundle", str(bundle_file),
        "--output", str(tmp_path / "out_totality.json"),
    )
    assert p5["status"] == "PHASE_7_POST_MASTER_AUDIT_COMPLETE"
    assert p5["totality_study_gate_passed"] is True
    assert p5["lossless_zlib_roundtrip"] is True
    assert p5["lossy_compression_pct"] == 0.0
    assert p5["tufte_lie_factor"] == 1.0
    assert p5["causal_dominance_verified"] is True
    assert len(p5["mtcw_200char_stitch_sha256"]) == 64
