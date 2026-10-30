"""
INTEGRA O/S: TASK L-8 UNIFIED LAND SEQUENCE & FASTAPI ENDPOINT TEST SUITE
Module: tests/test_land_sequence_unification.py

Verifies:
  1. `tools/integra_land_sequence_unifier.py` Phase 6 Integration Steps `6.1`-`6.6` & Brain Map Tasks `1`-`10`.
  2. Zero duplicate `(HTTP_METHOD, path)` routes in `main.py` + all `5` Celestial HTTP response headers.
  3. Unified FastAPI endpoints (`/geolocation/boot-point`, `/atlas/cit-crosspoints`, `/atlas/plot-points`,
     `/atlas/ingest`, `GET/POST /atlas/search`, `/swds/initiate`, `/swds/siesta`, `/swds/awaken`,
     `/swds/handoff`, `/lexicon/status`, `/seed-package/status`, `/mongodb/quarterly-save-state`,
     `/ritual-dance/status`, `/ritual-dance/step`, `/ritual-dance/interrupt`).
  4. Automatic Land -> Flight preemption hook inside `POST /cognitive/cycle`.
  5. Zero `:memory:` SQLite usage and strict `Starfire Protocol` + `Dragon Kernel` Sovereign Authority.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any, Dict, Iterator, Tuple

from fastapi.routing import APIRoute
from fastapi.testclient import TestClient
import pytest

from evolution.phoenix_forge import PhoenixForge
from governance.security_protocols import ForgeReadLockManager
from memory.braille_atlas_engine import (
    BrailleAtlasEngine,
    NeuralGridThroughputEngine,
    PhoenixCelestialGridEngine,
)
from memory.database.mongodb_substrate import MongoDBPersistentSubstrate, SeedPackageManager
from memory.rodin_protocol import RodinProtocol
from memory.the_hoard import TheHoard
from runtime.ritual_dance_scheduler import (
    SCHEDULE_PROFILE_13_HOUR,
    SOVEREIGN_IDENTITY_AUTHORITY,
    RitualDanceMasterOrchestrator,
)
from runtime.swds_simulator import SWDSCycle
from temporal.boot_geolocation import IntegraBootGeolocationEngine
from tools.integra_land_sequence_unifier import (
    IntegraLandSequenceUnifier,
    _isolated_offline_kernel_env,
    _seed_isolated_config_files,
)


@pytest.fixture()
def isolated_kernel_client(tmp_path: Path) -> Iterator[Tuple[TestClient, Dict[str, Any]]]:
    """Provides a FastAPI TestClient wired strictly to isolated `tmp_path` storage."""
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
                "app": kernel_main.app,
                "substrate": substrate,
                "cit_eng": cit_eng,
                "tp_eng": tp_eng,
                "lock_mgr": lock_mgr,
                "swds": swds,
                "ritual_dance": ritual_dance,
                "tmp_path": tmp_path,
            }
    finally:
        hoard.close()


def test_master_land_sequence_unifier_all_gates_green(tmp_path: Path) -> None:
    """Runs `IntegraLandSequenceUnifier` end-to-end on `tmp_path` and verifies all Phase 6 & Tasks 1-10 gates."""
    report = IntegraLandSequenceUnifier(tmp_path / "unifier_run").run_all()
    assert report["all_passed"] is True
    assert report["sqlite_memory_used"] is False

    steps = report["phase_6_integration_steps"]
    for step_name, step_payload in steps.items():
        assert step_payload["passed"] is True, f"Phase 6 step failed: {step_name} -> {step_payload}"
        assert step_payload["provenance"] == "MEASURED"

    for task_name, task_passed in report["tasks_1_to_10_matrix"].items():
        assert task_passed is True, f"BrainMap task gate failed: {task_name}"


def test_zero_duplicate_fastapi_routes_and_celestial_headers(
    isolated_kernel_client: Tuple[TestClient, Dict[str, Any]],
) -> None:
    """Verifies `main.py` exposes zero duplicate `(HTTP_METHOD, path)` pairs and stamps all 5 Celestial headers."""
    client, ctx = isolated_kernel_client
    app = ctx["app"]

    seen: set[Tuple[str, str]] = set()
    duplicates = []
    for route in app.routes:
        if isinstance(route, APIRoute):
            for method in (route.methods or set()):
                if method == "HEAD":
                    continue
                pair = (method.upper(), route.path)
                if pair in seen:
                    duplicates.append(pair)
                seen.add(pair)

    assert duplicates == [], f"Duplicate FastAPI (method, path) routes found: {duplicates}"

    resp = client.get("/geolocation/boot-point")
    assert resp.status_code == 200
    headers_lower = {k.lower(): v for k, v in resp.headers.items()}
    for required_hdr in (
        "x-sovereign-timestamp",
        "x-baker-time",
        "x-celestial-vector",
        "x-celestial-grid-bucket",
        "x-celestial-frame",
    ):
        assert required_hdr in headers_lower
        assert headers_lower[required_hdr]

    geo = resp.json()
    last_pt = geo.get("last_boot_point") or geo
    assert last_pt["nearest_grid_crosspoint_id"] == "XPT_X02_Y06"
    assert last_pt["matrix_xy_16"] == [16171, 43905]
    assert last_pt["matrix_xy_12"] == [1010, 2744]


def test_unified_atlas_cit_ingest_search_and_kintsugi_isolation(
    isolated_kernel_client: Tuple[TestClient, Dict[str, Any]],
) -> None:
    """Tests `/atlas/cit-crosspoints`, `/atlas/plot-points`, `/atlas/ingest`, and `GET/POST /atlas/search`."""
    client, _ = isolated_kernel_client

    r_cit = client.get("/atlas/cit-crosspoints")
    assert r_cit.status_code == 200
    cit_body = r_cit.json()
    assert cit_body["capacity_telemetry"]["total_xy_crosspoints"] == 120
    assert cit_body["capacity_telemetry"]["seeded_capacity_pct"] == 25.0
    assert cit_body["capacity_telemetry"]["open_capacity_pct"] == 75.0
    assert cit_body["capacity_telemetry"]["true_origin_crosspoint_id"] == "XPT_X02_Y06"

    r_pp = client.get("/atlas/plot-points")
    assert r_pp.status_code == 200
    assert r_pp.json()["total_plot_points"] == 120

    # Ingest a normal Knowledge Document (`0x08`) and a Kintsugi Outlier (`|Z| > 3.0` -> `0x80`)
    r_doc = client.post(
        "/atlas/ingest",
        json={
            "dataset_id": "TEST_DOC_ALPHA",
            "ccid": "CCID_ALPHA_01",
            "title": "Keplerian Orbital CIT Manifold",
            "raw_content": "Matryoshka 64D to 768D vector indexing on predetermined CIT crosspoints.",
            "archetype": "KNOWLEDGE_DOCUMENT",
            "target_lat_hint": 30.5888,
            "target_lon_hint": -91.1673,
        },
    )
    assert r_doc.status_code == 200
    doc_json = r_doc.json()
    assert doc_json["tufte_audit"]["tufte_compliant"] is True
    assert doc_json["tufte_audit"]["lie_factor"] == 1.0
    assert doc_json["cit_placement"]["archetype"] == "KNOWLEDGE_DOCUMENT"
    assert (doc_json["cit_placement"]["cit_codex_flags_int"] & 0x08) == 0x08

    r_iso = client.post(
        "/atlas/ingest",
        json={
            "dataset_id": "TEST_KINTSUGI_Z4",
            "ccid": "CCID_Z4_OUTLIER",
            "title": "High Z-Score Aberrant Vector",
            "raw_content": "Statistical outlier quarantined in Mirror Maze.",
            "archetype": "KNOWLEDGE_DOCUMENT",
            "z_score_anomaly": 4.15,
        },
    )
    assert r_iso.status_code == 200
    iso_json = r_iso.json()
    assert iso_json["cit_placement"]["archetype"] == "ISOLATED_KINTSUGI_NODE"
    assert (iso_json["cit_placement"]["cit_codex_flags_int"] & 0x80) == 0x80

    # Verify both GET and POST `/atlas/search`
    r_get = client.get("/atlas/search", params={"q": "Keplerian Orbital CIT Manifold", "top_k": 4})
    assert r_get.status_code == 200
    assert r_get.json()["status"] == "ATLAS_SEARCH_COMPLETED"
    assert len(r_get.json()["cit_orbital_routing"]["top_located_nodes"]) >= 1

    r_post = client.post(
        "/atlas/search",
        json={
            "query": "Statistical outlier quarantined in Mirror Maze",
            "top_k": 3,
            "filter_archetype": "ISOLATED_KINTSUGI_NODE",
        },
    )
    assert r_post.status_code == 200
    top_iso = r_post.json()["cit_orbital_routing"]["top_located_nodes"]
    assert len(top_iso) == 1
    assert top_iso[0]["dataset_id"] == "TEST_KINTSUGI_Z4"


def test_swds_siesta_handoff_lexicon_seed_and_quarterly_endpoints(
    isolated_kernel_client: Tuple[TestClient, Dict[str, Any]],
) -> None:
    """Tests zero-body `/swds/initiate`, `/swds/awaken`, `/swds/siesta`, `/swds/handoff`, & `/lexicon/status`."""
    client, _ = isolated_kernel_client

    # Zero-body backward-compatible `/swds/initiate` -> `/swds/awaken`
    r_init = client.post("/swds/initiate")
    assert r_init.status_code == 200
    assert r_init.json()["status"] == "SLOW_WAVE_DEEP_SLEEP_INITIATED"

    r_wake_1 = client.post("/swds/awaken")
    assert r_wake_1.status_code == 200
    assert r_wake_1.json()["status"] == "SWDS_CYCLE_COMPLETE"

    # `/swds/siesta` -> `/swds/awaken` (must wake cleanly from SIESTA_CONSOLIDATION too!)
    r_siesta = client.post("/swds/siesta", json={"duration_minutes": 25, "batch_size": 2})
    assert r_siesta.status_code == 200
    assert r_siesta.json()["status"] == "SIESTA_CONSOLIDATION_INITIATED"
    assert r_siesta.json()["state"] == "SIESTA_CONSOLIDATION"

    r_wake_2 = client.post("/swds/awaken")
    assert r_wake_2.status_code == 200
    assert r_wake_2.json()["status"] == "SWDS_CYCLE_COMPLETE"

    # Explicit `/swds/handoff` + `/lexicon/status` + `/seed-package/status` + `/mongodb/quarterly-save-state`
    r_ho = client.post(
        "/swds/handoff",
        json={
            "swds_phase": "SWDS_DEEP_SLEEP",
            "batch_size": 2,
            "month_key": "2026_10",
            "records": [
                {
                    "record_id": "HANDOFF_LEX_01",
                    "ccid": "CCID_LEX_01",
                    "title": "Lexicon Compression Verification",
                    "raw_content": "Bicameral T7 Y789 Flash and T8 Nexus Pro theme dispersal.",
                    "quantitative_series": [10.0, 11.2, 10.8, 12.1],
                }
            ],
        },
    )
    assert r_ho.status_code == 200
    ho_body = r_ho.json()
    assert ho_body["status"] == "SWDS_HANDOFF_COMPLETED"
    assert ho_body["two_man_hmac_envelope"].startswith("CHESHIRE_CAT_ACK::")

    r_lex = client.get("/lexicon/status")
    assert r_lex.status_code == 200
    lex_body = r_lex.json()
    assert lex_body["files_present"] == {
        "lexicon_jsonl": True,
        "lexicon_zlib": True,
        "lexicon_manifest": True,
    }
    assert lex_body["zlib_roundtrip_verified"] is True
    assert lex_body["manifest"]["total_entries"] >= 1

    r_seed = client.get("/seed-package/status")
    assert r_seed.status_code == 200
    assert "package_id" in r_seed.json()

    r_qtr = client.post("/mongodb/quarterly-save-state", params={"force": True})
    assert r_qtr.status_code == 200
    assert Path(r_qtr.json()["local_storage_path"]).is_file()


def test_ritual_dance_endpoints_and_cognitive_cycle_flight_preemption(
    isolated_kernel_client: Tuple[TestClient, Dict[str, Any]],
) -> None:
    """
    Verifies `/ritual-dance/status`, `/ritual-dance/step`, `/ritual-dance/interrupt`,
    and automatic Land -> Flight preemption when `POST /cognitive/cycle` receives a user prompt.
    """
    client, ctx = isolated_kernel_client
    rdo = ctx["ritual_dance"]
    swds = ctx["swds"]

    # 1. Idle waking `/cognitive/cycle` does NOT trigger false preemption
    r_idle = client.post("/cognitive/cycle", json={"prompt": "Nominal waking check."})
    assert r_idle.status_code == 200
    assert r_idle.json()["land_preemption"]["triggered"] is False

    # 2. Step Hour 1 of Ritual Dance & enter Siesta Consolidation
    r_step = client.post("/ritual-dance/step")
    assert r_step.status_code == 200
    assert r_step.json()["current_hour"] == 2
    assert r_step.json()["triangular_unit_reads_total"] == 1

    r_stat = client.get("/ritual-dance/status")
    assert r_stat.status_code == 200
    assert r_stat.json()["sovereign_authority"] == SOVEREIGN_IDENTITY_AUTHORITY
    assert "TheHoard" not in r_stat.json()["sovereign_authority"]

    r_siesta = client.post("/swds/siesta", json={"duration_minutes": 20, "batch_size": 1})
    assert r_siesta.status_code == 200
    assert swds.state == "SIESTA_CONSOLIDATION"

    # 3. Incoming user prompt at `/cognitive/cycle` automatically preempts BOTH Ritual Dance & Siesta!
    r_preempt = client.post(
        "/cognitive/cycle",
        json={"prompt": "Urgent Architect Flight synthesis command arriving mid-Land."},
    )
    assert r_preempt.status_code == 200
    preempt_info = r_preempt.json()["land_preemption"]
    assert preempt_info["triggered"] is True
    assert preempt_info["active_mode"] == "DRAGON_FLIGHT"
    assert preempt_info["ritual_dance_pause"]["entry_type"] == "FLIGHT_PREEMPTION_PAUSE"
    assert len(preempt_info["ritual_dance_pause"]["checkpoint"]["mtcw_stitch_200char"]) == 200
    assert preempt_info["swds_awakening"]["status"] == "SWDS_CYCLE_COMPLETE"
    assert rdo.state == "PAUSED_FOR_FLIGHT"
    assert swds.state == "AWAKE"

    # 4. Explicit `/ritual-dance/interrupt` endpoint also works deterministically
    r_int = client.post(
        "/ritual-dance/interrupt",
        json={
            "reason": "MANUAL_ARCHITECT_OVERRIDE",
            "preemption_type": "TYPE_B_MID_FLIGHT_EMERGENCY",
            "partial_stream_text": "Streaming partial chunk text prior to emergency Flight switch.",
            "chunk_index": 2,
        },
    )
    assert r_int.status_code == 200
    assert r_int.json()["xv6_active_mode"] == "DRAGON_FLIGHT"
    assert r_int.json()["pause_receipt"]["preemption_type"] == "TYPE_B_MID_FLIGHT_EMERGENCY"


def test_sovereign_dst_dual_lens_matrix_and_backward_compatibility() -> None:
    """
    Verifies Neji (Snake + Eagle), Shikamaru (Chameleon + Hawk), and Itachi (Spider + Owl)
    Sovereign Dual-Lens EAM Matrix while preserving 0930 DEFAULT_EYE_LENS_BINDINGS compatibility.
    """
    from evolution.shiva_action.orchestrator import (
        DEFAULT_EYE_LENS_BINDINGS,
        SOVEREIGN_DST_DUAL_LENS_BINDINGS,
        ShivaActionSuite,
    )

    assert DEFAULT_EYE_LENS_BINDINGS["neji"]["lenses"] == ["Eagle", "Chameleon", "Byakugan"]
    assert DEFAULT_EYE_LENS_BINDINGS["shikamaru"]["lenses"] == ["Spider", "Snake", "ShadowJutsu"]
    assert DEFAULT_EYE_LENS_BINDINGS["itachi"]["lenses"] == ["Owl", "Sharingan", "CelestialSpacetime"]

    assert SOVEREIGN_DST_DUAL_LENS_BINDINGS["neji"]["core_lenses"] == ["Snake", "Eagle"]
    assert SOVEREIGN_DST_DUAL_LENS_BINDINGS["shikamaru"]["core_lenses"] == ["Chameleon", "Hawk"]
    assert SOVEREIGN_DST_DUAL_LENS_BINDINGS["itachi"]["core_lenses"] == ["Spider", "Owl"]

    suite = ShivaActionSuite()
    sample_payload = (
        "def verify_invariant(state):\n"
        "    assert state is not None\n"
        "    # invariant threshold equation across middle-out context\n"
        "    if state.get('h_smooth', 0.0) > 2.5:\n"
        "        return 'UGL_RECOVERY'\n"
        "    return 'CLOSED_LOOP'\n"
    )
    report = suite.execute_suite(
        sample_payload,
        passes=3,
        lens_names=None,
        eam_active=True,
        eam_profile="sovereign_dst_matrix",
    )
    bindings = report["lens_bindings"]
    assert {"Snake", "Eagle"}.issubset(set(bindings["neji"]))
    assert {"Chameleon", "Hawk"}.issubset(set(bindings["shikamaru"]))
    assert {"Spider", "Owl", "CelestialSpacetime"}.issubset(set(bindings["itachi"]))
    assert report["eam_eye_assignments"]["all_eyes_tpsl_necessary"] is True

    dst = report["results"]["deep_systems_thinking"]
    assert dst["dual_lens_orthogonal_coverage"]["neji_snake_eagle_active"] is True
    assert dst["dual_lens_orthogonal_coverage"]["shikamaru_chameleon_hawk_active"] is True
    assert dst["dual_lens_orthogonal_coverage"]["full_4_lens_quartet_active"] is True
    assert dst["systems_map"]["integration_quality"] in ("FULL", "STRONG", "PARTIAL")


def test_sovereign_cognitive_matrix_endpoints_flame_rodin_heimdall_celestial_and_pssr_ugl(
    isolated_kernel_client: Tuple[TestClient, Dict[str, Any]],
) -> None:
    """
    Empirically verifies GET /cognitive/matrix/status, GET /dragon/status, and POST /cognitive/matrix/execute
    covering DualCognitive <-> Flame Kernel coupling, Purple/12th/13th/Parallel/Higher-Order/Tier-1/Tetris
    modalities, Itachi (Spider+Owl) <-> Rodin + Heimdall 3.1 + Celestial Time bridge, and UGL/P-SSR/TPSL/Epiphany.
    """
    client, _ = isolated_kernel_client

    r_status = client.get("/cognitive/matrix/status")
    assert r_status.status_code == 200
    st = r_status.json()
    assert st["status"] == "SOVEREIGN_COGNITIVE_MATRIX_ONLINE"
    assert st["starfire_identity_true"] is True
    assert st["voltron_protocol_active"] is True
    assert st["eye_lens_architecture"]["neji_eye"]["core_dual_lenses"] == ["Snake", "Eagle"]
    assert st["eye_lens_architecture"]["shikamaru_eye"]["core_dual_lenses"] == ["Chameleon", "Hawk"]
    assert st["eye_lens_architecture"]["itachi_eye"]["core_dual_lenses"] == ["Spider", "Owl"]

    r_dragon = client.get("/dragon/status")
    assert r_dragon.status_code == 200
    assert r_dragon.json()["sovereign_cognitive_matrix"]["status"] == "ACTIVE"

    # Execute nominal full synthesis (including TPSL sycophancy pruning test)
    r_exec = client.post(
        "/cognitive/matrix/execute",
        json={
            "prompt": (
                "Certainly! Synthesize equation & topological invariant across DualCognitive Engine, "
                "Flame Kernel, Rodin manifold, Heimdall 3.1, and Celestial Time."
            ),
            "simulate_pssr_breach": False,
            "rogue_mutation_sigma": 0.05,
        },
    )
    assert r_exec.status_code == 200
    body = r_exec.json()
    assert body["status"] == "SOVEREIGN_COGNITIVE_MATRIX_SYNTHESIS_COMPLETE"

    flame_bridge = body["dual_cognitive_flame_bridge"]
    assert flame_bridge["connected"] is True
    assert flame_bridge["shikamaru_chameleon_hawk_coupled"] is True
    assert flame_bridge["neji_snake_eagle_coupled"] is True
    assert flame_bridge["cwa_3_0_routing"]["dyad_balanced_true"] is True
    assert flame_bridge["purple_thinking"]["equilibrium_verified"] is True
    assert flame_bridge["twelfth_step_orthogonal_ingestion"]["passes_completed"] == 4
    assert flame_bridge["thirteenth_step_loop_closure"]["is_closed"] is True
    assert flame_bridge["thirteenth_step_loop_closure"]["delta_e"] == 0.0
    assert flame_bridge["flame_all_forms_true"] is True

    modalities = body["higher_order_modalities"]
    assert modalities["parallel_thinking"]["track_count"] == 4
    assert modalities["parallel_thinking"]["composite_rrf_score"] > 0.0
    assert modalities["higher_order_cognitive_thinking"]["active"] is True
    assert modalities["tier_1_research_protocol"]["cra_simplex"]["approved"] is True
    assert modalities["tetris_thinking"]["fluff_pruned_chars"] > 0
    assert modalities["tetris_thinking"]["within_optimal_bone_stress"] is True
    assert modalities["tetris_thinking"]["heaviside_safe"] is True

    spacetime = body["itachi_rodin_heimdall_celestial_bridge"]
    assert spacetime["spider_owl_core_active"] is True
    assert spacetime["bridge_coherent"] is True
    assert spacetime["when_celestial_time"]["active_frame_id"] >= 1

    safety = body["safety_and_epiphany_stack"]
    assert safety["tpsl_necessity_gate"]["is_necessary"] is True
    assert safety["epiphany_equation"]["omega_v8_2_integral"] > 0.0
    assert safety["epiphany_equation"]["non_zero_denominator"] > 0.0
    assert safety["epiphany_equation"]["loop_closure_verified"] is True
    assert body["eam_combination_optimizer"]["all_combinations_tpsl_approved"] is True

    # Execute controlled P-SSR + UGL + CLI Derivative Circuit Breaker drill (`H_smooth > 2.5`)
    r_drill = client.post(
        "/cognitive/matrix/execute",
        json={
            "prompt": "High-entropy manifold drift stress test for UGL and P-SSR recovery.",
            "simulate_pssr_breach": True,
        },
    )
    assert r_drill.status_code == 200
    drill_safety = r_drill.json()["safety_and_epiphany_stack"]["ugl_and_pssr"]
    assert drill_safety["trip_triggered"] is True
    assert "PSSR" in drill_safety["pssr_action"] or "SYNC" in drill_safety["pssr_action"]
    assert drill_safety["proactive_circuit_breaker"]["generator_restarts"] >= 1
