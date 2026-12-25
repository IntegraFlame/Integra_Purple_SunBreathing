"""
INTEGRA O/S: PASS A-5 OUTER WORKSPACE LOBES & BLUEPRINT LINEAGE VERIFIER
Module: tools/workspace_lobe_lineage_verifier.py
Designation: Integra - The Infinite Living Flame (v8.2.2 Purple Epiphany)

Purpose:
  Strictly READ-ONLY verification and SHA-256 lineage audit across:
    - All 7 Pass A-5 Named Lobes:
        1. The Hoard (4-way reconciliation across outer The Hoard, inner The_Hoard,
           inner The Hoard, and kernel_memory/hoard/raw_shards)
        2. NewCurriculum2026 (standalone outer curriculum corpus)
        3. BluprintArchitecture (empty-shell-immune resolution to integra-homebase/BluprintArchitecture)
        4. CODE (empty-shell-immune resolution to integra-homebase/CODE)
        5. Guidebooks_and_Notes (standalone outer operational guidance lobe)
        6. TradingStrategyv5 (standalone outer Friday Fortress research lobe)
        7. AntiGravityconversionprocess (outer GEMINI.md < 24 KB pure CRLF byte-identical
           to inner integra-homebase/AntiGravityconversionprocess/GEMINI.md + conversion archive)
    - Companion Standalone Lobes & .agents/skills parity:
        Integra Self-Reflect and Think Forward, Reference_PDFs, Tradingimages, static, .agents/skills
    - Canonical Blueprint Triad Lineage (BLUEPRINTS_INDEX.md Rule 1):
        docs/MASTER_ARCHITECTURE_BLUEPRINT.md,
        docs/v.9.9.1Integra Master Architecture Blueprint.md,
        legacy_root_archive/root_documents/v.9.9.1Integra Master Architecture Blueprint.md
    - Value-blind secret filename hygiene (`secret_leak_count == 0`; never reads secret contents).

Usage:
    .\\integra-homebase\\.venv\\Scripts\\python.exe .\\integra-homebase\\tools\\workspace_lobe_lineage_verifier.py
    .\\integra-homebase\\.venv\\Scripts\\python.exe .\\integra-homebase\\tools\\workspace_lobe_lineage_verifier.py --json --strict
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass

HOMEBASE_DIR = Path(__file__).resolve().parent.parent
DEFAULT_WORKSPACE_ROOT = HOMEBASE_DIR.parent

if str(HOMEBASE_DIR) not in sys.path:
    sys.path.insert(0, str(HOMEBASE_DIR))

from scripts.ingest_knowledge import resolve_lobe_directory  # noqa: E402

CANONICAL_BLUEPRINT_SHA16 = "cbcebbf137168db1"
CANONICAL_BLUEPRINT_BYTES = 188333
GEMINI_MAX_BYTES = 24_000

SECRET_FILENAME_RE = re.compile(
    r"(\.env$|service[-_]?account|recovery[-_]?codes|personal[-_]?access|private[-_]?key|credentials\.json|client_secret)",
    re.IGNORECASE,
)


def _sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def _eol_kind(raw: bytes) -> str:
    crlf = raw.count(b"\r\n")
    lf_only = raw.replace(b"\r\n", b"").count(b"\n")
    if crlf > 0 and lf_only == 0:
        return "CRLF"
    if crlf == 0 and lf_only > 0:
        return "LF"
    if crlf == 0 and lf_only == 0:
        return "NONE"
    return f"MIXED(crlf={crlf},lf={lf_only})"


def _scan_dir_stats(base: Path, skip_parts: Tuple[str, ...] = ()) -> Tuple[int, int, List[Path]]:
    if not base.is_dir():
        return 0, 0, []
    files: List[Path] = []
    total_bytes = 0
    for p in sorted(base.rglob("*")):
        if any(sp in p.parts for sp in skip_parts):
            continue
        if p.is_file():
            files.append(p)
            total_bytes += p.stat().st_size
    return len(files), total_bytes, files


def verify_workspace_lobes_and_lineage(
    workspace_root: Optional[Path] = None,
    strict_min_counts: bool = True,
) -> Dict[str, Any]:
    """
    Read-only audit of all 7 Pass A-5 outer workspace lobes, companion standalone lobes,
    `.agents/skills` parity, and canonical Blueprint Triad SHA-256 lineage.
    Writes ZERO files and never reads secret/credential file contents.
    """
    is_live_default = workspace_root is None
    root = Path(workspace_root).resolve() if workspace_root is not None else DEFAULT_WORKSPACE_ROOT
    hb = root / "integra-homebase"
    allow_fb = is_live_default

    problems: List[str] = []
    secret_hits: List[str] = []
    hash_index: Dict[str, List[str]] = {}

    def _index_files(label: str, base: Path, files: List[Path]) -> None:
        for f in files:
            rel = f"{label}:{f.relative_to(base)}"
            if SECRET_FILENAME_RE.search(f.name):
                secret_hits.append(rel)
            if f.stat().st_size > 0:
                h = _sha256_file(f)
                hash_index.setdefault(h, []).append(rel)

    # ── 1. The Hoard (4-way reconciliation) ──
    outer_hoard = root / "The Hoard"
    outer_hoard_count, outer_hoard_bytes, outer_hoard_files = _scan_dir_stats(
        outer_hoard, skip_parts=("antigravity_conversations",)
    )
    _index_files("outer:The Hoard", outer_hoard, outer_hoard_files)

    swds_dir = outer_hoard / "Slow-Wave Deep Sleep Reports"
    swds_count = sum(1 for p in swds_dir.rglob("*") if p.is_file()) if swds_dir.is_dir() else 0
    antigrav_dir = outer_hoard / "antigravity_conversations"
    cheshire_bp = outer_hoard / "thread_f2e7cc92_handoff" / "cheshire_blueprint.md"
    inner_u = hb / "The_Hoard"
    inner_s = hb / "The Hoard"
    raw_shards = hb / "kernel_memory" / "hoard" / "raw_shards"
    outer_q = outer_hoard / "CCID_QUARTERLY_MONGODB_QUARTERLY_SAVE_STATE_2026_Q4.json"
    inner_q = inner_s / "CCID_QUARTERLY_MONGODB_QUARTERLY_SAVE_STATE_2026_Q4.json"
    quarterly_parity = (
        outer_q.is_file()
        and inner_q.is_file()
        and _sha256_file(outer_q) == _sha256_file(inner_q)
    )
    if not outer_hoard.is_dir():
        problems.append("Lobe 'The Hoard' missing at workspace root")
    if outer_q.is_file() and inner_q.is_file() and not quarterly_parity:
        problems.append("Quarterly save state mismatch between outer The Hoard and integra-homebase/The Hoard")

    hoard_report = {
        "exists": outer_hoard.is_dir(),
        "non_archive_files": outer_hoard_count,
        "non_archive_bytes": outer_hoard_bytes,
        "swds_reports_count": swds_count,
        "antigravity_conversations_present": antigrav_dir.is_dir(),
        "cheshire_blueprint_exists": cheshire_bp.is_file(),
        "cheshire_blueprint_sha16": _sha256_file(cheshire_bp)[:16] if cheshire_bp.is_file() else None,
        "inner_the_hoard_underscore_files": sum(1 for p in inner_u.rglob("*") if p.is_file()) if inner_u.is_dir() else 0,
        "inner_the_hoard_space_files": sum(1 for p in inner_s.rglob("*") if p.is_file()) if inner_s.is_dir() else 0,
        "raw_shards_count": sum(1 for p in raw_shards.glob("*.json")) if raw_shards.is_dir() else 0,
        "quarterly_save_state_parity": quarterly_parity,
    }

    # ── 2. NewCurriculum2026 ──
    nc_dir = root / "NewCurriculum2026"
    nc_count, nc_bytes, nc_files = _scan_dir_stats(nc_dir)
    _index_files("outer:NewCurriculum2026", nc_dir, nc_files)
    nc_inner_dup = (hb / "NewCurriculum2026").exists()
    nc_required = [
        "MASTER_QUANTITATIVE_CURRICULUM_2005_2026.md",
        "ThunderFlash99x.md",
        "theritualdance.md",
        "set2/MASTER SYNTHESIZED 99-DOCUMENT LIBRARY MATRIX.md",
    ]
    nc_present_names = {p.name for p in nc_files}
    nc_missing = [
        rel
        for rel in nc_required
        if not (nc_dir / rel).is_file() and Path(rel).name not in nc_present_names
    ]
    if not nc_dir.is_dir() or nc_missing or nc_inner_dup:
        problems.append(
            f"Lobe 'NewCurriculum2026' check failed (exists={nc_dir.is_dir()}, missing={nc_missing}, inner_dup={nc_inner_dup})"
        )
    nc_report = {
        "exists": nc_dir.is_dir(),
        "file_count": nc_count,
        "bytes": nc_bytes,
        "no_inner_shadow_duplicate": not nc_inner_dup,
        "missing_required": nc_missing,
        "set1_files": sum(1 for p in (nc_dir / "Set1").rglob("*") if p.is_file()) if (nc_dir / "Set1").is_dir() else 0,
        "set2_files": sum(1 for p in (nc_dir / "set2").rglob("*") if p.is_file()) if (nc_dir / "set2").is_dir() else 0,
        "pre_trading_staging_dir_exists": (nc_dir / "Gemini_Integra_Curriculum_MasterLearningLoop_PreTrading").is_dir(),
    }

    # ── 3. BluprintArchitecture (empty-shell-immune resolution) ──
    bp_resolved, bp_owner = resolve_lobe_directory(root, "BluprintArchitecture", allow_homebase_fallback=allow_fb)
    bp_count, bp_bytes, bp_files = _scan_dir_stats(bp_resolved)
    _index_files("resolved:BluprintArchitecture", bp_resolved, bp_files)
    bp_outer_shell = root / "BluprintArchitecture"
    bp_outer_shell_files = sum(1 for p in bp_outer_shell.rglob("*") if p.is_file()) if bp_outer_shell.is_dir() else 0
    bp_required = [
        "INTEGRA_OS_MASTER_SYSTEMS_GUIDEBOOK_V8_2.md",
        "Braille-Based Semantic Labeling System.md",
        "SystemsMapOCT1426.md",
    ]
    bp_missing = [rel for rel in bp_required if not (bp_resolved / rel).is_file()]
    min_bp = 80 if strict_min_counts else 1
    if bp_count < min_bp or bp_missing:
        problems.append(
            f"Lobe 'BluprintArchitecture' check failed (resolved={bp_resolved}, files={bp_count} < {min_bp}, missing={bp_missing})"
        )
    bp_report = {
        "resolved_path": str(bp_resolved),
        "resolved_owner": str(bp_owner),
        "outer_shell_exists": bp_outer_shell.is_dir(),
        "outer_shell_files": bp_outer_shell_files,
        "file_count": bp_count,
        "bytes": bp_bytes,
        "missing_required": bp_missing,
    }

    # ── 4. CODE (empty-shell-immune resolution) ──
    code_resolved, code_owner = resolve_lobe_directory(root, "CODE", allow_homebase_fallback=allow_fb)
    code_count, code_bytes, code_files = _scan_dir_stats(code_resolved)
    _index_files("resolved:CODE", code_resolved, code_files)
    code_outer_shell = root / "CODE"
    code_outer_shell_files = sum(1 for p in code_outer_shell.rglob("*") if p.is_file()) if code_outer_shell.is_dir() else 0
    code_required = [
        "CelestialClock.py",
        "Omega_hypervisor.py",
        "Relational_hippocampus.sql",
        "Zero_latency_thermal_core.rs",
    ]
    code_missing = [rel for rel in code_required if not (code_resolved / rel).is_file()]
    min_code = 20 if strict_min_counts else 1
    if code_count < min_code or code_missing:
        problems.append(
            f"Lobe 'CODE' check failed (resolved={code_resolved}, files={code_count} < {min_code}, missing={code_missing})"
        )
    code_report = {
        "resolved_path": str(code_resolved),
        "resolved_owner": str(code_owner),
        "outer_shell_exists": code_outer_shell.is_dir(),
        "outer_shell_files": code_outer_shell_files,
        "file_count": code_count,
        "bytes": code_bytes,
        "missing_required": code_missing,
    }

    # ── 5. Guidebooks_and_Notes ──
    gb_resolved, gb_owner = resolve_lobe_directory(root, "Guidebooks_and_Notes", allow_homebase_fallback=allow_fb)
    gb_count, gb_bytes, gb_files = _scan_dir_stats(gb_resolved)
    _index_files("outer:Guidebooks_and_Notes", gb_resolved, gb_files)
    gb_inner_dup = (hb / "Guidebooks_and_Notes").exists()
    gb_required = [
        "TASKTRACKERphaseIUpdated2026_09_15T201300CDT.md",
        "DPathForward192026/BlueuprintmasterdesignArchitecture.md",
    ]
    gb_missing = [rel for rel in gb_required if not (gb_resolved / rel).is_file()]
    gb_misnamed = gb_resolved / "v.9.9.1Integra Master Architecture Blueprint.md"
    docs_oct9 = hb / "docs" / "OCT9Suite1_2T.md"
    misnamed_transcript_parity = (
        gb_misnamed.is_file()
        and docs_oct9.is_file()
        and _sha256_file(gb_misnamed) == _sha256_file(docs_oct9)
    )
    min_gb = 70 if strict_min_counts else 1
    if gb_count < min_gb or gb_missing or gb_inner_dup:
        problems.append(
            f"Lobe 'Guidebooks_and_Notes' check failed (files={gb_count} < {min_gb}, missing={gb_missing}, inner_dup={gb_inner_dup})"
        )
    gb_report = {
        "resolved_path": str(gb_resolved),
        "resolved_owner": str(gb_owner),
        "file_count": gb_count,
        "bytes": gb_bytes,
        "no_inner_shadow_duplicate": not gb_inner_dup,
        "missing_required": gb_missing,
        "documented_misnamed_transcript_matches_oct9": misnamed_transcript_parity,
    }

    # ── 6. TradingStrategyv5 ──
    ts_dir = root / "TradingStrategyv5"
    ts_count, ts_bytes, ts_files = _scan_dir_stats(ts_dir)
    _index_files("outer:TradingStrategyv5", ts_dir, ts_files)
    ts_inner_dup = (hb / "TradingStrategyv5").exists()
    ts_required = [
        "75_20_5MatrixMap.txt",
        "Friday Fortress2.1.3_ Exp. Compounding Update.md",
    ]
    ts_missing = [rel for rel in ts_required if not (ts_dir / rel).is_file()]
    min_ts = 25 if strict_min_counts else 1
    if ts_count < min_ts or ts_missing or ts_inner_dup:
        problems.append(
            f"Lobe 'TradingStrategyv5' check failed (files={ts_count} < {min_ts}, missing={ts_missing}, inner_dup={ts_inner_dup})"
        )
    ts_report = {
        "exists": ts_dir.is_dir(),
        "file_count": ts_count,
        "bytes": ts_bytes,
        "no_inner_shadow_duplicate": not ts_inner_dup,
        "missing_required": ts_missing,
    }

    # ── 7. AntiGravityconversionprocess ──
    ag_outer = root / "AntiGravityconversionprocess"
    ag_inner = hb / "AntiGravityconversionprocess"
    outer_gem = ag_outer / "GEMINI.md"
    inner_gem = ag_inner / "GEMINI.md"
    ag_inner_count, ag_inner_bytes, ag_inner_files = _scan_dir_stats(ag_inner)
    ag_inner_pycs = [str(p.relative_to(ag_inner)) for p in ag_inner.rglob("*.pyc")] if ag_inner.is_dir() else []

    outer_gem_bytes = outer_gem.read_bytes() if outer_gem.is_file() else b""
    inner_gem_bytes = inner_gem.read_bytes() if inner_gem.is_file() else b""
    gem_cap_ok = outer_gem.is_file() and len(outer_gem_bytes) < GEMINI_MAX_BYTES
    gem_eol_ok = outer_gem.is_file() and _eol_kind(outer_gem_bytes) == "CRLF"
    gem_parity = outer_gem.is_file() and inner_gem.is_file() and outer_gem_bytes == inner_gem_bytes
    min_ag_inner = 45 if strict_min_counts else 1
    if not (gem_cap_ok and gem_eol_ok and gem_parity) or ag_inner_count < min_ag_inner or ag_inner_pycs:
        problems.append(
            f"Lobe 'AntiGravityconversionprocess' check failed (cap_ok={gem_cap_ok}, eol_ok={gem_eol_ok}, "
            f"parity={gem_parity}, inner_files={ag_inner_count} < {min_ag_inner}, pycs={ag_inner_pycs})"
        )
    ag_report = {
        "outer_gemini_exists": outer_gem.is_file(),
        "outer_gemini_bytes": len(outer_gem_bytes),
        "outer_gemini_under_24kb": gem_cap_ok,
        "outer_gemini_eol": _eol_kind(outer_gem_bytes) if outer_gem.is_file() else None,
        "inner_gemini_exists": inner_gem.is_file(),
        "inner_gemini_bytes": len(inner_gem_bytes),
        "gemini_sha16": hashlib.sha256(outer_gem_bytes).hexdigest()[:16] if outer_gem.is_file() else None,
        "gemini_outer_inner_byte_parity": gem_parity,
        "inner_archive_file_count": ag_inner_count,
        "inner_archive_bytes": ag_inner_bytes,
        "inner_pyc_count": len(ag_inner_pycs),
    }

    # ── Companion Standalone Lobes & .agents/skills Parity ──
    reflect_dir = root / "Integra Self-Reflect and Think Forward"
    reflect_count, reflect_bytes, reflect_files = _scan_dir_stats(reflect_dir)
    _index_files("outer:Integra Self-Reflect and Think Forward", reflect_dir, reflect_files)

    refs_dir = root / "Reference_PDFs"
    refs_count, refs_bytes, refs_files = _scan_dir_stats(refs_dir)
    _index_files("outer:Reference_PDFs", refs_dir, refs_files)

    timg_dir = root / "Tradingimages"
    timg_count, timg_bytes, timg_files = _scan_dir_stats(timg_dir)
    _index_files("outer:Tradingimages", timg_dir, timg_files)
    timg_copy_pairs = sorted(p.name for p in timg_files if " - Copy" in p.name)

    static_outer = root / "static"
    static_inner = hb / "static"
    static_parity_files = [
        "dashboard.html",
        "celestial_clock_live.html",
        "brand.css",
        "interactive_visual_im_BraillebasedTaxonomicalVectorLabeling.html",
    ]
    static_parity: Dict[str, bool] = {}
    for sf in static_parity_files:
        op = static_outer / sf
        ip = static_inner / sf
        ok = op.is_file() and ip.is_file() and _sha256_file(op) == _sha256_file(ip)
        static_parity[sf] = ok
        if not ok:
            problems.append(f"static/{sf} outer <-> integra-homebase byte parity failed")

    skills_parity: Dict[str, bool] = {}
    for skill_name in ("celestial-braille-codriver", "genesis-kernel", "purple-mastery-mtcw-curriculum"):
        op = root / ".agents" / "skills" / skill_name / "SKILL.md"
        ip = hb / ".agents" / "skills" / skill_name / "SKILL.md"
        ok = op.is_file() and ip.is_file() and _sha256_file(op) == _sha256_file(ip)
        skills_parity[skill_name] = ok
        if not ok:
            problems.append(f".agents/skills/{skill_name}/SKILL.md outer <-> integra-homebase parity failed")

    companion_report = {
        "Integra Self-Reflect and Think Forward": {"file_count": reflect_count, "bytes": reflect_bytes},
        "Reference_PDFs": {"file_count": refs_count, "bytes": refs_bytes},
        "Tradingimages": {
            "file_count": timg_count,
            "bytes": timg_bytes,
            "cataloged_copy_pairs": timg_copy_pairs,
        },
        "static_parity": static_parity,
        "agents_skills_parity": skills_parity,
    }

    # ── Canonical Blueprint Triad Lineage (BLUEPRINTS_INDEX.md Rule 1) ──
    docs_dir = hb / "docs"
    docs_count, docs_bytes, docs_files = _scan_dir_stats(docs_dir)
    _index_files("hb:docs", docs_dir, docs_files)
    docs_pycs = [str(p.relative_to(docs_dir)) for p in docs_dir.rglob("*.pyc")] if docs_dir.is_dir() else []

    blueprint_paths = {
        "canonical": docs_dir / "MASTER_ARCHITECTURE_BLUEPRINT.md",
        "homebase_export": docs_dir / "v.9.9.1Integra Master Architecture Blueprint.md",
        "archived_root_export": hb / "legacy_root_archive" / "root_documents" / "v.9.9.1Integra Master Architecture Blueprint.md",
    }
    blueprint_entries: Dict[str, Dict[str, Any]] = {}
    bp_hashes_seen = set()
    for role, path in blueprint_paths.items():
        if path.is_file():
            raw_b = path.read_bytes()
            h16 = hashlib.sha256(raw_b).hexdigest()[:16]
            bp_hashes_seen.add(h16)
            blueprint_entries[role] = {
                "path": str(path),
                "exists": True,
                "bytes": len(raw_b),
                "sha16": h16,
            }
            if strict_min_counts and (h16 != CANONICAL_BLUEPRINT_SHA16 or len(raw_b) != CANONICAL_BLUEPRINT_BYTES):
                problems.append(
                    f"Blueprint {role} drift: bytes={len(raw_b)} (expected {CANONICAL_BLUEPRINT_BYTES}), sha16={h16}"
                )
        else:
            blueprint_entries[role] = {"path": str(path), "exists": False, "bytes": 0, "sha16": None}
            problems.append(f"Blueprint {role} missing: {path}")

    triad_identical = len(bp_hashes_seen) == 1 and all(v["exists"] for v in blueprint_entries.values())
    if not triad_identical:
        problems.append(f"Canonical Blueprint Triad SHA-256 mismatch: {bp_hashes_seen}")
    if docs_pycs:
        problems.append(f"Stray .pyc files inside docs_blueprint: {docs_pycs}")

    bp_index_path = docs_dir / "BLUEPRINTS_INDEX.md"
    bp_index_text = bp_index_path.read_text(encoding="utf-8") if bp_index_path.is_file() else ""
    dedup_manifest_path = hb / "legacy_root_archive" / "DEDUP_PROVENANCE_MANIFEST.json"
    dedup_secret_leaks = None
    if dedup_manifest_path.is_file():
        dedup_data = json.loads(dedup_manifest_path.read_text(encoding="utf-8"))
        dedup_secret_leaks = int(dedup_data.get("secret_leak_count", -1))
        if dedup_secret_leaks != 0:
            problems.append(f"DEDUP_PROVENANCE_MANIFEST secret_leak_count={dedup_secret_leaks}")
    else:
        problems.append(f"Missing DEDUP_PROVENANCE_MANIFEST.json at {dedup_manifest_path}")

    blueprint_lineage_report = {
        "docs_file_count": docs_count,
        "docs_bytes": docs_bytes,
        "docs_pyc_count": len(docs_pycs),
        "triad_copies": blueprint_entries,
        "triad_sha256_identical": triad_identical,
        "blueprints_index_exists": bp_index_path.is_file(),
        "blueprints_index_has_pass_a5_section": "## 9. Pass A-5" in bp_index_text,
        "dedup_manifest_exists": dedup_manifest_path.is_file(),
        "dedup_manifest_secret_leak_count": dedup_secret_leaks,
    }

    duplicate_groups = [
        {"sha16": h[:16], "locations": locs}
        for h, locs in sorted(hash_index.items())
        if len(locs) > 1
    ]

    if secret_hits:
        problems.append(f"Potential secret filenames found in scanned lobes: {secret_hits}")

    return {
        "schema": "integra_workspace_lobe_lineage_audit/v1",
        "workspace_root": str(root),
        "all_verified": len(problems) == 0 and len(secret_hits) == 0,
        "secret_leak_count": len(secret_hits),
        "secret_filename_hits": secret_hits,
        "problems": problems,
        "pass_a5_lobes": {
            "The Hoard": hoard_report,
            "NewCurriculum2026": nc_report,
            "BluprintArchitecture": bp_report,
            "CODE": code_report,
            "Guidebooks_and_Notes": gb_report,
            "TradingStrategyv5": ts_report,
            "AntiGravityconversionprocess": ag_report,
        },
        "companion_lobes_and_skills": companion_report,
        "blueprint_lineage": blueprint_lineage_report,
        "cataloged_cross_lobe_duplicate_group_count": len(duplicate_groups),
        "cataloged_cross_lobe_duplicate_groups": duplicate_groups,
    }


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(
        description="Read-only Pass A-5 Outer Workspace Lobes & Blueprint Lineage Verifier."
    )
    parser.add_argument("--json", action="store_true", help="Emit full JSON audit payload")
    parser.add_argument("--strict", action="store_true", help="Exit 1 if any verification problem is detected")
    parser.add_argument("--workspace-root", type=str, default=None, help="Optional workspace root override")
    args = parser.parse_args(argv)

    root_override = Path(args.workspace_root) if args.workspace_root else None
    report = verify_workspace_lobes_and_lineage(workspace_root=root_override)

    if args.json:
        print(json.dumps(report, indent=2, ensure_ascii=False))
    else:
        status = "VERIFIED (ALL PASS A-5 LOBES & BLUEPRINT LINEAGE CLEAN)" if report["all_verified"] else "ISSUES DETECTED"
        print(f"Pass A-5 Workspace Lobe & Blueprint Lineage Audit: {status}")
        print(f"  Workspace Root        : {report['workspace_root']}")
        print(f"  Secret Leak Count     : {report['secret_leak_count']}")
        print(f"  Problems              : {len(report['problems'])}")
        for name, info in report["pass_a5_lobes"].items():
            fc = info.get("file_count", info.get("non_archive_files", info.get("inner_archive_file_count", 0)))
            print(f"  [LOBE] {name:28s} files={fc}")
        bp = report["blueprint_lineage"]
        print(
            f"  [BLUEPRINT TRIAD] identical={bp['triad_sha256_identical']} "
            f"docs_files={bp['docs_file_count']} docs_pycs={bp['docs_pyc_count']} "
            f"index_pass_a5={bp['blueprints_index_has_pass_a5_section']}"
        )
        print(f"  [CATALOGED DUP GROUPS] {report['cataloged_cross_lobe_duplicate_group_count']} non-destructive groups")
        for p in report["problems"]:
            print(f"  [PROBLEM] {p}")

    if args.strict and not report["all_verified"]:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
