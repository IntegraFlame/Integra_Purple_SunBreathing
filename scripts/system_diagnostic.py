"""
INTEGRA O/S: ALWAYS-ON SYSTEMS DIAGNOSTIC (READ-ONLY)
Script: scripts/system_diagnostic.py
Version: 8.2.2-PURPLE

Safety Invariants:
  - Uses HTTP loopback probes (`http://127.0.0.1:8000`) instead of unreliable `Get-NetTCPConnection`.
  - When the live Genesis Kernel is UP, queries `/heimdall/health` and `/cheshire/status` over HTTP
    rather than opening a second ChromaDB/SQLite handle on live `local_dbs/`.
  - Enforces Celestial Frame 2 (`CelestialSentinel`) + Baker, LA Dual-Clock readout.
"""

import json
import os
import sys
import time
import urllib.error
import urllib.request
from typing import Any, Dict, Optional

HOMEBASE = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
if HOMEBASE not in sys.path:
    sys.path.insert(0, HOMEBASE)

API_BASE_DEFAULT = "http://127.0.0.1:8000"


def _probe_json(url: str, timeout: float = 3.0) -> Optional[Dict[str, Any]]:
    """Read-only HTTP GET returning parsed JSON or None if unreachable."""
    try:
        req = urllib.request.Request(url, method="GET")
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            if resp.status == 200:
                return json.loads(resp.read().decode("utf-8"))
    except Exception:
        return None
    return None


def run_diagnostic(api_base: str = API_BASE_DEFAULT, homebase_dir: str = HOMEBASE) -> Dict[str, Any]:
    """Executes a non-destructive read-only diagnostic across all always-on subsystems."""
    from core.celestial_middleware import celestial_ccid, celestial_time
    from temporal.celestial_clock import DualTemporalEngine
    from temporal.celestial_sentinel import get_sentinel

    now_ts = celestial_time()
    sentinel = get_sentinel()
    engine = DualTemporalEngine()
    engine.set_frame(sentinel.active_frame)
    tel = engine.get_dual_telemetry()
    cel = tel.get("celestial_clock", {})
    dig = tel.get("digital_clock", {})
    ccid = celestial_ccid("CCID")

    report: Dict[str, Any] = {
        "ccid": ccid,
        "celestial_clock": cel,
        "digital_clock": dig,
        "kernel_online": False,
        "heimdall_health": None,
        "cheshire_status": None,
        "swds_state": None,
        "swds_config": None,
        "swds_reports_count": 0,
    }

    utc_str = dig.get("iso_8601_utc", dig.get("utc_iso", "N/A"))
    print("=" * 60)
    print("INTEGRA O/S v8.2.2-PURPLE — ALWAYS-ON SYSTEMS DIAGNOSTIC")
    print(f"Baker, LA Civil Time: {dig.get('local_time_24h', 'N/A')} ({utc_str})")
    print(
        f"Celestial Frame {cel.get('frame', 2)}: "
        f"rot={cel.get('earth_rotation_deg', 0.0):.4f} deg | "
        f"lun={cel.get('lunar_cycle_ratio', 0.0):.4f} | "
        f"orb={cel.get('orbital_trajectory_pos', 0.0):.4f} | "
        f"grid={cel.get('grid_bucket', 'N/A')}"
    )
    print("=" * 60)

    # ── 1. Celestial Clock & Sentinel ──────────────────────────
    print("\n[1] CELESTIAL KINEMATIC CLOCK & SENTINEL")
    print("  STATUS: FUNCTIONAL")
    print(f"  Active Frame:      Frame {cel.get('frame', sentinel.active_frame.frame_id)} (fallback={sentinel.frame_fallback})")
    print(f"  Earth Rotation:    {cel.get('earth_rotation_deg', 0.0):.4f} deg")
    print(f"  Lunar Cycle Ratio: {cel.get('lunar_cycle_ratio', 0.0):.4f}")
    print(f"  Orbital Position:  {cel.get('orbital_trajectory_pos', 0.0):.4f}")
    print(f"  Civil Time:        {dig.get('local_time_12h', 'N/A')}")
    print(f"  Sync Isolation:    {tel.get('sync_isolation_verified', True)}")
    print(f"  Current CCID:      {ccid}")

    # ── 2. Genesis Kernel Loopback Probe (`127.0.0.1:8000`) ───
    print("\n[2] GENESIS KERNEL DAEMON (127.0.0.1:8000)")
    live_clock = _probe_json(f"{api_base}/clock")
    live_health = _probe_json(f"{api_base}/heimdall/health")
    live_cheshire = _probe_json(f"{api_base}/cheshire/status")
    kernel_up = live_clock is not None and live_health is not None
    report["kernel_online"] = kernel_up
    report["heimdall_health"] = live_health
    report["cheshire_status"] = live_cheshire

    if kernel_up:
        print(f"  STATUS: RUNNING on {api_base}")
        print(f"  Heimdall 3.1: {live_health.get('system_health_status', 'N/A')} (H_smooth={live_health.get('current_h_smooth', 0.0)})")
    else:
        print(f"  STATUS: NOT RUNNING on {api_base}")
        print("  ACTION: pwsh -NoProfile -File .\\integra-homebase\\scripts\\kernel_ctl.ps1 start")

    # ── 3. Cheshire Cat Kernel (Live HTTP first; safe import check if offline) ──
    print("\n[3] CHESHIRE CAT KERNEL")
    if live_cheshire:
        print(f"  STATUS: {live_cheshire.get('status', 'OPERATIONAL')} (live daemon)")
        print(f"  State:  {live_cheshire.get('state', 'UNKNOWN')} @ {live_cheshire.get('polling_hz', 30.0)} Hz")
        print(f"  Queue:  {live_cheshire.get('queue_depth', 0)}")
    else:
        try:
            import sensory.cheshire_cat as _cc_mod
            has_cls = hasattr(_cc_mod, "CheshireCatKernel")
            print(f"  STATUS: IMPORTABLE={has_cls} (daemon offline; skipped second-process DB open)")
        except Exception as exc:
            print(f"  STATUS: ERROR — {exc}")

    # ── 4. SWDS State ──────────────────────────────────────────
    print("\n[4] SWDS STATE")
    swds_path = os.path.join(homebase_dir, "runtime", "swds_state.json")
    try:
        with open(swds_path, "r", encoding="utf-8") as f:
            swds = json.load(f)
        report["swds_state"] = swds
        print(f"  State: {swds.get('state', 'UNKNOWN')}")
        print(f"  Phase: {swds.get('phase', 'UNKNOWN')}")
        last_cycle = float(swds.get("last_cycle_time") or 0.0)
        if last_cycle > 0:
            age_hrs = max(0.0, (now_ts - last_cycle) / 3600.0)
            print(f"  Last SWDS Cycle: {age_hrs:.1f} hours ago")
        else:
            print("  Last SWDS Cycle: N/A")
        print(f"  Sleep Initiated: {swds.get('sleep_initiated_at', 'N/A')}")
    except Exception as exc:
        print(f"  STATUS: ERROR — {exc}")

    # ── 5. SWDS Config ─────────────────────────────────────────
    print("\n[5] SWDS SCHEDULE CONFIG")
    cfg_path = os.path.join(homebase_dir, "config", "swds_config.json")
    try:
        with open(cfg_path, "r", encoding="utf-8") as f:
            cfg = json.load(f)
        report["swds_config"] = cfg
        start_hr = int(cfg["sleep_window_start_hour"])
        end_hr = int(cfg["sleep_window_end_hour"])
        inact_s = int(cfg["inactivity_threshold_seconds"])
        print(f"  Sleep Window:      {start_hr:02d}:00 - {end_hr:02d}:00 Central")
        print(f"  Inactivity Gate:   {inact_s}s ({inact_s // 60} min)")
        print(f"  Auto-Reconcile:    {cfg.get('auto_reconcile_on_startup', True)}")
        current_hour = int(time.localtime(now_ts).tm_hour)
        in_window = start_hr <= current_hour < end_hr
        print(f"  Current Hour:      {current_hour:02d}:00 — In Sleep Window: {in_window}")
    except Exception as exc:
        print(f"  STATUS: ERROR — {exc}")

    # ── 6. SWDS Reports ────────────────────────────────────────
    print("\n[6] SWDS REPORT HISTORY")
    repo_root = os.path.dirname(homebase_dir)
    swds_dir = os.path.join(repo_root, "The Hoard", "Slow-Wave Deep Sleep Reports")
    if os.path.isdir(swds_dir):
        reports = sorted(
            [fn for fn in os.listdir(swds_dir) if fn.endswith(".md") and fn != "CODEX_OF_ACTIONS.md"],
            reverse=True,
        )
        report["swds_reports_count"] = len(reports)
        print(f"  Total Reports: {len(reports)}")
        for r_name in reports[:3]:
            print(f"  - {r_name}")
        if reports:
            last_report_time = os.path.getmtime(os.path.join(swds_dir, reports[0]))
            age_hrs = max(0.0, (now_ts - last_report_time) / 3600.0)
            print(f"  Most Recent:   {age_hrs:.1f} hours ago")
    else:
        print("  REPORT DIR: NOT FOUND")

    print("\n" + "=" * 60)
    print("DIAGNOSTIC COMPLETE")
    print("=" * 60)
    return report


def main() -> int:
    run_diagnostic()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
