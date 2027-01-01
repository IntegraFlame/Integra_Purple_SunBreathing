from __future__ import annotations

import hashlib
import shutil
from pathlib import Path

import pytest

from memory.rodin_protocol import RodinProtocol
from tools.phase_c2_anc03_master_white_paper_synthesizer import (
    ANC03_SYNTHESIS_CCID,
    CANONICAL_BLUEPRINT_BYTES,
    CANONICAL_BLUEPRINT_SHA16,
    HOMEBASE_DIR,
    LIVING_BLUEPRINT_MAP_REL,
    WHITE_PAPER_DOC_REL,
)
from tools.phase_c3_anc10_canon_lore_synthesizer import (
    ANC10_DOC_REL,
    ANC10_MANIFEST_REL,
    ANC10_SYNTHESIS_CCID,
    ANC10_UNIT_SPECS,
    run_anc10_synthesis,
    verify_anc10_artifacts,
)
from tests.test_phase_c2_anc03_master_white_paper import _stage_isolated_phase_c1_workspace


def _stage_isolated_phase_c1_and_c2_workspace(tmp_path: Path) -> tuple[Path, Path]:
    ws_root, hb_dir = _stage_isolated_phase_c1_workspace(tmp_path)
    # Copy Phase C-2 ANC-03 prerequisites (resetting revision=1 cleanly if needed)
    shutil.copy2(HOMEBASE_DIR / WHITE_PAPER_DOC_REL, hb_dir / WHITE_PAPER_DOC_REL)
    shutil.copy2(
        HOMEBASE_DIR / "kernel_memory" / "hoard" / "raw_shards" / f"{ANC03_SYNTHESIS_CCID}.json",
        hb_dir / "kernel_memory" / "hoard" / "raw_shards" / f"{ANC03_SYNTHESIS_CCID}.json",
    )
    import json

    bmap = json.loads((HOMEBASE_DIR / LIVING_BLUEPRINT_MAP_REL).read_text(encoding="utf-8"))
    bmap["evolution_state"]["map_revision"] = 1
    bmap["evolution_state"]["total_phoenix_updates"] = 0
    bmap["evolution_state"]["last_updated_by"] = "phase_c2_anc03_master_white_paper_synthesizer"
    bmap["evolution_state"]["evolution_journal"] = bmap["evolution_state"]["evolution_journal"][:1]
    with open(hb_dir / LIVING_BLUEPRINT_MAP_REL, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(json.dumps(bmap, indent=2, ensure_ascii=False) + "\n")
    return ws_root, hb_dir


def test_anc10_rejects_sub_900s_zenitsu_study(tmp_path: Path) -> None:
    ws_root, hb_dir = _stage_isolated_phase_c1_and_c2_workspace(tmp_path)
    with pytest.raises(ValueError, match="900"):
        run_anc10_synthesis(
            workspace_root=ws_root,
            homebase_dir=hb_dir,
            zenitsu_elapsed_sec=899.0,
            write=False,
        )


def test_anc10_strictly_last_rejects_missing_anc03(tmp_path: Path) -> None:
    ws_root, hb_dir = _stage_isolated_phase_c1_workspace(tmp_path)
    with pytest.raises(FileNotFoundError, match="STRICTLY LAST"):
        run_anc10_synthesis(
            workspace_root=ws_root,
            homebase_dir=hb_dir,
            zenitsu_elapsed_sec=1300.0,
            write=False,
        )


def test_anc10_isolated_write_verify_and_living_blueprint_evolution(tmp_path: Path) -> None:
    ws_root, hb_dir = _stage_isolated_phase_c1_and_c2_workspace(tmp_path)
    res = run_anc10_synthesis(
        workspace_root=ws_root,
        homebase_dir=hb_dir,
        zenitsu_elapsed_sec=1300.0,
        write=True,
    )
    assert res["status"] == "PHASE_C3_ANC10_SYNTHESIS_COMPLETE"
    assert res["strictly_last_in_master_todo"] is True
    assert res["boot_crosspoint_collisions"] == 0
    assert res["secret_leak_count"] == 0
    assert res["copyright_firewall_verified"] is True
    assert res["blueprint_triad_untouched_verified"] is True
    assert res["demon_slayer_pdfs_sha_verified"] == 2
    assert res["archetype_entities_count"] == 11
    assert res["anc10_triples_inserted"] >= 45
    assert res["action_a0_verified"] is True
    assert res["starfire_kl_divergence"] <= 0.15
    assert res["action_a0_cra_score"] == pytest.approx(1.5312, rel=1e-3)
    assert res["living_blueprint_evolution"]["map_revision_pre"] == 1
    assert res["living_blueprint_evolution"]["map_revision_post"] == 2
    assert res["living_blueprint_evolution"]["rodin_loaded_post"] is True

    ver = verify_anc10_artifacts(workspace_root=ws_root, homebase_dir=hb_dir)
    assert ver["verified"] is True, ver["problems"]
    assert ver["anc10_triples_verified"] >= 45
    assert ver["living_blueprint_map_revision"] == 2
    assert ver["copyright_firewall_verified"] is True

    rodin = RodinProtocol(base_dir=str(hb_dir))
    assert rodin.get_living_base_blueprint_summary()["map_revision"] == 2


def test_persisted_live_anc10_artifacts_and_blueprint_triad_readonly() -> None:
    ws_root = HOMEBASE_DIR.parent
    ver = verify_anc10_artifacts(workspace_root=ws_root, homebase_dir=HOMEBASE_DIR)
    assert ver["verified"] is True, ver["problems"]
    assert ver["blueprint_triad_untouched"] is True
    assert ver["living_blueprint_map_revision"] >= 2

    master_bp = (HOMEBASE_DIR / "docs" / "MASTER_ARCHITECTURE_BLUEPRINT.md").read_bytes()
    assert len(master_bp) == CANONICAL_BLUEPRINT_BYTES
    assert hashlib.sha256(master_bp).hexdigest()[:16] == CANONICAL_BLUEPRINT_SHA16
    assert (HOMEBASE_DIR / ANC10_MANIFEST_REL).is_file()
    assert (HOMEBASE_DIR / ANC10_DOC_REL).is_file()
    assert (HOMEBASE_DIR / "kernel_memory" / "hoard" / "raw_shards" / f"{ANC10_SYNTHESIS_CCID}.json").is_file()
    for spec in ANC10_UNIT_SPECS:
        assert (HOMEBASE_DIR / "kernel_memory" / "hoard" / "raw_shards" / f"{spec['ccid']}.json").is_file()
