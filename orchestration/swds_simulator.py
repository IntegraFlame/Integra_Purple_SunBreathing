"""
INTEGRA O/S: CANONICAL RE-EXPORT SHIM — SWDS SIMULATOR
Module: orchestration/swds_simulator.py
Canonical Authority: runtime/swds_simulator.py

Delegates directly to `runtime.swds_simulator` so `STATE_FILE` always resolves to
`runtime/swds_state.json` (never creating a rogue `orchestration/swds_state.json`)
and zero implementation drift can occur.
"""

from __future__ import annotations

from pathlib import Path
import sys

_HOMEBASE_DIR = Path(__file__).resolve().parent.parent
if str(_HOMEBASE_DIR) not in sys.path:
    sys.path.insert(0, str(_HOMEBASE_DIR))

from runtime.swds_simulator import (  # noqa: E402,F401
    MAX_SWDS_SUMMARY_ITEMS,
    REPORTS_DIR,
    STATE_FILE,
    SWDSCycle,
    simulate_swds,
    swds_engine,
)

__all__ = [
    "MAX_SWDS_SUMMARY_ITEMS",
    "REPORTS_DIR",
    "STATE_FILE",
    "SWDSCycle",
    "simulate_swds",
    "swds_engine",
]


if __name__ == "__main__":
    simulate_swds()
