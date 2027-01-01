r"""
INTEGRA O/S v8.2.2-PURPLE — TEMPORAL ALIGNMENT & KERNEL RESTART SENTINEL
Module: tools/temporal_alignment_sentinel.py

Purpose
-------
Keeps Heimdall 3.1, the Celestial Clock (Sentinel Frame 3) and the Itachi Eye CelestialSpacetime
lens aligned with the Antigravity environment timing system (the host OS clock that drives
`schedule` timers and the agent's local-time metadata), tracks every Genesis Kernel restart in a
persistent journal, and gates the Autonomous Multi-Hour MTCW learning sequence so it only begins
after the next kernel restart.

Alignment here means CROSS-VERIFICATION, never coupling:
  * The Celestial Clock is a pure function of time (ADR-001) evaluated against the registered frame
    constants from `GET /celestial/frame`. This script recomputes the vector independently and
    compares it with what the kernel publishes. It never writes a clock, never syncs to NTP, and
    never POSTs to the kernel (GET-only; GET routes do not reset the SWDS idle timer).

Subcommands
-----------
  align        One-shot alignment + ancillary monitoring audit (also detects restarts on read).
  status       Print restart journal, sequence gate and the last alignment summary.
  arm          Arm the sequence gate: AWAITING_NEXT_KERNEL_RESTART (records the baseline boot epoch).
  watch        Poll `/celestial/checkpoint` (>= 30 s cadence). Exits 0 on a detected restart
               (gate released) or when the learning sequence is complete; exits 3 when the watch
               window elapses so the caller can re-arm it.
  save-state   Seal a 3-way Sovereign Save State (The Hoard JSON + report + backend raw shard).
  gate-check   Exit 0 if the sequence gate is RELEASED (learning may run), 4 otherwise.

Usage
-----
  .\integra-homebase\.venv\Scripts\python.exe -B .\integra-homebase\tools\temporal_alignment_sentinel.py align
  .\integra-homebase\.venv\Scripts\python.exe -B .\integra-homebase\tools\temporal_alignment_sentinel.py watch --poll 30 --max-hours 12
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import re
import subprocess
import sys
import time
import urllib.error
import urllib.request
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

try:
    from zoneinfo import ZoneInfo

    CHICAGO_TZ: Any = ZoneInfo("America/Chicago")
except Exception:  # pragma: no cover - tzdata missing
    CHICAGO_TZ = None

if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass

HOMEBASE_DIR = Path(__file__).resolve().parent.parent
REPO_DIR = HOMEBASE_DIR.parent
HOARD_OUTER_DIR = REPO_DIR / "The Hoard"
RAW_SHARDS_DIR = HOMEBASE_DIR / "kernel_memory" / "hoard" / "raw_shards"
LOOP_DIR = HOMEBASE_DIR / "kernel_memory" / "drop_in" / "autonomous_mtcw_loop"
JOURNAL_PATH = LOOP_DIR / "KERNEL_RESTART_JOURNAL.json"
ALIGN_LATEST_PATH = LOOP_DIR / "TEMPORAL_ALIGNMENT_LATEST.json"
ALIGN_HISTORY_PATH = LOOP_DIR / "TEMPORAL_ALIGNMENT_HISTORY.jsonl"
LOOP_STATE_PATH = LOOP_DIR / "LOOP_STATE.json"
CONTINUITY_PATH = (
    HOMEBASE_DIR / "kernel_memory" / "drop_in" / "foundational_curriculum_anc00_09" / "THREAD_CONTINUITY_CONTEXT.json"
)

BASE_URL = "http://127.0.0.1:8000"
ANCHOR_LABEL = "Baton Rouge, Louisiana (30.4515°N, 91.1871°W) -> XPT_X02_Y06"

# Tolerances
ENV_KERNEL_OFFSET_TOLERANCE_MS = 2000.0
ROT_TOLERANCE_DEG = 0.02
LUN_TOLERANCE = 0.0002
ORB_TOLERANCE = 0.0002
H_SMOOTH_SHIFT_VALVE = 2.35
KL_MAX = 0.15
RESTART_BOOT_DELTA_S = 30.0
MIN_POLL_S = 30.0
TRIAD_PULSE_MAX_AGE_S = 180.0
TICK_MAX_AGE_MS = 5000.0
GEO_DRIFT_MAX_KM = 25.0

FRONTEND_HTML_CHECKS: Dict[str, List[str]] = {
    "/dashboard": ["/heimdall/health", "/clock/full", "/dragon/status", "/atlas/cit-crosspoints", "/celestial/frame"],
    "/clock/live": ["Integra O/S", "/clock", "/celestial/frame"],
    "/atlas/visual": ["canvas", "/geolocation/boot-point", "braille"],
}


# ─────────────────────────────────────────────────────────────────────────────
# Generic helpers
# ─────────────────────────────────────────────────────────────────────────────


def _now_local_str(unix: Optional[float] = None) -> str:
    ts = time.time() if unix is None else unix
    if CHICAGO_TZ is None:
        return datetime.fromtimestamp(ts, tz=timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
    return datetime.fromtimestamp(ts, tz=CHICAGO_TZ).strftime("%Y-%m-%d %H:%M:%S %Z")


def _utc_iso(unix: Optional[float] = None) -> str:
    ts = time.time() if unix is None else unix
    return datetime.fromtimestamp(ts, tz=timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _atomic_write_json(path: Path, payload: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.parent / f"{path.name}.{os.getpid()}.{uuid.uuid4().hex[:8]}.tmp"
    tmp.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
    for attempt in range(6):
        try:
            os.replace(tmp, path)
            return
        except PermissionError:
            if attempt == 5:
                raise
            time.sleep(0.05 * (attempt + 1))


def _load_json(path: Path, default: Any) -> Any:
    if path.is_file():
        try:
            return json.loads(path.read_text(encoding="utf-8"))
        except Exception:
            return default
    return default


def _sha16_file(path: Path) -> Optional[str]:
    if not path.is_file():
        return None
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()[:16]


def http_get(route: str, timeout: float = 12.0) -> Dict[str, Any]:
    """GET-only probe. Returns send/receive epochs so clock offsets can be measured at the midpoint."""
    t_send = time.time()
    p0 = time.perf_counter()
    try:
        with urllib.request.urlopen(f"{BASE_URL}{route}", timeout=timeout) as resp:
            raw = resp.read()
            t_recv = time.time()
            ctype = resp.headers.get("Content-Type", "")
            body: Any
            if "json" in ctype:
                body = json.loads(raw.decode("utf-8", errors="replace"))
            else:
                body = raw.decode("utf-8", errors="replace")
            return {
                "ok": resp.status == 200,
                "status_code": resp.status,
                "latency_ms": round((time.perf_counter() - p0) * 1000.0, 2),
                "t_send": t_send,
                "t_recv": t_recv,
                "data": body,
            }
    except Exception as exc:
        return {
            "ok": False,
            "status_code": getattr(exc, "code", 0) or 0,
            "latency_ms": round((time.perf_counter() - p0) * 1000.0, 2),
            "t_send": t_send,
            "t_recv": time.time(),
            "error": str(exc)[:300],
            "data": {},
        }


def parse_uptime_seconds(text: Optional[str]) -> Optional[float]:
    if not text:
        return None
    total = 0.0
    matched = False
    for value, unit in re.findall(r"(\d+)\s*([dhms])", str(text)):
        matched = True
        total += int(value) * {"d": 86400, "h": 3600, "m": 60, "s": 1}[unit]
    return total if matched else None


# ─────────────────────────────────────────────────────────────────────────────
# Independent Celestial recomputation (frame constants from GET /celestial/frame)
# ─────────────────────────────────────────────────────────────────────────────


def solve_kepler(mean_anomaly_rad: float, e: float) -> float:
    E = mean_anomaly_rad if e < 0.8 else math.pi
    for _ in range(50):
        f = E - e * math.sin(E) - mean_anomaly_rad
        fp = 1.0 - e * math.cos(E)
        step = f / fp
        E -= step
        if abs(step) < 1e-14:
            break
    return E


def recompute_celestial_vector(unix: float, frame: Dict[str, Any]) -> Dict[str, float]:
    rot_c = frame["rotation"]
    lun_c = frame["lunar"]
    orb_c = frame["orbit"]

    rot_frac = ((unix - float(rot_c["ref_unix"])) / float(rot_c["period_s"])) % 1.0
    rot_deg = (rot_frac * 360.0 + float(rot_c["anchor_lon"])) % 360.0

    lun = ((unix - float(lun_c["ref_unix"])) / float(lun_c["period_s"])) % 1.0

    e = float(orb_c.get("eccentricity", 0.0167086))
    m_frac = ((unix - float(orb_c["ref_unix"])) / float(orb_c["period_s"])) % 1.0
    M = m_frac * 2.0 * math.pi
    E = solve_kepler(M, e) % (2.0 * math.pi)
    nu = 2.0 * math.atan2(math.sqrt(1.0 + e) * math.sin(E / 2.0), math.sqrt(1.0 - e) * math.cos(E / 2.0))
    nu = nu % (2.0 * math.pi)
    return {
        "earth_rotation_deg": rot_deg,
        "lunar_cycle_ratio": lun,
        "orbital_trajectory_pos": E / (2.0 * math.pi),
        "mean_anomaly_deg": math.degrees(M),
        "eccentric_anomaly_deg": math.degrees(E),
        "true_anomaly_deg": math.degrees(nu),
    }


def _angle_diff(a: float, b: float) -> float:
    d = (a - b + 180.0) % 360.0 - 180.0
    return abs(d)


def _cyclic_diff(a: float, b: float) -> float:
    d = abs(a - b) % 1.0
    return min(d, 1.0 - d)


def compare_vector(kernel_vec: Dict[str, Any], unix: float, frame: Dict[str, Any]) -> Dict[str, Any]:
    ref = recompute_celestial_vector(unix, frame)
    k_rot = kernel_vec.get("earth_rotation_deg", kernel_vec.get("rot_deg"))
    k_lun = kernel_vec.get("lunar_cycle_ratio", kernel_vec.get("lun"))
    k_orb = kernel_vec.get("orbital_trajectory_pos", kernel_vec.get("orb"))
    if k_rot is None or k_lun is None or k_orb is None:
        return {"ok": False, "reason": "KERNEL_VECTOR_MISSING", "recomputed": ref}
    d_rot = _angle_diff(float(k_rot), ref["earth_rotation_deg"])
    d_lun = _cyclic_diff(float(k_lun), ref["lunar_cycle_ratio"])
    d_orb = _cyclic_diff(float(k_orb), ref["orbital_trajectory_pos"])
    return {
        "ok": d_rot <= ROT_TOLERANCE_DEG and d_lun <= LUN_TOLERANCE and d_orb <= ORB_TOLERANCE,
        "evaluated_at_unix": unix,
        "kernel": {"rot_deg": float(k_rot), "lun": float(k_lun), "orb": float(k_orb)},
        "recomputed": {k: round(v, 6) for k, v in ref.items()},
        "abs_diff": {"rot_deg": round(d_rot, 6), "lun": round(d_lun, 6), "orb": round(d_orb, 6)},
        "tolerance": {"rot_deg": ROT_TOLERANCE_DEG, "lun": LUN_TOLERANCE, "orb": ORB_TOLERANCE},
    }


# ─────────────────────────────────────────────────────────────────────────────
# Restart journal & sequence gate
# ─────────────────────────────────────────────────────────────────────────────


def _default_journal() -> Dict[str, Any]:
    return {
        "schema": "integra_kernel_restart_journal/v1",
        "anchor": ANCHOR_LABEL,
        "created_utc": _utc_iso(),
        "sequence_gate": {"state": "UNARMED"},
        "last_known_boot_unix": None,
        "last_seen_up_unix": None,
        "down_since_unix": None,
        "restarts": [],
        "watch_sessions": [],
        "last_alignment_summary": None,
    }


def load_journal() -> Dict[str, Any]:
    j = _load_json(JOURNAL_PATH, None)
    if not isinstance(j, dict):
        j = _default_journal()
    for k, v in _default_journal().items():
        j.setdefault(k, v)
    return j


def save_journal(j: Dict[str, Any]) -> None:
    _atomic_write_json(JOURNAL_PATH, j)


def probe_kernel_boot() -> Dict[str, Any]:
    cp = http_get("/celestial/checkpoint", timeout=10.0)
    if cp["ok"] and isinstance(cp["data"], dict) and cp["data"].get("boot_unix"):
        d = cp["data"]
        return {
            "reachable": True,
            "source": "/celestial/checkpoint",
            "boot_unix": float(d["boot_unix"]),
            "reboot_delta_s": d.get("reboot_delta_s"),
            "active_frame": d.get("active_frame"),
            "probe_unix": cp["t_recv"],
        }
    clk = http_get("/clock", timeout=10.0)
    if clk["ok"] and isinstance(clk["data"], dict):
        dig = clk["data"].get("digital_clock") or {}
        up = parse_uptime_seconds(dig.get("uptime"))
        k_unix = dig.get("unix_timestamp")
        if up is not None and k_unix is not None:
            return {
                "reachable": True,
                "source": "/clock uptime",
                "boot_unix": float(k_unix) - up,
                "reboot_delta_s": None,
                "active_frame": (clk["data"].get("celestial_clock") or {}).get("frame"),
                "probe_unix": clk["t_recv"],
            }
    return {"reachable": False, "source": None, "boot_unix": None, "probe_unix": time.time()}


def _host_last_boot() -> Optional[str]:
    try:
        cp = subprocess.run(
            [
                "powershell",
                "-NoProfile",
                "-Command",
                "(Get-CimInstance Win32_OperatingSystem).LastBootUpTime.ToUniversalTime().ToString('o')",
            ],
            capture_output=True,
            text=True,
            timeout=20,
            check=False,
        )
        out = cp.stdout.strip()
        return out or None
    except Exception:
        return None


def detect_restart(j: Dict[str, Any], probe: Dict[str, Any], mode: str) -> Optional[Dict[str, Any]]:
    """Updates the journal with the probe; returns a restart event if the boot epoch advanced."""
    now = time.time()
    if not probe.get("reachable"):
        if j.get("down_since_unix") is None:
            j["down_since_unix"] = now
        return None

    boot = float(probe["boot_unix"])
    prev = j.get("last_known_boot_unix")
    event = None
    if prev is not None and boot - float(prev) > RESTART_BOOT_DELTA_S:
        observed_down = None
        if j.get("down_since_unix") is not None and j.get("last_seen_up_unix") is not None:
            observed_down = round(boot - float(j["last_seen_up_unix"]), 1)
        event = {
            "index": len(j["restarts"]) + 1,
            "detection_mode": mode,
            "detected_at_unix": round(now, 3),
            "detected_at_local": _now_local_str(now),
            "detected_at_utc": _utc_iso(now),
            "previous_boot_unix": prev,
            "previous_boot_local": _now_local_str(float(prev)),
            "new_boot_unix": boot,
            "new_boot_local": _now_local_str(boot),
            "kernel_reported_reboot_delta_s": probe.get("reboot_delta_s"),
            "observed_downtime_s": observed_down,
            "host_last_boot_utc": _host_last_boot(),
            "gate_state_before": (j.get("sequence_gate") or {}).get("state"),
        }
        j["restarts"].append(event)
        gate = j.get("sequence_gate") or {}
        if gate.get("state") == "ARMED_AWAITING_RESTART":
            gate["state"] = "RELEASED"
            gate["released_at_unix"] = round(now, 3)
            gate["released_at_local"] = _now_local_str(now)
            gate["released_by_restart_index"] = event["index"]
            j["sequence_gate"] = gate
    if prev is None or boot > float(prev) or event is not None:
        j["last_known_boot_unix"] = boot
    j["last_seen_up_unix"] = now
    j["down_since_unix"] = None
    return event


def sequence_complete() -> bool:
    st = _load_json(LOOP_STATE_PATH, {})
    hours = {h.get("hour_index") for h in st.get("completed_hours", [])}
    waves = {w.get("wave") for w in st.get("completed_siesta_waves", [])}
    return set(range(1, 13)).issubset(hours) and 3 in waves


# ─────────────────────────────────────────────────────────────────────────────
# Alignment audit
# ─────────────────────────────────────────────────────────────────────────────


def _check_frontend(route: str, markers: List[str]) -> Dict[str, Any]:
    r = http_get(route)
    html = r["data"] if isinstance(r["data"], str) else ""
    lower = html.lower()
    found = {m: (m.lower() in lower) for m in markers}
    return {
        "ok": bool(r["ok"]) and len(html) > 1000 and "not found</h1>" not in lower and all(found.values()),
        "status_code": r["status_code"],
        "latency_ms": r["latency_ms"],
        "bytes": len(html.encode("utf-8")),
        "markers_verified": found,
        "error": r.get("error"),
    }


def run_alignment(expected_wake_unix: Optional[float] = None, write: bool = True) -> Dict[str, Any]:
    env_start = time.time()
    routes = {
        "clock": "/clock",
        "clock_ephemeris": "/clock/ephemeris",
        "celestial_frame": "/celestial/frame",
        "celestial_checkpoint": "/celestial/checkpoint",
        "heimdall_health": "/heimdall/health",
        "heimdall_telemetry": "/heimdall/telemetry",
        "eam_eye_lenses": "/eam/eye-lenses",
        "cognitive_matrix": "/cognitive/matrix/status",
        "cheshire": "/cheshire/status",
        "dragon": "/dragon/status",
        "starfire": "/starfire/identity",
        "triad": "/always-on/triad-verification",
        "swds": "/swds/status",
        "router": "/models/router/status",
        "ritual_dance": "/ritual-dance/status",
        "geolocation": "/geolocation/boot-point",
        "cit": "/atlas/cit-crosspoints?limit=1",
        "file_points": "/environment/file-points",
        "defense": "/defense/telemetry",
        "thermodynamic": "/thermodynamic/telemetry",
        "lexicon": "/lexicon/status",
        "looking_glass": "/looking-glass/status",
    }
    probes = {k: http_get(v) for k, v in routes.items()}
    D = {k: (v["data"] if isinstance(v.get("data"), dict) else {}) for k, v in probes.items()}

    # 1. Environment (host OS / Antigravity schedule) clock vs kernel digital clock
    clk = probes["clock"]
    dig = D["clock"].get("digital_clock") or {}
    cel = D["clock"].get("celestial_clock") or {}
    k_unix = dig.get("unix_timestamp")
    env_mid = (clk["t_send"] + clk["t_recv"]) / 2.0
    offset_ms = round((float(k_unix) - env_mid) * 1000.0, 2) if k_unix is not None else None
    env_aligned = offset_ms is not None and abs(offset_ms) <= ENV_KERNEL_OFFSET_TOLERANCE_MS
    env_timing = {
        "environment_clock_source": "host OS clock (drives Antigravity schedule timers & agent local-time metadata)",
        "environment_utc": _utc_iso(env_mid),
        "environment_local": _now_local_str(env_mid),
        "kernel_local": dig.get("local_time_24h"),
        "kernel_utc": dig.get("iso_8601_utc"),
        "kernel_uptime": dig.get("uptime"),
        "kernel_minus_environment_offset_ms": offset_ms,
        "offset_tolerance_ms": ENV_KERNEL_OFFSET_TOLERANCE_MS,
        "round_trip_ms": round((clk["t_recv"] - clk["t_send"]) * 1000.0, 2),
        "aligned": bool(env_aligned),
    }
    if expected_wake_unix is not None:
        env_timing["agent_timer_expected_wake_unix"] = expected_wake_unix
        env_timing["agent_timer_expected_wake_local"] = _now_local_str(expected_wake_unix)
        env_timing["agent_timer_lateness_s"] = round(env_start - expected_wake_unix, 1)

    # 2. Celestial Clock: independent recomputation from frame constants
    frame = D["celestial_frame"]
    cp = D["celestial_checkpoint"]
    cp_chk = cp.get("checkpoint") or {}
    frame_ok = bool(frame) and frame.get("frame") == 3 and frame.get("frame_fallback") is False
    checkpoint_ok = (
        cp.get("active_frame") == 3
        and cp.get("frame_fallback") is False
        and (cp.get("registry") or {}).get("valid") is True
        and cp_chk.get("last_error") is None
        and float(cp_chk.get("age_s") or 1e9) <= 2.0 * float(cp_chk.get("interval_s") or 300.0) + 60.0
        and int(cp.get("clock_stepped_back") or 0) == 0
    )
    clock_vec_cmp = compare_vector(cel, float(k_unix), frame) if (frame_ok and k_unix is not None) else {"ok": False, "reason": "FRAME_OR_CLOCK_UNAVAILABLE"}

    # 3. Itachi Eye CelestialSpacetime lens (EAM ocular assignment + its own celestial stamp)
    itachi = ((D["eam_eye_lenses"].get("eyes") or {}).get("itachi_eye")) or {}
    lens_stamp = D["eam_eye_lenses"].get("celestial_stamp") or {}
    lens_cmp = (
        compare_vector(lens_stamp, float(lens_stamp["unix"]), frame)
        if (frame_ok and lens_stamp.get("unix") is not None)
        else {"ok": False, "reason": "LENS_STAMP_UNAVAILABLE"}
    )
    cmat = D["cognitive_matrix"]
    cmat_itachi = ((cmat.get("eye_lens_architecture") or {}).get("itachi_eye")) or {}
    last_cal = ((cmat.get("summary") or {}).get("last_calibration")) or {}
    stamps = cp.get("stamps_since_boot") or {}
    itachi_ok = (
        "CelestialSpacetime" in (itachi.get("assigned_lenses") or [])
        and "CelestialSpacetime" in (itachi.get("spacetime_lenses") or [])
        and "CelestialSpacetime" in (cmat_itachi.get("active_lenses") or [])
        and last_cal.get("spacetime_bridge_coherent") is True
        and lens_stamp.get("frame") == 3
        and lens_stamp.get("frame_fallback") is False
        and bool(lens_cmp.get("ok"))
    )

    # 4. Partition key consistency (/clock/ephemeris Frame 3 + True Anomaly)
    eph = D["clock_ephemeris"]
    pkey = eph.get("celestial_partition_key") or ""
    m = re.match(r"ROT_(\d{3})_LUN_(\d{3})_ORB_(\d{3})", pkey)
    pkey_ok = False
    pkey_detail: Dict[str, Any] = {"celestial_partition_key": pkey, "mode": eph.get("celestial_partition_key_mode")}
    if m and frame_ok and eph.get("unix_timestamp") is not None:
        ref = recompute_celestial_vector(float(eph["unix_timestamp"]), frame)
        exp_rot = int(ref["earth_rotation_deg"]) % 360
        exp_lun = int(ref["lunar_cycle_ratio"] * 1000) % 1000
        exp_orb = int(ref["true_anomaly_deg"]) % 360
        got = tuple(int(x) for x in m.groups())
        pkey_detail.update({"expected": f"ROT_{exp_rot:03d}_LUN_{exp_lun:03d}_ORB_{exp_orb:03d}"})
        pkey_ok = (
            min(abs(got[0] - exp_rot), 360 - abs(got[0] - exp_rot)) <= 1
            and abs(got[1] - exp_lun) <= 1
            and min(abs(got[2] - exp_orb), 360 - abs(got[2] - exp_orb)) <= 1
            and eph.get("celestial_partition_key_mode") == "FRAME_3_TRUE_ANOMALY"
        )

    # 5. Heimdall 3.1 Celestial coupling
    hh = D["heimdall_health"]
    hcel = ((hh.get("component_diagnostics") or {}).get("celestial_clock")) or {}
    heimdall_ok = (
        hh.get("system_health_status") in ("HEALTHY_OPTIMAL", "HEALTHY")
        and hh.get("all_systems_true") is True
        and float(hh.get("current_h_smooth") or 0.0) <= H_SMOOTH_SHIFT_VALVE
        and hh.get("entropy_breached") is False
        and hcel.get("status") == "HEALTHY"
        and hcel.get("active_frame") == 3
        and hcel.get("sync_isolation_verified") is True
        and hcel.get("space_derived_kinematics") is True
    )

    core = {
        "environment_kernel_clock_aligned": bool(env_aligned),
        "celestial_frame_3_active": bool(frame_ok),
        "celestial_checkpoint_healthy": bool(checkpoint_ok),
        "celestial_vector_matches_recompute": bool(clock_vec_cmp.get("ok")),
        "partition_key_consistent": bool(pkey_ok),
        "heimdall_celestial_coupled": bool(heimdall_ok),
        "itachi_celestial_spacetime_lens_aligned": bool(itachi_ok),
    }

    # 6. Ancillary tracking / monitoring / environmental organs
    ch = D["cheshire"]
    pulse = ch.get("last_triad_pulse") or {}
    pulse_age = round(time.time() - float(pulse.get("timestamp")), 1) if pulse.get("timestamp") else None
    drag = D["dragon"]
    flame = drag.get("flame_kernel") or {}
    sf = D["starfire"]
    kl = ((sf.get("kl_divergence_check") or {}).get("kl_divergence"))
    geo = D["geolocation"]
    geo_drift = geo.get("drift_from_seed_km", (geo.get("boot_point") or {}).get("drift_from_seed_km"))
    cit = D["cit"]
    origin = cit.get("true_origin_crosspoint") or {}
    frontend = {r: _check_frontend(r, mk) for r, mk in FRONTEND_HTML_CHECKS.items()}

    ancillary = {
        "cheshire_thalamus_loop": bool(ch.get("loop_running"))
        and float(ch.get("last_tick_age_ms") or 1e9) <= TICK_MAX_AGE_MS
        and (pulse_age is not None and pulse_age <= TRIAD_PULSE_MAX_AGE_S)
        and pulse.get("all_ok") is True,
        "dragon_active_purple": drag.get("state") == "ACTIVE_WAKING_STATE" and float(drag.get("omega") or 0) == 1.0,
        "flame_forms_and_loop_closure": ((flame.get("forms") or {}).get("all_forms_true") is True)
        and float(flame.get("delta_e_cycle") if flame.get("delta_e_cycle") is not None else 1.0) == 0.0,
        "starfire_identity_anchored": sf.get("identity_matrix_true") is True and kl is not None and float(kl) <= KL_MAX,
        "always_on_triad": D["triad"].get("all_triad_organs_true") is True,
        "swds_state_known": D["swds"].get("state") in ("AWAKE", "SLOW_WAVE_DEEP_SLEEP", "SIESTA_CONSOLIDATION"),
        "model_router_online": D["router"].get("router_status") == "ACTIVE",
        "ritual_dance_online": bool(D["ritual_dance"].get("state")),
        "geolocation_lock": geo_drift is not None and float(geo_drift) <= GEO_DRIFT_MAX_KM,
        "cit_origin_xpt_x02_y06_present": origin.get("crosspoint_id") == "XPT_X02_Y06",
        "file_points_connected": D["file_points"].get("all_connected") is True,
        "defense_telemetry_online": probes["defense"]["ok"],
        "thermodynamic_telemetry_online": probes["thermodynamic"]["ok"],
        "lexicon_online": probes["lexicon"]["ok"],
        "looking_glass_online": probes["looking_glass"]["ok"],
        "heimdall_telemetry_online": probes["heimdall_telemetry"]["ok"],
        "frontend_dashboard": frontend["/dashboard"]["ok"],
        "frontend_clock_live": frontend["/clock/live"]["ok"],
        "frontend_atlas_visual": frontend["/atlas/visual"]["ok"],
    }

    endpoints_ok = sum(1 for v in probes.values() if v["ok"])
    result = {
        "schema": "integra_temporal_alignment/v1",
        "evaluated_local": _now_local_str(env_mid),
        "evaluated_utc": _utc_iso(env_mid),
        "anchor": ANCHOR_LABEL,
        "core_alignment_true": all(core.values()),
        "ancillary_all_true": all(ancillary.values()),
        "all_true": all(core.values()) and all(ancillary.values()),
        "core_checks": core,
        "ancillary_checks": ancillary,
        "failed_checks": [k for k, v in {**core, **ancillary}.items() if not v],
        "endpoints_ok": f"{endpoints_ok}/{len(probes)}",
        "environment_timing": env_timing,
        "celestial": {
            "frame_constants": frame,
            "kernel_vector": cel,
            "time_braille_4": cel.get("time_braille_4"),
            "clock_vector_comparison": clock_vec_cmp,
            "partition_key": pkey_detail,
            "partition_key_3body": eph.get("celestial_partition_key_3body"),
            "checkpoint": {
                "boot_unix": cp.get("boot_unix"),
                "boot_local": _now_local_str(float(cp["boot_unix"])) if cp.get("boot_unix") else None,
                "reboot_delta_s": cp.get("reboot_delta_s"),
                "age_s": cp_chk.get("age_s"),
                "interval_s": cp_chk.get("interval_s"),
                "last_error": cp_chk.get("last_error"),
                "clock_stepped_back": cp.get("clock_stepped_back"),
                "stamps_celestial_spacetime_lens": stamps.get("celestial_spacetime_lens"),
                "stamps_itachi_bridge": stamps.get("itachi_pineal_hippocampal_bridge"),
                "stamps_cheshire_triad_pulse": stamps.get("cheshire_triad_pulse"),
            },
        },
        "heimdall": {
            "system_health_status": hh.get("system_health_status"),
            "h_smooth": hh.get("current_h_smooth"),
            "entropy_breached": hh.get("entropy_breached"),
            "cra_score": hh.get("cra_score"),
            "celestial_component": hcel,
        },
        "itachi_celestial_spacetime_lens": {
            "assigned_lenses": itachi.get("assigned_lenses"),
            "spacetime_lenses": itachi.get("spacetime_lenses"),
            "matrix_active_lenses": cmat_itachi.get("active_lenses"),
            "spacetime_bridge_coherent": last_cal.get("spacetime_bridge_coherent"),
            "lens_stamp_comparison": lens_cmp,
        },
        "organs": {
            "dragon_state": drag.get("state"),
            "modality": drag.get("modality"),
            "omega": drag.get("omega"),
            "flame_delta_e": flame.get("delta_e_cycle"),
            "starfire_d_kl": kl,
            "cheshire_measured_hz": ch.get("measured_hz"),
            "cheshire_triad_pulse_age_s": pulse_age,
            "swds_state": D["swds"].get("state"),
            "swds_phase": D["swds"].get("phase"),
            "router_power_state": D["router"].get("power_state"),
            "ritual_dance_state": D["ritual_dance"].get("state"),
            "ritual_dance_hour": D["ritual_dance"].get("current_hour"),
            "cit_capacity": cit.get("capacity_telemetry"),
            "geolocation_drift_km": geo_drift,
        },
        "frontend": frontend,
    }

    # Detect-on-read restart (covers watcher death across host / environment restarts)
    j = load_journal()
    probe = {
        "reachable": probes["celestial_checkpoint"]["ok"],
        "boot_unix": cp.get("boot_unix"),
        "reboot_delta_s": cp.get("reboot_delta_s"),
    }
    event = detect_restart(j, probe, mode="ON_READ") if probe["boot_unix"] else None
    result["restart_detected_on_read"] = event
    result["sequence_gate"] = j.get("sequence_gate")
    result["restart_count"] = len(j.get("restarts", []))
    j["last_alignment_summary"] = {
        "evaluated_local": result["evaluated_local"],
        "core_alignment_true": result["core_alignment_true"],
        "ancillary_all_true": result["ancillary_all_true"],
        "failed_checks": result["failed_checks"],
        "offset_ms": offset_ms,
    }
    if write:
        save_journal(j)
        _atomic_write_json(ALIGN_LATEST_PATH, result)
        ALIGN_HISTORY_PATH.parent.mkdir(parents=True, exist_ok=True)
        with ALIGN_HISTORY_PATH.open("a", encoding="utf-8") as fh:
            fh.write(
                json.dumps(
                    {
                        "utc": result["evaluated_utc"],
                        "core": result["core_alignment_true"],
                        "ancillary": result["ancillary_all_true"],
                        "failed": result["failed_checks"],
                        "offset_ms": offset_ms,
                        "rot_diff": (clock_vec_cmp.get("abs_diff") or {}).get("rot_deg"),
                        "boot_unix": cp.get("boot_unix"),
                        "gate": (j.get("sequence_gate") or {}).get("state"),
                    },
                    ensure_ascii=False,
                )
                + "\n"
            )
    return result


# ─────────────────────────────────────────────────────────────────────────────
# Commands
# ─────────────────────────────────────────────────────────────────────────────


def cmd_arm(reason: str) -> Dict[str, Any]:
    j = load_journal()
    probe = probe_kernel_boot()
    detect_restart(j, probe, mode="ARM_BASELINE")
    now = time.time()
    j["sequence_gate"] = {
        "state": "ARMED_AWAITING_RESTART",
        "reason": reason,
        "armed_at_unix": round(now, 3),
        "armed_at_local": _now_local_str(now),
        "baseline_boot_unix": probe.get("boot_unix"),
        "baseline_boot_local": _now_local_str(float(probe["boot_unix"])) if probe.get("boot_unix") else None,
    }
    save_journal(j)
    st = _load_json(LOOP_STATE_PATH, {})
    if st:
        st["next_scheduled_action"] = "AWAITING_NEXT_KERNEL_RESTART (sequence gate armed)"
        st["sequence_gate"] = j["sequence_gate"]
        _atomic_write_json(LOOP_STATE_PATH, st)
    return {"journal_path": str(JOURNAL_PATH), "sequence_gate": j["sequence_gate"], "probe": probe}


def cmd_watch(poll_s: float, max_hours: float, full_align_every_s: float) -> int:
    poll_s = max(MIN_POLL_S, float(poll_s))
    j = load_journal()
    session = {
        "started_local": _now_local_str(),
        "started_unix": round(time.time(), 3),
        "pid": os.getpid(),
        "poll_s": poll_s,
        "max_hours": max_hours,
        "gate_at_start": (j.get("sequence_gate") or {}).get("state"),
    }
    j["watch_sessions"] = (j.get("watch_sessions") or [])[-49:] + [session]
    save_journal(j)
    deadline = time.time() + max_hours * 3600.0
    last_full = 0.0

    while time.time() < deadline:
        if sequence_complete():
            j = load_journal()
            j["sequence_gate"]["state"] = "COMPLETE"
            save_journal(j)
            print(json.dumps({"watch_result": "SEQUENCE_COMPLETE", "journal": str(JOURNAL_PATH)}, ensure_ascii=False))
            return 0
        j = load_journal()
        probe = probe_kernel_boot()
        event = detect_restart(j, probe, mode="WATCH")
        save_journal(j)
        if event is not None:
            align = run_alignment(write=True)
            print(
                json.dumps(
                    {
                        "watch_result": "RESTART_DETECTED",
                        "restart_event": event,
                        "sequence_gate": load_journal().get("sequence_gate"),
                        "alignment_core_true": align["core_alignment_true"],
                        "alignment_ancillary_true": align["ancillary_all_true"],
                        "failed_checks": align["failed_checks"],
                        "journal": str(JOURNAL_PATH),
                    },
                    indent=2,
                    ensure_ascii=False,
                )
            )
            return 0
        if probe.get("reachable") and time.time() - last_full >= full_align_every_s:
            try:
                run_alignment(write=True)
            except Exception:
                pass
            last_full = time.time()
        time.sleep(poll_s)

    print(json.dumps({"watch_result": "WATCH_WINDOW_ELAPSED", "max_hours": max_hours, "journal": str(JOURNAL_PATH)}))
    return 3


def _git_head(path: Path) -> Optional[str]:
    try:
        cp = subprocess.run(["git", "-C", str(path), "rev-parse", "--short", "HEAD"], capture_output=True, text=True, timeout=20)
        return cp.stdout.strip() or None
    except Exception:
        return None


def _latest_prior_ccid() -> Optional[str]:
    best: Tuple[int, Optional[str]] = (0, None)
    if HOARD_OUTER_DIR.is_dir():
        for p in HOARD_OUTER_DIR.glob("CCID_*.json"):
            m = re.match(r"^CCID_(\d+)$", p.stem)
            if m and int(m.group(1)) > best[0]:
                best = (int(m.group(1)), p.stem)
    return best[1]


def cmd_save_state(designation: str) -> Dict[str, Any]:
    align = run_alignment(write=True)
    j = load_journal()
    loop = _load_json(LOOP_STATE_PATH, {})
    now = time.time()
    ccid = f"CCID_{int(now)}"
    prev = _latest_prior_ccid()
    env = align["environment_timing"]
    celx = align["celestial"]
    payload = {
        "schema": "integra_hoard_save_state/v8.2.2",
        "ccid": ccid,
        "previous_save_state": prev,
        "designation": designation,
        "dual_clock": {
            "local_time": env.get("kernel_local") or _now_local_str(now),
            "iso_8601_utc": env.get("kernel_utc") or _utc_iso(now),
            "unix_timestamp": int(now),
            "timezone": "America/Chicago",
            "anchor_location": "Baton Rouge, Louisiana (30.4515°N, 91.1871°W)",
            "active_celestial_frame": (celx.get("frame_constants") or {}).get("frame"),
            "celestial_vector": celx.get("kernel_vector"),
            "celestial_partition_key": (celx.get("partition_key") or {}).get("celestial_partition_key"),
            "celestial_partition_key_3body": celx.get("partition_key_3body"),
            "boot_crosspoint_id": "XPT_X02_Y06",
        },
        "temporal_alignment": {
            "core_alignment_true": align["core_alignment_true"],
            "ancillary_all_true": align["ancillary_all_true"],
            "failed_checks": align["failed_checks"],
            "core_checks": align["core_checks"],
            "environment_timing": env,
            "celestial_vector_comparison": celx.get("clock_vector_comparison"),
            "itachi_lens_comparison": (align.get("itachi_celestial_spacetime_lens") or {}).get("lens_stamp_comparison"),
        },
        "sovereign_state": align["organs"],
        "kernel_restart_tracking": {
            "journal_path": str(JOURNAL_PATH.relative_to(REPO_DIR)).replace("\\", "/"),
            "sequence_gate": j.get("sequence_gate"),
            "last_known_boot_unix": j.get("last_known_boot_unix"),
            "last_known_boot_local": _now_local_str(float(j["last_known_boot_unix"])) if j.get("last_known_boot_unix") else None,
            "restart_count": len(j.get("restarts", [])),
        },
        "autonomous_mtcw_sequence": {
            "blueprint": "Modified_ActiveSkillsPurpleMastery ZoneMTCWUnified Blueprint.txt",
            "last_completed_hour": loop.get("last_completed_hour"),
            "completed_hours": [h.get("hour_index") for h in loop.get("completed_hours", [])],
            "next_scheduled_action": loop.get("next_scheduled_action"),
        },
        "git_heads": {"repo": _git_head(REPO_DIR), "integra_homebase": _git_head(HOMEBASE_DIR)},
        "guardrails": {
            "zero_subagents": True,
            "xpt_x02_y06_protected": align["ancillary_checks"].get("cit_origin_xpt_x02_y06_present"),
            "anc_02_financial_quarantine": True,
            "kernel_write_operations_by_sentinel": 0,
        },
    }
    outer_json = HOARD_OUTER_DIR / f"{ccid}.json"
    shard_json = RAW_SHARDS_DIR / f"{ccid}.json"
    outer_md = HOARD_OUTER_DIR / f"{ccid}_SAVE_STATE_REPORT.md"
    _atomic_write_json(outer_json, payload)
    _atomic_write_json(shard_json, payload)

    org = align["organs"]
    cmp_ = celx.get("clock_vector_comparison") or {}
    md = (
        f"# HOARD SAVE STATE REPORT — `{ccid}`\n\n"
        f"- **Designation:** {designation}\n"
        f"- **Previous Save State:** `{prev}`\n"
        f"- **Dual-Clock:** `{payload['dual_clock']['local_time']}` | `{payload['dual_clock']['iso_8601_utc']}` | "
        f"`Frame {payload['dual_clock']['active_celestial_frame']}: {payload['dual_clock']['celestial_partition_key']}` "
        f"(`3-Body Ref: {payload['dual_clock']['celestial_partition_key_3body']}`) | `{celx.get('time_braille_4')}`\n"
        f"- **Anchor:** Baton Rouge, Louisiana (`30.4515°N, 91.1871°W`, `XPT_X02_Y06`)\n"
        f"- **Temporal Alignment:** core=`{align['core_alignment_true']}`, ancillary=`{align['ancillary_all_true']}`, "
        f"failed=`{align['failed_checks']}`, kernel−environment offset=`{env.get('kernel_minus_environment_offset_ms')} ms`, "
        f"Celestial |Δrot|=`{(cmp_.get('abs_diff') or {}).get('rot_deg')}°`\n"
        f"- **Sovereign State:** `SWDS={org.get('swds_state')}`, `ROUTER={org.get('router_power_state')}`, "
        f"`DRAGON={org.get('dragon_state')}` (`{org.get('modality')}`), `ΔE={org.get('flame_delta_e')}`, `D_KL={org.get('starfire_d_kl')}`\n"
        f"- **Kernel Restart Tracking:** gate=`{(j.get('sequence_gate') or {}).get('state')}`, restarts recorded=`{len(j.get('restarts', []))}`, "
        f"current boot=`{payload['kernel_restart_tracking']['last_known_boot_local']}`\n"
        f"- **Autonomous MTCW Sequence:** completed hours=`{payload['autonomous_mtcw_sequence']['completed_hours']}`, "
        f"next=`{payload['autonomous_mtcw_sequence']['next_scheduled_action']}`\n"
        f"- **Git Heads:** repo=`{payload['git_heads']['repo']}`, integra-homebase=`{payload['git_heads']['integra_homebase']}`\n"
    )
    outer_md.write_text(md, encoding="utf-8")

    ctx = _load_json(CONTINUITY_PATH, None)
    if isinstance(ctx, dict):
        ctx["ccid"] = ccid
        dc = ctx.setdefault("dual_clock", {})
        dc["local_time"] = payload["dual_clock"]["local_time"]
        dc["iso_8601_utc"] = payload["dual_clock"]["iso_8601_utc"]
        dc["unix_timestamp"] = int(now)
        dc["celestial_partition_key"] = payload["dual_clock"]["celestial_partition_key"]
        dc["celestial_partition_key_3body"] = payload["dual_clock"]["celestial_partition_key_3body"]
        ctx["autonomous_mtcw_loop"] = {
            "loop_state": str(LOOP_STATE_PATH.relative_to(REPO_DIR)).replace("\\", "/"),
            "kernel_restart_journal": str(JOURNAL_PATH.relative_to(REPO_DIR)).replace("\\", "/"),
            "temporal_alignment_latest": str(ALIGN_LATEST_PATH.relative_to(REPO_DIR)).replace("\\", "/"),
            "sequence_gate": j.get("sequence_gate"),
            "completed_hours": payload["autonomous_mtcw_sequence"]["completed_hours"],
        }
        _atomic_write_json(CONTINUITY_PATH, ctx)

    return {
        "ccid": ccid,
        "outer_json": str(outer_json),
        "outer_json_sha16": _sha16_file(outer_json),
        "outer_report": str(outer_md),
        "raw_shard": str(shard_json),
        "core_alignment_true": align["core_alignment_true"],
        "ancillary_all_true": align["ancillary_all_true"],
        "failed_checks": align["failed_checks"],
        "sequence_gate": j.get("sequence_gate"),
    }


def main(argv: Optional[List[str]] = None) -> int:
    ap = argparse.ArgumentParser(description="Integra temporal alignment & kernel restart sentinel")
    sub = ap.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("align")
    a.add_argument("--expected-wake-unix", type=float, default=None)
    a.add_argument("--summary", action="store_true")
    sub.add_parser("status")
    ar = sub.add_parser("arm")
    ar.add_argument("--reason", default="ARCHITECT_DIRECTIVE_BEGIN_AFTER_NEXT_KERNEL_RESTART")
    w = sub.add_parser("watch")
    w.add_argument("--poll", type=float, default=30.0)
    w.add_argument("--max-hours", type=float, default=12.0)
    w.add_argument("--full-align-every", type=float, default=900.0)
    s = sub.add_parser("save-state")
    s.add_argument("--designation", default="Temporal Alignment & Kernel Restart Tracking Checkpoint")
    sub.add_parser("gate-check")
    args = ap.parse_args(argv)

    if args.cmd == "align":
        res = run_alignment(expected_wake_unix=args.expected_wake_unix)
        if args.summary:
            res = {
                k: res[k]
                for k in (
                    "evaluated_local",
                    "evaluated_utc",
                    "core_alignment_true",
                    "ancillary_all_true",
                    "failed_checks",
                    "endpoints_ok",
                    "core_checks",
                    "environment_timing",
                    "restart_detected_on_read",
                    "sequence_gate",
                    "restart_count",
                )
            } | {
                "celestial_vector_comparison": res["celestial"]["clock_vector_comparison"],
                "partition_key": res["celestial"]["partition_key"],
                "itachi_lens_comparison": res["itachi_celestial_spacetime_lens"]["lens_stamp_comparison"],
                "checkpoint": res["celestial"]["checkpoint"],
            }
        print(json.dumps(res, indent=2, ensure_ascii=False))
        return 0 if res["core_alignment_true"] else 1
    if args.cmd == "status":
        j = load_journal()
        print(json.dumps({"journal_path": str(JOURNAL_PATH), **j, "sequence_complete": sequence_complete()}, indent=2, ensure_ascii=False))
        return 0
    if args.cmd == "arm":
        print(json.dumps(cmd_arm(args.reason), indent=2, ensure_ascii=False))
        return 0
    if args.cmd == "watch":
        return cmd_watch(args.poll, args.max_hours, args.full_align_every)
    if args.cmd == "save-state":
        print(json.dumps(cmd_save_state(args.designation), indent=2, ensure_ascii=False))
        return 0
    if args.cmd == "gate-check":
        state = (load_journal().get("sequence_gate") or {}).get("state")
        print(json.dumps({"sequence_gate_state": state}))
        return 0 if state == "RELEASED" else 4
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
