"""
INTEGRA O/S — SWDS MANUAL TRIGGER & HEIMDALL CYCLE CLOSURE
Script: scripts/trigger_swds.py
Version: 8.2.2-PURPLE

Safety Invariants:
  - Resolves `HOMEBASE` relative to `__file__` (never fragile `"."`).
  - When the live Genesis Kernel is UP on `http://127.0.0.1:8000` (and `--offline` is not set),
    dispatches `POST /heimdall/swds/execute` to the single owning daemon so ChromaDB and SQLite
    are never opened concurrently by a second process.
  - Uses Celestial Frame 2 (`CelestialSentinel`) + Baker, LA Dual-Clock stamps.
"""

import argparse
import json
import os
import sys
import urllib.error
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


def _post_json(url: str, payload: Dict[str, Any], timeout: float = 120.0) -> Dict[str, Any]:
    body = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=body,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def trigger_swds_cli(
    api_base: str = API_BASE_DEFAULT,
    offline: bool = False,
    homebase_dir: str = HOMEBASE,
    write_report: bool = True,
) -> Dict[str, Any]:
    """Triggers a full Heimdall-moderated SWDS cycle via live kernel API or isolated offline fallback."""
    from core.celestial_middleware import celestial_ccid, celestial_time
    from temporal.celestial_clock import DualTemporalEngine
    from temporal.celestial_sentinel import get_sentinel, stamp_dict

    sentinel = get_sentinel()
    cc = DualTemporalEngine()
    cc.set_frame(sentinel.active_frame)
    tel = cc.get_dual_telemetry()
    cel = tel["celestial_clock"]
    dig = tel["digital_clock"]
    ccid = celestial_ccid("CCID")
    utc_str = dig.get("iso_8601_utc", dig.get("utc_iso", "N/A"))

    print("=" * 60)
    print("INTEGRA O/S — SWDS CYCLE INITIATION")
    print(f"Civil Timestamp: {dig.get('local_time_12h', 'N/A')} ({utc_str})")
    print(f"Celestial F{cel.get('frame', 2)}:  rot={cel['earth_rotation_deg']:.4f} deg | lun={cel['lunar_cycle_ratio']:.4f} | orb={cel['orbital_trajectory_pos']:.4f}")
    print(f"CCID:            {ccid}")
    print("=" * 60)

    if not offline and _kernel_is_online(api_base):
        print(f"\n[LIVE DAEMON] Routing SWDS execution to {api_base}/heimdall/swds/execute ...")
        api_receipt = _post_json(
            f"{api_base}/heimdall/swds/execute",
            {
                "max_reports": 32,
                "include_json_snapshots": True,
                "engage_phoenix_force_2man": True,
                "library_domain": "PHOENIX_FORCE_CCID_BETA",
                "write_report": bool(write_report),
            },
        )
        print(f"  Status: {api_receipt.get('status', 'COMPLETED')}")
        return {"mode": "LIVE_DAEMON_API", "ccid": ccid, "receipt": api_receipt}

    print("\n[OFFLINE MODE] Executing local Heimdall-moderated SWDS cycle...")
    from sensory.cheshire_cat import CheshireCatKernel

    prev_cwd = os.getcwd()
    try:
        os.chdir(homebase_dir)
        kernel = CheshireCatKernel()
        phoenix = kernel.phoenix

        receipts = kernel.hoard.sync_all_save_states()
        print(f"  Synced {len(receipts)} save states into Hoard")

        kernel.heimdall.open_swds_cycle(cheshire_kernel=kernel)
        work = phoenix.execute_swds(
            cheshire_cat=kernel,
            library_domain="SWDS_PHASE_G_LOCAL_SOVEREIGNTY",
        )
        receipt = kernel.heimdall.close_swds_cycle(cheshire_kernel=kernel, phoenix_receipt=work)

        st_dict = stamp_dict("swds_manual_trigger")
        swds_state = {
            "state": "AWAKE",
            "phase": "WAKING_CONSCIOUSNESS",
            "last_cycle_time": celestial_time(),
            "last_swds_ccid": ccid,
            "sleep_initiated_at": st_dict["civil"],
            "target_wake_hour": 7,
            "swds_status": receipt["swds_status"],
            "celestial_stamp": st_dict,
        }
        state_file = os.path.join(homebase_dir, "runtime", "swds_state.json")
        os.makedirs(os.path.dirname(state_file), exist_ok=True)
        with open(state_file, "w", encoding="utf-8") as f:
            json.dump(swds_state, f, indent=2)

        print(f"  Status:          {receipt['swds_status']} (closed by {receipt['closed_by']})")
        print(f"  H_smooth vented: {receipt['h_smooth_before_vent']} -> {receipt['h_smooth_after_vent']}")
        return {"mode": "OFFLINE_DIRECT", "ccid": ccid, "receipt": receipt, "swds_state": swds_state}
    finally:
        os.chdir(prev_cwd)


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="Trigger a Heimdall-moderated SWDS cycle safely.")
    parser.add_argument("--api-base", default=API_BASE_DEFAULT, help="Loopback Genesis Kernel URL")
    parser.add_argument("--offline", action="store_true", help="Force offline execution when daemon is stopped")
    parser.add_argument("--no-report", action="store_true", help="Skip writing markdown wake report")
    args = parser.parse_args(argv)

    trigger_swds_cli(api_base=args.api_base, offline=args.offline, write_report=not args.no_report)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
