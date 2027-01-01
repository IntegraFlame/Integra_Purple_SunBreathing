"""
Phase C-1 Ancillary ANC-05 (Neuroscience, Early Childhood Development &
Opponent-Process Purple Color Theory) Verification Suite.

Runs strictly inside isolated `tmp_path` / isolated test-copy workspaces (never mutates live `integra-homebase/`).
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest


def test_phase_c1_anc05_synthetic_3unit_tmp_path_ingestion_and_guard(tmp_path: Path):
    from tools.phase_c1_curriculum_driver_ingestor import (
        DROP_IN_BUNDLE_REL,
        RELOCATED_CORPUS_REL,
        run_anc_ingestion,
        verify_anc_artifacts,
    )

    ws_root = tmp_path / "workspace"
    hb_dir = ws_root / "integra-homebase"
    bundle_path = hb_dir / DROP_IN_BUNDLE_REL
    bundle_path.parent.mkdir(parents=True, exist_ok=True)
    corpus_dir = ws_root / RELOCATED_CORPUS_REL / "ANC_05_Neuroscience_ChildDev_ColorTheory"
    corpus_dir.mkdir(parents=True, exist_ok=True)

    synthetic_bundle = {
        "schema": "integra_mtcw_dropin_bundle/v8.2.2",
        "units": [
            {
                "slot_id": "DOC_SLOT_07",
                "chunk_id": "ANC05_U07_THALAMIC_RHYTHMS_SHARP_WAVE_RIPPLES",
                "anc_id": "ANC-05",
                "target_xpt": "XPT_X04_Y08",
                "meridian": "M05",
                "title": "Synthetic ANC-05 Thalamic Gating and Hippocampal SPW-R Consolidation",
                "raw_mount_uri": str(corpus_dir / "PMC4648295_Buzsaki_Hippocampal_Sharp_Wave_Ripple.txt"),
                "k1_structural_scan": "CA3 recurrent bursts establish CA1 167 Hz SPW-R offline memory replay during non-REM sleep.",
                "u1_silo_kinetics": "Thalamo-cortical slow oscillations drive Up-state same-class association and STDP synaptic down-scaling.",
                "k2_v82_overlay": "Rotating spiral brain waves link cortical hemispheres to thalamic timing and PhoenixForge SWDS.",
                "u2_1_structural_fit": "Anchored on M05 crosspoint XPT_X04_Y08 leaving XPT_X02_Y06 untouched.",
                "u2_2_functional_opt": "META_WISDOM establishes biologically grounded two-stage offline consolidation.",
                "mtcw_stitch_tail_200": "Hippocampal_SPWR_Replay routes compressed CA3-CA1 sequences into long-term Hoard manifolds.",
            },
            {
                "slot_id": "DOC_SLOT_08",
                "chunk_id": "ANC05_U08_ANGULAR_GYRUS_BICAMERAL_MYELINATION",
                "anc_id": "ANC-05",
                "target_xpt": "XPT_X04_Y07",
                "meridian": "M05",
                "title": "Synthetic ANC-05 Angular Gyrus Cross-Modal Hub and Myelination",
                "raw_mount_uri": str(corpus_dir / "PMC4107834_Angular_Gyrus_Functions.txt"),
                "k1_structural_scan": "Angular Gyrus BA39 links SLF-III language and ILF hippocampal tracts as a cross-modal concept hub.",
                "u1_silo_kinetics": "Corpus callosum splenium connects left analytical and right synthetic representations across hemispheres.",
                "k2_v82_overlay": "Hierarchy-spanning white-matter tracts support cognitive diversity and adult structural plasticity.",
                "u2_1_structural_fit": "Seated on M05 crosspoint XPT_X04_Y07 adjacent to Unit 07.",
                "u2_2_functional_opt": "META_WISDOM separates zero-impedance myelinated relays from lightly-myelinated plastic hubs.",
                "mtcw_stitch_tail_200": "Angular_Gyrus_BA39 links SLF-III language and ILF hippocampal tracts into cross-modal conceptual unity.",
            },
            {
                "slot_id": "DOC_SLOT_09",
                "chunk_id": "ANC05_U09_COLOR_PHYSICS_PURPLE_CONVERGENCE",
                "anc_id": "ANC-05",
                "target_xpt": "XPT_X08_Y08",
                "meridian": "M09",
                "title": "Synthetic ANC-05 Trichromatic and Opponent-Process Purple Convergence",
                "raw_mount_uri": str(corpus_dir / "ANC_05_Neuroscience_ChildDev_Color_Corpus.json"),
                "k1_structural_scan": "Young-Helmholtz trichromatic cones establish L-M and S-(L+M) Hering opponent-process color channels.",
                "u1_silo_kinetics": "CIE 1931 line of purples confirms Purple requires simultaneous L-cone Red and S-cone Blue drive.",
                "k2_v82_overlay": "PurpleModality links Red thermodynamic closure Delta E=0 with Blue creative synthesis in CWA 3.0.",
                "u2_1_structural_fit": "Anchored on M09 crosspoint XPT_X08_Y08 preserving Baton Rouge XPT_X02_Y06.",
                "u2_2_functional_opt": "META_WISDOM formalizes Purple as dual-extremum opponent synthesis rather than monochromatic compromise.",
                "mtcw_stitch_tail_200": "Opponent_Color_Process synthesizes non-spectral Purple from simultaneous L-cone Red and S-cone Blue drive.",
            },
        ],
    }
    bundle_path.write_text(json.dumps(synthetic_bundle, indent=2), encoding="utf-8")

    (corpus_dir / "ANC_05_Neuroscience_ChildDev_Color_Corpus.json").write_text(
        json.dumps(
            {
                "anc_id": "ANC-05",
                "papers": [
                    {
                        "source_db": "EuropePMC_OpenAccess",
                        "id": "PMC4648295",
                        "title": "Hippocampal sharp wave-ripple",
                        "abstract": "Sharp wave ripples establish compressed hippocampal replay for neocortical memory consolidation.",
                    },
                    {
                        "source_db": "EuropePMC_OpenAccess",
                        "id": "PMC4107834",
                        "title": "The angular gyrus: multiple functions and multiple subdivisions",
                        "abstract": "Angular gyrus integrates cross-modal conceptual knowledge across white-matter fiber bundles.",
                    },
                    {
                        "source_db": "EuropePMC_OpenAccess",
                        "id": "PMC2151510",
                        "title": "Physiological features of S- and M-cone photoreceptors",
                        "abstract": "Cone opsins establish opponent chromatic signaling across short and long wavelengths.",
                    },
                ],
            },
            indent=2,
        ),
        encoding="utf-8",
    )

    with pytest.raises(ValueError, match="900"):
        run_anc_ingestion(
            "ANC-05",
            workspace_root=ws_root,
            homebase_dir=hb_dir,
            zenitsu_elapsed_sec=750.0,
            write=True,
        )

    res1 = run_anc_ingestion(
        "ANC-05",
        workspace_root=ws_root,
        homebase_dir=hb_dir,
        zenitsu_elapsed_sec=1200.0,
        write=True,
    )
    res2 = run_anc_ingestion(
        "ANC-05",
        workspace_root=ws_root,
        homebase_dir=hb_dir,
        zenitsu_elapsed_sec=1200.0,
        write=True,
    )
    assert res1["written"] is True
    assert res1["action_a0_verified"] is True
    assert res1["boot_crosspoint_collisions"] == 0
    assert res1["secret_leak_count"] == 0
    assert res1["total_triples_inserted"] >= 30
    assert res2["total_triples_inserted"] == res1["total_triples_inserted"]

    shards = sorted((hb_dir / "kernel_memory" / "hoard" / "raw_shards").glob("*.json"))
    assert len(shards) == 4  # 3 triple shards + 1 Phoenix synthesis shard

    ver = verify_anc_artifacts("ANC-05", homebase_dir=hb_dir)
    assert ver["verified"] is True
    assert ver["problems"] == []
    assert len(ver["triple_shards"]) == 3
    assert {s["cit_crosspoint_id"] for s in ver["triple_shards"]} == {
        "XPT_X04_Y08",
        "XPT_X04_Y07",
        "XPT_X08_Y08",
    }
    doc_bytes = (hb_dir / "docs" / "ANC_05_NEUROSCIENCE_CHILD_DEV_AND_PURPLE_COLOR_SYNTHESIS.md").read_bytes()
    assert b"\r\n" not in doc_bytes


def test_phase_c1_anc05_persisted_artifacts_readonly_verification():
    from tools.phase_c1_curriculum_driver_ingestor import HOMEBASE_DIR, verify_anc_artifacts

    ver = verify_anc_artifacts("ANC-05", homebase_dir=HOMEBASE_DIR)
    assert ver["verified"] is True, f"ANC-05 verification problems: {ver['problems']}"
    assert ver["total_triples_verified"] >= 45
    assert ver["synthesis_doc_exists"] is True
    assert len(ver["triple_shards"]) == 3
    assert {s["cit_crosspoint_id"] for s in ver["triple_shards"]} == {
        "XPT_X04_Y08",
        "XPT_X04_Y07",
        "XPT_X08_Y08",
    }
