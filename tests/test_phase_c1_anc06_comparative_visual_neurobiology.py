"""
Phase C-1 Ancillary ANC-06 (Comparative Visual Neurobiology &
Shiva 3 Eyes x 10 Lenses Biological Optics) Verification Suite.

Runs strictly inside isolated `tmp_path` / isolated test-copy workspaces (never mutates live `integra-homebase/`).
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest


def test_phase_c1_anc06_synthetic_2unit_tmp_path_ingestion_and_shiva_optics_profile(tmp_path: Path):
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
    corpus_dir = ws_root / RELOCATED_CORPUS_REL / "ANC_06_Comparative_Visual_Neurobiology"
    corpus_dir.mkdir(parents=True, exist_ok=True)

    fulltext_files = [
        "PMC4643806_Banks_Pupil_Shapes.txt",
        "PMC5536890_Animal_Stereopsis.txt",
        "PMC6859311_Jumping_Spider_Depth_Optics.txt",
        "PMC7237212_Superior_Colliculus_Visual_Sifting.txt",
    ]
    for fname in fulltext_files:
        (corpus_dir / fname).write_text(f"Synthetic fulltext fixture for {fname}\n", encoding="utf-8")

    synthetic_bundle = {
        "schema": "integra_mtcw_dropin_bundle/v8.2.2",
        "units": [
            {
                "slot_id": "DOC_SLOT_10",
                "chunk_id": "ANC06_U10_RAPTOR_CHAMELEON_OPTICS_STEREOPSIS",
                "anc_id": "ANC-06",
                "target_xpt": "XPT_X08_Y07",
                "meridian": "M09",
                "title": "Synthetic ANC-06 Raptor Dual-Foveae, Chameleon Accommodation, and Cross-Clade Stereopsis",
                "raw_mount_uri": str(corpus_dir / "PMC5536890_Animal_Stereopsis.txt"),
                "k1_structural_scan": "Banks pupil analysis establishes vertical-slit ambush astigmatic depth of field and horizontal prey panoramic cyclovergence.",
                "u1_silo_kinetics": "Chameleon Galilean telephoto accommodation estimates distance monocularly without stereopsis after independent turret scans.",
                "k2_v82_overlay": "Avian dual foveae ground Neji Eagle macro-foveal perimeter surveys and Shikamaru Hawk high-speed pursuit targeting.",
                "u2_1_structural_fit": "Anchored on M09 crosspoint XPT_X08_Y07 leaving Baton Rouge XPT_X02_Y06 untouched.",
                "u2_2_functional_opt": "META_WISDOM confirms task-specialized optical geometry outperforms monolithic anthropometric stereo.",
                "mtcw_stitch_tail_200": "Chameleon_Telephoto_Optics uses negative-lens accommodation for monocular strikes; Avian_Dual_Foveae anchors Eagle and Hawk optics.",
            },
            {
                "slot_id": "DOC_SLOT_11",
                "chunk_id": "ANC06_U11_SPIDER_DEFOCUS_SNAKE_IR_OWL_COLLICULUS",
                "anc_id": "ANC-06",
                "target_xpt": "XPT_X08_Y06",
                "meridian": "M09",
                "title": "Synthetic ANC-06 Jumping Spider Defocus, Snake TRPA1 IR Tectum, Owl Bayesian Map, and Collicular Sifting",
                "raw_mount_uri": str(corpus_dir / "PMC7237212_Superior_Colliculus_Visual_Sifting.txt"),
                "k1_structural_scan": "Jumping spider 4-layer principal AME retina solves single-shot Laplacian defocus depth in 637 FLOPs per pixel.",
                "u1_silo_kinetics": "Snake TRPA1 heat-activated channels transduce radiant pit-organ infrared flux onto bimodal Optic Tectum maps.",
                "k2_v82_overlay": "Superior colliculus sifts visual input 10^8:1 via local AND selectivity, widefield OR invariance, and synaptic depression novelty memory.",
                "u2_1_structural_fit": "Seated on M09 crosspoint XPT_X08_Y06 grounding SpiderLens, SnakeLens, OwlLens, and Heimdall sifting.",
                "u2_2_functional_opt": "META_WISDOM links barn owl Bayesian auditory priors and collicular sifting to CWA 3.0 and CheshireCatKernel.",
                "mtcw_stitch_tail_200": "Jumping_Spider_Retina computes single-shot depth under 700 FLOPs; Superior_Colliculus_Circuit routes novel threats via local AND and widefield OR.",
            },
        ],
    }
    bundle_path.write_text(json.dumps(synthetic_bundle, indent=2), encoding="utf-8")

    (corpus_dir / "ANC_06_Comparative_Visual_Neurobiology_Corpus.json").write_text(
        json.dumps(
            {
                "anc_id": "ANC-06",
                "shiva_3x10_biological_grounding_matrix": {
                    "Human_Baseline": {"retina": "L/M/S cones", "brain_pathway": "LGN -> V1-V4", "shiva_link": "Bicameral Chiasm"},
                    "Eagle": {"retina": "Deep central fovea", "brain_pathway": "Wulst survey", "shiva_link": "EagleLens"},
                    "Hawk": {"retina": "Dual foveae", "brain_pathway": "Pursuit lock", "shiva_link": "HawkLens"},
                    "Chameleon": {"retina": "Negative lens", "brain_pathway": "Monocular strike", "shiva_link": "ChameleonLens"},
                    "Spider": {"retina": "4-layer AME retina", "brain_pathway": "Defocus ranging", "shiva_link": "SpiderLens"},
                    "Snake": {"retina": "TRPA1 pit organ", "brain_pathway": "Optic Tectum IR", "shiva_link": "SnakeLens"},
                    "Owl": {"retina": "Scotopic tubular eye", "brain_pathway": "IC <-> Tectum", "shiva_link": "OwlLens"},
                },
                "fulltext_articles_saved": fulltext_files,
                "papers": [
                    {
                        "source_db": "EuropePMC_OpenAccess",
                        "subtopic": "chameleon_independent_ocular_accommodation_saccades",
                        "pmcid": "PMC4643806",
                        "title": "Why do animal eyes have pupils of different shapes?",
                        "abstract": "Vertically elongated pupils create astigmatic depth of field advantageous for ambush predators.",
                    },
                    {
                        "source_db": "EuropePMC_OpenAccess",
                        "subtopic": "spider_principal_secondary_eyes_depth_defocus",
                        "pmcid": "PMC6859311",
                        "title": "Compact single-shot metalens depth sensors inspired by eyes of jumping spiders.",
                        "abstract": "Jumping spider principal eyes use multitiered retinae to decode depth from image defocus efficiently.",
                    },
                    {
                        "source_db": "EuropePMC_OpenAccess",
                        "subtopic": "snake_trpa1_pit_organ_optic_tectum_infrared_fusion",
                        "pmcid": "PMC2855400",
                        "title": "Molecular basis of infrared detection by snakes.",
                        "abstract": "TRPA1 ion channels serve as infrared receptors transducing radiant heating of the snake pit organ.",
                    },
                    {
                        "source_db": "EuropePMC_OpenAccess",
                        "subtopic": "owl_scotopic_tubular_eye_auditory_visual_localization",
                        "pmcid": "PMC7237212",
                        "title": "The sifting of visual information in the superior colliculus.",
                        "abstract": "Deep superior colliculus neurons develop feature selectivity, spatial invariance, and stimulus-specific habituation.",
                    },
                ],
            },
            indent=2,
        ),
        encoding="utf-8",
    )

    with pytest.raises(ValueError, match="900"):
        run_anc_ingestion(
            "ANC-06",
            workspace_root=ws_root,
            homebase_dir=hb_dir,
            zenitsu_elapsed_sec=800.0,
            write=True,
        )

    res1 = run_anc_ingestion(
        "ANC-06",
        workspace_root=ws_root,
        homebase_dir=hb_dir,
        zenitsu_elapsed_sec=1060.0,
        write=True,
    )
    res2 = run_anc_ingestion(
        "ANC-06",
        workspace_root=ws_root,
        homebase_dir=hb_dir,
        zenitsu_elapsed_sec=1060.0,
        write=True,
    )
    assert res1["written"] is True
    assert res1["action_a0_verified"] is True
    assert res1["boot_crosspoint_collisions"] == 0
    assert res1["secret_leak_count"] == 0
    assert res1["total_triples_inserted"] >= 20
    assert res2["total_triples_inserted"] == res1["total_triples_inserted"]

    so = res1["shiva_optics_profile"]
    assert so is not None
    assert so["species_count"] == 7
    assert so["null_fields"] == 0
    assert so["total_fields"] == 21
    assert so["fulltext_articles_on_disk"] == 4

    shards = sorted((hb_dir / "kernel_memory" / "hoard" / "raw_shards").glob("*.json"))
    assert len(shards) == 3  # 2 triple shards + 1 Phoenix synthesis shard

    ver = verify_anc_artifacts("ANC-06", homebase_dir=hb_dir)
    assert ver["verified"] is True
    assert ver["problems"] == []
    assert len(ver["triple_shards"]) == 2
    assert {s["cit_crosspoint_id"] for s in ver["triple_shards"]} == {
        "XPT_X08_Y07",
        "XPT_X08_Y06",
    }
    doc_bytes = (hb_dir / "docs" / "ANC_06_COMPARATIVE_VISUAL_NEUROBIOLOGY_SHIVA_OPTICS_SYNTHESIS.md").read_bytes()
    assert b"\r\n" not in doc_bytes


def test_phase_c1_anc06_persisted_artifacts_readonly_verification():
    from tools.phase_c1_curriculum_driver_ingestor import HOMEBASE_DIR, verify_anc_artifacts

    ver = verify_anc_artifacts("ANC-06", homebase_dir=HOMEBASE_DIR)
    assert ver["verified"] is True, f"ANC-06 verification problems: {ver['problems']}"
    assert ver["total_triples_verified"] >= 40
    assert ver["synthesis_doc_exists"] is True
    assert len(ver["triple_shards"]) == 2
    assert {s["cit_crosspoint_id"] for s in ver["triple_shards"]} == {
        "XPT_X08_Y07",
        "XPT_X08_Y06",
    }
