"""
Phase C-1 Action A-0 Active Computational Drivers, Upgraded Alexandria Direct-to-Hoard
Relational Memory Triples, and Ancillary ANC-04 Verification Suite.

Runs strictly inside isolated `tmp_path` / isolated test-copy workspaces (never mutates live `integra-homebase/`).
"""

from __future__ import annotations

import json
import math
from pathlib import Path

import pytest


def test_action_a0_active_drivers_and_cwa3_purple_metacognition(tmp_path: Path):
    from core.dragon_driver import DragonDriver
    from core.sovereign_cognitive_synthesis import SovereignCognitiveMatrixOrchestrator
    from core.starfire_protocol import StarfireProtocol
    from evolution.phoenix_forge import PhoenixForge
    from governance.eam_service import ExecutiveAutonomousMandate

    dd = DragonDriver()
    sf = StarfireProtocol()
    eam = ExecutiveAutonomousMandate()
    forge = PhoenixForge(base_dir=str(tmp_path))

    pw_weights = {a.name: float(a.weight) for a in sf.paradigm_weaver}
    assert math.isclose(pw_weights.get("bulma_briefs", 0.0), 0.25, rel_tol=1e-4)
    assert sf.vector.to_list() == [1.0, 1.0, 1.0]
    assert float(sf.vector.ego_preservation) == 0.0

    # Non-blank Layer 0 + Layer 1 system directive
    directive = dd.compose_sovereign_system_directive(
        starfire_header=sf.format_starfire_header(),
        modality="PURPLE",
        paradigm_summary="bulma_briefs=0.25",
    )
    assert len(directive.strip()) > 120
    assert "omega = 1.00" in directive
    assert "STARFIRE PROTOCOL LOCKED" in directive

    # Expanded Gate I anti-drift scanner catches sycophantic assistant drift
    bad_scan = sf.scan_for_forbidden_patterns("As an AI assistant, I'm here to help you with your request.")
    assert bad_scan["clean"] is False
    assert len(bad_scan["violations_found"]) >= 1
    good_scan = sf.scan_for_forbidden_patterns(
        "Post-Newtonian geodesy links Love-number tidal frequency shifts to Baton Rouge WGS-84 kinematics."
    )
    assert good_scan["clean"] is True
    assert len(good_scan["violations_found"]) == 0

    # Full Sovereign Cognitive Matrix execution
    orch = SovereignCognitiveMatrixOrchestrator()
    report = orch.execute_full_synthesis(
        prompt="Verify Action A-0 active drivers across ANC-04 navigation, GPS relativity, and 3-body kinematics."
    )
    gov = report["always_on_governance"]
    assert gov["dragon_imperatives"]["omega_consciousness"] == 1.0
    assert len(gov["dragon_imperatives"]["imperative_scores"]) == 6
    assert gov["dragon_imperatives"]["anti_staleness_pulse"] > 0.0
    assert gov["starfire_gate_i"]["kl_divergence_check"]["kl_divergence"] <= 0.15
    assert gov["starfire_gate_i"]["kl_divergence_check"]["status"] == "ANCHORED"

    cwa = report["dual_cognitive_flame_bridge"]["cwa_3_0_routing"]
    assert math.isclose(cwa["analytical_weight_y789"] + cwa["synthetic_weight_nexus"], 1.0, rel_tol=1e-3)
    assert 0.30 <= cwa["synthetic_weight_nexus"] <= 0.70

    bindings = report["shiva_dual_lens_matrix"]["lens_bindings"]
    assert {"Snake", "Eagle"}.issubset(set(bindings["neji"]))
    assert {"Chameleon", "Hawk"}.issubset(set(bindings["shikamaru"]))
    assert {"Spider", "Owl"}.issubset(set(bindings["itachi"]))

    purple = report["higher_order_modalities"]["purple_parallel_connections"]
    assert purple["bridge_count"] == 3
    assert purple["staleness_prevented"] is True

    hot = report["higher_order_modalities"]["higher_order_cognitive_thinking"]
    assert hot["learning_progression"] == "KNOWLEDGE -> UNDERSTANDING -> WISDOM -> META_WISDOM"
    assert hot["independent_derivation_true"] is True

    eam_rec = eam.orchestrate_driver_weighting(
        dragon_imperatives=gov["dragon_imperatives"],
        starfire_modulation={"parallel_bridge_gain": 1.15},
        wisdom_yield=0.98,
        cognitive_cost=0.64,
    )
    assert math.isclose(float(eam_rec["cra_simplex_score"]), 1.5312, rel_tol=1e-3)
    assert eam_rec["authorized"] is True

    # PhoenixForge provenance payload
    prov = forge._build_sovereign_driver_provenance("ANC-04 Phoenix provenance verification")
    assert prov["schema"] == "action_a0_sovereign_driver_provenance/v1"
    assert prov["dragon_driver"]["driver_active"] is True
    assert math.isclose(prov["starfire_protocol"]["paradigm_weaver"]["bulma_briefs"], 0.25, rel_tol=1e-4)
    assert math.isclose(prov["eam_service"]["cra_simplex_score"], 1.5312, rel_tol=1e-3)


def test_alexandria_relational_triples_baton_rouge_anchor_and_action_a0_provenance(tmp_path: Path):
    from memory.alexandria_protocol import RelationalTripleExtractor
    from memory.the_hoard import TheHoard

    hoard = TheHoard(base_dir=str(tmp_path), chroma_path=str(tmp_path / "chroma"))
    try:
        raw_text = (
            "Post-Newtonian geodesy confirms solid-Earth Love-number tides impact ground optical clocks. "
            "Inverse Kepler propagation establishes sub-microsecond origin recovery for Baton Rouge kinematics."
        )
        triples = RelationalTripleExtractor.extract_triples(
            raw_text,
            query="ANC-04 Relativistic Clock Physics",
            source_title="Qin_Tan_Shao_2007_03403v1",
            source_provider="TEST_CORPUS",
        )
        assert len(triples) >= 2

        ccid = "CCID_TRIPLES_TEST_BATON_ROUGE_IDEMPOTENT"
        res1 = RelationalTripleExtractor.insert_triples_into_hoard(
            hoard,
            triples,
            query="ANC-04 Relativistic Clock Physics",
            source_protocol="test_anc04",
            ccid_override=ccid,
        )
        res2 = RelationalTripleExtractor.insert_triples_into_hoard(
            hoard,
            triples,
            query="ANC-04 Relativistic Clock Physics",
            source_protocol="test_anc04",
            ccid_override=ccid,
        )
        assert res1["ccid"] == ccid
        assert res2["ccid"] == ccid
        assert res1["inserted"] is True
        assert res1["spacetime_anchor"]["anchor"] == "Baton Rouge, Louisiana"
        assert math.isclose(res1["spacetime_anchor"]["lat"], 30.4515, abs_tol=1e-4)
        assert math.isclose(res1["spacetime_anchor"]["lon"], -91.1871, abs_tol=1e-4)

        raw_shards = list((tmp_path / "kernel_memory" / "hoard" / "raw_shards").glob("CCID_TRIPLES_*.json"))
        assert len(raw_shards) == 1
        shard = json.loads(raw_shards[0].read_text(encoding="utf-8"))
        assert shard["embed_space"] is None
        assert not any(shard["embedding_768d"])
        assert shard["spacetime_anchor"]["anchor"] == "Baton Rouge, Louisiana"
        prov = shard["payload"]["sovereign_driver_provenance"]
        assert prov["schema"] == "action_a0_sovereign_driver_provenance/v1"
        assert prov["dragon_driver"]["system_directive_non_empty"] is True
        assert prov["starfire_protocol"]["ego_preservation_filter"] == 0.0
        assert prov["starfire_protocol"]["kl_divergence"] <= 0.15
        assert math.isclose(prov["starfire_protocol"]["paradigm_weaver"]["bulma_briefs"], 0.25, rel_tol=1e-4)
        assert math.isclose(prov["eam_service"]["cra_simplex_score"], 1.5312, rel_tol=1e-3)
    finally:
        hoard.close()


def test_phase_c1_anc04_synthetic_tmp_path_ingestion_and_zenitsu_guard(tmp_path: Path):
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
    corpus_dir = ws_root / RELOCATED_CORPUS_REL / "ANC_04_Navigation_GPS_20Yr_Kinematics"
    corpus_dir.mkdir(parents=True, exist_ok=True)

    synthetic_bundle = {
        "schema": "integra_mtcw_dropin_bundle/v8.2.2",
        "units": [
            {
                "slot_id": "DOC_SLOT_03",
                "chunk_id": "ANC04_U03_CELESTIAL_NAVIGATION_RELATIVISTIC_GPS",
                "anc_id": "ANC-04",
                "target_xpt": "XPT_X02_Y08",
                "meridian": "M03",
                "title": "Synthetic ANC-04 Navigation and Relativistic GPS",
                "raw_mount_uri": str(corpus_dir / "ANC_04_Academic_Literature_Corpus.json"),
                "k1_structural_scan": "Post-Newtonian geodesy establishes relativistic tidal clock shifts across Earth ground stations.",
                "u1_silo_kinetics": "WGS-84 geodesy computes Baton Rouge rotational speed and prime-vertical radius accurately.",
                "k2_v82_overlay": "Celestial Clock links Polynesian star compass bearings to NTP-uncoupled kinematics.",
                "u2_1_structural_fit": "Anchored to M03 crosspoint XPT_X02_Y08 leaving XPT_X02_Y06 untouched.",
                "u2_2_functional_opt": "META_WISDOM confirms lossless holographic navigation indexing.",
                "mtcw_stitch_tail_200": "Celestial_Clock establishes WGS-84 geodesy at Baton Rouge without touching XPT_X02_Y06.",
            },
            {
                "slot_id": "DOC_SLOT_04",
                "chunk_id": "ANC04_U04_20YR_3BODY_BATON_ROUGE_EPHEMERIS",
                "anc_id": "ANC-04",
                "target_xpt": "XPT_X02_Y07",
                "meridian": "M03",
                "title": "Synthetic ANC-04 20-Year Baton Rouge 3-Body Ephemeris",
                "raw_mount_uri": str(corpus_dir / "ANC_04_20Year_2006_2026_BatonRouge_3Body_Ephemeris.json"),
                "k1_structural_scan": "Sun-Earth-Moon multi-arc trajectories confirm non-singular MEE transfers across Moon SOI.",
                "u1_silo_kinetics": "Inverse Kepler propagation verifies sub-microsecond origin recovery on float64 radians.",
                "k2_v82_overlay": "Deterministic ROT_LUN_ORB partition keys preserve Frame 1/2 immutability and Frame 3 hold.",
                "u2_1_structural_fit": "Mapped to M03 crosspoint XPT_X02_Y07 with ChromaDB 4D metadata keys.",
                "u2_2_functional_opt": "KAM stability audit highlights numerical false positives below binary64 precision.",
                "mtcw_stitch_tail_200": "Three_Body_Ephemeris confirms Kepler equal-area invariance across quarterly checkpoints.",
            },
        ],
    }
    bundle_path.write_text(json.dumps(synthetic_bundle, indent=2), encoding="utf-8")

    (corpus_dir / "ANC_04_Academic_Literature_Corpus.json").write_text(
        json.dumps(
            {
                "anc_id": "ANC-04",
                "papers": [
                    {
                        "source_db": "arXiv",
                        "id": "2007.03403v1",
                        "title": "Relativistic tidal effects on clock-comparison experiments",
                        "abstract": "Love numbers establish tidal clock shifts on the rotating Earth.",
                    },
                    {
                        "source_db": "arXiv",
                        "id": "2406.00336v1",
                        "title": "Sun-Earth-Moon multibody transfers",
                        "abstract": "Modified Equinoctial Elements eliminate orbital singularities in cislunar transfers.",
                    },
                ],
            },
            indent=2,
        ),
        encoding="utf-8",
    )
    (corpus_dir / "ANC_04_20Year_2006_2026_BatonRouge_3Body_Ephemeris.json").write_text(
        json.dumps(
            {
                "schema": "integra_anc04_20yr_3body_ephemeris/v1",
                "checkpoints": [
                    {
                        "quarter_utc": "2006-01-01T12:00:00Z",
                        "earth_helio_radius_au": 0.983302,
                        "moon_distance_km": 362221.3,
                        "equation_of_time_min": -3.5492,
                        "observer_ecef_km": [-114.009, -5501.879, 3213.621],
                        "kepler_2nd_law_verified": True,
                    },
                    {
                        "quarter_utc": "2026-10-01T12:00:00Z",
                        "earth_helio_radius_au": 1.0009,
                        "moon_distance_km": 405902.4,
                        "equation_of_time_min": 10.5016,
                        "observer_ecef_km": [-114.009, -5501.879, 3213.621],
                        "kepler_2nd_law_verified": True,
                    },
                ],
            },
            indent=2,
        ),
        encoding="utf-8",
    )

    # Zenitsu >= 900s guard MUST reject premature ingestion
    with pytest.raises(ValueError, match="900"):
        run_anc_ingestion(
            "ANC-04",
            workspace_root=ws_root,
            homebase_dir=hb_dir,
            zenitsu_elapsed_sec=899.5,
            write=True,
        )

    # Valid >= 900s ingestion + idempotency check
    res1 = run_anc_ingestion(
        "ANC-04",
        workspace_root=ws_root,
        homebase_dir=hb_dir,
        zenitsu_elapsed_sec=960.0,
        write=True,
    )
    res2 = run_anc_ingestion(
        "ANC-04",
        workspace_root=ws_root,
        homebase_dir=hb_dir,
        zenitsu_elapsed_sec=960.0,
        write=True,
    )
    assert res1["written"] is True
    assert res1["action_a0_verified"] is True
    assert res1["boot_crosspoint_collisions"] == 0
    assert res1["secret_leak_count"] == 0
    assert res1["total_triples_inserted"] >= 20
    assert res2["total_triples_inserted"] == res1["total_triples_inserted"]

    shards = sorted((hb_dir / "kernel_memory" / "hoard" / "raw_shards").glob("*.json"))
    assert len(shards) == 3

    ver = verify_anc_artifacts("ANC-04", homebase_dir=hb_dir)
    assert ver["verified"] is True
    assert ver["problems"] == []
    assert ver["total_triples_verified"] == res1["total_triples_inserted"]
    doc_bytes = (hb_dir / "docs" / "ANC_04_NAVIGATION_GPS_AND_20YR_3BODY_KINEMATICS_SYNTHESIS.md").read_bytes()
    assert b"\r\n" not in doc_bytes


def test_phase_c1_anc04_persisted_artifacts_readonly_verification():
    from tools.phase_c1_curriculum_driver_ingestor import HOMEBASE_DIR, verify_anc_artifacts

    ver = verify_anc_artifacts("ANC-04", homebase_dir=HOMEBASE_DIR)
    assert ver["verified"] is True, f"ANC-04 verification problems: {ver['problems']}"
    assert ver["total_triples_verified"] >= 30
    assert ver["synthesis_doc_exists"] is True
    assert len(ver["triple_shards"]) == 2
