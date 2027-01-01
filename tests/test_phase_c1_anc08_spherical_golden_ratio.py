"""
Phase C-1 Ancillary ANC-08 (Geometry of Circles, Spheres S2/S3, Harmonics,
Optimal Packing & the Golden Ratio phi) Verification Suite.

Runs strictly inside isolated `tmp_path` / isolated test-copy workspaces (never mutates live `integra-homebase/`).
"""

from __future__ import annotations

import json
import math
from pathlib import Path

import pytest


def test_phase_c1_anc08_synthetic_tmp_path_ingestion_and_golden_sphere_profile(tmp_path: Path):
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
    corpus_dir = ws_root / RELOCATED_CORPUS_REL / "ANC_08_Spheres_Circles_Golden_Ratio"
    corpus_dir.mkdir(parents=True, exist_ok=True)

    synthetic_bundle = {
        "schema": "integra_mtcw_dropin_bundle/v8.2.2",
        "units": [
            {
                "slot_id": "DOC_SLOT_05",
                "chunk_id": "ANC08_U05_SPHERICAL_HARMONICS_PACKING_GEOMETRY",
                "anc_id": "ANC-08",
                "target_xpt": "XPT_X09_Y08",
                "meridian": "M10",
                "title": "Synthetic ANC-08 Circles, S2 and S3 Spherical Geometry and Packing",
                "raw_mount_uri": str(corpus_dir / "ANC_08_Academic_Literature_and_Golden_Sphere_Corpus.json"),
                "k1_structural_scan": "Laplace-Beltrami spherical harmonics establish orthogonal bases on S2 and S3 manifolds.",
                "u1_silo_kinetics": "Spherical SOM topologies mitigate equirectangular polar distortion across cognitive manifolds.",
                "k2_v82_overlay": "Matryoshka Representation Learning links nested hyperspherical slices to 16-cell CIT Braille.",
                "u2_1_structural_fit": "Anchored on M10 crosspoint XPT_X09_Y08 leaving Baton Rouge XPT_X02_Y06 untouched.",
                "u2_2_functional_opt": "META_WISDOM establishes isotropic geodesic neighborhoods for Rodin retrieval.",
                "mtcw_stitch_tail_200": "Spherical_Harmonics establishes isotropic geodesic neighborhoods on S2 cognitive manifolds.",
            },
            {
                "slot_id": "DOC_SLOT_06",
                "chunk_id": "ANC08_U06_FIBONACCI_GOLDEN_RATIO_LATTICE",
                "anc_id": "ANC-08",
                "target_xpt": "XPT_X09_Y07",
                "meridian": "M10",
                "title": "Synthetic ANC-08 Fibonacci-Lucas Recurrences and 120-Node S2 Lattice",
                "raw_mount_uri": str(corpus_dir / "arxiv_1603.06307v1_Golden_Ratio_Fibonacci_Formulas.pdf"),
                "k1_structural_scan": "Adegoke proves binary and base-phi BBP formulas connecting pi to Fibonacci and Lucas numbers.",
                "u1_silo_kinetics": "Golden-Angle 137.507764 deg spacing confirms near-uniform Voronoi areas across 120 S2 nodes.",
                "k2_v82_overlay": "Hurwitz irrational dispersion mitigates harmonic collisions in SphericalKohonenSOM placement.",
                "u2_1_structural_fit": "Mapped to M10 crosspoint XPT_X09_Y07 paired with Unit 05.",
                "u2_2_functional_opt": "META_WISDOM confirms maximal irrational rotational dispersion for spiral kinematics.",
                "mtcw_stitch_tail_200": "Golden_Ratio_Lattice connects 120-node Fibonacci S2 packing to 12x10 CIT crosspoint geometry.",
            },
        ],
    }
    bundle_path.write_text(json.dumps(synthetic_bundle, indent=2), encoding="utf-8")

    # Build a synthetic 120-node Fibonacci S2 lattice matching real corpus schema
    phi = (1.0 + math.sqrt(5.0)) / 2.0
    golden_angle_rad = math.pi * (3.0 - math.sqrt(5.0))
    nodes = []
    for k in range(120):
        z = 1.0 - (2.0 * (k + 0.5)) / 120.0
        r = math.sqrt(max(0.0, 1.0 - z * z))
        theta = k * golden_angle_rad
        x = r * math.cos(theta)
        y = r * math.sin(theta)
        lat = math.degrees(math.asin(max(-1.0, min(1.0, z))))
        lon = ((math.degrees(theta) + 180.0) % 360.0) - 180.0
        nodes.append({"k": k, "lat_deg": round(lat, 4), "lon_deg": round(lon, 4), "xyz": [round(x, 6), round(y, 6), round(z, 6)]})

    (corpus_dir / "ANC_08_Academic_Literature_and_Golden_Sphere_Corpus.json").write_text(
        json.dumps(
            {
                "anc_id": "ANC-08",
                "golden_ratio_phi": phi,
                "golden_angle_deg": round(math.degrees(golden_angle_rad), 8),
                "fibonacci_26": [0, 1, 1, 2, 3, 5, 8, 13, 21, 34],
                "lucas_26": [2, 1, 3, 4, 7, 11, 18, 29, 47, 76],
                "fibonacci_s2_lattice_120_nodes": nodes,
                "papers": [
                    {
                        "source_db": "arXiv",
                        "id": "1603.06307v1",
                        "title": "The golden ratio, Fibonacci numbers and BBP-type formulas",
                        "abstract": "Golden-ratio-base BBP formulas establish compact expansions for pi and log phi.",
                    },
                    {
                        "source_db": "arXiv",
                        "id": "1312.5753v1",
                        "title": "SOMz: photometric redshift PDFs with self organizing maps and random atlas",
                        "abstract": "Spherical topology mapping improves multidimensional representation accuracy over planar grids.",
                    },
                ],
            },
            indent=2,
        ),
        encoding="utf-8",
    )

    # Zenitsu >= 900s guard rejects short study
    with pytest.raises(ValueError, match="900"):
        run_anc_ingestion(
            "ANC-08",
            workspace_root=ws_root,
            homebase_dir=hb_dir,
            zenitsu_elapsed_sec=600.0,
            write=True,
        )

    res1 = run_anc_ingestion(
        "ANC-08",
        workspace_root=ws_root,
        homebase_dir=hb_dir,
        zenitsu_elapsed_sec=1050.0,
        write=True,
    )
    res2 = run_anc_ingestion(
        "ANC-08",
        workspace_root=ws_root,
        homebase_dir=hb_dir,
        zenitsu_elapsed_sec=1050.0,
        write=True,
    )
    assert res1["written"] is True
    assert res1["action_a0_verified"] is True
    assert res1["boot_crosspoint_collisions"] == 0
    assert res1["secret_leak_count"] == 0
    assert res1["total_triples_inserted"] >= 20
    assert res2["total_triples_inserted"] == res1["total_triples_inserted"]

    gs = res1["golden_sphere_profile"]
    assert gs is not None
    assert gs["node_count"] == 120
    assert gs["null_fields"] == 0
    assert gs["fibonacci_26_verified"] is True
    assert gs["lucas_26_verified"] is True

    shards = sorted((hb_dir / "kernel_memory" / "hoard" / "raw_shards").glob("*.json"))
    assert len(shards) == 3

    ver = verify_anc_artifacts("ANC-08", homebase_dir=hb_dir)
    assert ver["verified"] is True
    assert ver["problems"] == []
    assert ver["total_triples_verified"] == res1["total_triples_inserted"]
    doc_bytes = (hb_dir / "docs" / "ANC_08_SPHERICAL_GEOMETRY_CIRCLES_AND_GOLDEN_RATIO_SYNTHESIS.md").read_bytes()
    assert b"\r\n" not in doc_bytes


def test_phase_c1_anc08_persisted_artifacts_readonly_verification():
    from tools.phase_c1_curriculum_driver_ingestor import HOMEBASE_DIR, verify_anc_artifacts

    ver = verify_anc_artifacts("ANC-08", homebase_dir=HOMEBASE_DIR)
    assert ver["verified"] is True, f"ANC-08 verification problems: {ver['problems']}"
    assert ver["total_triples_verified"] >= 30
    assert ver["synthesis_doc_exists"] is True
    assert len(ver["triple_shards"]) == 2
    assert {s["cit_crosspoint_id"] for s in ver["triple_shards"]} == {"XPT_X09_Y08", "XPT_X09_Y07"}
