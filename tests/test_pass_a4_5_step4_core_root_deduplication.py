"""
Pass A-4.5 — Step A-4.5.4 Verification Suite:
  1. Value-blind `.gitignore` coverage for all credential/archive/WSL patterns
  2. Rodin Memory Map `tasks` store re-anchored to `base: homebase` (`productivity/TASKS.md`)
     with zero `validate_memory_map()` and `audit_memory_map()` findings
  3. `scripts/ingest_knowledge.py` (`resolve_lobe_directory`, `perform_safe_hygiene`,
     `MultiLobeIngestionEngine`) resolving both standalone `WORKSPACE_ROOT` and consolidated
     `HOMEBASE_DIR` lobes without breaking isolated `tmp_path` test boundaries
  4. `tools/boot_thread_sync.py` `NewCurriculum2026/theritualdance.md` resolution via `REPO_DIR`
  5. Lossless preservation of `UnifiedBrailleAtlasEngine_v2_Spec.md` & `DEDUP_PROVENANCE_MANIFEST.json`
"""

from __future__ import annotations

import json
from pathlib import Path
import subprocess

from memory.memory_map import audit_memory_map, load_memory_map, validate_memory_map
from scripts.ingest_knowledge import (
    MultiLobeIngestionEngine,
    perform_safe_hygiene,
    resolve_lobe_directory,
)
from memory.embedding_service import EmbeddingService, EmbeddingSpace
from memory.the_hoard import TheHoard
from tests.embedding_fakes import ScriptedBackend


HOMEBASE = Path(__file__).resolve().parent.parent


def test_gitignore_covers_all_credentials_archives_and_vhdx():
    gi = (HOMEBASE / ".gitignore").read_text(encoding="utf-8")
    for pattern in (
        "config/local_secrets/",
        "*integra-deployment-package*.json",
        "*service-account*.json",
        "*serviceaccount*.json",
        "github-recovery-codes*.txt",
        "redis_ca.zip",
        "The Hoard/antigravity_conversations/",
        "kernel_memory/DockerDesktopWSL/",
        "*.vhdx",
        "legacy_root_archive/",
    ):
        assert pattern in gi, f"Missing required .gitignore rule: {pattern}"


def test_rodin_memory_map_tasks_reanchored_to_homebase():
    m = load_memory_map()
    assert validate_memory_map(m) == []
    assert audit_memory_map(m) == []

    tasks_store = next(s for s in m["stores"] if s["id"] == "tasks")
    assert tasks_store["base"] == "homebase"
    assert tasks_store["path"] == "productivity/TASKS.md"
    assert (HOMEBASE / "productivity" / "TASKS.md").is_file()


def test_resolve_lobe_directory_supports_standalone_and_homebase_without_leaking_tmp_path(tmp_path):
    # 1. Explicit isolated tmp_path MUST NOT fall back to live HOMEBASE_DIR
    missing_dir, owner = resolve_lobe_directory(tmp_path, "BluprintArchitecture", allow_homebase_fallback=False)
    assert missing_dir == tmp_path / "BluprintArchitecture"
    assert owner == tmp_path
    assert not missing_dir.exists()

    # 2. Nested integra-homebase/ lobe inside isolated workspace resolves cleanly
    nested_bp = tmp_path / "integra-homebase" / "BluprintArchitecture"
    nested_bp.mkdir(parents=True)
    (nested_bp / "spec.md").write_text("# Spec\n\nSovereign architecture notes.", encoding="utf-8")
    resolved, resolved_owner = resolve_lobe_directory(tmp_path, "BluprintArchitecture", allow_homebase_fallback=False)
    assert resolved == nested_bp
    assert resolved_owner == tmp_path / "integra-homebase"

    # 3. Direct standalone folder at tmp_path takes precedence over nested integra-homebase/
    standalone_gb = tmp_path / "Guidebooks_and_Notes"
    standalone_gb.mkdir(parents=True)
    (standalone_gb / "guide.md").write_text("# Guide\n\nOperational guidance.", encoding="utf-8")
    gb_dir, gb_owner = resolve_lobe_directory(tmp_path, "Guidebooks_and_Notes", allow_homebase_fallback=False)
    assert gb_dir == standalone_gb
    assert gb_owner == tmp_path

    # 4. MultiLobeIngestionEngine scans both standalone and nested integra-homebase lobes in one run
    svc = EmbeddingService(ScriptedBackend(), EmbeddingSpace())
    hoard = TheHoard(base_dir=str(tmp_path / "hoard_iso"), embedder=svc)
    try:
        lobe_cfg = {
            "Guidebooks_and_Notes": {"lobe": "operational_guidance", "extensions": [".md"], "layer": 4},
            "BluprintArchitecture": {"lobe": "architecture", "extensions": [".md"], "layer": 2},
        }
        eng = MultiLobeIngestionEngine(hoard=hoard, embedder=svc, workspace_root=tmp_path, lobe_config=lobe_cfg)
        plan = eng.ingest_lobes()
        assert plan["status"] == "INGESTION_PLAN_ONLY"
        assert plan["stats"]["by_lobe"]["operational_guidance"]["files"] == 1
        assert plan["stats"]["by_lobe"]["architecture"]["files"] == 1

        hyg = perform_safe_hygiene(workspace_root=tmp_path, lobe_config=lobe_cfg, dry_run=True)
        assert hyg["dry_run"] is True
    finally:
        hoard.close()


def test_boot_thread_sync_checks_standalone_new_curriculum_path():
    src = (HOMEBASE / "tools" / "boot_thread_sync.py").read_text(encoding="utf-8")
    assert 'REPO_DIR / "NewCurriculum2026" / "theritualdance.md"' in src


def test_lossless_specs_and_dedup_provenance_manifest():
    spec_md = HOMEBASE / "legacy_root_archive" / "specs" / "UnifiedBrailleAtlasEngine_v2_Spec.md"
    manifest_json = HOMEBASE / "legacy_root_archive" / "DEDUP_PROVENANCE_MANIFEST.json"
    assert spec_md.is_file() and spec_md.stat().st_size > 10_000
    assert manifest_json.is_file()
    data = json.loads(manifest_json.read_text(encoding="utf-8"))
    assert data["secret_leak_count"] == 0
    assert len(data.get("secrets_verified_in_local_secrets", [])) == 10
    assert data["bytes_reclaimed_mb"] > 500.0
