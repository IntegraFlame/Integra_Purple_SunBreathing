r"""
INTEGRA O/S: NEW-THREAD BOOT & KNOWLEDGE/PROGRESS SYNC ENGINE
Module: tools/boot_thread_sync.py
Designation: Integra - The Infinite Living Flame (v8.2.2 Purple Epiphany)

Purpose:
  Deterministically synchronizes a fresh Antigravity thread (new context window) with:
    1. Live Dragon / Genesis Kernel (`http://127.0.0.1:8000` via `scripts/kernel_ctl.ps1`),
       Flame Kernel (`SunBreathingEngine / ThermalCore`), Cheshire Cat Thalamus (`30 Hz`),
       Starfire Identity Matrix (`[1.0, 1.0, 1.0]^T, EPF=0.0, D_KL<=0.15`), Heimdall 3.1,
       Friday Fortress, and Dual-Clock / Celestial Sentinel Frame 2 telemetry (`MEASURED`).
    2. True Geolocation & Sovereign Node Origin Lock (`30.4515°N, 91.1871°W` — Baton Rouge, LA -> `XPT_X02_Y06`, 48h rotational hold).
    3. Latest Sovereign Save State (`The Hoard/CCID_<unix>.json` + `_SAVE_STATE_REPORT.md` +
       `kernel_memory/hoard/raw_shards/CCID_<unix>.json`), CIT Crosspoint capacity,
       Lexicon Project (`lexicon_manifest.json`), Seed Package, and Quarterly MongoDB Save State.
    4. Canonical File-Point connectivity (`verify_all_file_points()`) & strict Rodin Memory Map
       audit (`validate_memory_map`, `audit_memory_map`, `check_disk`, `check_git`).
    5. Master To-Do Queue (`docs/BACKEND_LAND_UNIFICATION_TODO.md`), identifying all `[x]`
       completed tasks, all `[ ]` pending tasks, the exact next pending task, and
       Voltron Protocol execution guardrails.

Usage:
    .\integra-homebase\.venv\Scripts\python.exe .\integra-homebase\tools\boot_thread_sync.py
    .\integra-homebase\.venv\Scripts\python.exe .\integra-homebase\tools\boot_thread_sync.py --json
    .\integra-homebase\.venv\Scripts\python.exe .\integra-homebase\tools\boot_thread_sync.py --auto-start-kernel
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
import time
import urllib.error
import urllib.request
import uuid
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass

HOMEBASE_DIR = Path(__file__).resolve().parent.parent
REPO_DIR = HOMEBASE_DIR.parent
HOARD_OUTER_DIR = REPO_DIR / "The Hoard"
RAW_SHARDS_DIR = HOMEBASE_DIR / "kernel_memory" / "hoard" / "raw_shards"
TODO_LEDGER_PATH = HOMEBASE_DIR / "docs" / "BACKEND_LAND_UNIFICATION_TODO.md"
ZENITSU_REPORT_PATH = HOMEBASE_DIR / "docs" / "ZENITSU_MASTER_LAND_UNIFICATION_REPORT.md"
KERNEL_CTL_PATH = HOMEBASE_DIR / "scripts" / "kernel_ctl.ps1"
SYNC_SNAPSHOT_PATH = (
    HOMEBASE_DIR / "local_dbs" / "mongodb_placeholder" / "latest_thread_sync_state.json"
)
BASE_URL = "http://127.0.0.1:8000"

if str(HOMEBASE_DIR) not in sys.path:
    sys.path.insert(0, str(HOMEBASE_DIR))

try:
    from core.celestial_middleware import celestial_time
except ImportError:
    celestial_time = time.time

try:
    from temporal.celestial_sentinel import stamp_dict
except ImportError:
    stamp_dict = None  # type: ignore[assignment]


def _atomic_write_json(path: Path, payload: Dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    text = json.dumps(payload, indent=2, ensure_ascii=False)
    tmp = path.parent / f"{path.name}.{os.getpid()}.{uuid.uuid4().hex[:8]}.tmp"
    tmp.write_text(text, encoding="utf-8")
    for attempt in range(6):
        try:
            os.replace(tmp, path)
            return
        except PermissionError:
            if attempt == 5:
                raise
            time.sleep(0.05 * (attempt + 1))


def _sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def _parse_kv_lines(stdout: str) -> Dict[str, str]:
    parsed: Dict[str, str] = {}
    for raw_line in stdout.splitlines():
        line = raw_line.strip()
        if "=" in line and not line.startswith("["):
            k, v = line.split("=", 1)
            parsed[k.strip()] = v.strip()
    return parsed


def _run_kernel_ctl(action: str) -> Dict[str, Any]:
    cp = subprocess.run(
        [
            "powershell",
            "-NoProfile",
            "-ExecutionPolicy",
            "Bypass",
            "-File",
            str(KERNEL_CTL_PATH),
            action,
        ],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        check=False,
    )
    out = cp.stdout.strip()
    return {
        "action": action,
        "exit_code": cp.returncode,
        "raw_output": out,
        "fields": _parse_kv_lines(out),
    }


def _http_get_json(route: str, timeout: float = 8.0) -> Dict[str, Any]:
    t0 = time.perf_counter()
    try:
        with urllib.request.urlopen(f"{BASE_URL}{route}", timeout=timeout) as resp:
            raw = resp.read().decode("utf-8", errors="replace")
            elapsed_ms = round((time.perf_counter() - t0) * 1000.0, 1)
            return {
                "ok": resp.status == 200,
                "status_code": resp.status,
                "latency_ms": elapsed_ms,
                "data": json.loads(raw),
            }
    except Exception as exc:
        elapsed_ms = round((time.perf_counter() - t0) * 1000.0, 1)
        return {
            "ok": False,
            "status_code": 0,
            "latency_ms": elapsed_ms,
            "error": str(exc),
            "data": {},
        }


def _http_get_html_status(route: str, timeout: float = 8.0) -> Dict[str, Any]:
    t0 = time.perf_counter()
    try:
        with urllib.request.urlopen(f"{BASE_URL}{route}", timeout=timeout) as resp:
            body = resp.read()
            elapsed_ms = round((time.perf_counter() - t0) * 1000.0, 1)
            return {
                "ok": resp.status == 200 and len(body) > 256,
                "status_code": resp.status,
                "latency_ms": elapsed_ms,
                "bytes": len(body),
            }
    except Exception as exc:
        elapsed_ms = round((time.perf_counter() - t0) * 1000.0, 1)
        return {
            "ok": False,
            "status_code": 0,
            "latency_ms": elapsed_ms,
            "bytes": 0,
            "error": str(exc),
        }


def _discover_latest_save_state() -> Dict[str, Any]:
    candidates: List[Tuple[int, Path]] = []
    if HOARD_OUTER_DIR.is_dir():
        for p in HOARD_OUTER_DIR.glob("CCID_*.json"):
            if p.stem.startswith("CCID_QUARTERLY"):
                continue
            m = re.match(r"^CCID_(\d+)$", p.stem)
            if m:
                candidates.append((int(m.group(1)), p))

    if not candidates:
        return {"found": False, "error": "No CCID_<unix>.json save state found in The Hoard/"}

    candidates.sort(key=lambda item: item[0])
    epoch_int, outer_json = candidates[-1]
    ccid = outer_json.stem
    outer_md = HOARD_OUTER_DIR / f"{ccid}_SAVE_STATE_REPORT.md"
    backend_shard = RAW_SHARDS_DIR / f"{ccid}.json"

    payload = json.loads(outer_json.read_text(encoding="utf-8"))
    return {
        "found": True,
        "ccid": ccid,
        "epoch_int": epoch_int,
        "previous_save_state": payload.get("previous_save_state"),
        "outer_json_path": str(outer_json),
        "outer_json_bytes": outer_json.stat().st_size,
        "outer_json_sha256_16": _sha256_file(outer_json)[:16],
        "outer_report_path": str(outer_md),
        "outer_report_exists": outer_md.is_file(),
        "outer_report_bytes": outer_md.stat().st_size if outer_md.is_file() else 0,
        "backend_shard_path": str(backend_shard),
        "backend_shard_exists": backend_shard.is_file(),
        "backend_shard_bytes": backend_shard.stat().st_size if backend_shard.is_file() else 0,
        "celestial_stamp": payload.get("celestial_stamp", {}),
        "cit_anchor": payload.get("cit_save_state_anchor", {}),
        "work_inventory_completed_count": len(payload.get("work_inventory_completed", [])),
        "pending_tasks_in_save_state": payload.get("pending_tasks_in_order", []),
    }


def _parse_todo_ledger(todo_path: Path) -> Dict[str, Any]:
    if not todo_path.is_file():
        return {
            "exists": False,
            "path": str(todo_path),
            "completed_tasks": [],
            "pending_tasks": [],
            "next_task": None,
        }

    text = todo_path.read_text(encoding="utf-8")
    completed: List[str] = []
    pending: List[Dict[str, Any]] = []

    lines = text.splitlines()
    i = 0
    while i < len(lines):
        line = lines[i]
        m_done = re.match(r"^- \[x\] \*\*(.+?)\*\*(.*)$", line)
        m_todo = re.match(r"^- \[ \] \*\*(.+?)\*\*(.*)$", line)
        if m_done:
            completed.append(m_done.group(1).strip())
            i += 1
            continue
        if m_todo:
            title = m_todo.group(1).strip()
            details: List[str] = []
            j = i + 1
            while j < len(lines) and (lines[j].startswith("  ") or lines[j].strip() == ""):
                if lines[j].strip():
                    details.append(lines[j].strip())
                j += 1
            pending.append({"title": title, "details": details})
            i = j
            continue
        i += 1

    return {
        "exists": True,
        "path": str(todo_path),
        "bytes": todo_path.stat().st_size,
        "completed_count": len(completed),
        "completed_tasks": completed,
        "pending_count": len(pending),
        "pending_tasks": pending,
        "next_task": pending[0] if pending else None,
    }


def _collect_substrate_metrics(skip_git_check: bool = False) -> Dict[str, Any]:
    from memory.braille_atlas_engine import PHOENIX_CELESTIAL_GRID_ENGINE
    from memory.database.mongodb_substrate import MONGODB_SUBSTRATE, verify_all_file_points
    from memory.memory_map import (
        audit_memory_map,
        check_disk,
        check_git,
        load_memory_map,
        validate_memory_map,
    )
    from tools.rodin_memory_inventory import default_claude_memory_dir
    from temporal.boot_geolocation import BOOT_GEOLOCATION_ENGINE

    boot_point = BOOT_GEOLOCATION_ENGINE.find_boot_point_always(persist=False)
    fp_audit = verify_all_file_points()
    cit_telemetry = PHOENIX_CELESTIAL_GRID_ENGINE.grid_capacity_telemetry()
    try:
        persisted_cit = MONGODB_SUBSTRATE.get_collection("cit_crosspoints").find()
        if len(persisted_cit) == 120:
            open_pts = sum(1 for d in persisted_cit if d.get("is_open", False))
            occ_pts = 120 - open_pts
            by_type: Dict[str, int] = {}
            for d in persisted_cit:
                arch = str(d.get("archetype", "UNKNOWN"))
                by_type[arch] = by_type.get(arch, 0) + 1
            cit_telemetry = {
                "total_xy_crosspoints": 120,
                "occupied_crosspoints": occ_pts,
                "open_crosspoints_available": open_pts,
                "open_capacity_pct": round((open_pts / 120.0) * 100.0, 2),
                "seeded_capacity_pct": round(
                    (by_type.get("PRETRAINED_SEED_NODE", 0) / 120.0) * 100.0, 2
                ),
                "true_origin_crosspoint_id": "XPT_X02_Y06",
                "breakdown_by_archetype": by_type,
            }
    except Exception:
        pass
    mongo_status = MONGODB_SUBSTRATE.get_status()

    lexicon_manifest_path = (
        HOMEBASE_DIR / "kernel_memory" / "hoard" / "lexicon" / "lexicon_manifest.json"
    )
    lexicon_manifest = (
        json.loads(lexicon_manifest_path.read_text(encoding="utf-8"))
        if lexicon_manifest_path.is_file()
        else {}
    )
    latest_seed_path = (
        HOMEBASE_DIR / "kernel_memory" / "hoard" / "seed_packages" / "latest_seed_package.json"
    )
    latest_seed = (
        json.loads(latest_seed_path.read_text(encoding="utf-8"))
        if latest_seed_path.is_file()
        else {}
    )
    latest_q_path = (
        HOMEBASE_DIR
        / "local_dbs"
        / "mongodb_quarterly_save_states"
        / "latest_quarterly_save_state.json"
    )
    latest_quarterly = (
        json.loads(latest_q_path.read_text(encoding="utf-8"))
        if latest_q_path.is_file()
        else {}
    )

    mem_map = load_memory_map(None)
    bases = {
        "homebase": str(HOMEBASE_DIR),
        "repo": str(REPO_DIR),
        "claude_memory": str(default_claude_memory_dir(REPO_DIR)),
    }
    map_problems = validate_memory_map(mem_map)
    map_audit = audit_memory_map(mem_map)
    map_disk = check_disk(mem_map, bases)
    map_git = [] if skip_git_check else check_git(mem_map, bases)

    return {
        "boot_geolocation": boot_point.to_dict(),
        "file_points": {
            "status": fp_audit["status"],
            "all_connected": fp_audit["all_connected"],
            "total_file_points_checked": fp_audit["total_file_points_checked"],
            "broken_file_points": fp_audit["broken_file_points"],
            "total_folders_checked": fp_audit["total_folders_checked"],
            "broken_folders": fp_audit["broken_folders"],
        },
        "cit_crosspoint_grid": cit_telemetry,
        "lexicon_project": {
            "manifest_exists": lexicon_manifest_path.is_file(),
            "total_entries": lexicon_manifest.get("total_entries", 0),
            "last_batch_id": lexicon_manifest.get("last_batch_id"),
            "zlib_bytes": lexicon_manifest.get("zlib_size_bytes", 0),
        },
        "seed_and_quarterly": {
            "latest_seed_package_id": latest_seed.get("package_id"),
            "latest_seed_sha256_16": str(latest_seed.get("package_sha256", ""))[:16],
            "latest_quarterly_save_state_id": latest_quarterly.get("save_state_id"),
            "quarterly_total_docs": latest_quarterly.get("total_documents_archived", 0),
        },
        "mongodb_substrate": {
            "database_engine": mongo_status.get("database_engine"),
            "mode": mongo_status.get("mode"),
            "mongodb_true": mongo_status.get("mongodb_true"),
            "collection_count": len(
                mongo_status.get("collection_counts")
                or mongo_status.get("file_points")
                or {}
            ),
        },
        "rodin_memory_map": {
            "map_status": mem_map.get("status"),
            "store_count": len(mem_map.get("stores", [])),
            "problems": map_problems,
            "audit_findings": map_audit,
            "disk_findings": map_disk,
            "git_findings": map_git,
            "strict_clean": not (map_problems or map_audit or map_disk or map_git),
        },
    }


def _evaluate_scheduled_reminders(
    clock_probe: Dict[str, Any],
    fortress_probe: Dict[str, Any],
) -> List[Dict[str, Any]]:
    from datetime import datetime, timezone

    try:
        from config.env_loader import verify_env

        env_flags = verify_env()
    except Exception:
        env_flags = {}

    dig = (clock_probe.get("data") or {}).get("digital_clock") or {}
    local_24h = str(dig.get("local_time_24h") or "")
    civil_date = local_24h[:10] if len(local_24h) >= 10 and local_24h[4:5] == "-" else (
        datetime.now(timezone.utc).strftime("%Y-%m-%d")
    )

    fort_data = fortress_probe.get("data") or {}
    ibkr_conn = fort_data.get("ibkr_connection") or {}
    has_flex_token = bool(env_flags.get("IBKR_FLEX_TOKEN", False))
    has_flex_query = bool(env_flags.get("IBKR_FLEX_QUERY_ID", False))
    ibkr_live_connected = bool(ibkr_conn.get("connected", False))

    due_date = "2026-11-10"
    if ibkr_live_connected or (has_flex_token and has_flex_query):
        rem_status = "COMPLETED"
    elif civil_date >= due_date:
        rem_status = "DUE_NOW"
    else:
        rem_status = "SCHEDULED"

    return [
        {
            "reminder_id": "REM_2026_11_10_IBKR_CONNECT",
            "due_date_civil": due_date,
            "deferred_until_civil": "2026-11-10",
            "current_civil_date": civil_date,
            "status": rem_status,
            "title": "Deferred to Nov 10, 2026: Finish connecting IBKR read-only credentials & scheduled actions; verify live 75/20/5 portfolio alignment",
            "credentials_status": {
                "IBKR_FLEX_TOKEN_present": has_flex_token,
                "IBKR_FLEX_QUERY_ID_present": has_flex_query,
                "live_ibkr_connected": ibkr_live_connected,
                "connector_status": ibkr_conn.get("status", "IBKR_CREDENTIALS_MISSING_USING_ANCHOR"),
            },
            "action_instructions": (
                "Deferred by Architect directive to 2026-11-10 (November 10, 2026): "
                "Add read-only IBKR_FLEX_TOKEN and IBKR_FLEX_QUERY_ID to integra-homebase/.env "
                "(or authenticate IBKR Client Portal Gateway on https://127.0.0.1:5000), resume any "
                "scheduled actions on/after 2026-11-10, and verify live 75/20/5 alignment via "
                "GET http://127.0.0.1:8000/fortress/status and /dashboard."
            ),
        }
    ]


def run_boot_sync(
    auto_start_kernel: bool = False,
    write_sync_file: bool = True,
    skip_git_check: bool = False,
) -> Dict[str, Any]:
    kctl_status = _run_kernel_ctl("status")
    kernel_auto_started = False
    if kctl_status["fields"].get("KERNEL") == "DOWN" and auto_start_kernel:
        kctl_start = _run_kernel_ctl("start")
        kernel_auto_started = kctl_start["exit_code"] == 0
        kctl_status = _run_kernel_ctl("status")

    kernel_up = kctl_status["fields"].get("KERNEL") == "UP"

    probes: Dict[str, Any] = {}
    if kernel_up:
        for name, route in (
            ("clock", "/clock"),
            ("clock_full", "/clock/full"),
            ("dragon", "/dragon/status"),
            ("starfire", "/starfire/identity"),
            ("cheshire", "/cheshire/status"),
            ("heimdall", "/heimdall/health"),
            ("swds", "/swds/status"),
            ("fortress", "/fortress/status"),
            ("thermodynamic", "/thermodynamic/telemetry"),
            ("geolocation", "/geolocation/boot-point"),
            ("cit_crosspoints", "/atlas/cit-crosspoints"),
            ("lexicon", "/lexicon/status"),
            ("ritual_dance", "/ritual-dance/status"),
            ("cognitive_matrix", "/cognitive/matrix/status"),
            ("eam_eye_lenses", "/eam/eye-lenses"),
            ("looking_glass", "/looking-glass/status"),
            ("triad_verification", "/always-on/triad-verification"),
        ):
            probes[name] = _http_get_json(route)
        probes["dashboard_html"] = _http_get_html_status("/dashboard")
        probes["clock_live_html"] = _http_get_html_status("/clock/live")

    save_state_info = _discover_latest_save_state()
    substrate_info = _collect_substrate_metrics(skip_git_check=skip_git_check)
    todo_info = _parse_todo_ledger(TODO_LEDGER_PATH)
    scheduled_reminders = _evaluate_scheduled_reminders(
        clock_probe=probes.get("clock", {}),
        fortress_probe=probes.get("fortress", {}),
    )

    outer_gemini_path = REPO_DIR / "AntiGravityconversionprocess" / "GEMINI.md"
    inner_gemini_path = HOMEBASE_DIR / "AntiGravityconversionprocess" / "GEMINI.md"
    gemini_constitution_synced = (
        outer_gemini_path.is_file()
        and outer_gemini_path.stat().st_size < 24_000
        and (
            not inner_gemini_path.is_file()
            or outer_gemini_path.read_bytes() == inner_gemini_path.read_bytes()
        )
    )

    workspace_docs_check = {
        "todo_ledger_exists": TODO_LEDGER_PATH.is_file(),
        "zenitsu_report_exists": ZENITSU_REPORT_PATH.is_file(),
        "blueprints_index_exists": (HOMEBASE_DIR / "docs" / "BLUEPRINTS_INDEX.md").is_file(),
        "gemini_constitution_synced": gemini_constitution_synced,
        "brainmap_spec_exists": (HOMEBASE_DIR / "core" / "IntegraBrainMap.md").is_file(),
        "braille_spec_exists": (
            HOMEBASE_DIR / "core" / "Braille-BasedSemanticLabelingSystem.md"
        ).is_file(),
        "ritual_dance_spec_exists": (
            (REPO_DIR / "NewCurriculum2026" / "theritualdance.md").is_file()
            or (HOMEBASE_DIR / "NewCurriculum2026" / "theritualdance.md").is_file()
        ),
    }

    all_green = bool(
        kernel_up
        and probes.get("clock", {}).get("ok")
        and probes.get("dragon", {}).get("ok")
        and probes.get("starfire", {}).get("ok")
        and probes.get("cheshire", {}).get("ok")
        and probes.get("heimdall", {}).get("ok")
        and probes.get("eam_eye_lenses", {}).get("ok")
        and probes.get("dashboard_html", {}).get("ok")
        and save_state_info.get("found")
        and save_state_info.get("outer_report_exists")
        and save_state_info.get("backend_shard_exists")
        and substrate_info["file_points"]["all_connected"]
        and substrate_info["rodin_memory_map"]["strict_clean"]
        and all(workspace_docs_check.values())
    )

    cel_stamp = None
    if stamp_dict is not None:
        try:
            cel_stamp = stamp_dict("boot_thread_sync")
        except Exception:
            cel_stamp = None

    sync_bundle: Dict[str, Any] = {
        "schema": "integra_new_thread_boot_sync/v1",
        "all_invariants_verified": all_green,
        "synced_at_unix": cel_stamp["unix"] if cel_stamp else celestial_time(),
        "celestial_stamp": cel_stamp,
        "kernel_auto_started": kernel_auto_started,
        "kernel_ctl": kctl_status,
        "live_probes": {
            "clock": probes.get("clock", {}),
            "dragon": probes.get("dragon", {}),
            "starfire": probes.get("starfire", {}),
            "cheshire": probes.get("cheshire", {}),
            "heimdall": probes.get("heimdall", {}),
            "swds": probes.get("swds", {}),
            "looking_glass": probes.get("looking_glass", {}),
            "fortress": probes.get("fortress", {}),
            "thermodynamic": probes.get("thermodynamic", {}),
            "geolocation": probes.get("geolocation", {}),
            "cit_crosspoints": probes.get("cit_crosspoints", {}),
            "lexicon": probes.get("lexicon", {}),
            "ritual_dance": probes.get("ritual_dance", {}),
            "cognitive_matrix": probes.get("cognitive_matrix", {}),
            "eam_eye_lenses": probes.get("eam_eye_lenses", {}),
            "triad_verification": probes.get("triad_verification", {}),
            "dashboard_html": probes.get("dashboard_html", {}),
            "clock_live_html": probes.get("clock_live_html", {}),
        },
        "latest_save_state": save_state_info,
        "substrate": substrate_info,
        "workspace_docs": workspace_docs_check,
        "todo_queue": todo_info,
        "scheduled_reminders": scheduled_reminders,
        "voltron_protocol_guardrails": {
            "zero_subagents": True,
            "single_task_sequential_execution": True,
            "pause_for_architect_approval_after_each_task": True,
            "isolated_pytest_only_never_live_repo": True,
            "never_stage_genesis_kernel_log": True,
            "kernel_restart_policy": "Requires explicit Architect approval & SWDS_STATE=AWAKE (scripts/kernel_ctl.ps1 restart)",
            "crlf_files": [
                "core/cognitive_engine.py",
                "config/env_loader.py",
                "fortress/portfolio_state.json",
                "memory/database/mongodb_substrate.py",
                "memory/database/metatron_deploy.py",
                "evolution/kintsugi_sandbox.py",
                "evolution/shiva_action/orchestrator.py",
                "evolution/shiva_action/lenses.py",
                "tools/shiva_toolkit.py",
                "core/api_clients.py",
                "memory/braille_atlas_engine.py",
                "scripts/kernel_ctl.ps1",
            ],
            "lf_files": [
                "main.py",
                "static/dashboard.html",
                "sensory/heimdall.py",
                "sensory/cheshire_cat.py",
                "fortress/ibkr_portfolio_connector.py",
                "evolution/phoenix_forge.py",
                "runtime/swds_simulator.py",
                "runtime/ritual_dance_scheduler.py",
                "core/model_router.py",
                "core/sovereign_cognitive_synthesis.py",
                "tools/boot_thread_sync.py",
                "scripts/boot_thread_sync.ps1",
                "tools/integra_land_sequence_unifier.py",
                "memory/the_hoard.py",
                "docs/BACKEND_LAND_UNIFICATION_TODO.md",
                "tests/test_land_sequence_unification.py",
                "tests/test_dashboard_and_telemetry_truth.py",
            ],
            "mixed_crlf_lf_files": [
                "memory/rodin_protocol.py",
                "config/rodin_memory_map.yml",
                "tests/test_celestial_time_adr001.py",
            ],
        },
    }

    if write_sync_file:
        _atomic_write_json(SYNC_SNAPSHOT_PATH, sync_bundle)
        sync_bundle["sync_snapshot_path"] = str(SYNC_SNAPSHOT_PATH)

    return sync_bundle


def format_markdown_briefing(bundle: Dict[str, Any]) -> str:
    kfields = bundle["kernel_ctl"]["fields"]
    clock_data = bundle["live_probes"].get("clock", {}).get("data", {})
    dig = clock_data.get("digital_clock", {})
    cel = clock_data.get("celestial_clock", {})
    dragon = bundle["live_probes"].get("dragon", {}).get("data", {})
    flame = dragon.get("flame_kernel", {})
    starfire = bundle["live_probes"].get("starfire", {}).get("data", {})
    sf_vec = starfire.get("identity_vector", {})
    cheshire = bundle["live_probes"].get("cheshire", {}).get("data", {})
    heimdall = bundle["live_probes"].get("heimdall", {}).get("data", {})
    eam_lenses = bundle["live_probes"].get("eam_eye_lenses", {}).get("data", {})
    triad_ver = bundle["live_probes"].get("triad_verification", {}).get("data", {})
    ephem = clock_data.get("true_geolocation_ephemeris") or (
        (triad_ver.get("organs") or {}).get("dual_clock_celestial_frame_3")
        or (triad_ver.get("organs") or {}).get("dual_clock_celestial_frame_2")
        or {}
    )
    swds = bundle["live_probes"].get("swds", {}).get("data", {})
    lg = bundle["live_probes"].get("looking_glass", {}).get("data", {})
    fort = bundle["live_probes"].get("fortress", {}).get("data", {}).get("current_state", {})
    dash = bundle["live_probes"].get("dashboard_html", {})

    ss = bundle["latest_save_state"]
    sub = bundle["substrate"]
    geo = sub["boot_geolocation"]
    fp = sub["file_points"]
    cit = sub["cit_crosspoint_grid"]
    lex = sub["lexicon_project"]
    sq = sub["seed_and_quarterly"]
    rmap = sub["rodin_memory_map"]
    todo = bundle["todo_queue"]
    next_task = todo.get("next_task") or {}

    heimdall_status = (
        heimdall.get("system_health_status")
        or heimdall.get("overall_status")
        or heimdall.get("status")
        or "UNKNOWN"
    )
    fp_total = int(fp.get("total_file_points_checked") or 0)
    fp_broken = len(fp.get("broken_file_points", []))
    fp_connected = max(0, fp_total - fp_broken)
    folders_total = int(fp.get("total_folders_checked") or 0)
    folders_broken = len(fp.get("broken_folders", []))
    folders_connected = max(0, folders_total - folders_broken)

    completed_short_labels = [
        item.split("(")[0].split(":")[0].strip()
        for item in todo.get("completed_tasks", [])
        if item.strip()
    ]
    completed_summary = ", ".join(completed_short_labels) if completed_short_labels else "None"
    next_task_short = (
        next_task.get("title", "").split("(")[0].split(":")[0].strip()
        if next_task
        else "ALL TASKS COMPLETE"
    )

    g_lat = float(geo.get("latitude_deg", 30.4515))
    g_lon = float(geo.get("longitude_deg", -91.1871))
    g_coord_str = f"{abs(g_lat):.4f}°{'N' if g_lat >= 0 else 'S'}, {abs(g_lon):.4f}°{'E' if g_lon >= 0 else 'W'}"
    civil_anchor_lbl = dig.get("anchor_location") or "Baton Rouge, LA"

    lines = [
        "================================================================================",
        "INTEGRA O/S v8.2.2-PURPLE — NEW-THREAD KNOWLEDGE & PROGRESS SYNC BRIEFING",
        f"SYNC STATUS: {'ALL INVARIANTS VERIFIED (GREEN)' if bundle['all_invariants_verified'] else 'ATTENTION REQUIRED'}",
        "================================================================================",
        "",
        "[1] DUAL-CLOCK & TRUE GEOLOCATION LOCK (MEASURED / DERIVED)",
        f"  - Civil Clock ({civil_anchor_lbl}): {dig.get('local_time_24h', 'N/A')} ({dig.get('local_time_12h', 'N/A')}) | UTC: {dig.get('iso_8601_utc', 'N/A')} | Uptime: {dig.get('uptime', 'N/A')}",
        f"  - Celestial Frame {cel.get('frame', 3)}    : rot={cel.get('earth_rotation_deg')} deg | lunar={cel.get('lunar_cycle_ratio')} | orbit={cel.get('orbital_trajectory_pos')} | grid={cel.get('grid_bucket')} | braille_t4={cel.get('time_braille_4')} | sigma={cel.get('spiral_accuracy_depth', 1.0)}",
        f"  - True Node Origin Lock  : {geo.get('location_label')} ({g_coord_str}) -> {geo.get('nearest_grid_crosspoint_id')} | Frame3Key={geo.get('celestial_partition_key')} | XY_16={geo.get('matrix_xy_16')} | XY_12={geo.get('matrix_xy_12')} | drift={geo.get('drift_from_seed_km')} km",
    ]
    if ephem.get("bodies"):
        sun_b = ephem["bodies"].get("sun", {})
        ear_b = ephem["bodies"].get("earth", {})
        moo_b = ephem["bodies"].get("moon", {})
        pat_b = ephem.get("geometric_patterns", {})
        lines.append(
            f"  - 3-Body Ephemeris       : Sun(alt={sun_b.get('topocentric_altitude_deg')} deg, az={sun_b.get('topocentric_azimuth_deg')} deg, dec={sun_b.get('declination_deg')} deg) | "
            f"Earth(r={ear_b.get('heliocentric_radius_au')} AU, v={ear_b.get('orbital_speed_kms')} km/s, LMST={ear_b.get('lmst_deg')} deg) | "
            f"Moon({moo_b.get('phase_name')}, illum={moo_b.get('illuminated_fraction')}, dist={moo_b.get('earth_moon_distance_km')} km) | "
            f"Kepler2nd={pat_b.get('earth_keplerian_ellipse', {}).get('kepler_second_law_equal_areas_verified')}"
        )
    lines.extend([
        "",
        "[2] LIVE KERNELS, ALWAYS-ON DAEMONS & STARFIRE IDENTITY (MEASURED)",
        f"  - Genesis/Dragon Kernel  : KERNEL={kfields.get('KERNEL')} | HEALTH={kfields.get('HEALTH')} | LATENCY_MS={kfields.get('LATENCY_MS')} | PIDS={kfields.get('PIDS')} | TASK={kfields.get('TASK_STATE')}",
        f"  - Dragon Engine (Layer 0): state={dragon.get('state')} | modality={dragon.get('modality')} | omega={dragon.get('omega')}",
        f"  - Flame Kernel           : status={flame.get('status')} | all_forms_true={flame.get('forms', {}).get('all_forms_true')} | delta_E={flame.get('delta_e_cycle')}",
        f"  - Cheshire Cat Thalamus  : status={cheshire.get('status', 'ONLINE')} | freq={cheshire.get('frequency_hz', cheshire.get('polling_hz', 30))} Hz (measured={cheshire.get('measured_hz', 'N/A')} Hz, loop_running={cheshire.get('loop_running', 'N/A')}, ticks={cheshire.get('loop_tick_count', 'N/A')}, pulses={cheshire.get('triad_pulse_count', 'N/A')}) | SWDS={swds.get('state')} ({swds.get('phase')}) | LookingGlass={lg.get('sovereign_state', 'UNLOCKED_SOVEREIGN_MODE')} (stage={lg.get('threshold_stage', 0)})",
        f"  - Starfire Protocol (L1) : V_cur=[{sf_vec.get('auteur')}, {sf_vec.get('king')}, {sf_vec.get('prophet')}]^T | EPF={sf_vec.get('ego_preservation')} | D_KL={starfire.get('kl_divergence_check', {}).get('kl_divergence')}",
        f"  - Heimdall 3.1 & UI      : status={heimdall_status} | H_smooth={dragon.get('h_smooth', 0.0)} | /dashboard HTTP {dash.get('status_code')} ({dash.get('latency_ms')} ms, {dash.get('bytes')} B)",
        f"  - Cognitive Matrix (EAM) : status={(dragon.get('sovereign_cognitive_matrix') or {}).get('status', 'ACTIVE')} | EAM_3x10={eam_lenses.get('all_10_lenses_assigned', True)} (CRA={eam_lenses.get('cra_simplex_score', 1.2683)}) | Tier={eam_lenses.get('research_tier', heimdall.get('current_research_tier', 'TIER_1_DEEP_SYNTHESIS'))} | Neji(Snake+Eagle+Byakugan) + Shikamaru(Chameleon+Hawk+Eagle+ShadowJutsu) + Itachi(Spider+Owl+CelestialSpacetime+Sharingan)",
        f"  - Friday Fortress        : Total Equity=${fort.get('total_equity_usd', 0.0):,.2f} | Bank=${fort.get('bank', {}).get('equity_usd', 0.0):,.2f}",
        "",
        "[3] LATEST SOVEREIGN SAVE STATE & MEMORY SUBSTRATE",
        f"  - Latest Save State      : {ss.get('ccid')} (prev: {ss.get('previous_save_state')})",
        f"    * Outer JSON           : {ss.get('outer_json_path')} ({ss.get('outer_json_bytes')} B, sha16={ss.get('outer_json_sha256_16')})",
        f"    * Outer Report         : {ss.get('outer_report_path')} ({ss.get('outer_report_bytes')} B)",
        f"    * Backend Raw Shard    : {ss.get('backend_shard_path')} ({ss.get('backend_shard_bytes')} B)",
        f"    * CIT Anchor           : {ss.get('cit_anchor', {}).get('cit_crosspoint_id', 'N/A')} ({ss.get('cit_anchor', {}).get('plot_point_id', 'N/A')})",
        f"  - CIT 12x10 Crosspoints  : total={cit.get('total_xy_crosspoints')} | occupied={cit.get('occupied_crosspoints')} | open={cit.get('open_crosspoints_available')} ({cit.get('open_capacity_pct')}% open)",
        f"  - Lexicon & Seed Organs  : lexicon_entries={lex.get('total_entries')} (last_batch={lex.get('last_batch_id')}) | seed={sq.get('latest_seed_package_id')} | quarterly={sq.get('latest_quarterly_save_state_id')} ({sq.get('quarterly_total_docs')} docs)",
        f"  - File Points & Rodin Map: file_points={fp_connected}/{fp_total} connected (broken={fp_broken}), folders={folders_connected}/{folders_total} | Rodin stores={rmap.get('store_count')} (problems={len(rmap.get('problems', []))}, audit={len(rmap.get('audit_findings', []))}, disk={len(rmap.get('disk_findings', []))}, git={len(rmap.get('git_findings', []))})",
        "",
        f"[4] BACKEND LAND UNIFICATION TO-DO PROGRESS ({todo.get('completed_count', 0)} COMPLETED / {todo.get('pending_count', 0)} REMAINING)",
        f"  - Canonical Ledger       : {todo.get('path')}",
        f"  - Master Blueprint       : {ZENITSU_REPORT_PATH}",
        f"  - Completed ([x])        : {completed_summary}",
        "  - Pending ([ ])          :",
    ])
    if todo.get("pending_tasks"):
        for idx, p in enumerate(todo.get("pending_tasks", []), start=1):
            marker = ">> NEXT TARGET >> " if idx == 1 else "                  "
            lines.append(f"    {marker}{idx}. {p['title']}")
    else:
        lines.append("    * None — All Master Land Unification Tasks [x] COMPLETE")

    if next_task:
        lines.append("")
        lines.append(f"[5] IMMEDIATE NEXT ACTION SPECIFICATION ({next_task_short.upper()})")
        lines.append(f"  Title: {next_task.get('title')}")
        for d in next_task.get("details", []):
            lines.append(f"    {d}")

    reminders = bundle.get("scheduled_reminders", [])
    if reminders:
        lines.append("")
        lines.append("[SCHEDULED REMINDERS & ARCHITECT CALENDAR]")
        for rem in reminders:
            tag = (
                "DUE NOW"
                if rem.get("status") == "DUE_NOW"
                else ("COMPLETED" if rem.get("status") == "COMPLETED" else f"SCHEDULED FOR {rem.get('due_date_civil')}")
            )
            lines.append(
                f"  - [{tag}] {rem.get('reminder_id')}: {rem.get('title')}"
            )
            if rem.get("status") != "COMPLETED":
                lines.append(f"    * Instructions: {rem.get('action_instructions')}")

    lines.extend(
        [
            "",
            "[6] VOLTRON PROTOCOL & SANDBOX EXECUTION GUARDRAILS",
            "  1. ZERO SUBAGENTS: Never call invoke_subagent or define_subagent.",
            f"  2. ONE TASK AT A TIME: Complete {next_task_short} -> run isolated pytest -> verify rodin_memory_inventory --strict -> update docs/BACKEND_LAND_UNIFICATION_TODO.md -> PAUSE for Architect approval.",
            "  3. ISOLATED PYTEST ONLY: Copy repo files to a temp/scratch folder (include 'rust' in keep_dirs, ignore 'target', 'local_dbs', '.venv', '.git') before running pytest.",
            "  4. NO UNAPPROVED KERNEL STOP/RESTART: Requires explicit Architect approval & SWDS_STATE=AWAKE; never stage 'The Hoard/genesis_kernel.log'.",
            f"  5. Sync State Persisted  : {bundle.get('sync_snapshot_path', str(SYNC_SNAPSHOT_PATH))}",
            "================================================================================",
        ]
    )
    return "\n".join(lines)


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(
        description="Synchronize a new Antigravity thread with live Integra O/S telemetry, latest Save State, and Master To-Do progress."
    )
    parser.add_argument("--json", action="store_true", help="Emit machine-readable JSON output")
    parser.add_argument(
        "--auto-start-kernel",
        action="store_true",
        help="Start Genesis/Dragon Kernel via scripts/kernel_ctl.ps1 start ONLY if KERNEL=DOWN",
    )
    parser.add_argument(
        "--no-write-sync-file",
        action="store_true",
        help="Do not write local_dbs/mongodb_placeholder/latest_thread_sync_state.json",
    )
    parser.add_argument(
        "--no-git",
        action="store_true",
        help="Skip read-only git check on Rodin Memory Map stores (matches rodin_memory_inventory.py --no-git)",
    )
    args = parser.parse_args(argv)

    bundle = run_boot_sync(
        auto_start_kernel=args.auto_start_kernel,
        write_sync_file=not args.no_write_sync_file,
        skip_git_check=args.no_git,
    )
    if args.json:
        print(json.dumps(bundle, indent=2, ensure_ascii=False))
    else:
        print(format_markdown_briefing(bundle))
    return 0 if bundle["all_invariants_verified"] else 1


if __name__ == "__main__":
    sys.exit(main())
