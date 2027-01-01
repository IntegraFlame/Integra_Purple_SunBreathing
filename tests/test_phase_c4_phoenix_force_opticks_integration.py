from __future__ import annotations

import hashlib
import json
import shutil
from pathlib import Path

import pytest

from memory.opticks_colorspacetime_upgrades import (
    RESERVED_BOOT_XPT,
    Z1_SOUTH_POLE_Y16_MAX,
    assign_antipodal_or_kintsugi_crosspoint,
    commit_vblank_reverse_fluxion_wal,
    encode_labeled_cit_braille_record,
    evaluate_crucis_modality_gate,
    issue_jean_grey_2man_hmac_signatures,
    verify_multi_observable_axiom_promotion,
    verify_newton_1704_mathematical_benchmarks,
)
from memory.rodin_protocol import RodinProtocol
from tests.test_phase_c3_anc10_canon_lore import _stage_isolated_phase_c1_and_c2_workspace
from tools.phase_c2_anc03_master_white_paper_synthesizer import (
    CANONICAL_BLUEPRINT_BYTES,
    CANONICAL_BLUEPRINT_SHA16,
    HOMEBASE_DIR,
    LIVING_BLUEPRINT_MAP_REL,
)
from tools.phase_c3_anc10_canon_lore_synthesizer import (
    ANC10_DOC_REL,
    ANC10_MANIFEST_REL,
    ANC10_SYNTHESIS_CCID,
    ANC10_UNIT_SPECS,
)
from tools.phase_c4_phoenix_force_opticks_integrator import (
    BRANCH_TREATISE_REL,
    CHESHIRE_DEEP_RESEARCH_CCID,
    OPTICKS_ACTIVE_UNITS,
    OPTICKS_DOC_REL,
    OPTICKS_SEED_MANIFEST_REL,
    OPTICKS_SYNTHESIS_CCID,
    SUPERSEDED_FALSE_INVALID_Z1_RECORDS,
    run_phase_c4_opticks_integration,
    verify_phase_c4_opticks_artifacts,
)


def _stage_isolated_phase_c1_c2_c3_workspace(tmp_path: Path) -> tuple[Path, Path]:
    ws_root, hb_dir = _stage_isolated_phase_c1_and_c2_workspace(tmp_path)
    # Copy ANC-10 prerequisites + BranchNewtonsOpticksTreatise.md
    (hb_dir / ANC10_MANIFEST_REL).parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(HOMEBASE_DIR / ANC10_MANIFEST_REL, hb_dir / ANC10_MANIFEST_REL)
    shutil.copy2(HOMEBASE_DIR / ANC10_DOC_REL, hb_dir / ANC10_DOC_REL)
    shutil.copy2(
        HOMEBASE_DIR / "kernel_memory" / "hoard" / "raw_shards" / f"{ANC10_SYNTHESIS_CCID}.json",
        hb_dir / "kernel_memory" / "hoard" / "raw_shards" / f"{ANC10_SYNTHESIS_CCID}.json",
    )
    for spec in ANC10_UNIT_SPECS:
        shutil.copy2(
            HOMEBASE_DIR / "kernel_memory" / "hoard" / "raw_shards" / f"{spec['ccid']}.json",
            hb_dir / "kernel_memory" / "hoard" / "raw_shards" / f"{spec['ccid']}.json",
        )
    (hb_dir / BRANCH_TREATISE_REL).parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(HOMEBASE_DIR / BRANCH_TREATISE_REL, hb_dir / BRANCH_TREATISE_REL)

    # Set Living Base Blueprint Map to revision 2 (post-ANC-10 pre-Phase-C4 state)
    bmap = json.loads((HOMEBASE_DIR / LIVING_BLUEPRINT_MAP_REL).read_text(encoding="utf-8"))
    bmap["evolution_state"]["map_revision"] = 2
    bmap["evolution_state"]["total_phoenix_updates"] = 1
    bmap["evolution_state"]["last_updated_by"] = "PhoenixForge.PHASE_C3_ANC10_TERMINAL_CANON_SEAL"
    bmap["evolution_state"]["evolution_journal"] = bmap["evolution_state"]["evolution_journal"][:2]
    with open(hb_dir / LIVING_BLUEPRINT_MAP_REL, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(json.dumps(bmap, indent=2, ensure_ascii=False) + "\n")
    return ws_root, hb_dir


def test_newton_1704_and_u22_upgrade_primitives() -> None:
    bm = verify_newton_1704_mathematical_benchmarks()
    assert bm["all_benchmarks_verified"] is True
    assert bm["baton_rouge_v_rot_kmh"] == pytest.approx(1444.642)
    assert abs(bm["thick_mirror_34386_fits_inches"] - 0.25) < 5e-6
    assert bm["stage5_inverse_kepler_error_sec"] < 1e-6

    z1_slot_0 = assign_antipodal_or_kintsugi_crosspoint(0, "SILO_E", z_score_anomaly=3.9, codex_byte=0xCF)
    z1_slot_1 = assign_antipodal_or_kintsugi_crosspoint(1, "SILO_E", z_score_anomaly=3.5, codex_byte=0xCF)
    assert z1_slot_0["crosspoint_id"] == "XPT_X07_Y00"
    assert z1_slot_1["crosspoint_id"] == "XPT_X11_Y00"
    assert z1_slot_0["y16"] < Z1_SOUTH_POLE_Y16_MAX and z1_slot_1["y16"] < Z1_SOUTH_POLE_Y16_MAX
    assert z1_slot_0["zone"] == "Z1_SOUTH_POLE"

    with pytest.raises(PermissionError):
        encode_labeled_cit_braille_record(
            epoch_sec=1798784179,
            codex_byte=0x4F,
            crosspoint_id=RESERVED_BOOT_XPT,
            semantic_text="Forbidden boot overwrite test",
            celestial_partition_key="ROT_183_LUN_785_ORB_357",
        )

    assert evaluate_crucis_modality_gate("Ping", [1.0], 0.3, 40.0)["gate"] == "SYSTEM_1_VERY_BLACK_TUNNEL"
    assert (
        evaluate_crucis_modality_gate("y = a*x^3 + b*x^2 = 0; v_out = sqrt(v_in^2 + v_0^2)", [0.92, 0.99], 0.4, 140.0)["gate"]
        == "Y789_FORMAL_CRUCIS_SSR_PLAN"
    )
    assert (
        verify_multi_observable_axiom_promotion(["single_channel_saccharum_saturni"], 2.0)["promote_to_z5_north_pole"]
        is False
    )

    import zlib

    raw = b'{"opticks":"reverse_fluxion_wal"}'
    comp = zlib.compress(raw, level=9)
    pkt = encode_labeled_cit_braille_record(
        epoch_sec=1798784179,
        codex_byte=0xCF,
        crosspoint_id="XPT_X07_Y00",
        semantic_text="Kintsugi WAL test",
        celestial_partition_key="ROT_183_LUN_785_ORB_357",
    )["cit_braille_16"]
    hm = issue_jean_grey_2man_hmac_signatures("TX_TEST")
    blocked_flight = commit_vblank_reverse_fluxion_wal(
        True, pkt, 1798784179, comp, hashlib.sha256(raw).hexdigest(), 0.99, hm["two_man_verified"]
    )
    assert blocked_flight["committed"] is False
    committed_vblank = commit_vblank_reverse_fluxion_wal(
        False, pkt, 1798784179, comp, hashlib.sha256(raw).hexdigest(), 0.99, hm["two_man_verified"]
    )
    assert committed_vblank["committed"] is True
    assert committed_vblank["psi_hoard_verified"] is True
    assert committed_vblank["immutable_safety_guard"] is True


def test_phase_c4_rejects_sub_900s_zenitsu_study(tmp_path: Path) -> None:
    ws_root, hb_dir = _stage_isolated_phase_c1_c2_c3_workspace(tmp_path)
    with pytest.raises(ValueError, match="900"):
        run_phase_c4_opticks_integration(
            workspace_root=ws_root,
            homebase_dir=hb_dir,
            zenitsu_elapsed_sec=899.5,
            write=False,
        )


def test_phase_c4_isolated_write_verify_intersections_z1_and_cheshire(tmp_path: Path) -> None:
    ws_root, hb_dir = _stage_isolated_phase_c1_c2_c3_workspace(tmp_path)
    res = run_phase_c4_opticks_integration(
        workspace_root=ws_root,
        homebase_dir=hb_dir,
        zenitsu_elapsed_sec=1040.0,
        write=True,
    )
    assert res["status"] == "PHASE_C4_PHOENIX_FORCE_OPTICKS_COMPLETE"
    assert res["boot_crosspoint_collisions"] == 0
    assert res["secret_leak_count"] == 0
    assert res["blueprint_triad_untouched_verified"] is True
    assert res["active_units_committed"] == 5
    assert res["tetris_chunks_mapped"] == 19
    assert res["rodin_synaptic_intersections_wired"] == 12
    assert res["all_intersections_parallel_meta_wisdom"] is True
    assert res["z1_superseded_false_invalid_shunted"] == 6
    assert res["opticks_unit_triples_inserted"] >= 75
    assert res["cheshire_deep_research_triples_inserted"] >= 20
    assert res["cheshire_post_phoenix_deep_research"]["executed_post_flight_and_land"] is True
    assert res["cheshire_post_phoenix_deep_research"]["dream_material_delivered_to_phoenix"] is True
    assert res["heimdall_3_1_surveillance"]["z1_kintsugi_isolation_verified"] is True
    assert res["heimdall_3_1_surveillance"]["max_chunk_axial_stress_mpa"] <= 144.0
    assert res["living_blueprint_evolution"]["map_revision_pre"] == 2
    assert res["living_blueprint_evolution"]["map_revision_post"] == 3
    assert len(res["handoff_stitch_200"].encode("ascii")) == 200

    ver = verify_phase_c4_opticks_artifacts(workspace_root=ws_root, homebase_dir=hb_dir)
    assert ver["verified"] is True, ver["problems"]
    assert ver["z1_cold_vault_records_verified"] == 6
    assert ver["rodin_synaptic_intersections_verified"] == 12
    assert ver["living_blueprint_map_revision"] == 3

    rodin = RodinProtocol(base_dir=str(hb_dir))
    assert rodin.get_living_base_blueprint_summary()["map_revision"] == 3


def test_persisted_live_phase_c4_opticks_artifacts_readonly() -> None:
    ws_root = HOMEBASE_DIR.parent
    ver = verify_phase_c4_opticks_artifacts(workspace_root=ws_root, homebase_dir=HOMEBASE_DIR)
    assert ver["verified"] is True, ver["problems"]
    assert ver["blueprint_triad_untouched"] is True
    assert ver["living_blueprint_map_revision"] >= 3

    master_bp = (HOMEBASE_DIR / "docs" / "MASTER_ARCHITECTURE_BLUEPRINT.md").read_bytes()
    assert len(master_bp) == CANONICAL_BLUEPRINT_BYTES
    assert hashlib.sha256(master_bp).hexdigest()[:16] == CANONICAL_BLUEPRINT_SHA16
    assert (HOMEBASE_DIR / OPTICKS_SEED_MANIFEST_REL).is_file()
    assert (HOMEBASE_DIR / OPTICKS_DOC_REL).is_file()
    assert (HOMEBASE_DIR / "kernel_memory" / "hoard" / "raw_shards" / f"{OPTICKS_SYNTHESIS_CCID}.json").is_file()
    assert (HOMEBASE_DIR / "kernel_memory" / "hoard" / "raw_shards" / f"{CHESHIRE_DEEP_RESEARCH_CCID}.json").is_file()
    for spec in OPTICKS_ACTIVE_UNITS:
        assert (HOMEBASE_DIR / "kernel_memory" / "hoard" / "raw_shards" / f"{spec['ccid']}.json").is_file()
    for zspec in SUPERSEDED_FALSE_INVALID_Z1_RECORDS:
        assert (HOMEBASE_DIR / "kernel_memory" / "hoard" / "cold_vault_z1" / f"{zspec['ccid']}.json").is_file()
