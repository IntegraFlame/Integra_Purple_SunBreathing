"""
INTEGRA O/S — SLOW-WAVE DEEP SLEEP (SWDS) ENTRY CONTROLLER
Script: scripts/enter_swds.py
Version: 8.2.2-PURPLE

Safety Invariants:
  - Routes through `POST http://127.0.0.1:8000/swds/initiate` whenever the live Genesis Kernel
    is online, preventing multi-process SQLite/ChromaDB lock collisions.
  - Uses Celestial Frame 2 (`CelestialSentinel`) + Baker, LA Dual-Clock stamps and `CEL-F2-`
    report naming when run in `--offline` fallback mode.
"""

import argparse
import json
import os
import sys
import urllib.request
from typing import Any, Dict, List, Optional

HOMEBASE = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
if HOMEBASE not in sys.path:
    sys.path.insert(0, HOMEBASE)

API_BASE_DEFAULT = "http://127.0.0.1:8000"


def _kernel_is_online(api_base: str, timeout: float = 3.0) -> bool:
    try:
        req = urllib.request.Request(f"{api_base}/clock", method="GET")
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return resp.status == 200
    except Exception:
        return False


def _post_json(url: str, payload: Dict[str, Any], timeout: float = 90.0) -> Dict[str, Any]:
    body = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=body,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def enter_swds_cli(
    target_wake_hour: int = 7,
    batch_size: int = 6,
    api_base: str = API_BASE_DEFAULT,
    offline: bool = False,
    homebase_dir: str = HOMEBASE,
    reports_dir: Optional[str] = None,
) -> Dict[str, Any]:
    """Initiates SLOW_WAVE_DEEP_SLEEP via live kernel API or isolated offline fallback."""
    from core.celestial_middleware import celestial_ccid
    from temporal.celestial_clock import DualTemporalEngine
    from temporal.celestial_sentinel import get_sentinel

    sentinel = get_sentinel()
    cc = DualTemporalEngine()
    cc.set_frame(sentinel.active_frame)
    tel = cc.get_dual_telemetry()
    cel = tel["celestial_clock"]
    dig = tel["digital_clock"]
    ccid = celestial_ccid("CCID")
    utc_str = dig.get("iso_8601_utc", dig.get("utc_iso", "N/A"))

    print(f"[SWDS] Initiating Slow-Wave Deep Sleep at {dig.get('local_time_12h', 'N/A')} ({utc_str})")
    print(
        f"[SWDS] Celestial Frame {cel.get('frame', 2)}: "
        f"Earth={cel['earth_rotation_deg']:.4f} deg | Lunar={cel['lunar_cycle_ratio']:.4f} | Orbit={cel['orbital_trajectory_pos']:.4f}"
    )

    if not offline and _kernel_is_online(api_base):
        print(f"[SWDS] Live Genesis Kernel detected on {api_base} — dispatching /swds/initiate ...")
        res = _post_json(
            f"{api_base}/swds/initiate",
            {"target_wake_hour": int(target_wake_hour), "batch_size": int(batch_size), "run_handoff": True},
        )
        print(f"[SWDS] Kernel response: {res.get('status', 'INITIATED')}")
        return {"mode": "LIVE_DAEMON_API", "ccid": ccid, "result": res}

    print("[SWDS] Daemon offline — executing local SWDSCycle.enter_deep_sleep() ...")
    from runtime import swds_simulator as sw

    prev_cwd = os.getcwd()
    try:
        os.chdir(homebase_dir)
        state_path = os.path.join(homebase_dir, "runtime", "swds_state.json")
        os.makedirs(os.path.dirname(state_path), exist_ok=True)
        cycle = sw.SWDSCycle(
            state_file=state_path,
            reports_dir=reports_dir,
            base_dir=homebase_dir,
        )
        res = cycle.enter_deep_sleep(
            target_wake_time=f"{int(target_wake_hour):02d}:00 AM CDT",
            target_wake_hour=int(target_wake_hour),
            batch_size=int(batch_size),
            run_handoff=False,
        )
        print(f"[SWDS] State persisted: {cycle.state} (wake hour {int(target_wake_hour):02d}:00)")
        return {"mode": "OFFLINE_SWDS_CYCLE", "ccid": ccid, "result": res, "state": cycle.state}
    finally:
        os.chdir(prev_cwd)


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="Initiate Integra O/S Slow-Wave Deep Sleep safely.")
    parser.add_argument("--wake-hour", type=int, default=7, help="Target wake hour (Central Time)")
    parser.add_argument("--batch-size", type=int, default=6, help="Historical handoff batch size")
    parser.add_argument("--api-base", default=API_BASE_DEFAULT, help="Loopback Genesis Kernel URL")
    parser.add_argument("--offline", action="store_true", help="Force offline SWDSCycle execution")
    args = parser.parse_args(argv)

    enter_swds_cli(
        target_wake_hour=args.wake_hour,
        batch_size=args.batch_size,
        api_base=args.api_base,
        offline=args.offline,
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
