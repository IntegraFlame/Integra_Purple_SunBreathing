from __future__ import annotations

import json
import shutil
from pathlib import Path

import pytest

from evolution.phoenix_forge import PhoenixForge
from memory.rodin_protocol import RodinProtocol
from tools.phase_c1_curriculum_driver_ingestor import ANC_CONFIGS as PHASE_C1_ANC_CONFIGS
from tools.phase_c2_anc03_master_white_paper_synthesizer import (
    ANC00_MANIFEST_REL,
    ANC03_SYNTHESIS_CCID,
    ANC03_TRIPLES_CCID,
    CANONICAL_BLUEPRINT_BYTES,
    CANONICAL_BLUEPRINT_SHA16,
    HOMEBASE_DIR,
    LEXICON_MANIFEST_REL,
    LIVING_BLUEPRINT_MAP_REL,
    WHITE_PAPER_DOC_REL,
    run_anc03_synthesis,
    verify_anc03_artifacts,
)


def _stage_isolated_phase_c1_workspace(tmp_path: Path) -> tuple[Path, Path]:
    """Stages a minimal, exact Phase C-1 completed workspace inside tmp_path without touching live files."""
    ws_root = tmp_path / "ws"
    hb_dir = ws_root / "integra-homebase"
    (hb_dir / "docs").mkdir(parents=True, exist_ok=True)
    (hb_dir / "kernel_memory" / "drop_in" / "foundational_curriculum_anc00_09").mkdir(parents=True, exist_ok=True)
    (hb_dir / "kernel_memory" / "hoard" / "raw_shards").mkdir(parents=True, exist_ok=True)
    (hb_dir / "kernel_memory" / "hoard" / "lexicon").mkdir(parents=True, exist_ok=True)
    (hb_dir / "config").mkdir(parents=True, exist_ok=True)

    # Copy Starfire identity config for Action A-0 driver execution
    shutil.copy2(
        HOMEBASE_DIR / "config" / "integra_identity_matrix.json",
        hb_dir / "config" / "integra_identity_matrix.json",
    )

    # Copy pinned v.9.9.1 Blueprint (read-only check)
    shutil.copy2(
        HOMEBASE_DIR / "docs" / "MASTER_ARCHITECTURE_BLUEPRINT.md",
        hb_dir / "docs" / "MASTER_ARCHITECTURE_BLUEPRINT.md",
    )
    shutil.copy2(
        HOMEBASE_DIR / "docs" / "v.9.9.1Integra Master Architecture Blueprint.md",
        hb_dir / "docs" / "v.9.9.1Integra Master Architecture Blueprint.md",
    )

    # Copy ANC-00 manifest, Lexicon manifest, and Phase C-1 docs & shards
    shutil.copy2(HOMEBASE_DIR / ANC00_MANIFEST_REL, hb_dir / ANC00_MANIFEST_REL)
    shutil.copy2(HOMEBASE_DIR / LEXICON_MANIFEST_REL, hb_dir / LEXICON_MANIFEST_REL)
    for doc_name in (
        "ANC_00_MASTER_CURRICULUM_TAXONOMY_AND_COMPETENCY_MANIFEST.md",
        "ANC_01_HISTORICAL_CONVERSATION_MIGRATION_AND_LINEAGE_SYNTHESIS.md",
    ):
        shutil.copy2(HOMEBASE_DIR / "docs" / doc_name, hb_dir / "docs" / doc_name)

    src_shards = HOMEBASE_DIR / "kernel_memory" / "hoard" / "raw_shards"
    dst_shards = hb_dir / "kernel_memory" / "hoard" / "raw_shards"
    for cfg in PHASE_C1_ANC_CONFIGS.values():
        shutil.copy2(HOMEBASE_DIR / cfg["doc_rel"], hb_dir / cfg["doc_rel"])
        shutil.copy2(src_shards / f"{cfg['synthesis_ccid']}.json", dst_shards / f"{cfg['synthesis_ccid']}.json")
        for uccid in cfg["unit_ccids"].values():
            shutil.copy2(src_shards / f"{uccid}.json", dst_shards / f"{uccid}.json")

    return ws_root, hb_dir


def test_anc03_rejects_sub_900s_zenitsu_study(tmp_path: Path) -> None:
    ws_root, hb_dir = _stage_isolated_phase_c1_workspace(tmp_path)
    with pytest.raises(ValueError, match="900"):
        run_anc03_synthesis(
            workspace_root=ws_root,
            homebase_dir=hb_dir,
            zenitsu_elapsed_sec=899.5,
            write=False,
        )


def test_anc03_isolated_write_verify_and_rodin_phoenix_living_blueprint_evolution(tmp_path: Path) -> None:
    # 1. Empty tmp_path graceful fallback: neither RodinProtocol nor PhoenixForge writes stray files
    empty_hb = tmp_path / "empty_hb"
    rodin_empty = RodinProtocol(base_dir=str(empty_hb))
    assert rodin_empty.get_living_base_blueprint_summary()["loaded"] is False
    assert rodin_empty.status()["living_base_blueprint"]["loaded"] is False

    phoenix_empty = PhoenixForge(base_dir=str(empty_hb))
    assert phoenix_empty.get_living_base_blueprint_summary()["loaded"] is False
    no_op = phoenix_empty.update_living_base_blueprint_map(
        event_type="UNIT_TEST",
        summary="Should skip cleanly when map is absent.",
    )
    assert no_op["updated"] is False
    assert not (empty_hb / LIVING_BLUEPRINT_MAP_REL).exists()

    # 2. Isolated full ANC-03 write + verify
    ws_root, hb_dir = _stage_isolated_phase_c1_workspace(tmp_path)
    res = run_anc03_synthesis(
        workspace_root=ws_root,
        homebase_dir=hb_dir,
        zenitsu_elapsed_sec=1133.217,
        write=True,
    )
    assert res["status"] == "PHASE_C2_ANC03_SYNTHESIS_COMPLETE"
    assert res["boot_crosspoint_collisions"] == 0
    assert res["secret_leak_count"] == 0
    assert res["blueprint_triad_untouched_verified"] is True
    assert res["action_a0_verified"] is True
    assert res["starfire_kl_divergence"] <= 0.15
    assert res["action_a0_cra_score"] == pytest.approx(1.5312, rel=1e-3)
    assert res["phase_c1_triples_consolidated"] == 421
    assert res["anc03_triples_inserted"] >= 25
    assert res["cumulative_curriculum_triples"] >= 446

    ver = verify_anc03_artifacts(workspace_root=ws_root, homebase_dir=hb_dir)
    assert ver["verified"] is True, ver["problems"]
    assert ver["rodin_blueprint_loaded"] is True
    assert ver["phoenix_blueprint_loaded"] is True
    assert ver["map_revision"] == 1

    # 3. Verify RodinProtocol initialization & PhoenixForge iterative atomic evolution
    rodin_iso = RodinProtocol(base_dir=str(hb_dir))
    r_sum_1 = rodin_iso.get_living_base_blueprint_summary()
    assert r_sum_1["loaded"] is True
    assert r_sum_1["map_revision"] == 1
    assert r_sum_1["layers_mapped"] == 8
    assert r_sum_1["meridians_mapped"] == 12
    assert r_sum_1["reserved_boot_xpt"] == "XPT_X02_Y06"

    phoenix_iso = PhoenixForge(base_dir=str(hb_dir))
    assert phoenix_iso.get_living_base_blueprint_summary()["map_revision"] == 1

    upd = phoenix_iso.update_living_base_blueprint_map(
        event_type="SIESTA_ITERATIVE_EVOLUTION_TEST",
        summary="Iteratively evolved Living Base Blueprint Map in isolated tmp_path.",
        metrics={"delta_e_cycle": 0.0, "test_nodes": 4},
    )
    assert upd["updated"] is True
    assert upd["map_revision"] == 2
    assert upd["total_phoenix_updates"] == 1

    map_bytes = (hb_dir / LIVING_BLUEPRINT_MAP_REL).read_bytes()
    assert b"\r\n" not in map_bytes  # Pure LF preserved on Windows
    parsed_map = json.loads(map_bytes.decode("utf-8"))
    assert parsed_map["evolution_state"]["map_revision"] == 2
    assert parsed_map["evolution_state"]["evolution_journal"][-1]["event_type"] == "SIESTA_ITERATIVE_EVOLUTION_TEST"

    # Refresh RodinProtocol and confirm it observes revision 2
    rodin_iso.initialize_living_base_blueprint_map(base_dir=str(hb_dir))
    assert rodin_iso.get_living_base_blueprint_summary()["map_revision"] == 2


def test_persisted_live_anc03_artifacts_and_blueprint_triad_readonly() -> None:
    ws_root = HOMEBASE_DIR.parent
    ver = verify_anc03_artifacts(workspace_root=ws_root, homebase_dir=HOMEBASE_DIR)
    assert ver["verified"] is True, ver["problems"]
    assert ver["blueprint_triad_untouched"] is True

    master_bp = (HOMEBASE_DIR / "docs" / "MASTER_ARCHITECTURE_BLUEPRINT.md").read_bytes()
    assert len(master_bp) == CANONICAL_BLUEPRINT_BYTES
    import hashlib

    assert hashlib.sha256(master_bp).hexdigest()[:16] == CANONICAL_BLUEPRINT_SHA16
    assert (HOMEBASE_DIR / LIVING_BLUEPRINT_MAP_REL).is_file()
    assert (HOMEBASE_DIR / WHITE_PAPER_DOC_REL).is_file()
    assert (HOMEBASE_DIR / "kernel_memory" / "hoard" / "raw_shards" / f"{ANC03_TRIPLES_CCID}.json").is_file()
    assert (HOMEBASE_DIR / "kernel_memory" / "hoard" / "raw_shards" / f"{ANC03_SYNTHESIS_CCID}.json").is_file()
