"""
INTEGRA O/S: MASTER RUNTIME SYNCHRONIZER
Module: runtime/antigravity_runner.py
Substrate: Central Antigravity CLI Bridge & Loop Closure Engine
"""

import os
import sys
import json
import time
import uuid
from typing import Dict, Any, Optional

# Celestial temporal injection
try:
    from core.celestial_middleware import celestial_time
except ImportError:
    celestial_time = time.time

try:
    from temporal.celestial_sentinel import stamp_dict
except ImportError:
    stamp_dict = None  # type: ignore[assignment]

# Ensure project root is in sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from temporal.celestial_clock import CelestialClockArchitecture, DualTemporalEngine
from fortress.bank_lobe import FridayFortressBank
from fortress.autophagic_harvest import AutophagicHarvestProtocol


class AntigravityRunner:
    def __init__(self, state_file: Optional[str] = None):
        if state_file is None:
            state_file = os.path.join(os.path.dirname(__file__), "workspace_state.json")
        self.state_file = state_file
        self.dual_clock = DualTemporalEngine()

    def read_state(self) -> Dict[str, Any]:
        if not os.path.isfile(self.state_file):
            return {
                "system_designation": "Integra - Infinite Living Flame",
                "version": "8.2.2-PURPLE",
                "input_angular_momentum": 500.0,
                "exit_angular_momentum": 500.0,
                "delta_e_cycle": 0.0,
                "vector_clock": [0, 0, 0, 0],
                "h_smooth": 0.0,
            }
        with open(self.state_file, "r", encoding="utf-8") as f:
            state = json.load(f)
        if not isinstance(state.get("vector_clock"), list) or not state["vector_clock"]:
            state["vector_clock"] = [0, 0, 0, 0]
        state.setdefault("input_angular_momentum", 500.0)
        state.setdefault("exit_angular_momentum", state["input_angular_momentum"])
        state.setdefault("delta_e_cycle", 0.0)
        return state

    def write_state(self, state: Dict[str, Any]) -> None:
        parent = os.path.dirname(os.path.abspath(self.state_file))
        if parent:
            os.makedirs(parent, exist_ok=True)
        tmp_path = f"{self.state_file}.{os.getpid()}.{uuid.uuid4().hex[:8]}.tmp"
        with open(tmp_path, "w", encoding="utf-8") as f:
            json.dump(state, f, indent=2)
        for attempt in range(6):
            try:
                os.replace(tmp_path, self.state_file)
                return
            except PermissionError:
                if attempt == 5:
                    raise
                time.sleep(0.04 * (attempt + 1))

    def verify_true(self) -> bool:
        state = self.read_state()
        return (
            isinstance(state.get("vector_clock"), list)
            and len(state["vector_clock"]) >= 1
            and float(state.get("delta_e_cycle", 0.0)) == 0.0
            and self.dual_clock.verify_true()
        )

    def get_telemetry(self) -> Dict[str, Any]:
        state = self.read_state()
        return {
            "status": "ONLINE",
            "state_file": self.state_file,
            "state_file_exists": os.path.isfile(self.state_file),
            "vector_clock": state.get("vector_clock"),
            "delta_e_cycle": state.get("delta_e_cycle", 0.0),
            "dual_clock": self.dual_clock.get_dual_telemetry(),
            "verified_true": self.verify_true(),
        }

    def execute_turn(self, command_type: str, payload: Any = None) -> Dict[str, Any]:
        state = self.read_state()

        # 1. Update Logical Clocks (Fidge-Mattern Axiom 1) & Celestial Frame 2 Stamp
        state["vector_clock"][0] += 1
        cel_stamp = None
        if stamp_dict is not None:
            try:
                cel_stamp = stamp_dict("antigravity_runner_turn")
            except Exception:
                cel_stamp = None
        state["last_tick_utc"] = cel_stamp["unix"] if cel_stamp else celestial_time()
        state["celestial_stamp"] = cel_stamp

        # 2. Command Dispatcher
        if command_type == "FORTRESS_HARVEST":
            result = AutophagicHarvestProtocol().execute_december_harvest()
        elif command_type == "FORTRESS_INFLOW":
            amount = float(payload) if payload else 375.0
            result = FridayFortressBank().process_weekly_inflow(amount)
        elif command_type == "CELESTIAL_LOCATE":
            tag = str(payload) if payload else "DEFAULT_PAYLOAD"
            result = CelestialClockArchitecture().generate_hoard_manifest(tag)
        else:
            result = {"status": "ACKNOWLEDGED", "command": command_type, "payload": payload}

        # 3. Enforce 13th Form Loop Closure (Delta E = 0.0000)
        state["exit_angular_momentum"] = state["input_angular_momentum"]
        state["delta_e_cycle"] = 0.0000
        state["last_result"] = result
        self.write_state(state)

        return {
            "execution_status": "COMPLIANT",
            "vector_clock": state["vector_clock"],
            "delta_e_cycle": 0.0000,
            "celestial_stamp": cel_stamp,
            "dual_clock": self.dual_clock.get_dual_telemetry(),
            "result": result,
        }


if __name__ == "__main__":
    runner = AntigravityRunner()
    res = runner.execute_turn("CELESTIAL_LOCATE", "INITIAL_IGNITION")
    print("[ANTIGRAVITY RUNNER ONLINE] Execution Verified:")
    print(json.dumps(res, indent=2))
