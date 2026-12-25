"""
Protocol Function Modifications Verification Suite — Alexandria Grounded Research,
2+ Hour Inactivity Background Web/News Ingestion, Daily Planet News Reporting
(Isolation & Tandem + Resource Tone), and Direct Hoard Relational Memory Triple Insertion.

Runs strictly inside isolated `tmp_path` workspaces (never touches live `integra-homebase/`).
"""

from __future__ import annotations

import json
from pathlib import Path
from fastapi.testclient import TestClient


def test_alexandria_grounded_google_firecrawl_hoard_search_and_triples(tmp_path: Path):
    from memory.alexandria_protocol import (
        AlexandriaProtocol,
        GoogleSearchGroundingClient,
        RelationalTripleExtractor,
    )
    from memory.database.mongodb_substrate import MongoDBPersistentSubstrate
    from memory.the_hoard import TheHoard
    from tools.daily_planet import FirecrawlClient

    hoard = TheHoard(base_dir=str(tmp_path), chroma_path=str(tmp_path / "chroma"))
    sub = MongoDBPersistentSubstrate(placeholder_root=tmp_path / "mongo")

    try:
        # Seed prior knowledge in The Hoard so Hoard Database Search grounds against real stored data
        hoard.commit_node_v2(
            payload={"summary": "Treasury liquidity drives short-duration SGOV collateral yields."},
            spacetime_anchor={"x": 30.5888, "y": -91.1673, "z": 0.0},
            ccid="CCID_PRIOR_TREASURY_01",
            outcome_label=1.0,
        )

        # Injectable Google Search Grounding provider (offline deterministic)
        google_client = GoogleSearchGroundingClient(
            search_fn=lambda q, lim: [
                {
                    "title": f"Google Grounding Brief on {q}",
                    "url": "https://www.federalreserve.gov/newsevents/test-brief",
                    "publisher": "Federal Reserve Board",
                    "snippet": "Federal Reserve policy indicates tighter overnight liquidity while Treasury yields impact credit spreads.",
                }
            ]
        )
        fc_client = FirecrawlClient(force_fallback=True)
        alex = AlexandriaProtocol(
            hoard=hoard,
            firecrawl_client=fc_client,
            google_client=google_client,
            substrate=sub,
        )

        # 1. Coupled Google + Firecrawl + Hoard Database Search -> Relational Memory Triples -> The Hoard
        res = alex.establish_grounded_knowledge(
            query="Treasury liquidity and credit spreads",
            sources=("google", "firecrawl", "hoard"),
            trigger_mode="USER_PROMPT",
            insert_triples=True,
        )
        assert res["status"] == "GROUNDED_KNOWLEDGE_ESTABLISHED"
        assert res["provider_reports"]["google"]["count"] == 1
        assert res["provider_reports"]["firecrawl"]["count"] >= 1
        assert res["provider_reports"]["hoard"]["count"] >= 1
        assert res["hoard_inserted"] is True
        assert res["triples_inserted_count"] >= 3
        assert res["triples_ccid"].startswith("CCID_TRIPLES_")

        # Verify zero fabricated vectors & relational triples physically persisted in The Hoard raw_shards
        shard_path = Path(hoard._shard_path(res["triples_ccid"]))
        assert shard_path.is_file()
        shard = json.loads(shard_path.read_text(encoding="utf-8"))
        assert shard["embed_space"] is None
        assert not any(shard["embedding_768d"])
        assert shard["payload"]["type"] == "RELATIONAL_MEMORY_TRIPLES"
        assert len(shard["payload"]["triples"]) == res["triples_inserted_count"]
        first_triple = shard["payload"]["triples"][0]
        assert {"subject", "predicate", "object", "source_provider"} <= set(first_triple.keys())

        # 2. Verify selective Hoard-only search works independently
        hoard_only = alex.establish_grounded_knowledge(
            query="SGOV collateral yields",
            sources=("hoard",),
            trigger_mode="USER_PROMPT",
            insert_triples=False,
        )
        assert hoard_only["sources_requested"] == ["hoard"]
        assert hoard_only["provider_reports"]["hoard"]["count"] >= 1
        assert len(hoard_only["relational_triples"]) >= 1

        # 3. Direct triple extraction sanity check
        extracted = RelationalTripleExtractor.extract_triples(
            "SGOV collateral protects margin buying power. Higher volatility increases option premiums.",
            query="Friday Fortress",
            source_provider="USER_PROMPT",
        )
        preds = {t["predicate"] for t in extracted}
        assert "MITIGATES" in preds or "INCREASES" in preds

        # 4. Safe boolean credential audit never leaks raw key values
        cred_client = GoogleSearchGroundingClient(gemini_api_key="TEST_SECRET_VALUE_SHOULD_NOT_APPEAR")
        cred_status = cred_client.get_credential_status()
        assert cred_status["gemini_or_google_key_present"] is True
        assert cred_status["live_grounding_ready"] is True
        assert "TEST_SECRET_VALUE_SHOULD_NOT_APPEAR" not in json.dumps(cred_status)
    finally:
        hoard.close()


def test_alexandria_2h_inactivity_background_research_and_daily_news_ingestion(tmp_path: Path):
    from memory.alexandria_protocol import AlexandriaProtocol, GoogleSearchGroundingClient
    from memory.the_hoard import TheHoard
    from tools.daily_planet import DailyPlanetProtocol, FirecrawlClient

    hoard = TheHoard(base_dir=str(tmp_path), chroma_path=str(tmp_path / "chroma"))
    try:
        google_client = GoogleSearchGroundingClient(
            search_fn=lambda q, lim: [
                {
                    "title": f"Breaking Wire: {q}",
                    "url": f"https://news.example.org/{abs(hash(q)) % 10000}",
                    "publisher": "Wire News Desk",
                    "snippet": f"New regulatory filings confirm {q} drives institutional allocation shifts.",
                }
            ]
        )
        fc = FirecrawlClient(force_fallback=True)
        dp = DailyPlanetProtocol(hoard=hoard, firecrawl_client=fc, google_client=google_client)
        alex = AlexandriaProtocol(
            daily_planet=dp,
            hoard=hoard,
            firecrawl_client=fc,
            google_client=google_client,
            inactivity_threshold_seconds=7200,
            research_watchlist=["Macro liquidity shifts"],
            daily_news_queries=["S&P 500 treasury yields today"],
        )

        t0 = 1797700000.0
        # 1. Under 2 hours idle (1.5h = 5400s) -> MUST skip background run
        skip_res = alex.evaluate_and_run_inactivity_research(last_activity_unix=t0, now_unix=t0 + 5400.0)
        assert skip_res["status"] == "ACTIVE_USER_WINDOW_SKIPPED"
        assert skip_res["inactivity_window_met"] is False
        assert skip_res["remaining_seconds"] == 1800.0

        # 2. At 2+ hours idle (2.1h = 7560s) -> MUST execute background web research + daily news ingestion
        run_res = alex.evaluate_and_run_inactivity_research(last_activity_unix=t0, now_unix=t0 + 7560.0)
        assert run_res["status"] == "INACTIVITY_BACKGROUND_INGESTION_COMPLETE"
        assert run_res["inactivity_window_met"] is True
        assert run_res["web_research_runs"] == 1
        assert run_res["daily_news_runs"] == 1
        assert run_res["total_relational_triples_inserted"] >= 2
        assert run_res["web_research_receipts"][0]["triples_ccid"].startswith("CCID_TRIPLES_")
        assert run_res["news_ingestion_receipts"][0]["hoard_ccid"].startswith("CCID_DAILY_PLANET_")

        # 3. Immediate re-check within cooldown -> MUST respect cooldown
        cd_res = alex.evaluate_and_run_inactivity_research(last_activity_unix=t0, now_unix=t0 + 7600.0)
        assert cd_res["status"] == "BACKGROUND_COOLDOWN_ACTIVE"

        # 4. Read-only background status reflects completed run
        st = alex.get_background_status(last_activity_unix=t0, now_unix=t0 + 7600.0)
        assert st["inactivity_threshold_hours"] == 2.0
        assert st["total_background_runs"] == 1
        assert st["eligible_for_background_run"] is True
    finally:
        hoard.close()


def test_daily_planet_news_reporting_isolation_tandem_tone_and_triples(tmp_path: Path):
    from memory.alexandria_protocol import GoogleSearchGroundingClient
    from memory.the_hoard import TheHoard
    from tools.daily_planet import DailyPlanetProtocol, FirecrawlClient

    hoard = TheHoard(base_dir=str(tmp_path), chroma_path=str(tmp_path / "chroma"))
    try:
        google_client = GoogleSearchGroundingClient(
            search_fn=lambda q, lim: [
                {
                    "title": f"Breaking Crisis Warning on {q}",
                    "url": "https://wire.urgentnews.org/breaking-alert",
                    "publisher": "Urgent Financial Wire",
                    "snippet": (
                        f"Breaking emergency warning: {q} triggered a sudden liquidity surge and market panic "
                        "as immediate policy intervention concerns widened credit spreads by 45 bps."
                    ),
                },
                {
                    "title": f"Quarterly Expansion Outlook for {q}",
                    "url": "https://analytics.growthdesk.org/outlook",
                    "publisher": "Growth Desk Analytics",
                    "snippet": (
                        f"Strong expansion and record high institutional growth confirm {q} improved earnings "
                        "visibility with bullish momentum across core sectors."
                    ),
                },
            ]
        )
        dp = DailyPlanetProtocol(
            hoard=hoard,
            firecrawl_client=FirecrawlClient(force_fallback=True),
            google_client=google_client,
        )

        # Mode A: ISOLATION (each cited news source reported individually with core data & tone)
        iso_rep = dp.execute_news_report(
            query="Treasury bond yields",
            source_mode="isolation",
            trigger_mode="USER_PROMPT",
            commit=True,
        )
        assert iso_rep["status"] == "DAILY_PLANET_NEWS_REPORT_COMPLETE"
        assert iso_rep["source_mode"] == "isolation"
        assert iso_rep["tandem_synthesis"] is None
        assert len(iso_rep["isolated_source_reports"]) >= 2
        tones = [s["tone"]["primary_tone"] for s in iso_rep["isolated_source_reports"]]
        assert "URGENT_ALARMIST" in tones
        assert "OPTIMISTIC_BULLISH" in tones
        for src_rep in iso_rep["isolated_source_reports"]:
            assert len(src_rep["core_requested_data"]) >= 1
            assert src_rep["url"]
            assert len(src_rep["tone"]["tone_indicators"]) >= 1
        assert iso_rep["triples_inserted_count"] >= 3
        assert iso_rep["hoard_ccid"].startswith("CCID_DAILY_PLANET_")

        # Mode B: TANDEM (all cited news sources synthesized together)
        tan_rep = dp.execute_news_report(
            query="Treasury bond yields",
            source_mode="tandem",
            trigger_mode="USER_PROMPT",
            commit=True,
        )
        assert tan_rep["source_mode"] == "tandem"
        assert tan_rep["isolated_source_reports"] == []
        assert tan_rep["tandem_synthesis"] is not None
        assert tan_rep["tandem_synthesis"]["cited_sources_count"] == len(tan_rep["cited_sources"])
        assert len(tan_rep["tandem_synthesis"]["tone_distribution"]) >= 2
        assert len(tan_rep["core_requested_data"]) >= 1

        # Verify committed shard holds relational_memory_triples with zero invented vectors
        shard = json.loads(Path(hoard._shard_path(tan_rep["hoard_ccid"])).read_text(encoding="utf-8"))
        assert shard["embed_space"] is None
        assert not any(shard["embedding_768d"])
        assert len(shard["payload"]["relational_memory_triples"]) >= 3

        # Mode C: BOTH (isolation + tandem simultaneously)
        both_rep = dp.execute_news_report(
            query="Treasury bond yields",
            source_mode="both",
            trigger_mode="USER_PROMPT",
            commit=False,
        )
        assert len(both_rep["isolated_source_reports"]) >= 2
        assert both_rep["tandem_synthesis"] is not None
    finally:
        hoard.close()


def test_cheshire_dispatch_and_fastapi_protocol_endpoints_isolated(tmp_path: Path):
    from memory.database.mongodb_substrate import MongoDBPersistentSubstrate
    from memory.rodin_protocol import RodinProtocol
    from memory.the_hoard import TheHoard
    from sensory.cheshire_cat import CheshireCatKernel
    import main as kernel_main

    hoard = TheHoard(base_dir=str(tmp_path), chroma_path=str(tmp_path / "chroma"))
    sub = MongoDBPersistentSubstrate(placeholder_root=tmp_path / "mongo_api")

    try:
        # 1. Cheshire Cat dispatch_protocol for ALEXANDRIA & DAILY_PLANET (no TypeError/AttributeError)
        cheshire = CheshireCatKernel()
        cheshire.hoard = hoard
        alex_dispatch = cheshire.dispatch_protocol(
            "ALEXANDRIA",
            "Analyze complex systemic liquidity architecture across multi-layer treasury markets and orbital kinematics",
        )
        assert alex_dispatch.get("status") in ("DISPATCHED", "TPSL_PRUNED")
        if alex_dispatch.get("status") == "DISPATCHED":
            assert alex_dispatch["result"]["status"] == "GROUNDED_KNOWLEDGE_ESTABLISHED"
            assert alex_dispatch["result"]["hoard_inserted"] is True

        dp_dispatch = cheshire.dispatch_protocol(
            "DAILY_PLANET",
            "Analyze complex global semiconductor supply chain news coverage and macroeconomic policy shifts",
        )
        assert dp_dispatch.get("status") in ("DISPATCHED", "TPSL_PRUNED")
        if dp_dispatch.get("status") == "DISPATCHED":
            assert dp_dispatch["result"]["status"] == "DAILY_PLANET_NEWS_REPORT_COMPLETE"
            assert dp_dispatch["result"]["triples_inserted_count"] >= 1

        # 2. FastAPI isolated TestClient endpoints (/alexandria/* & /daily-planet/news)
        prev_ctx = getattr(kernel_main.app.state, "land_test_context", None)
        kernel_main.app.state.land_test_context = {
            "enabled": True,
            "base_dir": str(tmp_path),
            "substrate": sub,
            "rodin_protocol": RodinProtocol(hoard=hoard),
        }
        try:
            client = TestClient(kernel_main.app)

            r_res = client.post(
                "/alexandria/research",
                json={"query": "Federal Reserve treasury liquidity", "sources": ["firecrawl", "hoard"], "insert_triples": True},
            )
            assert r_res.status_code == 200
            r_body = r_res.json()
            assert r_body["status"] == "GROUNDED_KNOWLEDGE_ESTABLISHED"
            assert r_body["hoard_inserted"] is True

            r_bg_st = client.get("/alexandria/background-status")
            assert r_bg_st.status_code == 200
            assert r_bg_st.json()["inactivity_threshold_seconds"] == 7200

            r_bg_chk = client.post(
                "/alexandria/background-check",
                json={"force": True, "research_topics": ["Macro liquidity"], "news_queries": ["Market news today"], "sources": ["firecrawl", "hoard"]},
            )
            assert r_bg_chk.status_code == 200
            assert r_bg_chk.json()["status"] == "INACTIVITY_BACKGROUND_INGESTION_COMPLETE"

            r_dp = client.post(
                "/daily-planet/news",
                json={"query": "S&P 500 treasury yields", "source_mode": "both", "commit": True},
            )
            assert r_dp.status_code == 200
            dp_body = r_dp.json()
            assert dp_body["status"] == "DAILY_PLANET_NEWS_REPORT_COMPLETE"
            assert len(dp_body["isolated_source_reports"]) >= 1
            assert dp_body["tandem_synthesis"] is not None
            assert dp_body["triples_inserted_count"] >= 1
        finally:
            kernel_main.app.state.land_test_context = prev_ctx
    finally:
        hoard.close()
