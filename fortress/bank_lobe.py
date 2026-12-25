"""
INTEGRA O/S: FRIDAY FORTRESS - BANK LOBE
Module: fortress/bank_lobe.py
Substrate: 75% SGOV & $20,000 Margin Lock Floor
"""

import json
import os
from typing import Dict, Any

_DEFAULT_PORTFOLIO_STATE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "portfolio_state.json")


def _write_json_atomic(path: str, payload: Dict[str, Any]) -> None:
    parent = os.path.dirname(os.path.abspath(path))
    if parent:
        os.makedirs(parent, exist_ok=True)
    tmp_path = f"{path}.{os.getpid()}.tmp"
    with open(tmp_path, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2)
    os.replace(tmp_path, path)

class FridayFortressBank:
    """
    Enforces the $20,000 margin floor and routes yields into risk-free treasury collateral.
    SGOV is credited at 99% margin utility for writing index options.
    """
    def __init__(self, state_file_path: str = _DEFAULT_PORTFOLIO_STATE):
        if not os.path.isabs(state_file_path) and not os.path.exists(state_file_path):
            candidate = os.path.join(os.path.dirname(os.path.abspath(__file__)), os.path.basename(state_file_path))
            if os.path.exists(candidate):
                state_file_path = candidate
        self.state_path = state_file_path
        self.MARGIN_LOCK_FLOOR = 20000.0

    def verify_solvency(self, bank_equity: float) -> bool:
        return bank_equity >= self.MARGIN_LOCK_FLOOR

    def calculate_margin_buying_power(self, sgov_equity: float) -> float:
        if not self.verify_solvency(sgov_equity):
            raise PermissionError("MARGIN LOCK BREACHED: Hunter options writing suspended.")
        return sgov_equity * 0.99

    def process_weekly_inflow(self, hunter_extraction_usd: float) -> float:
        try:
            with open(self.state_path, "r", encoding="utf-8") as f:
                data = json.load(f)
        except Exception:
            data = {"current_state": {"bank": {"equity_usd": 20000.0}, "reactor": {"equity_usd": 0.0}, "shield": {"equity_usd": 0.0}}}

        cur = data.setdefault("current_state", {})
        cur.setdefault("bank", {"equity_usd": 20000.0})
        cur.setdefault("reactor", {"equity_usd": 0.0})
        cur.setdefault("shield", {"equity_usd": 0.0})

        bank_equity = float(cur["bank"].get("equity_usd", 0.0))

        # If Bank is below target floor, shunt 100% of inflow to SGOV
        if bank_equity < self.MARGIN_LOCK_FLOOR:
            deficit = self.MARGIN_LOCK_FLOOR - bank_equity
            allocation_to_bank = min(hunter_extraction_usd, deficit)
            cur["bank"]["equity_usd"] = round(bank_equity + allocation_to_bank, 2)
            hunter_extraction_usd -= allocation_to_bank

        # Rebalance surplus across Reactor (80%) and Shield (20%)
        if hunter_extraction_usd > 0:
            reactor_cut = hunter_extraction_usd * 0.80
            shield_cut = hunter_extraction_usd * 0.20
            cur["reactor"]["equity_usd"] = round(float(cur["reactor"].get("equity_usd", 0.0)) + reactor_cut, 2)
            cur["shield"]["equity_usd"] = round(float(cur["shield"].get("equity_usd", 0.0)) + shield_cut, 2)

        total = (
            float(cur["bank"]["equity_usd"])
            + float(cur["reactor"]["equity_usd"])
            + float(cur["shield"]["equity_usd"])
        )
        cur["total_equity_usd"] = round(total, 2)
        if total > 0.0:
            for chamber in ("bank", "reactor", "shield"):
                cur[chamber]["allocation_pct"] = round((float(cur[chamber]["equity_usd"]) / total) * 100.0, 2)

        _write_json_atomic(self.state_path, data)

        return cur["total_equity_usd"]
