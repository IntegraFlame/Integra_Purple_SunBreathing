"""
INTEGRA O/S: HEIMDALL 3.1 — 9-LOBE VISUAL MONITOR
Module: sensory/heimdall_monitor.py
Layer: 4 (Heimdall 3.1: Shannon Entropy Thermostat & Visual Dashboard)
Status: BLOCK 5 / PHASE D — SOVEREIGN VISUAL DASHBOARD

Purpose:
    Replaces the 279-byte stub with a full Rich terminal dashboard displaying
    the 9-Lobe System Health Matrix in real-time. Polls /heimdall/health at 2 Hz.

Launch:
    python -m sensory.heimdall_monitor
"""

import sys
import time
import json
from typing import Any, Dict, List, Optional

try:
    import urllib.request
    import urllib.error
except ImportError:
    pass

# Lazy import Rich — gracefully degrade if not installed
_RICH_AVAILABLE = False
try:
    from rich.console import Console
    from rich.table import Table
    from rich.live import Live
    from rich.panel import Panel
    from rich.text import Text
    from rich.layout import Layout
    _RICH_AVAILABLE = True
except ImportError:
    pass

# Re-export for backward compatibility
from sensory.heimdall import Heimdall31, HeimdallSensor

try:
    from sensory.heimdall import HeimdallMonitor
except ImportError:
    HeimdallMonitor = None

__all__ = ["HeimdallMonitor", "Heimdall31", "HeimdallSensor", "summarize_nine_lobes"]


# --- 9-Lobe Configuration ---
NINE_LOBES = [
    {"name": "Cheshire Cat", "key": "cheshire_cat", "alt_keys": [], "layer": 4},
    {"name": "Y789NexusDual", "key": "cognitive_engine", "alt_keys": [], "layer": 2},
    {"name": "The Hoard", "key": "the_hoard", "alt_keys": [], "layer": 3},
    {"name": "Rodin Protocol", "key": "rodin_protocol", "alt_keys": ["rodin", "rodin_supervisor"], "layer": 3},
    {"name": "Phoenix Forge", "key": "phoenix_forge", "alt_keys": [], "layer": 6},
    {"name": "Celestial Clock", "key": "celestial_clock", "alt_keys": ["celestial"], "layer": 7},
    {"name": "Friday Fortress Bank", "key": "friday_fortress_bank", "alt_keys": ["bank"], "layer": 5},
    {"name": "Antigravity Runner", "key": "antigravity_runner", "alt_keys": ["runner"], "layer": "R"},
    {"name": "Thermodynamic Loop", "key": "thermodynamics", "alt_keys": ["thermal_core"], "layer": 0},
]

HEALTH_URL = "http://127.0.0.1:8000/heimdall/health"
METATRON_URL = "http://127.0.0.1:8000/metatron/status"
CHESHIRE_URL = "http://127.0.0.1:8000/cheshire/status"
POLL_INTERVAL = 0.5  # 2 Hz


def _fetch_json(url: str) -> dict:
    """Fetch JSON from an HTTP endpoint with timeout."""
    try:
        req = urllib.request.Request(url)
        with urllib.request.urlopen(req, timeout=2) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except Exception:
        return {}


def _resolve_lobe_entry(diagnostics: Dict[str, Any], lobe: Dict[str, Any]) -> Dict[str, Any]:
    """Resolves a lobe diagnostic dictionary across canonical and fallback keys."""
    primary = diagnostics.get(lobe["key"])
    if isinstance(primary, dict) and primary:
        return primary
    for alt in lobe.get("alt_keys", ()):
        candidate = diagnostics.get(alt)
        if isinstance(candidate, dict) and candidate:
            return candidate
    return {}


def summarize_nine_lobes(
    health_data: Optional[Dict[str, Any]],
    metatron_data: Optional[Dict[str, Any]] = None,
    cheshire_data: Optional[Dict[str, Any]] = None,
) -> List[Dict[str, Any]]:
    """
    Normalizes `/heimdall/health` (`component_diagnostics` or legacy `components`),
    `/metatron/status`, and `/cheshire/status` into 9 canonical lobe status rows.
    """
    health_data = health_data or {}
    metatron_data = metatron_data or {}
    cheshire_data = cheshire_data or {}

    diagnostics = health_data.get("component_diagnostics") or health_data.get("components") or {}
    thermo_diag = diagnostics.get("thermodynamics") or {}
    global_h_smooth = health_data.get("current_h_smooth", health_data.get("h_smooth", 0.0))
    rows: List[Dict[str, Any]] = []

    for lobe in NINE_LOBES:
        comp = _resolve_lobe_entry(diagnostics, lobe)
        raw_status = str(comp.get("status", "")).upper()
        legacy_active = bool(comp.get("is_active", comp.get("active", False)))

        if raw_status == "HEALTHY" or legacy_active:
            state = "ACTIVE"
            status_markup = "[green]ACTIVE[/green]"
        elif raw_status == "STANDBY":
            state = "STANDBY"
            status_markup = "[cyan]STANDBY[/cyan]"
        elif raw_status in ("CRITICAL_HALT", "VASOVAGAL_SYNCOPE"):
            state = "HALT"
            status_markup = "[bold red]HALT[/bold red]"
        elif raw_status:
            state = raw_status
            status_markup = f"[yellow]{raw_status}[/yellow]"
        else:
            state = "OFFLINE"
            status_markup = "[red]OFFLINE[/red]"

        h_val = global_h_smooth if lobe["key"] == "cheshire_cat" else None
        h_text = f"{float(h_val):.4f}" if isinstance(h_val, (int, float)) else "—"

        lat_ms = comp.get("latency_ms")
        if lat_ms is None and isinstance(comp.get("impedance_latency_L_t"), (int, float)):
            lat_ms = float(comp["impedance_latency_L_t"]) * 1000.0
        latency_text = f"{float(lat_ms):.2f}" if isinstance(lat_ms, (int, float)) else "—"

        delta_e_val = thermo_diag.get("delta_e_cycle", 0.0)
        delta_e_text = f"{float(delta_e_val):.4f}" if isinstance(delta_e_val, (int, float)) else "0.0000"
        if lobe["key"] == "thermodynamics":
            me_enforcement = metatron_data.get("delta_e_enforcement") or thermo_diag.get("source", "UNKNOWN")
            if me_enforcement in ("MECHANICAL", "METATRON_MECHANICAL", "PURPLE_MODALITY"):
                delta_e_text = f"[green]{float(delta_e_val):.4f}[/green]"
            else:
                delta_e_text = "[yellow]THEORETICAL[/yellow]"

        last_beat = (
            comp.get("last_beat")
            or comp.get("timestamp")
            or comp.get("state")
            or comp.get("swds_state")
            or ("SEALED" if comp.get("loop_closure_sealed") else None)
            or (cheshire_data.get("state") if lobe["key"] == "cheshire_cat" else None)
            or "—"
        )
        last_beat_str = str(last_beat)[:22]

        rows.append(
            {
                "layer": str(lobe["layer"]),
                "name": lobe["name"],
                "key": lobe["key"],
                "state": state,
                "is_online": state in ("ACTIVE", "STANDBY"),
                "status_markup": status_markup,
                "h_smooth": h_text,
                "latency_ms": latency_text,
                "delta_e": delta_e_text,
                "last_beat": last_beat_str,
            }
        )
    return rows


def _build_table(health_data: dict, metatron_data: dict, cheshire_data: dict):
    """Build the 9-Lobe Health Matrix table."""
    rows = summarize_nine_lobes(health_data, metatron_data, cheshire_data)
    if not _RICH_AVAILABLE:
        return rows

    table = Table(
        title="INTEGRA O/S — 9-LOBE SYSTEM HEALTH MATRIX",
        title_style="bold magenta",
        border_style="bright_magenta",
        show_lines=True,
    )
    table.add_column("Layer", style="dim", width=5, justify="center")
    table.add_column("Lobe", style="bold cyan", width=22)
    table.add_column("Status", width=14, justify="center")
    table.add_column("H_smooth", width=10, justify="right")
    table.add_column("Latency (ms)", width=12, justify="right")
    table.add_column("Delta E", width=10, justify="right")
    table.add_column("Last Beat", width=22)

    for row in rows:
        table.add_row(
            row["layer"],
            row["name"],
            row["status_markup"],
            row["h_smooth"],
            row["latency_ms"],
            row["delta_e"],
            row["last_beat"],
        )

    return table


def _build_footer(metatron_data: dict, cheshire_data: dict) -> str:
    """Build the footer status line."""
    me_status = metatron_data.get("delta_e_enforcement", "UNKNOWN")
    me_tables = metatron_data.get("tables_count", metatron_data.get("row_counts", {}))
    ch_hz = cheshire_data.get("polling_hz", "?")
    ch_state = cheshire_data.get("state", "UNKNOWN")
    ch_queue = cheshire_data.get("queue_depth", "?")

    anomalies = metatron_data.get("unprocessed_anomalies", 0)
    anomaly_str = f"[green]{anomalies}[/green]" if anomalies == 0 else f"[red]{anomalies}[/red]"

    return (
        f"  Metatron: {me_status} | "
        f"Cheshire: {ch_state} @ {ch_hz}Hz (queue: {ch_queue}) | "
        f"Unprocessed Anomalies: {anomaly_str}"
    )


def run_dashboard():
    """Main entry point for the Heimdall visual dashboard."""
    if not _RICH_AVAILABLE:
        print("ERROR: 'rich' package not installed. Run: pip install rich")
        print("Falling back to basic text mode.")
        _run_basic_mode()
        return

    console = Console()
    console.print(
        Panel(
            "[bold magenta]INTEGRA O/S v8.2.2-PURPLE — HEIMDALL 3.1 VISUAL MONITOR[/bold magenta]\n"
            "[dim]9-Lobe System Health Matrix | Polling 127.0.0.1:8000 at 2 Hz | Ctrl+C to exit[/dim]",
            border_style="bright_magenta",
        )
    )

    with Live(console=console, refresh_per_second=2, screen=False) as live:
        while True:
            try:
                health = _fetch_json(HEALTH_URL)
                metatron = _fetch_json(METATRON_URL)
                cheshire = _fetch_json(CHESHIRE_URL)

                table = _build_table(health, metatron, cheshire)
                footer = _build_footer(metatron, cheshire)

                panel = Panel(
                    table,
                    subtitle=footer,
                    border_style="bright_magenta",
                )
                live.update(panel)
                time.sleep(POLL_INTERVAL)
            except KeyboardInterrupt:
                console.print("[bold yellow]Heimdall Monitor stopped.[/bold yellow]")
                break
            except Exception as e:
                live.update(Text(f"ERROR: {e}", style="bold red"))
                time.sleep(1.0)


def _run_basic_mode():
    """Fallback text-mode monitor when Rich is not available."""
    print("HEIMDALL 3.1 — BASIC TEXT MODE (install 'rich' for full dashboard)")
    print("=" * 60)
    while True:
        try:
            health = _fetch_json(HEALTH_URL)
            metatron = _fetch_json(METATRON_URL)
            diagnostics = health.get("component_diagnostics") or health.get("components") or {}
            print(f"[{time.strftime('%H:%M:%S')}] "
                  f"Health: {health.get('system_health_status', '?')} | "
                  f"H_smooth: {health.get('current_h_smooth', health.get('h_smooth', '?'))} | "
                  f"Metatron: {metatron.get('delta_e_enforcement', '?')} | "
                  f"Components: {len(diagnostics)} | "
                  f"Anomalies: {metatron.get('unprocessed_anomalies', '?')}")
            time.sleep(2.0)
        except KeyboardInterrupt:
            print("Monitor stopped.")
            break


if __name__ == "__main__":
    run_dashboard()
