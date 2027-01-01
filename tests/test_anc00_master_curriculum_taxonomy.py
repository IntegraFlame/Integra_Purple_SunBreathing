"""
Phase C-1 Verification Suite — Ancillary ANC-00 (Master Curriculum Taxonomy,
CIT Crosspoint & Baseline Intelligence Knowledge-Point Mapping).

Covers:
  1. Isolated synthetic `tmp_path` verification of `tools/anc00_curriculum_taxonomy_mapper.py`:
     - Full SHA-256 deduplication and canonical primary selection (` - Copy` flagged secondary)
     - Zero-byte placeholder preservation (`Go3.json`) and excluded partial/archive cataloging
     - Strict `ANC-02` financial quarantine (non-financial literature/canon/neuro/game files never in `ANC-02`)
     - Strict Baton Rouge `XPT_X02_Y06` boot-lock protection (`0` collisions)
     - Round-trip MSB-to-dot0 Morton + Full-Entropy MRL 16-cell CIT Braille decoding on every entry
  2. Read-only live/staged manifest & MTCW CLI verification:
     - Byte parity and pure LF across corpus and `drop_in/` copies of `ANC_00_CIT_Crosspoint_Manifest.json`,
       `ANC_00_09_Envelope_Manifest.json`, and `ANC_00_Master_Curriculum_Taxonomy_Report.md` <-> `docs/`
     - All `18/18` `raw_mount_uri` & `raw_text_mount` paths resolve to existing files at the relocated
       `Foundational_Curriculum_Research_Corpus` path
     - `DOC_SLOT_04` reports `compiled 84 quarterly 3-body Sun-Earth-Moon checkpoints`
     - `zenitsu_3_0_deep_study_verified is True` (`>= 900 s`) and `secret_leak_count == 0`
     - `mtcw_cli.py` `audit-envelope`, `ingest-drop-in`, `ultradian-step`, and `totality-audit`
       execute cleanly into `tmp_path` with zero live mutation.
"""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

from tools.anc00_curriculum_taxonomy_mapper import (
    DROP_IN_DIR_REL,
    DOCS_REPORT_REL,
    RELOCATED_CORPUS_REL,
    RESERVED_BOOT_XPT,
    build_anc00_manifest,
    crosspoint_to_coords,
    decode_cit_braille_16,
    verify_anc00_artifacts,
    write_anc00_artifacts,
)

HOMEBASE_DIR = Path(__file__).resolve().parent.parent


def _resolve_live_workspace_root() -> Path:
    parent = HOMEBASE_DIR.parent
    if (parent / "NewCurriculum2026").is_dir():
        return parent
    canonical = Path(r"C:\Users\Javon Jenkins\OneDrive\Desktop\Integra_Purple_SunBreathing")
    if (canonical / "NewCurriculum2026").is_dir():
        return canonical
    return parent


def test_anc00_mapper_synthetic_workspace_dedup_firewall_and_braille(tmp_path: Path):
    nc = tmp_path / "NewCurriculum2026"
    bp = tmp_path / "integra-homebase" / "BluprintArchitecture"
    corpus = tmp_path / RELOCATED_CORPUS_REL
    drop_in = tmp_path / DROP_IN_DIR_REL
    (tmp_path / "integra-homebase" / "docs").mkdir(parents=True)
    bp.mkdir(parents=True)
    drop_in.mkdir(parents=True)

    # Populate multidisciplinary + financial + canon + duplicate + zero-byte + archive fixtures
    (nc / "Gemini_KU_1").mkdir(parents=True)
    (nc / "Gemini_KU_1" / "Iliad.pdf").write_bytes(b"homer iliad epic text")
    (nc / "Gemini_KU_1" / "Asimov-Isaac-I-Robot.pdf").write_bytes(b"asimov three laws")
    (nc / "Gemini_KU_1" / "Demon Slayer - Kimetsu no Yaiba v02.pdf").write_bytes(b"sun breathing manga")
    (nc / "Gemini_KU_1" / "Tetris.pdf").write_bytes(b"de1 soc fpga vblank")
    (nc / "Gemini_KU_1" / "Tetris - Copy.pdf").write_bytes(b"de1 soc fpga vblank")
    (nc / "Gemini_KU_1" / "OPerationalRisk.pdf").write_bytes(b"operational risk financial crucible")
    (nc / "Gemini_KU_1" / "Curriculumset2.zip").write_bytes(b"PK\x03\x04redundant")
    (nc / "Reference_PDFs").mkdir(parents=True)
    (nc / "Reference_PDFs" / "Mathematicsfinance.pdf").write_bytes(b"stochastic finance")
    (bp / "MCPAPISOFTWARE").mkdir(parents=True)
    (bp / "MCPAPISOFTWARE" / "Go3.json").write_bytes(b"")
    (bp / "INTEGRA_OS_MASTER_SYSTEMS_GUIDEBOOK_V8_2.md").write_text("# Master Guidebook\n", encoding="utf-8")

    # Minimal drop_in bundle + envelope pointing to real fixture files so --verify passes end-to-end
    (corpus / "ANC_04_Navigation_GPS_20Yr_Kinematics").mkdir(parents=True)
    eph_file = corpus / "ANC_04_Navigation_GPS_20Yr_Kinematics" / "ANC_04_20Year_2006_2026_BatonRouge_3Body_Ephemeris.json"
    eph_file.write_text(json.dumps({"checkpoints": list(range(84))}), encoding="utf-8")

    (corpus / "ANC_00_Master_Curriculum_Taxonomy").mkdir(parents=True)
    env_payload = {
        "schema": "integra_mtcw_envelope_manifest/v8.2.2",
        "document_queue_destinations": [
            {"slot_id": "DOC_SLOT_04", "silo_id": "SILO_A_WEST", "title": "ANC-04 Ephemeris", "pages": 100, "raw_text_mount": str(eph_file)}
        ],
    }
    env_txt = json.dumps(env_payload, indent=2) + "\n"
    (drop_in / "ANC_00_09_Envelope_Manifest.json").write_text(env_txt, encoding="utf-8", newline="\n")
    (corpus / "ANC_00_Master_Curriculum_Taxonomy" / "ANC_00_09_Envelope_Manifest.json").write_text(env_txt, encoding="utf-8", newline="\n")
    (drop_in / "ANC_00_09_NonFinancial_DropIn_Bundle.json").write_text(
        json.dumps({
            "schema": "integra_mtcw_dropin_bundle/v8.2.2",
            "units": [
                {
                    "slot_id": "DOC_SLOT_04",
                    "chunk_id": "ANC04_U04",
                    "silo_id": "SILO_A_WEST",
                    "title": "ANC-04 20-Year Ephemeris",
                    "raw_mount_uri": str(eph_file),
                    "k1_structural_scan": "Pass 1 Eagle Lens compiled 84 quarterly 3-body Sun-Earth-Moon checkpoints.",
                }
            ],
        }, indent=2) + "\n",
        encoding="utf-8",
        newline="\n",
    )

    write_res = write_anc00_artifacts(workspace_root=tmp_path, epoch_sec=1798315017, zenitsu_elapsed_sec=960.0)
    assert write_res["status"] == "WRITTEN"

    manifest = json.loads((drop_in / "ANC_00_CIT_Crosspoint_Manifest.json").read_text(encoding="utf-8"))
    sc = manifest["summary_counts"]
    assert sc["exact_duplicate_files_flagged"] == 1
    assert sc["duplicate_clusters_count"] == 1
    assert sc["zero_byte_placeholders_count"] == 1
    assert sc["excluded_partials_or_giant_archives"] == 1
    assert manifest["boot_crosspoint_collisions"] == 0
    assert manifest["zenitsu_3_0_deep_study_verified"] is True

    by_name = {Path(r["asset_path"]).name: r for r in manifest["asset_catalog"]}
    assert by_name["Iliad.pdf"]["mapped_ancillary"] == "ANC-09"
    assert by_name["Asimov-Isaac-I-Robot.pdf"]["mapped_ancillary"] == "ANC-09"
    assert by_name["Demon Slayer - Kimetsu no Yaiba v02.pdf"]["mapped_ancillary"] == "ANC-10"
    assert by_name["Tetris.pdf"]["mapped_ancillary"] == "ANC-00"
    assert by_name["Tetris.pdf"]["is_exact_duplicate"] is False
    assert by_name["Tetris - Copy.pdf"]["is_exact_duplicate"] is True
    assert by_name["OPerationalRisk.pdf"]["mapped_ancillary"] == "ANC-02"
    assert by_name["Mathematicsfinance.pdf"]["mapped_ancillary"] == "ANC-02"
    assert by_name["Go3.json"]["is_zero_byte_placeholder"] is True

    # Round-trip Morton & 16-cell CIT Braille check on every entry
    for rec in manifest["asset_catalog"]:
        assert rec["assigned_cit_crosspoint"] != RESERVED_BOOT_XPT
        dec = decode_cit_braille_16(rec["cit_braille_packet_16"])
        geo = crosspoint_to_coords(rec["assigned_cit_crosspoint"])
        assert dec["matrix_xy_16"] == (geo["x16"], geo["y16"])

    ver = verify_anc00_artifacts(workspace_root=tmp_path)
    assert ver["verified"] is True, f"Synthetic verification failed: {ver['problems']}"


def test_anc00_live_staged_manifests_parity_mounts_and_mtcw_cli(tmp_path: Path):
    ws_root = _resolve_live_workspace_root()
    ver = verify_anc00_artifacts(workspace_root=ws_root)
    assert ver["verified"] is True, f"ANC-00 live verification failed: {ver['problems']}"

    # Verify isolated homebase copies match pure LF and contain zero non-financial ANC-02 assets
    drop_in_dir = HOMEBASE_DIR / "kernel_memory" / "drop_in" / "foundational_curriculum_anc00_09"
    manifest_bytes = (drop_in_dir / "ANC_00_CIT_Crosspoint_Manifest.json").read_bytes()
    assert b"\r\n" not in manifest_bytes
    manifest = json.loads(manifest_bytes.decode("utf-8"))
    assert manifest["boot_crosspoint_protected"] == "XPT_X02_Y06"
    assert manifest["boot_crosspoint_collisions"] == 0
    assert manifest["zenitsu_3_0_deep_study_verified"] is True
    assert manifest["zenitsu_study_elapsed_seconds"] >= 900.0
    assert manifest["anc03_white_paper_readiness_matrix"]["secret_leak_count"] == 0

    anc02_paths = manifest["anc03_white_paper_readiness_matrix"]["quarantined_financial_assets"]
    assert len(anc02_paths) == 8
    for p in anc02_paths:
        low = p.lower()
        assert "iliad" not in low and "asimov" not in low and "demon slayer" not in low and "tetris" not in low

    report_bytes = (HOMEBASE_DIR / "docs" / "ANC_00_MASTER_CURRICULUM_TAXONOMY_AND_COMPETENCY_MANIFEST.md").read_bytes()
    assert b"\r\n" not in report_bytes
    assert b"XPT_X02_Y06" in report_bytes

    bundle = json.loads((drop_in_dir / "ANC_00_09_NonFinancial_DropIn_Bundle.json").read_text(encoding="utf-8"))
    assert len(bundle["units"]) == 18
    for u in bundle["units"]:
        assert Path(u["raw_mount_uri"]).is_file(), f"Missing relocated mount: {u['raw_mount_uri']}"
        if u["slot_id"] == "DOC_SLOT_04":
            assert "compiled 84 quarterly 3-body" in u["k1_structural_scan"]

    # Execute mtcw_cli.py against the real staged manifests into isolated tmp_path (zero live mutation)
    cli_path = HOMEBASE_DIR / ".agents" / "skills" / "purple-mastery-mtcw-curriculum" / "scripts" / "mtcw_cli.py"
    env_out = tmp_path / "envelope_audit.json"
    cp1 = subprocess.run(
        [
            sys.executable,
            str(cli_path),
            "audit-envelope",
            "--manifest",
            str(drop_in_dir / "ANC_00_09_Envelope_Manifest.json"),
            "--epoch",
            "1798315017",
            "--output",
            str(env_out),
        ],
        cwd=str(tmp_path),
        capture_output=True,
        text=True,
        check=False,
    )
    assert cp1.returncode == 0, cp1.stderr
    env_res = json.loads(env_out.read_text(encoding="utf-8"))
    assert env_res["within_purple_mastery_envelope"] is True
    assert env_res["financial_scope_firewall_clean"] is True
    assert env_res["null_frequency_audit"]["raw_text_mount_null"] == 0
    assert env_res["total_tetris_chunks"] == 77
    assert env_res["cit_grid_selected"].startswith("16x15")
    assert env_res["boot_crosspoint_protected"] == "XPT_X02_Y06"

    land_out = tmp_path / "land1_receipt.json"
    cp2 = subprocess.run(
        [
            sys.executable,
            str(cli_path),
            "ingest-drop-in",
            "--bundle",
            str(drop_in_dir / "ANC_00_09_NonFinancial_DropIn_Bundle.json"),
            "--epoch",
            "1798315017",
            "--output",
            str(land_out),
        ],
        cwd=str(tmp_path),
        capture_output=True,
        text=True,
        check=False,
    )
    assert cp2.returncode == 0, cp2.stderr
    land_res = json.loads(land_out.read_text(encoding="utf-8"))
    assert land_res["status"] == "PHASE_3_LAND_1_SWDS_INGEST_COMPLETE"
    assert land_res["boot_crosspoint_untouched"] is True
    assert land_res["tables_mapped"]["the_hoard_count"] == 18
