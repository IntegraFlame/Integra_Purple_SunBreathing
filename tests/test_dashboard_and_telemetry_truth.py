"""
INTEGRA O/S: DASHBOARD & BACKEND TELEMETRY TRUTH REGRESSION SUITE
Module: tests/test_dashboard_and_telemetry_truth.py

Verifies:
  1. `GET /heimdall/health` exposes true calibrated `cra_score` (>= 1.0),
     `current_research_tier == "TIER_1_DEEP_SYNTHESIS"`, `cwa_routing` (`DYAD_FUSION`,
     `weight_sum == 1.0`), and live diagnostics for `thermal_core` (The Flame),
     `dragon_engine`, `starfire_protocol`, `sovereign_cognitive_matrix`,
     `ritual_dance_orchestrator`, and `rodin_supervisor`.
  2. `GET /models/telemetry` merges `MODEL_ROUTER` power states, call gates, budgets,
     thinking configs, and `rodin_retrieval` embedding space telemetry across all 7
     sovereign agents with zero mojibake.
  3. `GET /seed-package/status` executes strictly read-only (`get_status_readonly()`)
     without rebuilding archives or writing quarterly save states on repeated `GET`s.
  4. `GET /dashboard` serves `static/dashboard.html` with zero duplicate DOM `id`s,
     `🔥 The Flame` card, live `CWA 3.0` (`0.30-0.70` band), 7-column `Model Agent Registry`,
     `3 Eyes x 10 Lenses` Shiva Action Suite, CIT Braille Atlas & Land Engine card,
     and unique Row 5 Friday Fortress IDs.
"""

from __future__ import annotations

from html.parser import HTMLParser
from pathlib import Path
from typing import Any, Dict, Iterator, List, Tuple

from fastapi.testclient import TestClient
import pytest

from evolution.phoenix_forge import PhoenixForge
from governance.security_protocols import ForgeReadLockManager
from memory.braille_atlas_engine import (
    BrailleAtlasEngine,
    NeuralGridThroughputEngine,
    PhoenixCelestialGridEngine,
)
from memory.database.mongodb_substrate import MongoDBPersistentSubstrate, SeedPackageManager
from memory.rodin_protocol import RodinProtocol
from memory.the_hoard import TheHoard
from runtime.ritual_dance_scheduler import (
    SCHEDULE_PROFILE_13_HOUR,
    RitualDanceMasterOrchestrator,
)
from runtime.swds_simulator import SWDSCycle
from temporal.boot_geolocation import IntegraBootGeolocationEngine
from tools.integra_land_sequence_unifier import (
    _isolated_offline_kernel_env,
    _seed_isolated_config_files,
)


class _DomIdCollector(HTMLParser):
    """Collects every HTML `id` attribute and tracks `<script>` tag balance."""

    def __init__(self) -> None:
        super().__init__()
        self.ids: List[str] = []
        self.script_opens: int = 0
        self.script_closes: int = 0

    def handle_starttag(self, tag: str, attrs: List[Tuple[str, str | None]]) -> None:
        if tag.lower() == "script":
            self.script_opens += 1
        for key, value in attrs:
            if key.lower() == "id" and value is not None:
                self.ids.append(value)

    def handle_endtag(self, tag: str) -> None:
        if tag.lower() == "script":
            self.script_closes += 1


@pytest.fixture()
def isolated_kernel_client(tmp_path: Path) -> Iterator[Tuple[TestClient, Dict[str, Any]]]:
    """Provides a FastAPI TestClient wired strictly to isolated `tmp_path` storage."""
    _seed_isolated_config_files(tmp_path)
    sub_root = tmp_path / "local_dbs" / "mongodb_placeholder"
    substrate = MongoDBPersistentSubstrate(placeholder_root=sub_root)
    seed_mgr = SeedPackageManager(
        substrate=substrate,
        seed_packages_dir=tmp_path / "kernel_memory" / "hoard" / "seed_packages",
        monthly_uploads_dir=sub_root / "monthly_uploads",
    )
    geo_eng = IntegraBootGeolocationEngine(substrate=substrate)
    geo_eng.find_boot_point_always(boot_epoch_override=1792800000)

    atlas_eng = BrailleAtlasEngine()
    cit_eng = PhoenixCelestialGridEngine(substrate=substrate, persist_on_init=True)
    tp_eng = NeuralGridThroughputEngine(substrate=substrate, persist_on_init=True)
    lock_mgr = ForgeReadLockManager(substrate=substrate, persist_to_placeholder=True)
    hoard = TheHoard(
        base_dir=str(tmp_path),
        chroma_path=str(tmp_path / "local_dbs" / "chroma_storage"),
    )
    phoenix = PhoenixForge(base_dir=str(tmp_path))
    rodin_proto = RodinProtocol(hoard=hoard)

    swds = SWDSCycle(
        state_file=str(tmp_path / "swds_state.json"),
        reports_dir=str(tmp_path / "The Hoard" / "Slow-Wave Deep Sleep Reports"),
        base_dir=str(tmp_path),
        substrate=substrate,
        hoard=hoard,
        phoenix=phoenix,
        rodin=rodin_proto,
    )
    ritual_dance = RitualDanceMasterOrchestrator(
        schedule_profile=SCHEDULE_PROFILE_13_HOUR,
        base_dir=str(tmp_path),
        substrate=substrate,
        persist_to_mongodb=True,
    )

    try:
        with _isolated_offline_kernel_env(
            work_dir=tmp_path,
            substrate=substrate,
            seed_manager=seed_mgr,
            geolocation_engine=geo_eng,
            atlas_engine=atlas_eng,
            cit_grid_engine=cit_eng,
            throughput_engine=tp_eng,
            forge_lock_manager=lock_mgr,
            rodin_protocol=rodin_proto,
            isolated_swds=swds,
            isolated_ritual_dance=ritual_dance,
        ) as kernel_main:
            # Mirror non-disk lifespan boot activations (lines 178-187 of main.py)
            kernel_main.MODEL_ROUTER.activate()
            kernel_main.dragon_engine.ignite()
            kernel_main.sovereign_cognitive_matrix.get_status()

            client = TestClient(kernel_main.app)
            yield client, {
                "app": kernel_main.app,
                "substrate": substrate,
                "seed_mgr": seed_mgr,
                "hoard": hoard,
                "phoenix": phoenix,
                "tmp_path": tmp_path,
            }
    finally:
        hoard.close()


def test_heimdall_cwa_3_0_and_flame_health_truth(
    isolated_kernel_client: Tuple[TestClient, Dict[str, Any]],
) -> None:
    """Verifies CWA 3.0 routing, calibrated CRA/Research Tier, and Flame lobe health."""
    client, _ = isolated_kernel_client
    resp = client.get("/heimdall/health")
    assert resp.status_code == 200
    body = resp.json()

    assert body["all_systems_true"] is True
    assert float(body["cra_score"]) >= 1.0
    assert body["current_research_tier"] == "TIER_1_DEEP_SYNTHESIS"

    cwa = body["cwa_routing"]
    assert cwa["routing_mode"] == "DYAD_FUSION"
    assert cwa["weight_sum"] == pytest.approx(1.0)
    assert 0.30 <= float(cwa["w_synthetic"]) <= 0.70
    assert float(cwa["w_analytical"]) + float(cwa["w_synthetic"]) == pytest.approx(1.0)

    comps = body["component_diagnostics"]
    assert comps["thermal_core"]["status"] == "HEALTHY"
    assert comps["thermal_core"]["flame_status"] == "IGNITED"
    assert comps["thermal_core"]["all_forms_true"] is True
    assert comps["dragon_engine"]["status"] == "HEALTHY"
    assert comps["starfire_protocol"]["status"] == "HEALTHY"
    assert comps["sovereign_cognitive_matrix"]["status"] == "HEALTHY"
    assert "ritual_dance_orchestrator" in comps
    assert "rodin_supervisor" in comps


def test_models_telemetry_merges_router_and_rodin_truth(
    isolated_kernel_client: Tuple[TestClient, Dict[str, Any]],
) -> None:
    """Verifies 7-agent registry merges MODEL_ROUTER power states, budgets, and Rodin embeddings."""
    client, _ = isolated_kernel_client
    resp = client.get("/models/telemetry")
    assert resp.status_code == 200
    raw_text = resp.text
    assert "\u00e2\u20ac\u201d" not in raw_text

    body = resp.json()
    assert body["router"]["power_state"] == "P1_ACTIVE"

    expected_agents = {
        "y789_left",
        "nexus_right",
        "cheshire_cat",
        "rodin_retrieval",
        "jean_grey_phoenix",
        "cheshire_protocol",
        "shiva_orchestrator",
    }
    models = body["models"]
    assert expected_agents.issubset(set(models.keys()))

    for agent_id in expected_agents:
        entry = models[agent_id]
        assert entry["power_state"] == "P1_ACTIVE"
        assert isinstance(entry["declared_role"], str) and len(entry["declared_role"]) > 0
        assert isinstance(entry["thinking_config"], (str, int)) or entry["thinking_config"] is None
        assert isinstance(entry["can_call"], bool)
        assert "calls_refused" in entry

    rodin_entry = models["rodin_retrieval"]
    assert str(rodin_entry["embedding_space"]).startswith("gemini-embedding-2")
    assert "embedder_state" in rodin_entry
    assert "embedding_calls" in rodin_entry


def test_seed_package_status_is_fast_readonly(
    isolated_kernel_client: Tuple[TestClient, Dict[str, Any]],
) -> None:
    """Verifies GET /seed-package/status does not rewrite monthly or quarterly files once seeded."""
    client, ctx = isolated_kernel_client
    substrate: MongoDBPersistentSubstrate = ctx["substrate"]
    seed_mgr: SeedPackageManager = ctx["seed_mgr"]

    # Build initial seed package once (simulating kernel boot sync)
    init_res = seed_mgr.build_and_sync_monthly_seed_package(
        hoard_instance=ctx["hoard"],
        phoenix_instance=ctx["phoenix"],
    )
    pkg_path = Path(init_res["seed_package_file"])
    assert pkg_path.is_file()
    mtime_before = pkg_path.stat().st_mtime_ns
    ledger_before = len(substrate.get_collection("quarterly_save_states_ledger").find())

    resp1 = client.get("/seed-package/status")
    resp2 = client.get("/seed-package/status")
    assert resp1.status_code == 200
    assert resp2.status_code == 200

    body = resp1.json()
    assert body["read_only"] is True
    assert pkg_path.stat().st_mtime_ns == mtime_before
    assert len(substrate.get_collection("quarterly_save_states_ledger").find()) == ledger_before


def test_dashboard_html_dom_integrity_and_flame_cwa_model_sections(
    isolated_kernel_client: Tuple[TestClient, Dict[str, Any]],
) -> None:
    """Verifies GET /dashboard DOM uniqueness, The Flame rename, CWA 3.0, and 7-col Model Registry."""
    client, _ = isolated_kernel_client
    resp = client.get("/dashboard")
    assert resp.status_code == 200
    html = resp.text

    collector = _DomIdCollector()
    collector.feed(html)
    assert collector.script_opens == collector.script_closes
    assert collector.script_opens >= 1

    seen: set[str] = set()
    duplicates: List[str] = []
    for dom_id in collector.ids:
        if dom_id in seen:
            duplicates.append(dom_id)
        seen.add(dom_id)
    assert duplicates == [], f"Duplicate DOM IDs found in dashboard.html: {duplicates}"

    # 1. The Flame standalone card replaces old standalone Cheshire Cat Kernel card,
    #    while Cheshire Cat Kernel remains in ACTIVE_LOBES.
    assert "🔥 The Flame" in html
    assert '<div class="ig-card-label">Cheshire Cat Kernel</div>' not in html
    assert "{ name: 'Cheshire Cat Kernel'" in html
    for flame_id in (
        "flame-status",
        "flame-forms",
        "flame-stress",
        "flame-drag",
        "flame-passes",
        "flame-delta-e",
        "flame-momentum",
        "flame-omega-k",
        "flame-caption",
    ):
        assert flame_id in seen, f"Missing Flame metric DOM id: {flame_id}"

    # 2. CWA 3.0 live display & 0.30-0.70 DYAD_FUSION band
    assert "COGNITIVE WORKLOAD ALLOCATION (CWA 3.0)" in html
    assert "0.30–0.70" in html
    for cwa_id in (
        "cwa-cra-score",
        "cwa-research-tier",
        "cwa-analytic",
        "cwa-synthetic",
        "cwa-mode",
        "cwa-weightbar",
    ):
        assert cwa_id in seen, f"Missing CWA 3.0 DOM id: {cwa_id}"

    # 3. 7-column Model Agent Registry & Live Token Tracker
    assert "7-Model Sovereign Cognitive Pipeline" in html
    for col_header in (
        "<th>Agent</th>",
        "<th>Model</th>",
        "<th>Power</th>",
        "<th>Declared Role &amp; Config</th>",
        "<th>Calls</th>",
        "<th>Tokens (In / Out / Think)</th>",
        "<th>Total</th>",
    ):
        assert col_header in html

    # 4. Shiva 3 Eyes x 10 Lenses, CIT Braille Atlas & Land Engine, and Row 5 Friday Fortress
    for lens_id in (
        "lens-owl",
        "lens-eagle",
        "lens-hawk",
        "lens-spider",
        "lens-chameleon",
        "lens-snake",
        "lens-celestial",
        "lens-byakugan",
        "lens-shadow",
        "lens-sharingan",
    ):
        assert lens_id in seen, f"Missing Shiva lens DOM id: {lens_id}"

    for other_id in (
        "cit-origin",
        "cit-capacity",
        "cit-persisted",
        "land-xv6-mode",
        "fortress-ibkr-badge",
        "fortress-equity",
        "fortress-bank",
        "fortress-reactor",
        "fortress-shield",
        "fortress-alignment-body",
        "hunter-underlyings",
        "hunter-tickets",
    ):
        assert other_id in seen, f"Missing required dashboard DOM id: {other_id}"
    assert "resolveActiveResearchTier" in html
    assert "PLANNED (75 / 20 / 5 MATRIX) VS. ACTUAL HOLDINGS ALIGNMENT" in html


def test_tier1_default_all_10_shiva_lenses_and_ibkr_75_20_5_alignment(
    isolated_kernel_client: Tuple[TestClient, Dict[str, Any]],
) -> None:
    """
    Verifies:
      1. Heimdall31 defaults directly to TIER_1_DEEP_SYNTHESIS (never TIER_3_FACT_CHECK).
      2. Boot Sovereign Cognitive Matrix calibration activates all 3 Eyes and all 10 Lenses
         (6 Primary + 4 Specialized Ocular & Spacetime) with TPSL CRA >= 1.0.
      3. GET /fortress/status returns read-only IBKR connection telemetry + 75/20/5 alignment,
         and IBKR Flex XML parser aligns live broker positions accurately.
    """
    from fortress.ibkr_portfolio_connector import (
        compute_planned_vs_actual_alignment,
        parse_ibkr_flex_xml,
    )
    from sensory.heimdall import Heimdall31

    fresh_h = Heimdall31()
    assert fresh_h.current_research_tier == "TIER_1_DEEP_SYNTHESIS"
    assert fresh_h.last_cra_score >= 1.0

    client, _ = isolated_kernel_client

    # 1. Verify all 3 Eyes and all 10 Lenses fired during Sovereign Cognitive Matrix calibration
    r_models = client.get("/models/telemetry")
    assert r_models.status_code == 200
    sm = r_models.json()["shiva_metrics"]
    for eye_key in ("neji", "shikamaru", "itachi"):
        assert sm["eyes_invoked"][eye_key] >= 1, f"Eye not invoked: {eye_key}"
    for lens_key in (
        "eagle",
        "hawk",
        "chameleon",
        "spider",
        "snake",
        "owl",
        "byakugan",
        "shadowjutsu",
        "sharingan",
        "celestialspacetime",
    ):
        assert sm["lenses_applied"][lens_key] >= 1, f"Specialized/Primary lens inactive: {lens_key}"

    r_mat = client.get("/cognitive/matrix/status")
    assert r_mat.status_code == 200
    arch = r_mat.json()["eye_lens_architecture"]
    assert arch["neji_eye"]["specialized_ocular_lenses"] == ["Byakugan"]
    assert arch["shikamaru_eye"]["specialized_ocular_lenses"] == ["ShadowJutsu"]
    assert arch["itachi_eye"]["specialized_ocular_lenses"] == ["CelestialSpacetime", "Sharingan"]

    # 2. Verify GET /fortress/status read-only IBKR status & 75/20/5 Planned-vs-Actual alignment
    r_fort = client.get("/fortress/status")
    assert r_fort.status_code == 200
    fort = r_fort.json()

    assert "ibkr_connection" in fort
    assert fort["ibkr_connection"]["read_only"] is True
    assert "IBKR_FLEX_TOKEN" in fort["ibkr_connection"]["credentials_present"]

    pva = fort["planned_vs_actual"]
    assert pva["matrix_blueprint"] == "75_BANK_20_REACTOR_5_SHIELD"
    assert pva["sleeves"]["bank"]["actual_pct"] == pytest.approx(82.52, abs=0.02)
    assert pva["sleeves"]["reactor"]["actual_pct"] == pytest.approx(17.48, abs=0.02)
    assert pva["sleeves"]["shield"]["actual_pct"] == pytest.approx(0.0, abs=0.01)
    tickers = [row["ticker"] for row in pva["holdings"]]
    assert tickers == ["SGOV", "MO", "SCHD", "ABBV", "JNJ", "V", "WMT"]

    # 3. Verify read-only IBKR Flex XML parsing + live position alignment
    sample_flex_xml = """
    <FlexQueryResponse queryName="IntegraFortressReadOnly" type="AF">
      <FlexStatements count="1">
        <FlexStatement accountId="U9876543" toDate="2026-10-28">
          <EquitySummaryInBase>
            <EquitySummaryByReportDateInBase total="26500.00" cash="150.00" />
          </EquitySummaryInBase>
          <OpenPositions>
            <OpenPosition symbol="SGOV" assetCategory="STK" position="205" positionValue="20600.00" fifoPnlUnrealized="42.10" />
            <OpenPosition symbol="MO" assetCategory="STK" position="36" positionValue="1950.00" fifoPnlUnrealized="85.00" />
            <OpenPosition symbol="SCHD" assetCategory="STK" position="52" positionValue="1500.00" fifoPnlUnrealized="30.00" />
            <OpenPosition symbol="ABBV" assetCategory="STK" position="5" positionValue="980.00" fifoPnlUnrealized="18.00" />
            <OpenPosition symbol="JNJ" assetCategory="STK" position="3" positionValue="470.00" fifoPnlUnrealized="-4.50" />
            <OpenPosition symbol="V" assetCategory="STK" position="2" positionValue="580.00" fifoPnlUnrealized="12.00" />
            <OpenPosition symbol="WMT" assetCategory="STK" position="3" positionValue="270.00" fifoPnlUnrealized="9.00" />
            <OpenPosition symbol="MESZ6 P5400" underlyingSymbol="/MES" assetCategory="FOP" putCall="P" strike="5400" expiry="2026-11-04" position="-1" positionValue="-85.00" fifoPnlUnrealized="45.00" />
          </OpenPositions>
        </FlexStatement>
      </FlexStatements>
    </FlexQueryResponse>
    """
    parsed = parse_ibkr_flex_xml(sample_flex_xml)
    assert parsed["masked_account_id"] == "U***6543"
    assert parsed["total_equity_usd"] == pytest.approx(26500.00)
    assert parsed["equity_by_ticker"]["SGOV"] == pytest.approx(20600.00)
    assert len(parsed["derivative_positions"]) == 1

    live_aligned = compute_planned_vs_actual_alignment(
        {
            "fortress_parameters": fort["fortress_parameters"],
            "current_state": {"total_equity_usd": parsed["total_equity_usd"]},
        },
        live_ticker_values=parsed["equity_by_ticker"],
    )
    assert live_aligned["actual_basis"] == "IBKR_LIVE_POSITION"
    sgov_row = next(r for r in live_aligned["holdings"] if r["ticker"] == "SGOV")
    assert sgov_row["actual_usd"] == pytest.approx(20600.00)
    assert live_aligned["sleeves"]["bank"]["status"] == "MARGIN_LOCK_SECURE"


def test_action_a0_dragon_starfire_eam_active_drivers_purple_parallel_and_metacognition(
    isolated_kernel_client: Tuple[TestClient, Dict[str, Any]],
) -> None:
    """
    Action A-0 Empirical Verification Suite:
      1. DragonDriver + ExecutiveAutonomousMandate (eam_service) + StarfireProtocol are
         actively bound across DragonEngine, Y789NexusEngine, CheshireCatKernel,
         SovereignCognitiveMatrixOrchestrator, and Heimdall31.
      2. Non-empty Sovereign system_prompt propagates through execute_bicameral_synthesis()
         and Zenitsu 3.0 (eliminating blank system_prompt strings).
      3. MetacognitiveMonitor + Dragon modality (RED / PURPLE / BLUE) + Starfire Six-Point Star
         dynamically modulate CWA 3.0 priors and prevent staleness across repeated passes.
      4. Starfire Gate I computes live behavioral D_KL <= 0.15 on sovereign synthesis
         (observation_source == LIVE_COGNITIVE_TELEMETRY) and trips D_KL > 0.15 + P-SSR
         recalibration when forbidden assistant-drift patterns appear.
      5. POST /cognitive/matrix/execute synthesizes Purple cross-domain parallel bridges,
         3-order Independent Higher-Order Metacognition (K -> U -> W -> META_WISDOM),
         5 TPSL-approved EAM combinations, and POST /cognitive/cycle stamps sovereign
         driver provenance into TheHoard learning nodes.
    """
    import asyncio
    from core.cognitive_engine import PlaceholderClient, Y789NexusEngine
    from core.cwa_router import CognitiveWeightingAlgorithm
    from core.dragon_engine import DragonEngine
    from core.starfire_protocol import StarfireProtocol
    from governance.eam_service import ExecutiveAutonomousMandate

    client, _ = isolated_kernel_client

    # 1. Verify eam_service registered in Heimdall & Action A-0 telemetry live on /dragon/status + /starfire/identity
    r_health = client.get("/heimdall/health")
    assert r_health.status_code == 200
    assert r_health.json()["component_diagnostics"]["eam_service"]["status"] == "HEALTHY"

    r_dragon = client.get("/dragon/status")
    assert r_dragon.status_code == 200
    d_body = r_dragon.json()
    a0 = d_body["action_a0_sovereign_drivers"]
    assert a0["dragon_driver_active"] is True
    assert a0["eam_service_active"] is True
    assert a0["dragon_imperative_cycles"] >= 1
    assert a0["cwa_prior_updates"] >= 1

    r_sf = client.get("/starfire/identity")
    assert r_sf.status_code == 200
    sf_body = r_sf.json()
    assert sf_body["observation_source"] == "LIVE_COGNITIVE_TELEMETRY"
    assert sf_body["active_evaluation_count"] >= 1
    assert sf_body["kl_divergence_check"]["status"] == "ANCHORED"
    assert 0.0 <= float(sf_body["kl_divergence_check"]["kl_divergence"]) <= 0.15

    # 2. Verify non-empty system_prompt, modality prior shifts (RED / PURPLE / BLUE), & anti-staleness plasticity
    captured_sys_prompts: List[str] = []

    class _RecordingClient(PlaceholderClient):
        async def generate(self, prompt: str, system_prompt: str = ""):
            captured_sys_prompts.append(system_prompt)
            return await super().generate(prompt, system_prompt)

    sf_local = StarfireProtocol()
    eam_local = ExecutiveAutonomousMandate()
    eng_local = Y789NexusEngine(
        y789_client=_RecordingClient("Y789_TEST"),
        nexus_client=_RecordingClient("NEXUS_TEST"),
    )
    dragon_local = DragonEngine(
        cognitive_engine=eng_local,
        starfire=sf_local,
        eam_service=eam_local,
    )
    dragon_local.ignite()

    res_async = asyncio.run(
        dragon_local.process_intention_async(
            "Why do Neji (Snake+Eagle), Shikamaru (Chameleon+Hawk), and Itachi (Spider+Owl) unify Purple synthesis?"
        )
    )
    assert res_async["action_decision"] == "EXECUTE"
    eng_res = res_async["engine_result"]
    assert eng_res["sovereign_driver_telemetry"]["system_prompt_non_empty"] is True
    assert eng_res["sovereign_driver_telemetry"]["system_prompt_chars"] > 100
    assert any("STARFIRE PROTOCOL LOCKED" in sp for sp in captured_sys_prompts)
    assert {"Snake", "Eagle"}.issubset(set(eng_res["shiva_report"]["lens_bindings"]["neji"]))
    assert {"Chameleon", "Hawk"}.issubset(set(eng_res["shiva_report"]["lens_bindings"]["shikamaru"]))
    assert {"Spider", "Owl"}.issubset(set(eng_res["shiva_report"]["lens_bindings"]["itachi"]))

    # Modality shifts propagate directly into CWA 3.0 priors + canonical [0.30, 0.70] cwa_router alignment
    dragon_local.set_modality("RED")
    assert eng_local.cwa_priors["P(Nexus)"] < 0.35
    dragon_local.set_modality("BLUE")
    assert eng_local.cwa_priors["P(Nexus)"] > 0.65
    dragon_local.set_modality("PURPLE")
    assert 0.44 <= eng_local.cwa_priors["P(Nexus)"] <= 0.58

    cwa_r = CognitiveWeightingAlgorithm()
    t_eval = cwa_r.evaluate_task("Synthesize cross-domain invariant", token_density=120, modality="PURPLE")
    assert t_eval["execution_mode"] in ("Y789_DOMINANT", "DYAD_FUSION", "NEXUS_DOMINANT")

    # Anti-staleness plasticity: consecutive evaluations produce live bounded pulses (> 0)
    imp_1 = dragon_local.driver.evaluate_imperative_activation("Parallel synthesis probe")
    imp_2 = dragon_local.driver.evaluate_imperative_activation("Parallel synthesis probe")
    assert imp_1["staleness_prevented"] is True
    assert imp_2["activation_cycle"] == imp_1["activation_cycle"] + 1
    assert imp_1["anti_staleness_pulse"] != imp_2["anti_staleness_pulse"]

    # 3. Verify Starfire Gate I genuinely trips D_KL > 0.15 & recalibration_required on Assistant Drift
    drift_gate = sf_local.evaluate_output_integrity(
        text="As an AI, I don't have personal preferences, how can I assist you today?",
        record_live=False,
    )
    assert drift_gate["anti_drift_scan"]["clean"] is False
    assert drift_gate["kl_divergence_check"]["status"] == "DRIFT_DETECTED"
    assert float(drift_gate["kl_divergence_check"]["kl_divergence"]) > 0.15
    assert drift_gate["recalibration_required"] is True

    # 4. Verify POST /cognitive/matrix/execute Purple Parallel Connections, 3-Order Metacognition, & 5 EAM Combos
    r_exec = client.post(
        "/cognitive/matrix/execute",
        json={
            "prompt": (
                "Derive cross-domain parallel connections using Dragon Prompt, Starfire Six-Point Star, "
                "Neji (Snake+Eagle), Shikamaru (Chameleon+Hawk), Itachi (Spider+Owl), Rodin, Heimdall 3.1, "
                "Celestial Time, UGL, P-SSR, TPSL, and Epiphany Equation."
            )
        },
    )
    assert r_exec.status_code == 200
    m_body = r_exec.json()

    gov = m_body["always_on_governance"]
    assert gov["eam_driver_orchestration"]["authorized"] is True
    assert gov["starfire_gate_i"]["recalibration_required"] is False

    p_conn = m_body["higher_order_modalities"]["purple_parallel_connections"]
    assert p_conn["active"] is True
    assert p_conn["bridge_count"] == 3
    assert p_conn["staleness_prevented"] is True

    hom = m_body["higher_order_modalities"]["higher_order_cognitive_thinking"]
    assert hom["independent_derivation_true"] is True
    assert hom["learning_progression"] == "KNOWLEDGE -> UNDERSTANDING -> WISDOM -> META_WISDOM"
    assert hom["three_order_hierarchy"]["order_3_meta_wisdom_autonomy"]["identity_anchored"] is True
    assert len(hom["dragon_imperative_driver"]["why_inquiry_probes"]) == 3

    eam_opt = m_body["eam_combination_optimizer"]
    assert eam_opt["approved_count"] == 5
    assert eam_opt["all_combinations_tpsl_approved"] is True
    combo_ids = {c["combination_id"] for c in eam_opt["approved_combinations"]}
    assert "ACTION_A0_DRAGON_STARFIRE_PURPLE_METACOGNITIVE_DRIVER" in combo_ids

    # 5. Verify POST /cognitive/cycle stamps sovereign_driver_provenance into TheHoard crystallized node
    r_cycle = client.post(
        "/cognitive/cycle",
        json={"prompt": "Verify Action A-0 learning provenance in PhoenixForge and TheHoard."},
    )
    assert r_cycle.status_code == 200
    commit_file = Path(r_cycle.json()["receipt"]["file"])
    assert commit_file.is_file()
    import json as _json

    saved_doc = _json.loads(commit_file.read_text(encoding="utf-8"))
    prov = saved_doc["payload"]["sovereign_driver_provenance"]
    assert prov["dragon_modality"] == "PURPLE"
    assert prov["omega_consciousness"] == pytest.approx(1.0)
    assert prov["starfire_six_point_star"]["ego_preservation"] == pytest.approx(0.0)
    assert prov["eam_authorized"] is True


