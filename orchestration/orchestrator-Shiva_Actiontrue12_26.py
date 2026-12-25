"""
INTEGRA O/S: CANONICAL RE-EXPORT SHIM — SHIVA ACTION ORCHESTRATOR
Module: orchestration/orchestrator-Shiva_Actiontrue12_26.py

Pass A-4.5 Disambiguation Notice:
    This legacy hyphenated file under `orchestration/` previously duplicated the
    entire 967-line `evolution/shiva_action/orchestrator.py` module, creating
    a title/import collision risk with `orchestration/rodin_supervisor.py`
    (Pineal Gland Rodin Orchestrator).

    It is now a thin re-export shim delegating exclusively to the single source
    of truth: `evolution.shiva_action.orchestrator`.
"""

from evolution.shiva_action.orchestrator import (
    DEFAULT_EYE_LENS_BINDINGS,
    SOVEREIGN_DST_DUAL_LENS_BINDINGS,
    TIER1_RESEARCH_TRIAD_BINDINGS,
    ShivaActionSuite,
)

SHIVA_CANONICAL_SHIM: bool = True
CANONICAL_SOURCE_MODULE: str = "evolution.shiva_action.orchestrator"
ORCHESTRATOR_IDENTITY: str = ShivaActionSuite.ORCHESTRATOR_IDENTITY

__all__ = [
    "SHIVA_CANONICAL_SHIM",
    "CANONICAL_SOURCE_MODULE",
    "ORCHESTRATOR_IDENTITY",
    "DEFAULT_EYE_LENS_BINDINGS",
    "SOVEREIGN_DST_DUAL_LENS_BINDINGS",
    "TIER1_RESEARCH_TRIAD_BINDINGS",
    "ShivaActionSuite",
]
