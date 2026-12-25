"""
INTEGRA O/S: CANONICAL RE-EXPORT SHIM — NEW-THREAD BOOT SYNC
Module: orchestration/boot_thread_sync.py
Canonical Authority: tools/boot_thread_sync.py

Eliminates duplicate 758-line drift between `orchestration/boot_thread_sync.py`
and `tools/boot_thread_sync.py` while preserving backward-compatible imports and CLI execution.
"""

from __future__ import annotations

from pathlib import Path
import sys

HOMEBASE_DIR = Path(__file__).resolve().parent.parent
if str(HOMEBASE_DIR) not in sys.path:
    sys.path.insert(0, str(HOMEBASE_DIR))

from tools.boot_thread_sync import (  # noqa: E402,F401
    BASE_URL,
    HOARD_OUTER_DIR,
    KERNEL_CTL_PATH,
    RAW_SHARDS_DIR,
    REPO_DIR,
    SYNC_SNAPSHOT_PATH,
    TODO_LEDGER_PATH,
    ZENITSU_REPORT_PATH,
    _collect_substrate_metrics,
    _discover_latest_save_state,
    _evaluate_scheduled_reminders,
    _parse_todo_ledger,
    format_markdown_briefing,
    main,
    run_boot_sync,
)

__all__ = [
    "BASE_URL",
    "HOMEBASE_DIR",
    "HOARD_OUTER_DIR",
    "KERNEL_CTL_PATH",
    "RAW_SHARDS_DIR",
    "REPO_DIR",
    "SYNC_SNAPSHOT_PATH",
    "TODO_LEDGER_PATH",
    "ZENITSU_REPORT_PATH",
    "format_markdown_briefing",
    "main",
    "run_boot_sync",
]


if __name__ == "__main__":
    sys.exit(main())
