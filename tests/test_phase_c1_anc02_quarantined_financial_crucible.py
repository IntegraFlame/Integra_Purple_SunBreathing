"""
Phase C-1 Quarantined Ancillary ANC-02 (20-Year Finance, US Quarterly Industry &
World Economic Causal Crucible — Live IBKR & Scheduled Actions Deferred to 2026-11-10) Verification Suite.

Runs strictly inside isolated `tmp_path` / isolated test-copy workspaces (never mutates live `integra-homebase/`).
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest


def test_phase_c1_anc02_synthetic_quarantined_tmp_path_ingestion_and_zero_proxy_firewall(tmp_path: Path):
    from tools.phase_c1_curriculum_driver_ingestor import (
        QUARANTINED_ANC02_BUNDLE_REL,
        RELOCATED_CORPUS_REL,
        run_anc_ingestion,
        verify_anc_artifacts,
    )

    ws_root = tmp_path / "workspace"
    hb_dir = ws_root / "integra-homebase"
    bundle_path = hb_dir / QUARANTINED_ANC02_BUNDLE_REL
    bundle_path.parent.mkdir(parents=True, exist_ok=True)
    corpus_dir = ws_root / RELOCATED_CORPUS_REL / "ANC_02_Quarantined_20Yr_Finance_Macro_Crucible"
    corpus_dir.mkdir(parents=True, exist_ok=True)

    spec_obj = {
        "live_ibkr_and_scheduled_actions_deferred_until": "2026-11-10",
        "tpsl_financial_scope_firewall": "STRICTLY_QUARANTINED_FROM_NON_FINANCIAL_SILOS_ANC00_01_04_05_06_07_08_09",
        "zero_pre_inception_proxy_law": True,
        "focus_assets": [
            {"ticker": "SGOV", "authentic_inception": "2020-05-26", "pre_inception_proxy_allowed": False, "sector": "US 0-3 Month Treasury Bills"},
            {"ticker": "MO", "authentic_inception": "pre-2006 (20-yr window 2006-2026 full)", "pre_inception_proxy_allowed": False, "sector": "Consumer Staples"},
            {"ticker": "SCHD", "authentic_inception": "2011-10-20", "pre_inception_proxy_allowed": False, "sector": "US Dividend Equity Quality"},
            {"ticker": "ABBV", "authentic_inception": "2013-01-02", "pre_inception_proxy_allowed": False, "sector": "Biopharmaceuticals"},
            {"ticker": "JNJ", "authentic_inception": "pre-2006 (20-yr window 2006-2026 full)", "pre_inception_proxy_allowed": False, "sector": "Diversified Healthcare"},
            {"ticker": "V", "authentic_inception": "2008-03-19", "pre_inception_proxy_allowed": False, "sector": "Global Payment Networks"},
            {"ticker": "WMT", "authentic_inception": "pre-2006 (20-yr window 2006-2026 full)", "pre_inception_proxy_allowed": False, "sector": "Omnichannel Retail"},
            {"ticker": "/MES", "authentic_inception": "2019-05-06", "pre_inception_proxy_allowed": False, "sector": "CME Micro E-mini S&P 500 Futures"},
            {"ticker": "/MNQ", "authentic_inception": "2019-05-06", "pre_inception_proxy_allowed": False, "sector": "CME Micro E-mini Nasdaq-100 Futures"},
        ],
        "macro_quarterly_crucible_horizon": "80 US Economic Quarters (2006Q1 - 2025Q4/2026) x World Economic Industry & Geopolitical Crosspoints -> Omega_v8.2 Multi-SWDS Convergence",
    }
    papers = [
        {
            "source_db": "arXiv",
            "subtopic": "20yr_us_world_macro_industry_quarterly_dynamics",
            "id": "2606.24950v1",
            "title": "MacroLens: A Multi-Task Benchmark for Contextual Financial Reasoning under Macroeconomic Scenarios",
            "abstract": "Financial time-series evaluation requires point-in-time text gating, accounting lag enforcement, and zero macro regime leakage across calendar splits.",
        },
        {
            "source_db": "arXiv",
            "subtopic": "index_futures_mes_mnq_volatility_regime_modeling",
            "id": "2511.08571v1",
            "title": "Forecast-to-Fill: Benchmark-Neutral Alpha and Billion-Dollar Capacity in Gold Futures (2015-2025)",
            "abstract": "Walk-forward volatility-targeted impact-adjusted Kelly sizing delivers robust out-of-sample Sharpe and low drawdown.",
        },
        {
            "source_db": "arXiv",
            "subtopic": "index_futures_mes_mnq_volatility_regime_modeling",
            "id": "2512.15739v1",
            "title": "Bayesian Modeling for Uncertainty Management in Financial Risk Forecasting and Compliance",
            "abstract": "Strict 2000-2019 train and 2020-2024 out-of-sample Kupiec and Christoffersen tests reveal GARCH(1,1)-t tail underestimation.",
        },
    ]
    corpus_payload = {
        "anc_id": "ANC-02",
        "cit_crosspoint": "XPT_X00_Y07",
        "meridian": "M01",
        "quarantined_financial": True,
        "asset_crucible_specification": spec_obj,
        "paper_count": len(papers),
        "papers": papers,
    }
    bundle_payload = {
        "schema": "integra_quarantined_financial_crucible/v8.2.2",
        "anc_id": "ANC-02",
        "quarantine_status": "STRICTLY_QUARANTINED_FROM_NON_FINANCIAL_SILOS",
        "live_ibkr_and_scheduled_actions_deferred_until": "2026-11-10",
        "zero_pre_inception_proxies_enforced": True,
        "cit_crosspoint": "XPT_X00_Y07",
        "meridian": "M01",
        "source_corpus": corpus_payload,
    }
    bundle_path.write_text(json.dumps(bundle_payload, indent=2), encoding="utf-8")
    (corpus_dir / "ANC_02_Quarantined_20Yr_Macro_Finance_Research_Corpus.json").write_text(
        json.dumps(corpus_payload, indent=2), encoding="utf-8"
    )

    with pytest.raises(ValueError, match="900"):
        run_anc_ingestion(
            "ANC-02",
            workspace_root=ws_root,
            homebase_dir=hb_dir,
            zenitsu_elapsed_sec=899.0,
            write=True,
        )

    res1 = run_anc_ingestion(
        "ANC-02",
        workspace_root=ws_root,
        homebase_dir=hb_dir,
        zenitsu_elapsed_sec=1165.850,
        write=True,
    )
    res2 = run_anc_ingestion(
        "ANC-02",
        workspace_root=ws_root,
        homebase_dir=hb_dir,
        zenitsu_elapsed_sec=1165.850,
        write=True,
    )
    assert res1["written"] is True
    assert res1["action_a0_verified"] is True
    assert res1["boot_crosspoint_collisions"] == 0
    assert res1["secret_leak_count"] == 0
    assert res1["total_triples_inserted"] >= 20
    assert res2["total_triples_inserted"] == res1["total_triples_inserted"]

    qf = res1["quarantined_finance_profile"]
    assert qf is not None
    assert qf["focus_asset_count"] == 9
    assert qf["zero_pre_inception_verified"] is True
    assert qf["ibkr_deferred_2026_11_10_verified"] is True
    assert qf["quarantine_firewall_verified"] is True
    assert qf["null_fields"] == 0
    assert qf["total_fields"] == 40

    # Verify Cell 04 quarantine codex byte 0xCF (Dot 8 quarantine bit set)
    unit_braille = res1["unit_receipts"][0]["braille_16"]
    assert (ord(unit_braille[4]) - 0x2800) == 0xCF

    shards = sorted((hb_dir / "kernel_memory" / "hoard" / "raw_shards").glob("*.json"))
    assert len(shards) == 2  # 1 quarantined triple shard + 1 Phoenix synthesis shard

    ver = verify_anc_artifacts("ANC-02", homebase_dir=hb_dir)
    assert ver["verified"] is True
    assert ver["problems"] == []
    assert len(ver["triple_shards"]) == 1
    assert ver["triple_shards"][0]["cit_crosspoint_id"] == "XPT_X00_Y07"
    doc_bytes = (hb_dir / "docs" / "ANC_02_QUARANTINED_FINANCIAL_CRUCIBLE_SYNTHESIS.md").read_bytes()
    assert b"\r\n" not in doc_bytes


def test_phase_c1_anc02_persisted_artifacts_readonly_verification():
    from tools.phase_c1_curriculum_driver_ingestor import HOMEBASE_DIR, verify_anc_artifacts

    ver = verify_anc_artifacts("ANC-02", homebase_dir=HOMEBASE_DIR)
    assert ver["verified"] is True, f"ANC-02 verification problems: {ver['problems']}"
    assert ver["total_triples_verified"] >= 20
    assert ver["synthesis_doc_exists"] is True
    assert len(ver["triple_shards"]) == 1
    assert ver["triple_shards"][0]["cit_crosspoint_id"] == "XPT_X00_Y07"
