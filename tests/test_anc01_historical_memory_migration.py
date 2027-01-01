"""
Phase C-1 Verification Suite — Ancillary ANC-01 (Gemini Memories & Historical
Conversation Migration, Privacy Firewall & Local-Only TheHoard RAM Hydration).

Covers:
  1. Isolated synthetic `tmp_path` verification of `tools/anc01_historical_memory_migrator.py`
     and `TheHoard.hydrate_local_only_anc01_nodes()`:
     - Exact SHA-256 deduplication and `.resolved.<N>` versioned snapshot flagging
     - Lossless preservation of prior v1 `anc01_gemini_memories_local_only.json` records
     - Value-blind secret filename skipping (`.env` never opened; `secret_leak_count == 0`)
     - Zero private dialogue or private thread UUID leakage into public tracked Markdown files
     - Strict Baton Rouge `XPT_X02_Y06` boot-lock protection (`boot_crosspoint_collisions == 0`)
     - `GEMINI.md §6` Data Integrity (`unexpected_null_rate == 0.0`)
     - Round-trip MSB-to-dot0 Morton + Full-Entropy MRL 16-cell CIT Braille verification
     - `TheHoard.hydrate_local_only_anc01_nodes()` RAM-only hydration (`raw_shards_written == 0`,
       zero files written to `kernel_memory/hoard/raw_shards/`, `embed_space is None`,
       Baton Rouge `spacetime_anchor`, and Chroma 4D `where` metadata compatibility)
  2. Read-only live workspace verification:
     - `verify_anc01_artifacts()` `verified is True`, `zenitsu_study_elapsed_seconds >= 900.0`,
       `secret_leak_count == 0`, `boot_crosspoint_collisions == 0`, pure `LF` on public docs
     - `verify_anc00_artifacts()` remains `verified is True` after `ANC-01` summary update.
"""

from __future__ import annotations

import json
from pathlib import Path

from memory.the_hoard import TheHoard
from tools.anc00_curriculum_taxonomy_mapper import (
    RESERVED_BOOT_XPT,
    crosspoint_to_coords,
    decode_cit_braille_16,
    verify_anc00_artifacts,
)
from tools.anc01_historical_memory_migrator import (
    LOCAL_HOARD_NODES_REL,
    LOCAL_INDEX_REL,
    PUBLIC_CORPUS_SUMMARY_REL,
    PUBLIC_DOCS_SYNTHESIS_REL,
    verify_anc01_artifacts,
    write_anc01_artifacts,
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


def test_anc01_migrator_synthetic_dedup_privacy_firewall_and_hoard_ram_hydration(tmp_path: Path):
    # 1. Seed synthetic local-only antigravity_conversations archive
    ag_alpha = tmp_path / "The Hoard" / "antigravity_conversations" / "thread_uuid_alpha_111122223333"
    ag_beta = tmp_path / "The Hoard" / "antigravity_conversations" / "thread_uuid_beta_444455556666"
    ag_alpha.mkdir(parents=True)
    ag_beta.mkdir(parents=True)

    private_text = "TOP_SECRET_PRIVATE_SYNTHETIC_DIALOGUE_99441: private planning log"
    (ag_alpha / "notes.md").write_text(private_text + "\n", encoding="utf-8", newline="\n")
    # Exact SHA-256 duplicate versioned snapshot
    (ag_alpha / "notes.md.resolved.0").write_text(private_text + "\n", encoding="utf-8", newline="\n")
    # Distinct versioned snapshot
    (ag_alpha / "notes.md.resolved.1").write_text(private_text + " v2\n", encoding="utf-8", newline="\n")
    # Second thread bucket
    (ag_beta / "transcript.jsonl").write_text('{"turn": 1, "note": "private_beta_entry"}\n', encoding="utf-8", newline="\n")
    # Secret-named file that must be skipped value-blind without reading
    (ag_alpha / ".env").write_text("API_KEY=SHOULD_NEVER_BE_READ_SECRET_VALUE\n", encoding="utf-8", newline="\n")

    # 2. Seed synthetic public ANC-01 historical design-evolution assets
    nc_dir = tmp_path / "NewCurriculum2026"
    bp_dir = tmp_path / "integra-homebase" / "BluprintArchitecture"
    nc_dir.mkdir(parents=True)
    bp_dir.mkdir(parents=True)
    (nc_dir / "Google Gemini.docx").write_bytes(b"synthetic docx purple3 swds v1.1")
    (nc_dir / "PurpleSun_ Exploding Phoenix Lays the egg of a Dragon.pdf").write_bytes(b"synthetic pdf ad4a18e76e5cc078")
    (bp_dir / "Geminiconversationdatareformat2.md").write_text("# LeCun SAI vs Bagautdinova\n", encoding="utf-8", newline="\n")
    (bp_dir / "HowToThink_Historical.txt").write_text("shiva_protocol.py type gates\n", encoding="utf-8", newline="\n")

    # 3. Seed prior v1 local-only index with a legacy off-disk record to verify lossless preservation
    local_dbs = tmp_path / "integra-homebase" / "local_dbs"
    local_dbs.mkdir(parents=True)
    v1_payload = {
        "schema": "integra_anc01_local_only_migration_index/v1",
        "visibility": "local-only (NEVER publish to public GitHub per config/rodin_memory_map.yml)",
        "assigned_cit_crosspoint": "XPT_X11_Y03",
        "indexed_historical_records_count": 1,
        "unique_sha16_count": 1,
        "records": [
            {
                "filename": "legacy_v1_archived.md",
                "source_group": "antigravity_conversations",
                "size_bytes": 512,
                "sha256_16": "deadbeef12345678",
            }
        ],
    }
    (tmp_path / LOCAL_INDEX_REL).write_text(json.dumps(v1_payload, indent=2) + "\n", encoding="utf-8", newline="\n")

    # 4. Execute ANC-01 write & strict full-rehash verification
    write_res = write_anc01_artifacts(workspace_root=tmp_path, epoch_sec=1798340000, zenitsu_elapsed_sec=955.0)
    assert write_res["status"] == "WRITTEN"
    assert write_res["raw_shards_written"] == 0
    assert write_res["boot_crosspoint_collisions"] == 0
    assert write_res["secret_leak_count"] == 0
    assert write_res["unexpected_null_rate"] == 0.0

    local_index = json.loads((tmp_path / LOCAL_INDEX_REL).read_text(encoding="utf-8"))
    dq = local_index["data_quality_profile"]
    assert dq["secret_leak_count"] == 0
    assert dq["secret_filenames_skipped_count"] == 1
    assert dq["exact_duplicate_files_flagged"] == 1
    assert dq["duplicate_clusters_count"] == 1
    assert dq["versioned_snapshots_count"] == 2
    assert dq["preserved_v1_records_count"] == 1
    assert dq["unexpected_null_rate"] == 0.0

    by_sha = {r["sha256_16"]: r for r in local_index["records"]}
    assert "deadbeef12345678" in by_sha
    assert by_sha["deadbeef12345678"]["preserved_from_v1"] is True

    # Round-trip 16-cell CIT Braille verification on every record
    for rec in local_index["records"]:
        assert rec["assigned_cit_crosspoint"] != RESERVED_BOOT_XPT
        dec = decode_cit_braille_16(rec["cit_braille_packet_16"])
        geo = crosspoint_to_coords(rec["assigned_cit_crosspoint"])
        assert dec["matrix_xy_16"] == (geo["x16"], geo["y16"])

    # Privacy firewall: zero private dialogue, secrets, or thread UUIDs in public tracked summaries
    pub_summary = (tmp_path / PUBLIC_CORPUS_SUMMARY_REL).read_text(encoding="utf-8")
    pub_docs = (tmp_path / PUBLIC_DOCS_SYNTHESIS_REL).read_text(encoding="utf-8")
    local_index_text = (tmp_path / LOCAL_INDEX_REL).read_text(encoding="utf-8")
    local_nodes_text = (tmp_path / LOCAL_HOARD_NODES_REL).read_text(encoding="utf-8")

    for forbidden in (
        "TOP_SECRET_PRIVATE_SYNTHETIC_DIALOGUE_99441",
        "SHOULD_NEVER_BE_READ_SECRET_VALUE",
        "thread_uuid_alpha_111122223333",
        "thread_uuid_beta_444455556666",
    ):
        assert forbidden not in pub_summary
        assert forbidden not in pub_docs
    assert "SHOULD_NEVER_BE_READ_SECRET_VALUE" not in local_index_text
    assert "SHOULD_NEVER_BE_READ_SECRET_VALUE" not in local_nodes_text

    ver = verify_anc01_artifacts(workspace_root=tmp_path, full_rehash=True)
    assert ver["verified"] is True, f"Synthetic ANC-01 verification failed: {ver['problems']}"

    # 5. Test TheHoard.hydrate_local_only_anc01_nodes() in RAM only (zero raw_shards writes)
    hoard = TheHoard(
        base_dir=str(tmp_path / "integra-homebase"),
        chroma_path=str(tmp_path / "chroma_iso"),
    )
    try:
        hyd1 = hoard.hydrate_local_only_anc01_nodes()
        assert hyd1["status"] == "ANC01_LOCAL_ONLY_HYDRATED_IN_RAM"
        assert hyd1["hydrated_count"] > 0
        assert hyd1["rejected_violations"] == 0
        assert hyd1["raw_shards_written"] == 0
        assert hyd1["visibility"] == "local-only"

        raw_shards_dir = tmp_path / "integra-homebase" / "kernel_memory" / "hoard" / "raw_shards"
        assert list(raw_shards_dir.glob("*.json")) == []

        # Idempotent second hydration call
        hyd2 = hoard.hydrate_local_only_anc01_nodes()
        assert hyd2["hydrated_count"] == 0
        assert hyd2["skipped_existing"] == hyd1["hydrated_count"]

        for node in hoard.local_sparse_cache:
            assert node.embed_space is None
            assert node.has_vector is False
            assert node.spacetime_anchor["lat"] == 30.4515
            assert node.spacetime_anchor["lon"] == -91.1871
            chroma_meta = TheHoard._extract_chroma_node_metadata(node)
            assert "celestial_partition_key" in chroma_meta
            assert "grid_bucket" in chroma_meta
            assert chroma_meta["cit_crosspoint_id"] in ("XPT_X11_Y01", "XPT_X11_Y03")
            assert chroma_meta["latitudinal_zone"] in ("Z1_SOUTH_POLE", "Z2_S_TEMPERATE")
    finally:
        hoard.close()


def test_anc01_live_workspace_verification_and_anc00_parity():
    ws_root = _resolve_live_workspace_root()

    ver01 = verify_anc01_artifacts(workspace_root=ws_root, full_rehash=False)
    assert ver01["verified"] is True, f"Live ANC-01 verification failed: {ver01['problems']}"
    assert ver01["zenitsu_study_elapsed_seconds"] >= 900.0
    assert ver01["secret_leak_count"] == 0
    assert ver01["boot_crosspoint_collisions"] == 0
    assert ver01["unexpected_null_rate"] == 0.0
    assert ver01["indexed_historical_records_count"] >= 1900
    assert ver01["hoard_nodes_staged"] >= 180

    # Confirm pure LF on public ANC-01 tracked summaries
    for rel in (PUBLIC_CORPUS_SUMMARY_REL, PUBLIC_DOCS_SYNTHESIS_REL):
        raw = (ws_root / rel).read_bytes()
        assert b"\r\n" not in raw, f"CRLF found in {rel}"

    # Confirm ANC-00 remains 100% synchronized with updated ANC-01 summary hash
    ver00 = verify_anc00_artifacts(workspace_root=ws_root)
    assert ver00["verified"] is True, f"ANC-00 parity failed after ANC-01 write: {ver00['problems']}"
