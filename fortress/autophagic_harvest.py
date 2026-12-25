"""
INTEGRA O/S: FRIDAY FORTRESS - AUTOPHAGIC HARVEST
Module: fortress/autophagic_harvest.py
Protocol: Protocol B (Annual Late December Rebalancing)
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

class AutophagicHarvestProtocol:
    """
    Protocol B: The Cannibal Rebalancing Mechanic.
    Executed annually in late December:
    - 50% ABBV liquidation (ABBV is 20% of Reactor -> 10% total Reactor equity)
    - 25% JNJ liquidation (JNJ is 10% of Reactor -> 2.5% total Reactor equity)
    Total harvested capital is flushed directly into SGOV (The Bank).
    """
    def __init__(self, state_file_path: str = _DEFAULT_PORTFOLIO_STATE):
        if not os.path.isabs(state_file_path) and not os.path.exists(state_file_path):
            candidate = os.path.join(os.path.dirname(os.path.abspath(__file__)), os.path.basename(state_file_path))
            if os.path.exists(candidate):
                state_file_path = candidate
        self.state_path = state_file_path

    def execute_december_harvest(self) -> Dict[str, Any]:
        try:
            with open(self.state_path, "r", encoding="utf-8") as f:
                data = json.load(f)
        except Exception:
            data = {
                "current_state": {
                    "reactor": {"equity_usd": 5000.0},
                    "bank": {"equity_usd": 20000.0},
                    "shield": {"equity_usd": 0.0},
                }
            }

        cur = data.setdefault("current_state", {})
        cur.setdefault("reactor", {"equity_usd": 5000.0})
        cur.setdefault("bank", {"equity_usd": 20000.0})
        cur.setdefault("shield", {"equity_usd": 0.0})

        reactor_equity = float(cur["reactor"].get("equity_usd", 0.0))

        abbv_harvest = reactor_equity * 0.20 * 0.50
        jnj_harvest = reactor_equity * 0.10 * 0.25
        total_harvested = abbv_harvest + jnj_harvest

        cur["reactor"]["equity_usd"] = round(reactor_equity - total_harvested, 2)
        cur["bank"]["equity_usd"] = round(float(cur["bank"].get("equity_usd", 0.0)) + total_harvested, 2)

        total = (
            float(cur["bank"]["equity_usd"])
            + float(cur["reactor"]["equity_usd"])
            + float(cur["shield"].get("equity_usd", 0.0))
        )
        cur["total_equity_usd"] = round(total, 2)
        if total > 0.0:
            for chamber in ("bank", "reactor", "shield"):
                if isinstance(cur.get(chamber), dict) and "equity_usd" in cur[chamber]:
                    cur[chamber]["allocation_pct"] = round((float(cur[chamber]["equity_usd"]) / total) * 100.0, 2)

        try:
            _write_json_atomic(self.state_path, data)
        except Exception:
            pass

        return {
            "abbv_harvested_usd": round(abbv_harvest, 2),
            "jnj_harvested_usd": round(jnj_harvest, 2),
            "total_flushed_to_bank_usd": round(total_harvested, 2),
            "post_harvest_bank_usd": cur["bank"]["equity_usd"],
            "post_harvest_total_equity_usd": cur["total_equity_usd"],
            "margin_lock_floor_satisfied": cur["bank"]["equity_usd"] >= 20000.0,
        }
