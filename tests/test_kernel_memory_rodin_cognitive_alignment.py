"""
Isolated regression tests for:
  1. RodinProtocol read-only `kernel_memory/` manifold hydration & active retrieval
     (`hydrate_kernel_memory_manifold`, `align_and_retrieve_kernel_memory`).
  2. SovereignCognitiveMatrixOrchestrator active Rodin bridge + UPG_V822_02 Crucis Gate
     + 200-byte MTCW continuity stitch.
  3. FastAPI `/rodin/telemetry` and `/atlas/search` hydrated telemetry & synaptic routing.
  4. Strict safety invariants: 0 disk mutations, 0 `Z1` `0xCF` / `ANC-02` leaks, 0 `XPT_X02_Y06` collisions,
     and ADR-005 pinned methods untouched.
"""

from __future__ import annotations

import inspect
import json
import os
from pathlib import Path

from fastapi.testclient import TestClient

from core.sovereign_cognitive_synthesis import SovereignCognitiveMatrixOrchestrator
import main as main_mod
from memory.braille_atlas_engine import (
    BrailleAtlasEngine,
    NeuralGridThroughputEngine,
    PhoenixCelestialGridEngine,
)
from memory.database.mongodb_substrate import MongoDBPersistentSubstrate, SeedPackageManager
from memory.rodin_protocol import RodinProtocol
from tools.align_kernel_memory_systems_awareness import run_systems_awareness_alignment

ISO_ROOT = Path(__file__).resolve().parent.parent


def _snapshot_dir(root: Path) -> dict:
    snap = {}
    if not root.is_dir():
        return snap
    for dp, _, fns in os.walk(root):
        for fn in fns:
            p = Path(dp) / fn
            st = p.stat()
            snap[str(p.relative_to(root))] = (st.st_size, int(st.st_mtime_ns))
    return snap


def test_adr005_rodin_methods_remain_pure_without_hash_fallback():
    for method in (
        RodinProtocol.generate_query_embedding,
        RodinProtocol.generate_query_vector,
        RodinProtocol.route_retrieval,
        RodinProtocol.review_node_integrity,
    ):
        src = inspect.getsource(method)
        assert "hashlib" not in src and "sha256" not in src.lower()


def test_rodin_hydrates_kernel_memory_read_only_and_retrieves_without_leaks():
    km_dir = ISO_ROOT / "kernel_memory"
    pre = _snapshot_dir(km_dir)

    rodin = RodinProtocol(base_dir=str(ISO_ROOT))
    summary = rodin.hydrate_kernel_memory_manifold(base_dir=str(ISO_ROOT), force=True)

    assert summary["hydrated"] is True
    assert summary["read_only_on_disk"] is True
    assert summary["disk_writes"] == 0
    assert summary["boot_crosspoint_collisions"] == 0
    assert summary["router_v2_plot_points_count"] >= 20
    assert summary["synaptic_edges_count"] >= 12
    assert summary["total_triples_indexed"] >= 100

    res = rodin.align_and_retrieve_kernel_memory(
        "Newton 1704 Opticks 72:1 collimation Optic Chiasm 16-tooth comb Purple Chord OD Enumeratio Cauchy moments",
        top_k=5,
        base_dir=str(ISO_ROOT),
    )
    assert res["status"] == "RODIN_KERNEL_MEMORY_ALIGNED"
    assert res["router_v2"]["candidates_screened_64d"] >= 10
    assert res["router_v2"]["aligned_ssr_confidence"] >= 0.95
    assert res["router_v2"]["ssr_gate_action"] == "PROCEED_TO_OUTPUT"
    assert res["parallel_thinking"]["parallel_thinking_engaged"] is True
    assert res["metacognition"]["ceiling_reached"] == "META_WISDOM"
    assert res["retrieved_triples_count"] >= 1
    assert res["hot_ram_hits_count"] >= 1
    assert res["zero_z1_leaks_verified"] is True
    assert res["zero_boot_xpt_collisions"] is True

    post = _snapshot_dir(km_dir)
    assert pre == post, "hydrate_kernel_memory_manifold must be 100% read-only on disk"


def test_sovereign_cognitive_matrix_integrates_active_rodin_crucis_and_mtcw_stitch():
    rodin = RodinProtocol(base_dir=str(ISO_ROOT))
    matrix = SovereignCognitiveMatrixOrchestrator(rodin_protocol=rodin)

    out = matrix.execute_full_synthesis(
        prompt=(
            "Starfire Protocol Dragon Prompt Celestial Time Frame 3 Baton Rouge 16-cell CIT Braille "
            "EAM CWA 3.0 CRA Simplex TPSL P-SSR UGL Rodin Orchestrator Opticks 1704"
        ),
        simulate_pssr_breach=False,
    )
    assert out["status"] == "SOVEREIGN_COGNITIVE_MATRIX_SYNTHESIS_COMPLETE"
    assert out["mtcw_handoff_stitch"]["byte_length"] == 200
    assert len(out["mtcw_handoff_stitch"]["sha256"]) == 64

    rodin_info = out["itachi_rodin_heimdall_celestial_bridge"]["where_rodin"]
    retrieval = rodin_info["active_kernel_memory_retrieval"]
    assert retrieval is not None
    assert retrieval["hydrated"] is True
    assert retrieval["router_v2"]["aligned_ssr_confidence"] >= 0.95
    assert retrieval["zero_z1_leaks_verified"] is True
    assert retrieval["zero_boot_xpt_collisions"] is True
    assert out["safety_and_epiphany_stack"]["ugl_and_pssr"]["crucis_modality_gate"]["gate"] in (
        "Y789_FORMAL_CRUCIS_SSR_PLAN",
        "NEXUS_PROSE_MOCK_SUN_INTERSECTION",
        "SYSTEM_1_VERY_BLACK_TUNNEL",
    )


def test_alignment_cli_passes_all_7_sweeps_strictly_read_only():
    report = run_systems_awareness_alignment(homebase_dir=ISO_ROOT, strict=False)
    assert report["verified"] is True, f"Alignment problems: {report['problems']}"
    assert report["sweeps_executed"] == 7
    assert report["read_only_disk_check"]["disk_mutations"] == 0
    assert report["read_only_disk_check"]["secret_leak_count"] == 0
    assert report["eam_3x10_eye_lens_matrix"]["all_3_eyes_assigned"] is True
    assert report["eam_3x10_eye_lens_matrix"]["all_10_lenses_assigned"] is True
    for sw in report["sweep_reports"]:
        assert sw["rodin_aligned_ssr"] >= 0.95
        assert sw["rodin_ssr_action"] == "PROCEED_TO_OUTPUT"
        assert sw["rodin_parallel_thinking"] is True
        assert sw["rodin_metacognitive_ceiling"] == "META_WISDOM"
        assert sw["zero_z1_leaks_verified"] is True
        assert sw["zero_boot_xpt_collisions"] is True
        assert sw["delta_e_cycle"] == 0.0


def test_fastapi_rodin_telemetry_and_atlas_search_expose_hydrated_manifold(tmp_path):
    sub = MongoDBPersistentSubstrate(placeholder_root=tmp_path / "mongo")
    cit_eng = PhoenixCelestialGridEngine(substrate=sub, persist_on_init=False)
    tp_eng = NeuralGridThroughputEngine(substrate=sub, persist_on_init=False)
    atlas_eng = BrailleAtlasEngine(substrate=sub, persist_on_init=False)
    seed_mgr = SeedPackageManager(substrate=sub, seed_packages_dir=tmp_path / "seeds")
    rodin_proto = RodinProtocol(base_dir=str(ISO_ROOT))

    prev_ctx = getattr(main_mod.app.state, "land_test_context", None)
    main_mod.app.state.land_test_context = {
        "enabled": True,
        "base_dir": str(ISO_ROOT),
        "substrate": sub,
        "seed_manager": seed_mgr,
        "atlas_engine": atlas_eng,
        "cit_grid_engine": cit_eng,
        "throughput_engine": tp_eng,
        "rodin_protocol": rodin_proto,
    }
    try:
        client = TestClient(main_mod.app)
        r_tel = client.get("/rodin/telemetry")
        assert r_tel.status_code == 200
        j_tel = r_tel.json()
        assert "living_base_blueprint" in j_tel
        assert "kernel_memory_manifold" in j_tel

        r_search = client.get(
            "/atlas/search",
            params={"q": "Opticks 1704 ColorSpaceTime Optic Chiasm Cheshire Thalamus", "top_k": 5},
        )
        assert r_search.status_code == 200
        j_search = r_search.json()
        assert j_search["mrl_64d_768d_nexus_routing"]["candidates_screened_64d"] >= 10
        syn_res = j_search.get("rodin_synaptic_intersection_routing")
        assert syn_res is not None
        assert syn_res["router_v2"]["aligned_ssr_confidence"] >= 0.95
        assert syn_res["zero_z1_leaks_verified"] is True
        assert syn_res["zero_boot_xpt_collisions"] is True
    finally:
        main_mod.app.state.land_test_context = prev_ctx
