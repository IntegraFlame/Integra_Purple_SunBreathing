"""
Phase C-1 Ancillary ANC-07 (English Reading Pedagogy, Orthography, Grammar,
Literary Elements & Metrical Poetics) Verification Suite.

Runs strictly inside isolated `tmp_path` / isolated test-copy workspaces (never mutates live `integra-homebase/`).
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest


def test_phase_c1_anc07_synthetic_2unit_tmp_path_ingestion_and_pedagogy_poetics_profile(tmp_path: Path):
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
    corpus_dir = ws_root / RELOCATED_CORPUS_REL / "ANC_07_English_Pedagogy_Grammar_Poetics"
    corpus_dir.mkdir(parents=True, exist_ok=True)

    synthetic_bundle = {
        "schema": "integra_mtcw_dropin_bundle/v8.2.2",
        "units": [
            {
                "slot_id": "DOC_SLOT_12",
                "chunk_id": "ANC07_U12_ENGLISH_PEDAGOGY_ORTHOGRAPHY_SYNTAX",
                "anc_id": "ANC-07",
                "target_xpt": "XPT_X06_Y08",
                "meridian": "M07",
                "title": "Synthetic ANC-07 Progressive L-to-R English Reading Pedagogy, Orthography, and Syntax",
                "raw_mount_uri": str(corpus_dir / "ANC_07_English_Pedagogy_Grammar_Poetics_Corpus.json"),
                "k1_structural_scan": "Orthographic depth and grain size theory establish dual phoneme and morpheme decoding across English literacy.",
                "u1_silo_kinetics": "Progressive Elementary, EL Bridge, and Adult Academic tiers structure clause subordination and punctuation precision.",
                "k2_v82_overlay": "Lexicon Project Branch-A indexes hierarchical syntactic boundaries and 200-char SHA-256 MTCW stitches.",
                "u2_1_structural_fit": "Anchored on M07 Epistemology crosspoint XPT_X06_Y08 leaving Baton Rouge XPT_X02_Y06 untouched.",
                "u2_2_functional_opt": "META_WISDOM establishes deterministic multi-tier lexical indexing for Y789 parsing.",
                "mtcw_stitch_tail_200": "English_Orthography_Engine maps grapheme-phoneme decoding across Elementary EL and Adult tiers into Lexicon_Project.",
            },
            {
                "slot_id": "DOC_SLOT_13",
                "chunk_id": "ANC07_U13_LITERARY_ELEMENTS_METRICAL_POETICS",
                "anc_id": "ANC-07",
                "target_xpt": "XPT_X06_Y07",
                "meridian": "M07",
                "title": "Synthetic ANC-07 Literary Elements Taxonomy, Metrical Tree Prosody, and Poetics",
                "raw_mount_uri": str(corpus_dir / "PMC3813894_Rhythmic_Cognition_Meter.txt"),
                "k1_structural_scan": "Fitch distinguishes isochronous pulse extraction from headed hierarchical metrical trees in time.",
                "u1_silo_kinetics": "Regular meter and end-rhyme elevate cognitive fluency while 150,000 European poems prove semantic-metrical inertia.",
                "k2_v82_overlay": "Starfire Six-Point Star links formal prosodic structure with Auteur, King, and Prophet expressive depth.",
                "u2_1_structural_fit": "Seated on M07 crosspoint XPT_X06_Y07 bridging syntax to classical poetics.",
                "u2_2_functional_opt": "META_WISDOM confirms metrical prosody as error-correcting temporal compression for symbolic memory.",
                "mtcw_stitch_tail_200": "Metrical_Prosody_Tree governs hierarchical rhythmic prominence; Starfire_Auteur_Vector fuses syntax with expressive cadence.",
            },
        ],
    }
    bundle_path.write_text(json.dumps(synthetic_bundle, indent=2), encoding="utf-8")

    (corpus_dir / "ANC_07_English_Pedagogy_Grammar_Poetics_Corpus.json").write_text(
        json.dumps(
            {
                "anc_id": "ANC-07",
                "pedagogy_and_poetics_taxonomy": {
                    "orthography_and_pedagogy_tiers": {
                        "Tier_1_Elementary_Foundational": [
                            "left-to-right grapheme-phoneme decoding",
                            "phonological awareness",
                            "syllable morphology",
                            "terminal punctuation (. ? !)",
                            "SVO clause foundations",
                        ],
                        "Tier_2_English_Learner_EL_Bridge": [
                            "orthographic depth navigation",
                            "tense-aspect-modality alignment",
                            "idiomatic & prepositional semantics",
                            "clause subordination & cohesion",
                        ],
                        "Tier_3_Adult_Academic_Rhetoric": [
                            "hypotactic/paratactic cadence",
                            "semicolon/em-dash/colon precision",
                            "argumentative synthesis",
                            "pragmatic register & precision",
                        ],
                    },
                    "literary_elements_matrix": [
                        "archetype",
                        "irony (dramatic/situational/verbal)",
                        "paradox",
                        "chiasmus",
                        "anagnorisis",
                        "peripeteia",
                        "motif",
                        "allegory",
                        "metonymy/synecdoche",
                        "foil",
                        "in_medias_res",
                    ],
                    "poetic_forms_and_prosody": {
                        "meters": ["iambic pentameter", "dactylic hexameter (Homeric)", "trochaic", "anapestic", "spondaic"],
                        "forms": [
                            "Homeric epic",
                            "Shakespearean & Petrarchan sonnet",
                            "villanelle",
                            "sestina",
                            "ghazal",
                            "haiku/tanka",
                            "ode",
                            "elegy",
                            "blank verse",
                            "free verse",
                        ],
                        "starfire_6pt_star_link": "Auteur x King x Prophet",
                    },
                },
                "papers": [
                    {
                        "source_db": "EuropePMC_OpenAccess",
                        "subtopic": "english_reading_pedagogy_ltr_orthography_el_adult",
                        "pmcid": "PMC6328448",
                        "title": "Cracking the Code: Orthographic Transparency and Morphological-Syllabic Complexity",
                        "abstract": "Orthographic depth and morphological complexity shape phonological recoding and reading strategies.",
                    },
                    {
                        "source_db": "EuropePMC_OpenAccess",
                        "subtopic": "poetics_prosody_syntactic_processing",
                        "pmcid": "PMC3813894",
                        "title": "Rhythmic cognition in humans and animals: distinguishing meter and pulse perception.",
                        "abstract": "Meter perception organizes temporal events into headed hierarchical trees in time.",
                    },
                    {
                        "source_db": "arXiv",
                        "subtopic": "computational_linguistics_grammar_poetics",
                        "id": "2109.07148v1",
                        "title": "Semantics of European poetry is shaped by conservative forces",
                        "abstract": "Poetic meters maintain long-term semantic inertia across 150,000 European poems.",
                    },
                ],
            },
            indent=2,
        ),
        encoding="utf-8",
    )

    with pytest.raises(ValueError, match="900"):
        run_anc_ingestion(
            "ANC-07",
            workspace_root=ws_root,
            homebase_dir=hb_dir,
            zenitsu_elapsed_sec=800.0,
            write=True,
        )

    res1 = run_anc_ingestion(
        "ANC-07",
        workspace_root=ws_root,
        homebase_dir=hb_dir,
        zenitsu_elapsed_sec=1020.0,
        write=True,
    )
    res2 = run_anc_ingestion(
        "ANC-07",
        workspace_root=ws_root,
        homebase_dir=hb_dir,
        zenitsu_elapsed_sec=1020.0,
        write=True,
    )
    assert res1["written"] is True
    assert res1["action_a0_verified"] is True
    assert res1["boot_crosspoint_collisions"] == 0
    assert res1["secret_leak_count"] == 0
    assert res1["total_triples_inserted"] >= 20
    assert res2["total_triples_inserted"] == res1["total_triples_inserted"]

    pp = res1["pedagogy_poetics_profile"]
    assert pp is not None
    assert pp["pedagogy_tier_count"] == 3
    assert pp["pedagogy_skill_count"] == 13
    assert pp["literary_elements_count"] == 11
    assert pp["meters_count"] == 5
    assert pp["poetic_forms_count"] == 10
    assert pp["null_fields"] == 0
    assert pp["total_fields"] == 40

    shards = sorted((hb_dir / "kernel_memory" / "hoard" / "raw_shards").glob("*.json"))
    assert len(shards) == 3  # 2 triple shards + 1 Phoenix synthesis shard

    ver = verify_anc_artifacts("ANC-07", homebase_dir=hb_dir)
    assert ver["verified"] is True
    assert ver["problems"] == []
    assert len(ver["triple_shards"]) == 2
    assert {s["cit_crosspoint_id"] for s in ver["triple_shards"]} == {
        "XPT_X06_Y08",
        "XPT_X06_Y07",
    }
    doc_bytes = (hb_dir / "docs" / "ANC_07_ENGLISH_PEDAGOGY_GRAMMAR_AND_POETICS_SYNTHESIS.md").read_bytes()
    assert b"\r\n" not in doc_bytes


def test_phase_c1_anc07_persisted_artifacts_readonly_verification():
    from tools.phase_c1_curriculum_driver_ingestor import HOMEBASE_DIR, verify_anc_artifacts

    ver = verify_anc_artifacts("ANC-07", homebase_dir=HOMEBASE_DIR)
    assert ver["verified"] is True, f"ANC-07 verification problems: {ver['problems']}"
    assert ver["total_triples_verified"] >= 40
    assert ver["synthesis_doc_exists"] is True
    assert len(ver["triple_shards"]) == 2
    assert {s["cit_crosspoint_id"] for s in ver["triple_shards"]} == {
        "XPT_X06_Y08",
        "XPT_X06_Y07",
    }
