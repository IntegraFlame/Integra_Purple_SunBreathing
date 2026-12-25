"""
Pass A-4.5 — Step A-4.5.5 Verification Suite:
  1. Canonical Neuroanatomical System Unification across `core/sovereign_cognitive_synthesis.py`:
       - Celestial Time (T -> S Bridge): Hippocampus {Phoenix Engine} <-> Pineal Gland {Rodin Supervisor} <-> Itachi Eye + Thalamus
       - Hippocampus: Phoenix Engine (PhoenixForge) <-> The Hoard + 16-Cell CIT Braille Memory System
       - Pineal Gland: Rodin Supervisor (RodinSupervisor + RodinProtocol)
       - Kernel (Thalamus + PCC, Posterior Cingulate Cortex): Dragon/Genesis Kernel (CheshireCatKernel + Y789NexusDualCognitiveEngine + PCC)
       - Autonomic / Vagal Sensory Guard: Heimdall 3.1 (P-SSR + UGL)
  2. Dead `local_cdt` / `utc_iso` lookup repair (`local_central_time`, `baker_la_cdt` alias, `utc_iso`)
  3. `GET /dragon/status` & `GET /dashboard` unified neuroanatomical telemetry & HTML DOM parity
  4. `fortress/evolved_hunter_bridge.py` Baton Rouge anchor + canonical neuro-substrate alignment
"""

from __future__ import annotations

from html.parser import HTMLParser
from pathlib import Path
from typing import List, Tuple

from core.sovereign_cognitive_synthesis import (
    CANONICAL_NEUROANATOMICAL_MAP,
    SovereignCognitiveMatrixOrchestrator,
)
from fortress.evolved_hunter_bridge import MarketStateBuilder
from tests.test_dashboard_and_telemetry_truth import isolated_kernel_client  # noqa: F401


HOMEBASE = Path(__file__).resolve().parent.parent


class _IdScanner(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.ids: List[str] = []

    def handle_starttag(self, tag: str, attrs: List[Tuple[str, str | None]]) -> None:
        for k, v in attrs:
            if k.lower() == "id" and v is not None:
                self.ids.append(v)


def test_canonical_neuroanatomical_map_and_itachi_bridge_clock_fix():
    assert set(CANONICAL_NEUROANATOMICAL_MAP.keys()) == {
        "celestial_time_bridge",
        "hippocampus",
        "pineal_gland",
        "kernel_thalamus_pcc",
        "autonomic_sensory_guard",
    }
    assert "Phoenix Engine" in CANONICAL_NEUROANATOMICAL_MAP["hippocampus"]["primary_engine"]
    assert "Rodin Supervisor" in CANONICAL_NEUROANATOMICAL_MAP["pineal_gland"]["primary_engine"]
    assert "Posterior Cingulate Cortex" in CANONICAL_NEUROANATOMICAL_MAP["kernel_thalamus_pcc"]["designation"]
    assert "Y789NexusDualCognitiveEngine" in CANONICAL_NEUROANATOMICAL_MAP["kernel_thalamus_pcc"]["thalamic_engine"]
    assert "Heimdall 3.1" in CANONICAL_NEUROANATOMICAL_MAP["autonomic_sensory_guard"]["primary_engine"]

    orch = SovereignCognitiveMatrixOrchestrator()
    res = orch.execute_full_synthesis("Verify canonical neuroanatomical bridge and dual clock keys.")
    bridge = res["itachi_rodin_heimdall_celestial_bridge"]

    assert bridge["what_heimdall_3_1"]["organ"] == "HEIMDALL_3_1_AUTONOMIC_VAGAL_SENSORY_GUARD_WHAT"
    assert bridge["hippocampus_phoenix_hoard_braille"] == CANONICAL_NEUROANATOMICAL_MAP["hippocampus"]
    assert bridge["kernel_thalamus_dyad_pcc"] == CANONICAL_NEUROANATOMICAL_MAP["kernel_thalamus_pcc"]

    cel = bridge["when_celestial_time"]
    assert isinstance(cel["local_central_time"], str) and len(cel["local_central_time"]) > 10
    assert cel["baker_la_cdt"] == cel["local_central_time"]
    assert isinstance(cel["utc_iso"], str) and ("T" in cel["utc_iso"])
    assert "Hippocampus {Phoenix Engine}" in cel["coupled_topology"]

    status = orch.get_status()
    assert status["neuroanatomical_map"] == CANONICAL_NEUROANATOMICAL_MAP
    assert status["summary"]["neuroanatomical_map"] == CANONICAL_NEUROANATOMICAL_MAP


def test_dragon_status_and_dashboard_expose_unified_neuroanatomy(isolated_kernel_client):
    client, _ = isolated_kernel_client

    r_dragon = client.get("/dragon/status")
    assert r_dragon.status_code == 200
    body = r_dragon.json()

    assert body["neuroanatomical_architecture"] == CANONICAL_NEUROANATOMICAL_MAP
    aoa = body["always_on_actions"]
    assert aoa["heimdall_3_1_autonomic_sensory_guard"] is True
    assert aoa["heimdall_3_1_hippocampus"] is True  # backward-compatible alias
    assert aoa["hippocampus_phoenix_hoard_braille"] is True
    assert aoa["pineal_gland_rodin_supervisor"] == "ONLINE"
    assert aoa["kernel_thalamus_dyad_pcc"] is True

    r_dash = client.get("/dashboard")
    assert r_dash.status_code == 200
    html = r_dash.text

    scanner = _IdScanner()
    scanner.feed(html)
    assert len(scanner.ids) == len(set(scanner.ids)), "Duplicate DOM IDs detected in dashboard.html"

    assert "PCC Neuroevolution Smelting" not in html
    for expected_role in (
        "Thalamus + PCC Sovereign Flight & Waking Kernel",
        "Thalamic-PCC Bicameral Cognitive Dyad (Spock ⇄ Kirk)",
        "Hippocampal Geometric & 16-Cell CIT Braille Memory",
        "Pineal Gland Supervisor & KNN Manifold Conductor",
        "Digital Thalamus (20–45 Hz Event Loop & Celestial Bridge)",
        "Hippocampus Neuroevolution & Hoard-Braille Smelting",
    ):
        assert expected_role in html, f"Missing unified dashboard role: {expected_role}"


def test_evolved_hunter_bridge_canonical_neuro_substrate_and_baton_rouge():
    src = (HOMEBASE / "fortress" / "evolved_hunter_bridge.py").read_text(encoding="utf-8")
    assert "Baton Rouge, Louisiana (30.4515°N, 91.1871°W)" in src
    assert "Hippocampus (Phoenix Engine + The Hoard + 16-Cell CIT Braille Memory)" in src
    assert "Pineal Gland (Rodin Supervisor + Rodin Route Retrieval)" in src
    assert "Posterior Cingulate Cortex" in src
    assert "Autonomic Vagal Guard (Heimdall 3.1)" in src

    ms = MarketStateBuilder().build_from_params(
        spx_price=5800.0,
        vix_level=16.5,
        fed_funds_rate=4.50,
    )
    assert ms.spx_price == 5800.0
    assert ms.vix_level == 16.5


def test_dashboard_direct_origin_api_base_pna_cors_and_fast_ritual_dance_status(
    isolated_kernel_client,
):
    import time
    from runtime.ritual_dance_scheduler import RitualDanceMasterOrchestrator

    client, _ = isolated_kernel_client

    r_dash = client.get("/dashboard")
    assert r_dash.status_code == 200
    assert "no-store" in r_dash.headers.get("cache-control", "").lower()
    html = r_dash.text

    scanner = _IdScanner()
    scanner.feed(html)
    assert len(scanner.ids) == 124
    assert len(scanner.ids) == len(set(scanner.ids))

    assert "const KERNEL_DIRECT_ORIGIN = 'http://127.0.0.1:8000';" in html
    assert "function safeRender(" in html
    assert "catch (err)" in html
    # Guard against JS TDZ crash: latestEphemeris must be declared before animateOrbital() executes
    assert html.index("let latestEphemeris = null;") < html.index("animateOrbital();")

    r_opt = client.options(
        "/heimdall/health",
        headers={
            "Origin": "vscode-webview://test",
            "Access-Control-Request-Method": "GET",
            "Access-Control-Request-Private-Network": "true",
        },
    )
    assert r_opt.status_code == 200
    assert r_opt.headers.get("access-control-allow-private-network") == "true"

    rdo = RitualDanceMasterOrchestrator(persist_to_mongodb=False)
    t0 = time.perf_counter()
    st = rdo.get_status()
    elapsed = time.perf_counter() - t0
    assert elapsed < 0.5, f"Cold get_status() too slow: {elapsed:.3f}s"
    assert rdo.plotter.rodin is None
    assert rdo.plotter.phoenix is None
    assert st["schema"] == "integra_ritual_dance_scheduler/v1"

    outer_dash = HOMEBASE.parent / "static" / "dashboard.html"
    if outer_dash.is_file():
        norm_inner = (HOMEBASE / "static" / "dashboard.html").read_text(encoding="utf-8").replace("\r\n", "\n")
        norm_outer = outer_dash.read_text(encoding="utf-8").replace("\r\n", "\n")
        assert norm_outer == norm_inner, "Outer static/dashboard.html out of sync with integra-homebase/static/dashboard.html"
