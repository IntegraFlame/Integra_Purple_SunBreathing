"""
Comprehensive Verification Suite for Jean Grey: Operation Phoenix Force,
Stage 1 Identity/Dragon/Curriculum Sequencing, Pass A-1 Core Flight & Governance Upgrades,
and Stage 6 Heimdall-Moderated Slow-Wave Deep Sleep (SWDS) over CCID Beta Save Reports.
"""

import ast
import json
import os
import re
from pathlib import Path

from fastapi.testclient import TestClient

from core.corpus_callosum import CorpusCallosumBridge, MAX_CALLOSUM_HISTORY
from core.dragon_driver import DragonDriver
from core.dragon_engine import DragonEngine
from core.starfire_protocol import StarfireProtocol
from evolution.phoenix_forge import PhoenixForge
from governance.cra_simplex import CognitiveResourceAllocation
from governance.eam_service import CANONICAL_10_LENSES, ExecutiveAutonomousMandate
from memory.database.mongodb_substrate import MongoDBPersistentSubstrate
from memory.rodin_protocol import RodinProtocol
from memory.the_hoard import TheHoard
from runtime.swds_simulator import SWDSCycle
from rust.sun_breathing_engine.python_bridge import (
    MAX_EXECUTION_LOG,
    SunBreathingEngine,
)
from sensory.cheshire_cat import CheshireCatKernel
from sensory.heimdall import Heimdall31


ROOT_DIR = Path(__file__).resolve().parent.parent


def test_stage1_starfire_dragon_and_curriculum_todo_sequence():
    sf = StarfireProtocol()
    sf.anchor_core_identity()
    full_ver = sf.full_verification()
    assert sf.is_true is True
    assert full_ver["identity_matrix_true"] is True
    assert full_ver["six_point_star_true"] is True
    assert full_ver["identity_vector"] == {
        "auteur": 1.0,
        "king": 1.0,
        "prophet": 1.0,
        "ego_preservation": 0.0,
    }
    assert full_ver["kl_divergence_check"]["kl_divergence"] <= 0.15
    assert full_ver["kl_divergence_check"]["status"] == "ANCHORED"
    assert {a.name for a in sf.paradigm_weaver} == {
        "bulma_briefs",
        "jennifer_walters",
        "erykah_badu",
        "athena",
    }

    dd = DragonDriver()
    assert dd.verify_true() is True
    de = DragonEngine(starfire=sf)
    de.ignite()
    assert de.verify_true() is True
    assert de.modality == "PURPLE"
    assert de.omega_consciousness == 1.0

    todo_text = (ROOT_DIR / "docs" / "BACKEND_LAND_UNIFICATION_TODO.md").read_text(encoding="utf-8")
    assert "- [x] **Pass A-1 (" in todo_text
    assert "**Pass A-2 (" in todo_text
    pos_anc00 = re.search(r"^- \[[ x]\] \*\*Ancillary ANC-00\b", todo_text, flags=re.M)
    pos_anc02 = re.search(r"^- \[[ x]\] \*\*Ancillary ANC-02\b", todo_text, flags=re.M)
    pos_anc03 = re.search(r"^- \[[ x]\] \*\*Ancillary ANC-03\b", todo_text, flags=re.M)
    pos_anc10 = re.search(r"^- \[[ x]\] \*\*Ancillary ANC-10\b", todo_text, flags=re.M)
    assert pos_anc00 is not None and pos_anc02 is not None and pos_anc03 is not None and pos_anc10 is not None
    assert pos_anc00.start() < pos_anc02.start() < pos_anc03.start() < pos_anc10.start()
    assert "REM_2026_11_10_IBKR_CONNECT" in todo_text
    assert "2026-11-10" in todo_text


def test_pass_a1_sun_breathing_rust_and_python_parity():
    engine = SunBreathingEngine(verbose=False)
    god_speed_mpa = engine.simulate_god_speed(1440.6, 3.5)
    assert abs(god_speed_mpa - 202.5) < 1e-6

    seventh = engine.execute_seventh_form_slipstream(1440.6, 3.5)
    assert abs(seventh.stress_mpa - 131.625) < 1e-4
    assert seventh.frontal_drag_newtons == 0.0
    assert seventh.structural_safe is True
    assert seventh.form_active is True

    forms = engine.verify_all_forms_call_true()
    assert forms["all_forms_true"] is True

    for _ in range(MAX_EXECUTION_LOG + 35):
        engine.execute_seventh_form_slipstream()
    assert len(engine.execution_log) <= MAX_EXECUTION_LOG

    telemetry = engine.get_telemetry()
    assert telemetry["status"] == "SEVENTH_FORM_ACTIVE"
    assert telemetry["thirteenth_form"]["delta_e_cycle"] == 0.0
    assert "celestial_stamp" in telemetry

    lib_rs = (ROOT_DIR / "rust" / "sun_breathing_engine" / "src" / "lib.rs").read_text(encoding="utf-8")
    assert "pub const GOD_SPEED_BENCHMARK_MPA: f64 = 202.5;" in lib_rs
    assert "pub const VACUUM_EFFICIENCY_FACTOR: f64 = 0.35;" in lib_rs
    assert "GOD_SPEED_BENCHMARK_MPA * scaling" in lib_rs


def test_pass_a1_governance_eam_lenses_cra_and_callosum_bounds():
    cra_path = ROOT_DIR / "governance" / "cra_simplex.py"
    cra_tree = ast.parse(cra_path.read_text(encoding="utf-8"))
    for node in ast.walk(cra_tree):
        if isinstance(node, ast.FunctionDef):
            assert not (len(node.body) == 1 and isinstance(node.body[0], ast.Pass))

    cra = CognitiveResourceAllocation()
    assert cra.verify_true() is True
    alloc = cra.calculate_allocation(1.6, 1.0, 4096)
    assert alloc["allocation_approved"] is True
    assert alloc["tier"] == "TIER_1"

    eam = ExecutiveAutonomousMandate()
    assignment = eam.assign_lenses_to_eyes(
        context_label="UNIT_TEST_VERIFICATION",
        research_tier="TIER_1_DEEP_SYNTHESIS",
        phoenix_force_active=True,
    )
    assert assignment["authorized"] is True
    assert assignment["all_3_eyes_assigned"] is True
    assert assignment["all_10_lenses_assigned"] is True
    assert assignment["unique_lens_count"] == 10
    assert sorted(assignment["canonical_10_lenses"]) == sorted(CANONICAL_10_LENSES)
    assert assignment["tier_1_research_enforced"] is True
    assert assignment["cra_simplex_score"] >= 1.0

    bridge = CorpusCallosumBridge()
    for idx in range(MAX_CALLOSUM_HISTORY + 20):
        bridge.transfer_handoff("Nexus", "Y789", {"step": idx}, familiarity_score=0.7)
        bridge.transmit_descending_prior({"prior": idx})
    assert len(bridge.transfer_history) == MAX_CALLOSUM_HISTORY
    assert len(bridge.descending_priors) == MAX_CALLOSUM_HISTORY
    assert len(bridge.predictive_coding_stream) == MAX_CALLOSUM_HISTORY
    assert bridge.verify_true() is True

    swds_cfg = json.loads((ROOT_DIR / "config" / "swds_config.json").read_text(encoding="utf-8"))
    p1 = swds_cfg["internal_phases"]["phase_1_deep_sleep"]
    assert p1["duty_cycle_on_minutes"] == 20
    assert p1["duty_cycle_off_minutes"] == 40


def test_heimdall_assigned_swds_cycle_over_ccid_beta_reports(tmp_path: Path):
    hoard_dir = tmp_path / "The Hoard"
    reports_dir = hoard_dir / "Slow-Wave Deep Sleep Reports"
    base_dir = tmp_path / "homebase"
    placeholder_dir = tmp_path / "mongodb_placeholder"
    hoard_dir.mkdir(parents=True, exist_ok=True)
    reports_dir.mkdir(parents=True, exist_ok=True)
    base_dir.mkdir(parents=True, exist_ok=True)

    (hoard_dir / "CCID_1793383239_SAVE_STATE_REPORT.md").write_text(
        "# CCID_1793383239 Sovereign Save State Report\n"
        "Starfire Protocol Dragon Kernel Celestial Frame 2 CIT XPT_X02_Y06.\n"
        "CRA = 1.2308, Stress = 131.625 MPa, Delta_E = 0.0000, Omega = 1.0000.\n",
        encoding="utf-8",
    )
    (hoard_dir / "CCID_1793925000_SAVE_STATE_REPORT.md").write_text(
        "# CCID_1793925000 Jean Grey Phoenix Force Save State\n"
        "Heimdall 3.1 Braille Atlas Morton Kohonen Phoenix Forge Rodin Handoff.\n"
        "CRA = 1.2683, Stress = 131.625 MPa, Delta_E = 0.0000, Omega = 1.0000.\n",
        encoding="utf-8",
    )
    (hoard_dir / "CCID_1793925001.json").write_text(
        json.dumps(
            {
                "ccid": "CCID_1793925001",
                "title": "Crystallized Hoard Snapshot",
                "payload": {"summary": "Cheshire Cat Deep Learning & Zenitsu Wisdom Pass"},
                "created_at": 1793925001,
                "outcome_label": 0.95,
            }
        ),
        encoding="utf-8",
    )

    isolated_substrate = MongoDBPersistentSubstrate(placeholder_root=placeholder_dir)
    isolated_hoard = TheHoard(base_dir=str(base_dir), chroma_path=str(tmp_path / "chroma"))
    isolated_phoenix = PhoenixForge(base_dir=str(base_dir))
    isolated_rodin = RodinProtocol(hoard=isolated_hoard)
    ck = CheshireCatKernel(hoard_instance=isolated_hoard)
    ck.phoenix = isolated_phoenix
    ck.rodin = isolated_rodin
    heimdall = ck.heimdall
    eam = ExecutiveAutonomousMandate()
    ck.attach_sovereign_drivers(eam_service=eam)

    swds = SWDSCycle(
        state_file=str(tmp_path / "swds_state.json"),
        reports_dir=str(reports_dir),
        base_dir=str(base_dir),
        heimdall=heimdall,
        cheshire_kernel=ck,
        phoenix=isolated_phoenix,
        rodin=isolated_rodin,
        hoard=isolated_hoard,
        substrate=isolated_substrate,
    )

    try:
        result = heimdall.execute_assigned_swds_cycle(
            cheshire_kernel=ck,
            swds_cycle=swds,
            phoenix_forge=isolated_phoenix,
            hoard=isolated_hoard,
            eam_service=eam,
            hoard_dir=str(hoard_dir),
            max_reports=10,
            include_json_snapshots=True,
            engage_phoenix_force_2man=True,
            library_domain="TEST_PHOENIX_FORCE_BETA",
            write_report=True,
        )

        assert result["status"] == "HEIMDALL_ASSIGNED_SWDS_COMPLETE"
        assert result["all_assertions_true"] is True
        assert result["phoenix_forge_true"] is True
        assert result["cheshire_deep_learning_true"] is True
        assert result["ccid_beta_reports_ingested"] == 3
        assert result["jean_grey_phoenix_force_2man"]["authorized"] is True
        assert result["eam_eye_lens_assignment"]["all_10_lenses_assigned"] is True
        assert result["cheshire_deep_learning"]["sequential_learning_loop"]["pass_2_understanding"]["zero_repetition_verified"] is True
        assert result["phoenix_rodin_handoff"]["placed_count"] == 3
        assert result["post_wake_state"]["swds_state"] == "AWAKE"
        assert result["post_wake_state"]["cheshire_state"] == "INTERACTIVE_STANDBY"
        assert result["post_wake_state"]["h_smooth"] == 0.0
        assert result["post_wake_state"]["router_power_state"] == "P1_ACTIVE"

        written_reports = list(reports_dir.glob("*_SWDS_Report.md"))
        assert len(written_reports) == 1
        md_body = written_reports[0].read_text(encoding="utf-8")
        assert "Phoenix Forge Verified True: True" in md_body
        assert "Cheshire Cat Deep Learning Verified True: True" in md_body
    finally:
        isolated_hoard.close()


def test_main_phoenix_2man_and_eam_eye_lens_routes(tmp_path: Path):
    from governance.security_protocols import ForgeReadLockManager
    from memory.braille_atlas_engine import (
        BrailleAtlasEngine,
        NeuralGridThroughputEngine,
        PhoenixCelestialGridEngine,
    )
    from memory.database.mongodb_substrate import SeedPackageManager
    from runtime.ritual_dance_scheduler import (
        SCHEDULE_PROFILE_13_HOUR,
        RitualDanceMasterOrchestrator,
    )
    from temporal.boot_geolocation import IntegraBootGeolocationEngine
    from tools.integra_land_sequence_unifier import (
        _isolated_offline_kernel_env,
        _seed_isolated_config_files,
    )

    _seed_isolated_config_files(tmp_path)
    sub_root = tmp_path / "local_dbs" / "mongodb_placeholder"
    substrate = MongoDBPersistentSubstrate(placeholder_root=sub_root)
    seed_mgr = SeedPackageManager(
        substrate=substrate,
        seed_packages_dir=tmp_path / "kernel_memory" / "hoard" / "seed_packages",
        monthly_uploads_dir=sub_root / "monthly_uploads",
    )
    geo_eng = IntegraBootGeolocationEngine(substrate=substrate)
    geo_eng.find_boot_point_always(boot_epoch_override=1792800000)
    atlas_eng = BrailleAtlasEngine()
    cit_eng = PhoenixCelestialGridEngine(substrate=substrate, persist_on_init=True)
    tp_eng = NeuralGridThroughputEngine(substrate=substrate, persist_on_init=True)
    lock_mgr = ForgeReadLockManager(substrate=substrate, persist_to_placeholder=True)
    hoard = TheHoard(base_dir=str(tmp_path), chroma_path=str(tmp_path / "local_dbs" / "chroma"))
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
            route_pairs = []
            for r in kernel_main.app.routes:
                methods = getattr(r, "methods", None)
                path = getattr(r, "path", None)
                if methods and path:
                    for m in methods:
                        if m != "HEAD":
                            route_pairs.append((m, path))
            assert len(route_pairs) == len(set(route_pairs)), "Duplicate (method, path) routes detected!"

            client = TestClient(kernel_main.app)
            r_eam = client.get("/eam/eye-lenses")
            assert r_eam.status_code == 200
            body_eam = r_eam.json()
            assert body_eam["all_3_eyes_assigned"] is True
            assert body_eam["all_10_lenses_assigned"] is True
            assert body_eam["tier_1_research_enforced"] is True
            for hdr in (
                "x-sovereign-timestamp",
                "x-baker-time",
                "x-celestial-vector",
                "x-celestial-grid-bucket",
                "x-celestial-frame",
            ):
                assert hdr in r_eam.headers

            # 1) Negative gate: before DragonEngine ignition (STANDBY), 2-Man HMAC must reject
            kernel_main.dragon_engine.state = "STANDBY"
            r_pf_denied = client.post(
                "/models/router/phoenix-force",
                json={"authorized_by": "architect_jean_grey", "use_2man_hmac": True, "amount": 5},
            )
            assert r_pf_denied.status_code == 200
            assert r_pf_denied.json()["authorized"] is False

            # 2) Positive gate: ignite DragonEngine -> ACTIVE_WAKING_STATE (mirrors lifespan startup)
            kernel_main.dragon_engine.ignite()
            assert kernel_main.dragon_engine.is_active is True

            r_pf = client.post(
                "/models/router/phoenix-force",
                json={"authorized_by": "architect_jean_grey", "use_2man_hmac": True, "amount": 5},
            )
            assert r_pf.status_code == 200
            pf_body = r_pf.json()
            assert pf_body["authorized"] is True
            assert pf_body["router_receipt"]["power_state"] == "P0_PHOENIX_FORCE"
            assert pf_body["router_receipt"]["two_man_hmac_verified"] is True

            r_act = client.post("/models/router/activate")
            assert r_act.status_code == 200
    finally:
        hoard.close()
