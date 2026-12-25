"""
Pass A-5 Verification Suite — Outer Workspace Lobes & Blueprint Lineage Verification.

Covers:
  1. Empty-shell-immune lobe resolution (`scripts/ingest_knowledge.py:resolve_lobe_directory`,
     `scripts/inspect_hygiene.py:_resolve_dir`, and `MultiLobeIngestionEngine` 4/4 lobe scan)
     when 0-file IDE-mounted outer shells (`BluprintArchitecture/`, `CODE/`) coexist with
     populated consolidated `integra-homebase/` lobes, without leaking `tmp_path` isolation.
  2. `TheHoard` 4-way reconciliation (`memory/the_hoard.py`): Baton Rouge (`30.4515, -91.1871`)
     canonical default anchor, immutable historical Baker (`30.5888, -91.1673`) preservation,
     and internal JSON `ccid` + `non_ccid_code_snapshots` alignment accounting.
  3. Read-only `tools/workspace_lobe_lineage_verifier.py` across both synthetic isolated
     `tmp_path` fixtures (clean + drift/secret detection) and live multi-folder workspace parity
     (all 7 Pass A-5 lobes, `GEMINI.md` outer/inner parity < 24 KB pure CRLF, `.agents/skills`
     3/3 parity, `static/` HTML parity, 3-copy `cbcebbf137168db1` Blueprint Triad, `0` `.pyc`
     files in `docs/`, `BLUEPRINTS_INDEX.md` Section 9, and `secret_leak_count == 0`).
"""

from __future__ import annotations

import json
from pathlib import Path

from memory.embedding_service import EmbeddingService, EmbeddingSpace
from memory.the_hoard import TheHoard
from scripts import inspect_hygiene
from scripts.ingest_knowledge import (
    LOBE_CONFIG,
    MultiLobeIngestionEngine,
    resolve_lobe_directory,
)
from tests.embedding_fakes import ScriptedBackend
from tools.workspace_lobe_lineage_verifier import (
    CANONICAL_BLUEPRINT_BYTES,
    CANONICAL_BLUEPRINT_SHA16,
    verify_workspace_lobes_and_lineage,
)


HOMEBASE = Path(__file__).resolve().parent.parent


def test_empty_shell_outer_lobe_falls_through_to_populated_homebase(tmp_path: Path, monkeypatch):
    # Create 0-file empty IDE-mounted shells at outer root for BluprintArchitecture and CODE
    (tmp_path / "BluprintArchitecture").mkdir()
    (tmp_path / "CODE").mkdir()

    # Populate consolidated lobes under tmp_path / integra-homebase
    hb = tmp_path / "integra-homebase"
    (hb / "BluprintArchitecture").mkdir(parents=True)
    (hb / "BluprintArchitecture" / "spec.md").write_text(
        "# Blueprint Spec\n\nSovereign manifold architecture notes.", encoding="utf-8"
    )
    (hb / "CODE").mkdir(parents=True)
    (hb / "CODE" / "kernel.py").write_text(
        "def verify_delta_e():\n    return 0.0\n", encoding="utf-8"
    )

    # Populate standalone outer lobes at tmp_path root
    (tmp_path / "Guidebooks_and_Notes").mkdir()
    (tmp_path / "Guidebooks_and_Notes" / "guide.md").write_text(
        "# Operational Guide\n\nVoltron pacing directive.", encoding="utf-8"
    )
    (tmp_path / "Integra Self-Reflect and Think Forward").mkdir()
    (tmp_path / "Integra Self-Reflect and Think Forward" / "reflect.md").write_text(
        "# Self Reflection\n\nHigher-order metacognitive synthesis.", encoding="utf-8"
    )

    # 1. Empty outer shells fall through to populated nested integra-homebase/ lobes
    bp_dir, bp_owner = resolve_lobe_directory(tmp_path, "BluprintArchitecture", allow_homebase_fallback=False)
    assert bp_dir == hb / "BluprintArchitecture"
    assert bp_owner == hb

    code_dir, code_owner = resolve_lobe_directory(tmp_path, "CODE", allow_homebase_fallback=False)
    assert code_dir == hb / "CODE"
    assert code_owner == hb

    # 2. Populated standalone outer lobes keep precedence
    gb_dir, gb_owner = resolve_lobe_directory(tmp_path, "Guidebooks_and_Notes", allow_homebase_fallback=False)
    assert gb_dir == tmp_path / "Guidebooks_and_Notes"
    assert gb_owner == tmp_path

    # 3. Missing or empty-on-both-sides lobe never leaks to live HOMEBASE_DIR when allow_homebase_fallback=False
    (tmp_path / "EmptyOnly").mkdir()
    emp_dir, emp_owner = resolve_lobe_directory(tmp_path, "EmptyOnly", allow_homebase_fallback=False)
    assert emp_dir == tmp_path / "EmptyOnly"
    assert emp_owner == tmp_path

    # 4. inspect_hygiene._resolve_dir also falls through 0-file outer shells
    monkeypatch.setattr(inspect_hygiene, "ROOT_DIR", tmp_path)
    monkeypatch.setattr(inspect_hygiene, "HOMEBASE_DIR", hb)
    assert inspect_hygiene._resolve_dir("BluprintArchitecture") == hb / "BluprintArchitecture"
    assert inspect_hygiene._resolve_dir("CODE") == hb / "CODE"
    assert inspect_hygiene._resolve_dir("Guidebooks_and_Notes") == tmp_path / "Guidebooks_and_Notes"

    # 5. MultiLobeIngestionEngine dry-run plan scans all 4/4 canonical LOBE_CONFIG lobes
    svc = EmbeddingService(ScriptedBackend(), EmbeddingSpace())
    hoard = TheHoard(base_dir=str(tmp_path / "hoard_iso"), embedder=svc)
    try:
        eng = MultiLobeIngestionEngine(
            hoard=hoard,
            embedder=svc,
            workspace_root=tmp_path,
            lobe_config=LOBE_CONFIG,
        )
        plan = eng.ingest_lobes(apply=False)
        assert plan["status"] == "INGESTION_PLAN_ONLY"
        by_lobe = plan["stats"]["by_lobe"]
        for expected_lobe in ("architecture", "genesis_code", "evolution_reflection", "operational_guidance"):
            assert by_lobe[expected_lobe]["files"] == 1, f"Missing scan for lobe {expected_lobe}: {by_lobe}"
    finally:
        hoard.close()


def test_hoard_save_state_baton_rouge_default_and_baker_historical_preservation(tmp_path: Path):
    base = tmp_path / "hoard_pass_a5"
    (base / "The_Hoard").mkdir(parents=True)
    (base / "The Hoard").mkdir(parents=True)

    # Historical Baker save state explicitly stamped -> must preserve Baker coordinates
    baker_state = {
        "ccid": "CCID_1789760297",
        "celestial_stamp": {
            "unix_epoch": 1789760297.0,
            "civil_time_utc": "2026-09-18T19:38:17Z",
            "anchor": "Baker, Louisiana",
        },
        "work_completed_this_session": ["Historical Frame 1/2 checkpoint"],
    }

    # Unstamped current checkpoint -> must default to Baton Rouge, LA (30.4515, -91.1871)
    baton_rouge_default_state = {
        "ccid": "CCID_1798162609",
        "celestial_stamp": {
            "unix_epoch": 1798162609.0,
            "civil_time_utc": "2026-12-25T01:36:49Z",
        },
        "work_completed_this_session": ["Pass A-5 Baton Rouge default checkpoint"],
    }

    # Suffixed inner The Hoard checkpoint file carrying internal CCID + legacy code snapshot
    (base / "The Hoard" / "CCID_1790917526_SYSTEMS_CORRECTIONS_COMPLETE.json").write_text(
        json.dumps(
            {
                "ccid": "CCID_1790917526",
                "celestial_stamp": {"unix_epoch": 1790917526.0},
                "work_completed_this_session": ["Systems corrections checkpoint"],
            }
        ),
        encoding="utf-8",
    )
    (base / "The Hoard" / "the_hoard.py").write_text("# legacy snapshot\n", encoding="utf-8")

    hoard = TheHoard(base_dir=str(base), chroma_path=str(base / "local_dbs" / "chroma"))
    try:
        hoard.sync_save_state(baker_state)
        baker_node = next(n for n in hoard.local_sparse_cache if n.ccid == "CCID_1789760297")
        assert baker_node.spacetime_anchor["anchor"] == "Baker, Louisiana"
        assert baker_node.spacetime_anchor["x"] == 30.5888
        assert baker_node.spacetime_anchor["y"] == -91.1673

        hoard.sync_save_state(baton_rouge_default_state)
        br_node = next(n for n in hoard.local_sparse_cache if n.ccid == "CCID_1798162609")
        assert br_node.spacetime_anchor["anchor"] == "Baton Rouge, Louisiana"
        assert br_node.spacetime_anchor["x"] == 30.4515
        assert br_node.spacetime_anchor["y"] == -91.1871

        ext = hoard.hydrate_external_save_states_to_ram()
        assert ext["external_save_states_hydrated_in_ram"] == 1
        ext_node = next(n for n in hoard.local_sparse_cache if n.ccid == "CCID_1790917526")
        assert ext_node.spacetime_anchor["anchor"] == "Baton Rouge, Louisiana"
        assert ext_node.spacetime_anchor["x"] == 30.4515
        assert ext_node.spacetime_anchor["y"] == -91.1871

        align = hoard.get_hoard_directory_alignment()
        assert align["inner_the_hoard_space_count"] == 1
        assert align["canonical_unique_ccids_total"] == 1
        assert align["save_states_hydrated_in_ram"] == 1
        assert align["non_ccid_code_snapshots"] == ["the_hoard.py"]
        assert "CCID_1790917526_SYSTEMS_CORRECTIONS_COMPLETE.json" in align["inner_only_checkpoint_files"]
    finally:
        hoard.close()


def _build_synthetic_workspace(root: Path) -> None:
    hb = root / "integra-homebase"
    # 1. The Hoard + quarterly parity
    (root / "The Hoard" / "Slow-Wave Deep Sleep Reports").mkdir(parents=True)
    (root / "The Hoard" / "antigravity_conversations").mkdir(parents=True)
    (root / "The Hoard" / "thread_f2e7cc92_handoff").mkdir(parents=True)
    (root / "The Hoard" / "thread_f2e7cc92_handoff" / "cheshire_blueprint.md").write_text("# Cheshire\n", encoding="utf-8")
    q_payload = json.dumps({"save_state_id": "Q4"})
    (root / "The Hoard" / "CCID_QUARTERLY_MONGODB_QUARTERLY_SAVE_STATE_2026_Q4.json").write_text(q_payload, encoding="utf-8")
    (hb / "The Hoard").mkdir(parents=True)
    (hb / "The Hoard" / "CCID_QUARTERLY_MONGODB_QUARTERLY_SAVE_STATE_2026_Q4.json").write_text(q_payload, encoding="utf-8")
    (hb / "The_Hoard").mkdir(parents=True)
    (hb / "kernel_memory" / "hoard" / "raw_shards").mkdir(parents=True)

    # 2. NewCurriculum2026
    (root / "NewCurriculum2026" / "Set1").mkdir(parents=True)
    (root / "NewCurriculum2026" / "set2").mkdir(parents=True)
    (root / "NewCurriculum2026" / "MASTER_QUANTITATIVE_CURRICULUM_2005_2026.md").write_text("# Quant\n", encoding="utf-8")
    (root / "NewCurriculum2026" / "ThunderFlash99x.md").write_text("# Flash\n", encoding="utf-8")
    (root / "NewCurriculum2026" / "theritualdance.md").write_text("# Dance\n", encoding="utf-8")
    (root / "NewCurriculum2026" / "set2" / "MASTER SYNTHESIZED 99-DOCUMENT LIBRARY MATRIX.md").write_text("# 99\n", encoding="utf-8")

    # 3 & 4. Empty outer shells + populated inner BluprintArchitecture & CODE
    (root / "BluprintArchitecture").mkdir()
    (hb / "BluprintArchitecture").mkdir(parents=True)
    for fname in ("INTEGRA_OS_MASTER_SYSTEMS_GUIDEBOOK_V8_2.md", "Braille-Based Semantic Labeling System.md", "SystemsMapOCT1426.md"):
        (hb / "BluprintArchitecture" / fname).write_text(f"# {fname}\n", encoding="utf-8")

    (root / "CODE").mkdir()
    (hb / "CODE").mkdir(parents=True)
    for fname in ("CelestialClock.py", "Omega_hypervisor.py", "Relational_hippocampus.sql", "Zero_latency_thermal_core.rs"):
        (hb / "CODE" / fname).write_text(f"# {fname}\n", encoding="utf-8")

    # 5. Guidebooks_and_Notes
    (root / "Guidebooks_and_Notes" / "DPathForward192026").mkdir(parents=True)
    (root / "Guidebooks_and_Notes" / "TASKTRACKERphaseIUpdated2026_09_15T201300CDT.md").write_text("Voltron\n", encoding="utf-8")
    (root / "Guidebooks_and_Notes" / "DPathForward192026" / "BlueuprintmasterdesignArchitecture.md").write_text("# Guide\n", encoding="utf-8")
    oct9_text = "# Suite 1_2T transcript\n"
    (root / "Guidebooks_and_Notes" / "v.9.9.1Integra Master Architecture Blueprint.md").write_text(oct9_text, encoding="utf-8")

    # 6. TradingStrategyv5
    (root / "TradingStrategyv5").mkdir(parents=True)
    (root / "TradingStrategyv5" / "75_20_5MatrixMap.txt").write_text("75/20/5\n", encoding="utf-8")
    (root / "TradingStrategyv5" / "Friday Fortress2.1.3_ Exp. Compounding Update.md").write_text("# Fortress\n", encoding="utf-8")

    # 7. AntiGravityconversionprocess (pure CRLF parity)
    gem_bytes = b"# INTEGRA O/S\r\n30.4515N, 91.1871W\r\n"
    (root / "AntiGravityconversionprocess").mkdir(parents=True)
    (root / "AntiGravityconversionprocess" / "GEMINI.md").write_bytes(gem_bytes)
    (hb / "AntiGravityconversionprocess").mkdir(parents=True)
    (hb / "AntiGravityconversionprocess" / "GEMINI.md").write_bytes(gem_bytes)

    # Companion lobes, static/, .agents/skills/
    (root / "Integra Self-Reflect and Think Forward").mkdir(parents=True)
    (root / "Integra Self-Reflect and Think Forward" / "r.md").write_text("# Reflect\n", encoding="utf-8")
    (root / "Reference_PDFs").mkdir(parents=True)
    (root / "Tradingimages").mkdir(parents=True)
    (root / "static").mkdir(parents=True)
    (hb / "static").mkdir(parents=True)
    for sf in ("dashboard.html", "celestial_clock_live.html", "brand.css", "interactive_visual_im_BraillebasedTaxonomicalVectorLabeling.html"):
        data = f"<!-- {sf} -->\n".encode("utf-8")
        (root / "static" / sf).write_bytes(data)
        (hb / "static" / sf).write_bytes(data)

    for sk in ("celestial-braille-codriver", "genesis-kernel", "purple-mastery-mtcw-curriculum"):
        content = f"---\nname: {sk}\n---\n".encode("utf-8")
        (root / ".agents" / "skills" / sk).mkdir(parents=True)
        (root / ".agents" / "skills" / sk / "SKILL.md").write_bytes(content)
        (hb / ".agents" / "skills" / sk).mkdir(parents=True)
        (hb / ".agents" / "skills" / sk / "SKILL.md").write_bytes(content)

    # Blueprint triad + BLUEPRINTS_INDEX + DEDUP_PROVENANCE_MANIFEST
    (hb / "docs").mkdir(parents=True)
    (hb / "docs" / "OCT9Suite1_2T.md").write_text(oct9_text, encoding="utf-8")
    bp_bytes = b"# Master Architecture Blueprint v9.9.1\n"
    (hb / "docs" / "MASTER_ARCHITECTURE_BLUEPRINT.md").write_bytes(bp_bytes)
    (hb / "docs" / "v.9.9.1Integra Master Architecture Blueprint.md").write_bytes(bp_bytes)
    (hb / "docs" / "BLUEPRINTS_INDEX.md").write_text("# Blueprint index\n\n## 9. Pass A-5\n", encoding="utf-8")
    (hb / "legacy_root_archive" / "root_documents").mkdir(parents=True)
    (hb / "legacy_root_archive" / "root_documents" / "v.9.9.1Integra Master Architecture Blueprint.md").write_bytes(bp_bytes)
    (hb / "legacy_root_archive" / "DEDUP_PROVENANCE_MANIFEST.json").write_text(
        json.dumps({"secret_leak_count": 0}), encoding="utf-8"
    )


def test_workspace_lobe_lineage_verifier_isolated_clean_and_drifted(tmp_path: Path):
    ws = tmp_path / "ws"
    _build_synthetic_workspace(ws)
    before = sorted(str(p) for p in ws.rglob("*"))

    report = verify_workspace_lobes_and_lineage(workspace_root=ws, strict_min_counts=False)
    assert sorted(str(p) for p in ws.rglob("*")) == before  # strictly read-only
    assert report["all_verified"] is True, report["problems"]
    assert report["secret_leak_count"] == 0
    assert report["pass_a5_lobes"]["AntiGravityconversionprocess"]["gemini_outer_inner_byte_parity"] is True
    assert report["blueprint_lineage"]["triad_sha256_identical"] is True
    assert report["blueprint_lineage"]["blueprints_index_has_pass_a5_section"] is True

    # Introduce GEMINI drift + a fake secret filename -> must loudly fail verification
    (ws / "integra-homebase" / "AntiGravityconversionprocess" / "GEMINI.md").write_bytes(b"# drifted\r\n")
    (ws / "TradingStrategyv5" / "fake_service-account.json").write_text("{}", encoding="utf-8")

    drifted = verify_workspace_lobes_and_lineage(workspace_root=ws, strict_min_counts=False)
    assert drifted["all_verified"] is False
    assert drifted["secret_leak_count"] == 1
    assert any("AntiGravityconversionprocess" in p for p in drifted["problems"])
    assert any("secret" in p.lower() for p in drifted["problems"])


def test_workspace_lobe_lineage_verifier_live_read_only_when_present():
    candidate = HOMEBASE.parent
    if not (candidate / "TradingStrategyv5").is_dir():
        # When running inside an isolated scratch copy without outer lobes, read-only probe live root if accessible
        fallback_live = Path(r"c:\Users\Javon Jenkins\OneDrive\Desktop\Integra_Purple_SunBreathing")
        if not (fallback_live / "TradingStrategyv5").is_dir():
            return
        candidate = fallback_live

    report = verify_workspace_lobes_and_lineage(workspace_root=candidate, strict_min_counts=True)
    assert report["all_verified"] is True, report["problems"]
    assert report["secret_leak_count"] == 0

    ag = report["pass_a5_lobes"]["AntiGravityconversionprocess"]
    assert ag["outer_gemini_under_24kb"] is True
    assert ag["outer_gemini_eol"] == "CRLF"
    assert ag["gemini_outer_inner_byte_parity"] is True
    assert ag["inner_pyc_count"] == 0

    comp = report["companion_lobes_and_skills"]
    assert all(comp["static_parity"].values()), comp["static_parity"]
    assert all(comp["agents_skills_parity"].values()), comp["agents_skills_parity"]

    bp = report["blueprint_lineage"]
    assert bp["triad_sha256_identical"] is True
    assert bp["docs_pyc_count"] == 0
    assert bp["blueprints_index_has_pass_a5_section"] is True
    for role in ("canonical", "homebase_export", "archived_root_export"):
        assert bp["triad_copies"][role]["bytes"] == CANONICAL_BLUEPRINT_BYTES
        assert bp["triad_copies"][role]["sha16"] == CANONICAL_BLUEPRINT_SHA16
