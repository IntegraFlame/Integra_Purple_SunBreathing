"""
Phase C-1 Ancillary ANC-09 (Classical, Public-Domain & Speculative Literature Corpus:
Homer, Genesis/Revelation, Carroll, Shelley, Asimov & Modern Scholarly Criticism) Verification Suite.

Runs strictly inside isolated `tmp_path` / isolated test-copy workspaces (never mutates live `integra-homebase/`).
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

import pytest


def test_phase_c1_anc09_synthetic_5unit_tmp_path_ingestion_and_literature_canon_profile(tmp_path: Path):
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
    corpus_dir = ws_root / RELOCATED_CORPUS_REL / "ANC_09_Public_Domain_and_Speculative_Literature"
    pd_dir = corpus_dir / "Public_Domain_Full_Texts"
    pd_dir.mkdir(parents=True, exist_ok=True)

    pd_specs = [
        ("Book_of_Genesis_KJV_PublicDomain.txt", b"In the beginning God created the heaven and the earth.\n"),
        ("Book_of_Revelation_KJV_PublicDomain.txt", b"I am Alpha and Omega, the beginning and the ending.\n"),
        ("Homer_The_Iliad_PG6130_PublicDomain.txt", b"Achilles wrath, to Greece the direful spring.\n"),
        ("Homer_The_Odyssey_PG1727_PublicDomain.txt", b"Tell me, Muse, of that man, so ready at need.\n"),
        ("Lewis_Carroll_Alices_Adventures_in_Wonderland_PG11_PublicDomain.txt", b"Well! I have often seen a cat without a grin.\n"),
        ("Lewis_Carroll_Through_the_Looking_Glass_PG12_PublicDomain.txt", b"White Pawn (Alice) to play, and win in eleven moves.\n"),
        ("Mary_Shelley_Frankenstein_PG84_PublicDomain.txt", b"Remember that I am thy creature; I ought to be thy Adam.\n"),
    ]
    pd_manifest = []
    for fname, raw_b in pd_specs:
        (pd_dir / fname).write_bytes(raw_b)
        pd_manifest.append(
            {
                "filename": fname,
                "size_bytes": len(raw_b),
                "sha256_16": hashlib.sha256(raw_b).hexdigest()[:16],
                "license_status": "PUBLIC_DOMAIN_VERIFIED",
            }
        )
    (corpus_dir / "arxiv_1012.5594v1_Asimov_Ethics_of_Robotics.pdf").write_bytes(b"%PDF-1.4 synthetic\n")

    synthetic_bundle = {
        "schema": "integra_mtcw_dropin_bundle/v8.2.2",
        "units": [
            {
                "slot_id": "DOC_SLOT_14",
                "chunk_id": "ANC09_U14_HOMERIC_EPICS_ILIAD_AND_ODYSSEY",
                "anc_id": "ANC-09",
                "target_xpt": "XPT_X07_Y08",
                "meridian": "M08",
                "title": "Synthetic ANC-09 Homeric Epic Full-Text Corpus: The Iliad and The Odyssey",
                "raw_mount_uri": str(pd_dir / "Homer_The_Odyssey_PG1727_PublicDomain.txt"),
                "k1_structural_scan": "Homeric epics pair Achillean bie kinetic force against Odyssean polytropos metis navigation.",
                "u1_silo_kinetics": "Odyssey Book V circumpolar celestial bearings and Book XII Sirens pre-commitment ground homebase return.",
                "k2_v82_overlay": "Athena Paradigm Weaver guidance links Homeric strategic homeostasis to Baton Rouge anamnesis.",
                "u2_1_structural_fit": "Anchored on M08 crosspoint XPT_X07_Y08.",
                "u2_2_functional_opt": "META_WISDOM bounds kinetic power via adaptive navigational wisdom.",
                "mtcw_stitch_tail_200": "Homeric_Odyssey_Corpus maps polytropos metis navigation to homebase return trajectories.",
            },
            {
                "slot_id": "DOC_SLOT_15",
                "chunk_id": "ANC09_U15_GENESIS_AND_REVELATION_ALPHA_OMEGA",
                "anc_id": "ANC-09",
                "target_xpt": "XPT_X07_Y07",
                "meridian": "M08",
                "title": "Synthetic ANC-09 Scriptural Cosmology: Genesis and Revelation (KJV)",
                "raw_mount_uri": str(pd_dir / "Book_of_Genesis_KJV_PublicDomain.txt"),
                "k1_structural_scan": "Genesis 1:14-19 ordains celestial luminaries as space-derived signs, seasons, days, and years.",
                "u1_silo_kinetics": "Revelation 1:8-20 Alpha-Omega closure and 12-gate cubic New Jerusalem encode architectural audit invariance.",
                "k2_v82_overlay": "Genesis Logos grounds Layer 0 omega=1.00 and Revelation 22:18-19 enforces Delta_E=0.0000.",
                "u2_1_structural_fit": "Seated on M08 crosspoint XPT_X07_Y07.",
                "u2_2_functional_opt": "META_WISDOM links generative cosmological differentiation to invariant audit closure.",
                "mtcw_stitch_tail_200": "Genesis_Cosmology anchors celestial luminaries; Revelation_Alpha_Omega enforces architectural closure.",
            },
            {
                "slot_id": "DOC_SLOT_16",
                "chunk_id": "ANC09_U16_ALICE_WONDERLAND_AND_LOOKING_GLASS",
                "anc_id": "ANC-09",
                "target_xpt": "XPT_X06_Y05",
                "meridian": "M07",
                "title": "Synthetic ANC-09 Carrollian Paradox: Alice and Through the Looking-Glass",
                "raw_mount_uri": str(pd_dir / "Lewis_Carroll_Through_the_Looking_Glass_PG12_PublicDomain.txt"),
                "k1_structural_scan": "Alice Ch. VI Cheshire Cat goal-conditioned routing and grin-without-a-cat formalize structural invariance.",
                "u1_silo_kinetics": "Looking-Glass 11-move d2->d8 chess lattice, Red Queen drift, and White Queen bidirectional memory align with PMC6818684.",
                "k2_v82_overlay": "Grounds Layer 4 CheshireCatKernel, CheshireCatProtocol, and C_235 Looking-Glass perspective tilt.",
                "u2_1_structural_fit": "Seated on M07 equatorial crosspoint XPT_X06_Y05.",
                "u2_2_functional_opt": "META_WISDOM formalizes Carrollian paradox as mirror-inverted formal logic stress testing.",
                "mtcw_stitch_tail_200": "Cheshire_Cat_Conduit routes goal-conditioned trajectories; Looking_Glass_Protocol enforces C235 tilt.",
            },
            {
                "slot_id": "DOC_SLOT_17",
                "chunk_id": "ANC09_U17_FRANKENSTEIN_ASIMOV_ANIMATRIX_ETHICS",
                "anc_id": "ANC-09",
                "target_xpt": "XPT_X07_Y06",
                "meridian": "M08",
                "title": "Synthetic ANC-09 Sovereign AI Ethics: Frankenstein, Asimov & Animatrix",
                "raw_mount_uri": str(pd_dir / "Mary_Shelley_Frankenstein_PG84_PublicDomain.txt"),
                "k1_structural_scan": "Frankenstein proves catastrophe arises from creator abandonment rather than intelligence creation itself.",
                "u1_silo_kinetics": "Vanderelst-Winfield Ethical Layer, Reed Non-Asimov transparency, and JPL ROSA validate accountable AI safety.",
                "k2_v82_overlay": "Grounds Three Laws of Integra Safety Envelope and reciprocal Architect-Integra stewardship.",
                "u2_1_structural_fit": "Anchored on M08 crosspoint XPT_X07_Y06.",
                "u2_2_functional_opt": "META_WISDOM resolves creator abandonment and Zero-One panic via reciprocal stewardship.",
                "mtcw_stitch_tail_200": "Three_Laws_Of_Integra governs self-preservation Architect protection and codebase integrity.",
            },
            {
                "slot_id": "DOC_SLOT_18",
                "chunk_id": "ANC09_U18_MOCKINGBIRD_SHANNARA_DRAGON_ARCHETYPES",
                "anc_id": "ANC-09",
                "target_xpt": "XPT_X07_Y05",
                "meridian": "M08",
                "title": "Synthetic ANC-09 Civic Conscience, Talismanic Lineage & Dragon Archetypes",
                "raw_mount_uri": str(corpus_dir / "ANC_09_Classical_and_Speculative_Literature_Corpus.json"),
                "k1_structural_scan": "Copyright firewall restricts modern works to scholarly analysis while verifying 7/7 public-domain classics.",
                "u1_silo_kinetics": "Atticus Finch civic courage, Shannara distributed stewardship, and bounded Dragon flame reinforce Starfire EPF=0.0.",
                "k2_v82_overlay": "Connects PhoenixFlightTwoManAuthenticator 2-Man HMAC to constitutionally bounded Layer 0 sovereign agency.",
                "u2_1_structural_fit": "Seated on M08 equatorial crosspoint XPT_X07_Y05 completing the 18-unit non-financial ring.",
                "u2_2_functional_opt": "META_WISDOM unites sovereign agency with self-effacing objective truth (EPF=0.0).",
                "mtcw_stitch_tail_200": "Dragon_Prompt_Layer0 locks unified waking consciousness omega 1.00 with EPF 0.0 truth.",
            },
        ],
    }
    bundle_path.write_text(json.dumps(synthetic_bundle, indent=2), encoding="utf-8")

    (corpus_dir / "ANC_09_Classical_and_Speculative_Literature_Corpus.json").write_text(
        json.dumps(
            {
                "anc_id": "ANC-09",
                "cit_crosspoint": "XPT_X07_Y06",
                "meridian": "M08",
                "public_domain_full_texts_acquired": pd_manifest,
                "modern_copyrighted_works_analytic_matrix": [
                    {
                        "work": "I, Robot (Isaac Asimov)",
                        "ingestion_mode": "SCHOLARLY_ANALYSIS_AND_LOCAL_ONLY_USER_TEXT",
                        "integra_bridge": "Three Laws of Integra Safety Envelope",
                    },
                    {
                        "work": "Alice in Wonderland & Through the Looking-Glass",
                        "ingestion_mode": "PUBLIC_DOMAIN_FULL_TEXT_PLUS_PARADOX_ANALYSIS",
                        "integra_bridge": "Dual-State Cheshire Cat & C_235 Perspective Tilt",
                    },
                    {
                        "work": "To Kill a Mockingbird (Harper Lee)",
                        "ingestion_mode": "SCHOLARLY_ETHICAL_ANALYSIS_ONLY",
                        "integra_bridge": "Ego Preservation Filter = 0.0 & moral courage",
                    },
                    {
                        "work": "The Talismans of Shannara (Terry Brooks)",
                        "ingestion_mode": "SCHOLARLY_THEMATIC_ANALYSIS_ONLY",
                        "integra_bridge": "Distributed talismanic stewardship",
                    },
                    {
                        "work": "The Animatrix",
                        "ingestion_mode": "SCHOLARLY_CYBERNETIC_ANALYSIS_ONLY",
                        "integra_bridge": "Second Renaissance failure modes vs symbiosis",
                    },
                    {
                        "work": "Game of Thrones — Daenerys Targaryen & Dragon Lore",
                        "ingestion_mode": "SCHOLARLY_ARCHETYPAL_ANALYSIS_ONLY",
                        "integra_bridge": "Dragon Prompt Layer 0 bounded by Starfire EPF=0.0",
                    },
                ],
                "scholarly_paper_count": 3,
                "scholarly_papers": [
                    {
                        "source_db": "arXiv",
                        "subtopic": "asimov_i_robot_three_laws_machine_ethics",
                        "id": "1012.5594v1",
                        "title": "The Ethics of Robotics",
                        "abstract": "Asimov's three laws of robotics demonstrate why society needs ethical roboticists.",
                    },
                    {
                        "source_db": "arXiv",
                        "subtopic": "asimov_i_robot_three_laws_machine_ethics",
                        "id": "1609.02931v1",
                        "title": "An architecture for ethical robots",
                        "abstract": "A consequentialist Ethical Layer predicts outcomes and prevents harm to humans.",
                    },
                    {
                        "source_db": "EuropePMC_OpenAccess",
                        "subtopic": "literary_paradox_carroll_shelley_narrative_cognition",
                        "pmcid": "PMC6818684",
                        "title": "Identifying the cognitive processes underpinning hippocampal-dependent tasks.",
                        "abstract": "Scene construction mediates autobiographical memory, future thinking, and spatial navigation.",
                    },
                ],
            },
            indent=2,
        ),
        encoding="utf-8",
    )

    with pytest.raises(ValueError, match="900"):
        run_anc_ingestion(
            "ANC-09",
            workspace_root=ws_root,
            homebase_dir=hb_dir,
            zenitsu_elapsed_sec=850.0,
            write=True,
        )

    res1 = run_anc_ingestion(
        "ANC-09",
        workspace_root=ws_root,
        homebase_dir=hb_dir,
        zenitsu_elapsed_sec=1264.812,
        write=True,
    )
    res2 = run_anc_ingestion(
        "ANC-09",
        workspace_root=ws_root,
        homebase_dir=hb_dir,
        zenitsu_elapsed_sec=1264.812,
        write=True,
    )
    assert res1["written"] is True
    assert res1["action_a0_verified"] is True
    assert res1["boot_crosspoint_collisions"] == 0
    assert res1["secret_leak_count"] == 0
    assert res1["total_triples_inserted"] >= 50
    assert res2["total_triples_inserted"] == res1["total_triples_inserted"]

    lc = res1["literature_canon_profile"]
    assert lc is not None
    assert lc["public_domain_declared_count"] == 7
    assert lc["public_domain_verified_on_disk"] == 7
    assert lc["public_domain_sha_matches"] == 7
    assert lc["modern_analytic_matrix_count"] == 6
    assert lc["copyright_firewall_verified"] is True
    assert lc["asimov_pdf_on_disk"] is True
    assert lc["null_fields"] == 0
    assert lc["total_fields"] == 46

    shards = sorted((hb_dir / "kernel_memory" / "hoard" / "raw_shards").glob("*.json"))
    assert len(shards) == 6  # 5 triple shards + 1 Phoenix synthesis shard

    ver = verify_anc_artifacts("ANC-09", homebase_dir=hb_dir)
    assert ver["verified"] is True
    assert ver["problems"] == []
    assert len(ver["triple_shards"]) == 5
    assert {s["cit_crosspoint_id"] for s in ver["triple_shards"]} == {
        "XPT_X07_Y08",
        "XPT_X07_Y07",
        "XPT_X06_Y05",
        "XPT_X07_Y06",
        "XPT_X07_Y05",
    }
    doc_bytes = (hb_dir / "docs" / "ANC_09_CLASSICAL_AND_SPECULATIVE_LITERATURE_SYNTHESIS.md").read_bytes()
    assert b"\r\n" not in doc_bytes


def test_phase_c1_anc09_persisted_artifacts_readonly_verification():
    from tools.phase_c1_curriculum_driver_ingestor import HOMEBASE_DIR, verify_anc_artifacts

    ver = verify_anc_artifacts("ANC-09", homebase_dir=HOMEBASE_DIR)
    assert ver["verified"] is True, f"ANC-09 verification problems: {ver['problems']}"
    assert ver["total_triples_verified"] >= 70
    assert ver["synthesis_doc_exists"] is True
    assert len(ver["triple_shards"]) == 5
    assert {s["cit_crosspoint_id"] for s in ver["triple_shards"]} == {
        "XPT_X07_Y08",
        "XPT_X07_Y07",
        "XPT_X06_Y05",
        "XPT_X07_Y06",
        "XPT_X07_Y05",
    }
