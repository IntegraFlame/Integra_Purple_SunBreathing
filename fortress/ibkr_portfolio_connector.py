"""
INTEGRA O/S: READ-ONLY IBKR PORTFOLIO CONNECTOR & 75/20/5 ALIGNMENT ENGINE
Module: fortress/ibkr_portfolio_connector.py
Layer: 5 (Friday Fortress — Capital & Margin Lock Telemetry)

Governance & Safety Invariants:
  1. STRICTLY READ-ONLY (genesis-kernel Rule 4): Never places, routes, modifies,
     or cancels orders. Only reads portfolio NAV, cash, equity holdings, and open
     positions when read-only IBKR credentials or local Client Portal are present.
  2. ZERO SECRET EXPOSURE (credentials skill): Never logs, prints, or returns raw
     `IBKR_FLEX_TOKEN` values or unmasked account numbers.
  3. EMPIRICAL TRUTH (GEMINI.md §4.1): Explicitly distinguishes live IBKR sync
     (`LIVE_IBKR_FLEX` / `LIVE_IBKR_CLIENT_PORTAL`) from local paper blueprint state
     (`AWAITING_IBKR_CREDENTIALS`) with zero fabricated broker connections.
"""

from __future__ import annotations

import copy
import json
import os
import socket
import ssl
import time
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from typing import Any, Dict, List, Optional, Tuple


# Canonical 75 / 20 / 5 Sovereign Matrix Blueprint (TradingStrategyv5/75_20_5MatrixMap.txt)
CANONICAL_MATRIX_HOLDINGS: List[Dict[str, Any]] = [
    {
        "ticker": "SGOV",
        "sleeve": "BANK",
        "sleeve_weight_pct": 100.0,
        "portfolio_target_pct": 75.0,
        "rule": "99% Reg-T Collateral · $20k Margin Floor Lock",
    },
    {
        "ticker": "MO",
        "sleeve": "REACTOR",
        "sleeve_weight_pct": 40.0,
        "portfolio_target_pct": 8.0,
        "rule": "No-DRIP -> Bank Tax Escrow",
    },
    {
        "ticker": "SCHD",
        "sleeve": "REACTOR",
        "sleeve_weight_pct": 30.0,
        "portfolio_target_pct": 6.0,
        "rule": "Auto-DRIP Dividend Compounder",
    },
    {
        "ticker": "ABBV",
        "sleeve": "REACTOR",
        "sleeve_weight_pct": 20.0,
        "portfolio_target_pct": 4.0,
        "rule": "Auto-DRIP · Protocol B 50% Harvest",
    },
    {
        "ticker": "JNJ",
        "sleeve": "REACTOR",
        "sleeve_weight_pct": 10.0,
        "portfolio_target_pct": 2.0,
        "rule": "Auto-DRIP · Protocol B 25% Harvest",
    },
    {
        "ticker": "V",
        "sleeve": "SHIELD",
        "sleeve_weight_pct": 55.0,
        "portfolio_target_pct": 2.75,
        "rule": "Defensive Tollbooth (55% of Shield)",
    },
    {
        "ticker": "WMT",
        "sleeve": "SHIELD",
        "sleeve_weight_pct": 45.0,
        "portfolio_target_pct": 2.25,
        "rule": "Consumer Fortress (45% of Shield)",
    },
]

FLEX_SEND_URL = "https://ndcdyn.interactivebrokers.com/AccountManagement/FlexWebService/SendRequest"
FLEX_GET_URL = "https://ndcdyn.interactivebrokers.com/AccountManagement/FlexWebService/GetStatement"


def _mask_account_id(acct: Optional[str]) -> Optional[str]:
    if not acct:
        return None
    clean = acct.strip()
    if len(clean) <= 4:
        return "***"
    return f"{clean[0]}***{clean[-4:]}"


def _is_valid_env_secret(val: Optional[str]) -> bool:
    if not val:
        return False
    stripped = val.strip()
    if not stripped or "YOUR_" in stripped.upper() or stripped.upper() in ("NONE", "NULL", "PLACEHOLDER"):
        return False
    return True


def _probe_local_port(port: int, timeout_s: float = 0.08) -> bool:
    try:
        with socket.create_connection(("127.0.0.1", port), timeout=timeout_s):
            return True
    except OSError:
        return False


def parse_ibkr_flex_xml(xml_text: str) -> Dict[str, Any]:
    """
    Parses an IBKR Flex Web Service XML statement (read-only) into normalized
    Integra Friday Fortress portfolio telemetry.
    """
    if "<!DOCTYPE" in xml_text.upper() or "<!ENTITY" in xml_text.upper():
        raise ValueError("Rejected XML containing DOCTYPE/ENTITY declarations.")

    root = ET.fromstring(xml_text.strip())

    # Check if this is an error response from Flex Web Service
    status_node = root.find("Status")
    if status_node is not None and (status_node.text or "").strip().lower() != "success":
        err_code = (root.findtext("ErrorCode") or "UNKNOWN").strip()
        err_msg = (root.findtext("ErrorMessage") or "Flex Web Service error").strip()
        raise RuntimeError(f"IBKR Flex error {err_code}: {err_msg}")

    stmt = root.find(".//FlexStatement")
    account_id = stmt.attrib.get("accountId") if stmt is not None else None
    to_date = stmt.attrib.get("toDate") if stmt is not None else None

    # 1. Total NAV / Equity Summary
    total_nav: Optional[float] = None
    cash_total: float = 0.0
    eq_nodes = root.findall(".//EquitySummaryByReportDateInBase")
    if eq_nodes:
        latest_eq = eq_nodes[-1]
        for attr in ("total", "totalLong", "netLiquidation"):
            if attr in latest_eq.attrib:
                try:
                    total_nav = float(latest_eq.attrib[attr])
                    break
                except ValueError:
                    pass
        if "cash" in latest_eq.attrib:
            try:
                cash_total = float(latest_eq.attrib["cash"])
            except ValueError:
                pass

    if cash_total == 0.0:
        for cash_node in root.findall(".//CashReportCurrency"):
            if cash_node.attrib.get("currency", "BASE_SUMMARY") in ("BASE_SUMMARY", "USD"):
                raw_cash = cash_node.attrib.get("endingCash") or cash_node.attrib.get("endingSettledCash")
                if raw_cash is not None:
                    try:
                        cash_total = float(raw_cash)
                        break
                    except ValueError:
                        pass

    # 2. Open Positions (Stocks/ETFs + Futures Options / Options)
    equity_by_ticker: Dict[str, float] = {}
    shares_by_ticker: Dict[str, float] = {}
    derivative_positions: List[Dict[str, Any]] = []

    for pos in root.findall(".//OpenPosition"):
        at = pos.attrib
        sym = (at.get("symbol") or "").strip().upper()
        cat = (at.get("assetCategory") or "STK").strip().upper()
        try:
            qty = float(at.get("position") or at.get("quantity") or 0.0)
        except ValueError:
            qty = 0.0
        try:
            mkt_val = float(at.get("positionValue") or at.get("marketValue") or 0.0)
        except ValueError:
            mkt_val = 0.0
        try:
            unreal_pl = float(at.get("fifoPnlUnrealized") or at.get("unrealizedPnL") or 0.0)
        except ValueError:
            unreal_pl = 0.0

        if cat in ("OPT", "FOP", "FUT"):
            strike = at.get("strike") or ""
            right = at.get("putCall") or ""
            expiry = at.get("expiry") or ""
            derivative_positions.append(
                {
                    "ticker": at.get("underlyingSymbol") or sym,
                    "symbol": sym,
                    "type": f"{cat} {right}".strip(),
                    "strikes": [strike] if strike else [],
                    "dte": expiry or "—",
                    "quantity": qty,
                    "market_value_usd": round(mkt_val, 2),
                    "unrealized_pl_usd": round(unreal_pl, 2),
                }
            )
        else:
            base_sym = sym.split()[0] if sym else "UNKNOWN"
            equity_by_ticker[base_sym] = round(equity_by_ticker.get(base_sym, 0.0) + mkt_val, 2)
            shares_by_ticker[base_sym] = round(shares_by_ticker.get(base_sym, 0.0) + qty, 6)

    summed_positions = sum(equity_by_ticker.values()) + sum(
        p["market_value_usd"] for p in derivative_positions
    ) + cash_total
    if total_nav is None or total_nav <= 0.0:
        total_nav = round(max(0.0, summed_positions), 2)

    return {
        "masked_account_id": _mask_account_id(account_id),
        "statement_date": to_date,
        "total_equity_usd": round(float(total_nav), 2),
        "cash_usd": round(float(cash_total), 2),
        "equity_by_ticker": equity_by_ticker,
        "shares_by_ticker": shares_by_ticker,
        "derivative_positions": derivative_positions,
    }


def compute_planned_vs_actual_alignment(
    portfolio: Dict[str, Any],
    live_ticker_values: Optional[Dict[str, float]] = None,
) -> Dict[str, Any]:
    """
    Computes exact Planned (75% Bank / 20% Reactor / 5% Shield + $20,000 SGOV Floor)
    vs. Actual USD and percentage alignment across all 3 sleeves and 7 canonical tickers.
    """
    params = portfolio.get("fortress_parameters") or {}
    targets = params.get("target_allocations") or {}
    cur = portfolio.get("current_state") or {}

    bank_target_pct = float(targets.get("bank_sgov_pct", 75.0))
    reactor_target_pct = float(targets.get("reactor_compounders_pct", 20.0))
    shield_target_pct = float(targets.get("shield_defensive_pct", 5.0))
    floor_usd = float(params.get("margin_lock_floor_usd", 20000.0))

    bank_state = cur.get("bank") or {}
    reactor_state = cur.get("reactor") or {}
    shield_state = cur.get("shield") or {}

    if live_ticker_values is not None:
        bank_actual_usd = round(float(live_ticker_values.get("SGOV", 0.0)), 2)
        reactor_actual_usd = round(
            sum(float(live_ticker_values.get(t, 0.0)) for t in ("MO", "SCHD", "ABBV", "JNJ")),
            2,
        )
        shield_actual_usd = round(
            sum(float(live_ticker_values.get(t, 0.0)) for t in ("V", "WMT")),
            2,
        )
        total_equity = float(
            cur.get("total_equity_usd")
            or (bank_actual_usd + reactor_actual_usd + shield_actual_usd)
        )
    else:
        bank_actual_usd = round(float(bank_state.get("equity_usd", 0.0)), 2)
        reactor_actual_usd = round(float(reactor_state.get("equity_usd", 0.0)), 2)
        shield_actual_usd = round(float(shield_state.get("equity_usd", 0.0)), 2)
        total_equity = float(
            cur.get("total_equity_usd")
            or (bank_actual_usd + reactor_actual_usd + shield_actual_usd)
        )

    denom = max(total_equity, 0.01)
    bank_actual_pct = round((bank_actual_usd / denom) * 100.0, 2)
    reactor_actual_pct = round((reactor_actual_usd / denom) * 100.0, 2)
    shield_actual_pct = round((shield_actual_usd / denom) * 100.0, 2)
    floor_min_pct = round((floor_usd / denom) * 100.0, 2)

    bank_planned_usd = round(total_equity * (bank_target_pct / 100.0), 2)
    bank_effective_min_usd = round(max(bank_planned_usd, floor_usd), 2)
    reactor_planned_usd = round(total_equity * (reactor_target_pct / 100.0), 2)
    shield_planned_usd = round(total_equity * (shield_target_pct / 100.0), 2)

    sleeves = {
        "bank": {
            "name": "The Bank (SGOV)",
            "planned_pct": bank_target_pct,
            "floor_enforced_min_pct": floor_min_pct,
            "planned_usd": bank_planned_usd,
            "effective_floor_usd": bank_effective_min_usd,
            "actual_usd": bank_actual_usd,
            "actual_pct": bank_actual_pct,
            "drift_vs_nominal_usd": round(bank_actual_usd - bank_planned_usd, 2),
            "drift_vs_nominal_pct": round(bank_actual_pct - bank_target_pct, 2),
            "floor_surplus_usd": round(bank_actual_usd - floor_usd, 2),
            "status": "MARGIN_LOCK_SECURE" if bank_actual_usd >= floor_usd else "FLOOR_BREACHED",
        },
        "reactor": {
            "name": "The Reactor (MO · SCHD · ABBV · JNJ)",
            "planned_pct": reactor_target_pct,
            "planned_usd": reactor_planned_usd,
            "actual_usd": reactor_actual_usd,
            "actual_pct": reactor_actual_pct,
            "drift_vs_nominal_usd": round(reactor_actual_usd - reactor_planned_usd, 2),
            "drift_vs_nominal_pct": round(reactor_actual_pct - reactor_target_pct, 2),
            "status": (
                "ALIGNED"
                if abs(reactor_actual_pct - reactor_target_pct) <= 2.0
                else ("UNDERWEIGHT" if reactor_actual_pct < reactor_target_pct else "OVERWEIGHT")
            ),
        },
        "shield": {
            "name": "The Shield (V · WMT)",
            "planned_pct": shield_target_pct,
            "planned_usd": shield_planned_usd,
            "actual_usd": shield_actual_usd,
            "actual_pct": shield_actual_pct,
            "drift_vs_nominal_usd": round(shield_actual_usd - shield_planned_usd, 2),
            "drift_vs_nominal_pct": round(shield_actual_pct - shield_target_pct, 2),
            "status": (
                "UNSEEDED_FLOOR_GUARDED"
                if shield_actual_usd == 0.0 and bank_actual_usd >= floor_usd
                else (
                    "ALIGNED"
                    if abs(shield_actual_pct - shield_target_pct) <= 1.5
                    else ("UNDERWEIGHT" if shield_actual_pct < shield_target_pct else "OVERWEIGHT")
                )
            ),
        },
    }

    holdings_rows: List[Dict[str, Any]] = []
    actual_basis = "IBKR_LIVE_POSITION" if live_ticker_values is not None else "SLEEVE_PROPORTIONAL_PAPER"

    for spec in CANONICAL_MATRIX_HOLDINGS:
        ticker = spec["ticker"]
        sleeve = spec["sleeve"]
        p_pct = float(spec["portfolio_target_pct"])
        s_wt = float(spec["sleeve_weight_pct"])
        planned_val = round(total_equity * (p_pct / 100.0), 2)

        if live_ticker_values is not None:
            actual_val = round(float(live_ticker_values.get(ticker, 0.0)), 2)
        else:
            if sleeve == "BANK":
                actual_val = bank_actual_usd
            elif sleeve == "REACTOR":
                actual_val = round(reactor_actual_usd * (s_wt / 100.0), 2)
            else:
                actual_val = round(shield_actual_usd * (s_wt / 100.0), 2)

        actual_pct = round((actual_val / denom) * 100.0, 2)
        drift_val = round(actual_val - planned_val, 2)
        drift_pct = round(actual_pct - p_pct, 2)

        holdings_rows.append(
            {
                "ticker": ticker,
                "sleeve": sleeve,
                "sleeve_weight_pct": s_wt,
                "planned_pct": p_pct,
                "planned_usd": planned_val,
                "actual_usd": actual_val,
                "actual_pct": actual_pct,
                "drift_usd": drift_val,
                "drift_pct": drift_pct,
                "actual_basis": actual_basis,
                "rule": spec["rule"],
            }
        )

    # Include any non-canonical equity holdings present in a live IBKR account
    if live_ticker_values is not None:
        canonical_set = {h["ticker"] for h in CANONICAL_MATRIX_HOLDINGS}
        for extra_sym, extra_val in sorted(live_ticker_values.items()):
            if extra_sym not in canonical_set and abs(extra_val) > 0.01:
                extra_pct = round((extra_val / denom) * 100.0, 2)
                holdings_rows.append(
                    {
                        "ticker": extra_sym,
                        "sleeve": "UNMAPPED_IBKR",
                        "sleeve_weight_pct": 0.0,
                        "planned_pct": 0.0,
                        "planned_usd": 0.0,
                        "actual_usd": round(extra_val, 2),
                        "actual_pct": extra_pct,
                        "drift_usd": round(extra_val, 2),
                        "drift_pct": extra_pct,
                        "actual_basis": "IBKR_LIVE_POSITION",
                        "rule": "Unmapped live IBKR holding",
                    }
                )

    return {
        "matrix_blueprint": "75_BANK_20_REACTOR_5_SHIELD",
        "total_equity_usd": round(total_equity, 2),
        "margin_lock_floor_usd": floor_usd,
        "actual_basis": actual_basis,
        "sleeves": sleeves,
        "holdings": holdings_rows,
    }


class IBKRPortfolioConnector:
    """
    Read-only IBKR Portfolio Sync & Planned-vs-Actual Alignment Connector.
    Supports:
      1. IBKR Flex Web Service v3 (`IBKR_FLEX_TOKEN` + `IBKR_FLEX_QUERY_ID`) — headless HTTPS XML
      2. IBKR Client Portal Web API (`IBKR_CP_BASE_URL`, default `https://127.0.0.1:5000/v1/api`)
      3. Local TWS / IB Gateway passive port detection (`7497`, `7496`, `4002`, `4001`)
    """

    def __init__(self, flex_cache_ttl_s: float = 120.0, port_probe_ttl_s: float = 30.0) -> None:
        self.flex_cache_ttl_s = flex_cache_ttl_s
        self.port_probe_ttl_s = port_probe_ttl_s
        self._cached_live_snapshot: Optional[Dict[str, Any]] = None
        self._cached_live_at: float = 0.0
        self._cached_ports: Optional[Dict[str, bool]] = None
        self._cached_ports_at: float = 0.0

    def get_credential_presence(self) -> Dict[str, bool]:
        """Boolean-only credential audit (never exposes secret values)."""
        return {
            "IBKR_FLEX_TOKEN": _is_valid_env_secret(os.environ.get("IBKR_FLEX_TOKEN")),
            "IBKR_FLEX_QUERY_ID": _is_valid_env_secret(os.environ.get("IBKR_FLEX_QUERY_ID")),
            "IBKR_ACCOUNT_ID": _is_valid_env_secret(os.environ.get("IBKR_ACCOUNT_ID")),
            "IBKR_CP_BASE_URL": _is_valid_env_secret(os.environ.get("IBKR_CP_BASE_URL")),
        }

    def _probe_gateways_cached(self) -> Dict[str, bool]:
        now = time.monotonic()
        if (
            self._cached_ports is not None
            and (now - self._cached_ports_at) < self.port_probe_ttl_s
        ):
            return dict(self._cached_ports)

        ports = {
            "client_portal_5000": _probe_local_port(5000),
            "tws_paper_7497": _probe_local_port(7497),
            "tws_live_7496": _probe_local_port(7496),
            "ibg_paper_4002": _probe_local_port(4002),
            "ibg_live_4001": _probe_local_port(4001),
        }
        self._cached_ports = ports
        self._cached_ports_at = now
        return dict(ports)

    def _fetch_flex_statement_readonly(self, token: str, query_id: str) -> Dict[str, Any]:
        """Executes IBKR Flex Web Service v3 two-step read-only statement fetch."""
        send_qs = urllib.parse.urlencode({"t": token, "q": query_id, "v": "3"})
        req1 = urllib.request.Request(
            f"{FLEX_SEND_URL}?{send_qs}",
            headers={"User-Agent": "IntegraOS-FridayFortress/8.2 (ReadOnly)"},
            method="GET",
        )
        with urllib.request.urlopen(req1, timeout=6.0) as resp1:
            xml1 = resp1.read().decode("utf-8", errors="replace")

        root1 = ET.fromstring(xml1.strip())
        status1 = (root1.findtext("Status") or "").strip()
        if status1.lower() != "success":
            code = (root1.findtext("ErrorCode") or "UNKNOWN").strip()
            msg = (root1.findtext("ErrorMessage") or "SendRequest failed").strip()
            raise RuntimeError(f"IBKR Flex SendRequest {code}: {msg}")

        ref_code = (root1.findtext("ReferenceCode") or "").strip()
        base_url = (root1.findtext("Url") or FLEX_GET_URL).strip()
        if not ref_code:
            raise RuntimeError("IBKR Flex SendRequest returned empty ReferenceCode.")

        get_qs = urllib.parse.urlencode({"t": token, "q": ref_code, "v": "3"})
        req2 = urllib.request.Request(
            f"{base_url}?{get_qs}",
            headers={"User-Agent": "IntegraOS-FridayFortress/8.2 (ReadOnly)"},
            method="GET",
        )
        with urllib.request.urlopen(req2, timeout=8.0) as resp2:
            xml2 = resp2.read().decode("utf-8", errors="replace")

        return parse_ibkr_flex_xml(xml2)

    def _fetch_client_portal_readonly(self, base_url: str) -> Dict[str, Any]:
        """Reads portfolio summary & positions from a local authenticated IBKR Client Portal Gateway."""
        ctx = ssl.create_default_context()
        ctx.check_hostname = False
        ctx.verify_mode = ssl.CERT_NONE

        def _cp_get(path: str) -> Any:
            req = urllib.request.Request(
                f"{base_url.rstrip('/')}/{path.lstrip('/')}",
                headers={"Accept": "application/json", "User-Agent": "IntegraOS/8.2"},
                method="GET",
            )
            with urllib.request.urlopen(req, timeout=3.0, context=ctx) as resp:
                return json.loads(resp.read().decode("utf-8"))

        auth = _cp_get("/iserver/auth/status")
        if not isinstance(auth, dict) or not auth.get("authenticated"):
            raise RuntimeError("Local IBKR Client Portal Gateway detected on port 5000, but session is not authenticated.")

        accounts = _cp_get("/portfolio/accounts")
        if not isinstance(accounts, list) or not accounts:
            raise RuntimeError("IBKR Client Portal returned no portfolio accounts.")

        target_acct = os.environ.get("IBKR_ACCOUNT_ID", "").strip()
        acct_id = target_acct if target_acct else str(accounts[0].get("id") or accounts[0].get("accountId") or "")
        if not acct_id:
            raise RuntimeError("Could not resolve IBKR accountId from Client Portal.")

        summary = _cp_get(f"/portfolio/{acct_id}/summary")
        positions = _cp_get(f"/portfolio/{acct_id}/positions/0")

        nav = float((summary.get("netliquidation") or {}).get("amount") or 0.0)
        cash = float((summary.get("totalcashvalue") or {}).get("amount") or 0.0)
        equity_by_ticker: Dict[str, float] = {}
        shares_by_ticker: Dict[str, float] = {}
        derivative_positions: List[Dict[str, Any]] = []

        if isinstance(positions, list):
            for p in positions:
                sym = str(p.get("contractDesc") or p.get("ticker") or "").strip().upper()
                asset_cls = str(p.get("assetClass") or "STK").strip().upper()
                mkt_val = float(p.get("mktValue") or 0.0)
                qty = float(p.get("position") or 0.0)
                unreal = float(p.get("unrealizedPnl") or 0.0)
                if asset_cls in ("OPT", "FOP", "FUT"):
                    derivative_positions.append(
                        {
                            "ticker": sym.split()[0] if sym else "FOP",
                            "symbol": sym,
                            "type": asset_cls,
                            "strikes": [str(p.get("strike"))] if p.get("strike") else [],
                            "dte": str(p.get("expiry") or "—"),
                            "quantity": qty,
                            "market_value_usd": round(mkt_val, 2),
                            "unrealized_pl_usd": round(unreal, 2),
                        }
                    )
                else:
                    base_sym = sym.split()[0] if sym else "UNKNOWN"
                    equity_by_ticker[base_sym] = round(equity_by_ticker.get(base_sym, 0.0) + mkt_val, 2)
                    shares_by_ticker[base_sym] = round(shares_by_ticker.get(base_sym, 0.0) + qty, 6)

        return {
            "masked_account_id": _mask_account_id(acct_id),
            "statement_date": time.strftime("%Y-%m-%d"),
            "total_equity_usd": round(nav if nav > 0 else (sum(equity_by_ticker.values()) + cash), 2),
            "cash_usd": round(cash, 2),
            "equity_by_ticker": equity_by_ticker,
            "shares_by_ticker": shares_by_ticker,
            "derivative_positions": derivative_positions,
        }

    def sync_readonly(self) -> Tuple[Dict[str, Any], Optional[Dict[str, Any]]]:
        """
        Attempts read-only IBKR sync if credentials or local gateway exist.
        Returns `(ibkr_connection_meta, live_snapshot_or_none)`.
        """
        creds = self.get_credential_presence()
        ports = self._probe_gateways_cached()
        now = time.monotonic()

        # Return cached live snapshot if fresh
        if (
            self._cached_live_snapshot is not None
            and (now - self._cached_live_at) < self.flex_cache_ttl_s
        ):
            snap = self._cached_live_snapshot
            return (
                {
                    "connected": True,
                    "read_only": True,
                    "mode": snap.get("_source_mode", "LIVE_IBKR_CACHED"),
                    "data_source": "IBKR_LIVE_SYNC",
                    "masked_account_id": snap.get("masked_account_id"),
                    "statement_date": snap.get("statement_date"),
                    "credentials_present": creds,
                    "gateway_ports": ports,
                    "last_sync_age_s": round(now - self._cached_live_at, 1),
                },
                snap,
            )

        last_error: Optional[str] = None

        # Path 1: IBKR Flex Web Service (preferred headless read-only API key path)
        if creds["IBKR_FLEX_TOKEN"] and creds["IBKR_FLEX_QUERY_ID"]:
            try:
                snap = self._fetch_flex_statement_readonly(
                    os.environ["IBKR_FLEX_TOKEN"].strip(),
                    os.environ["IBKR_FLEX_QUERY_ID"].strip(),
                )
                snap["_source_mode"] = "LIVE_IBKR_FLEX"
                self._cached_live_snapshot = snap
                self._cached_live_at = now
                return (
                    {
                        "connected": True,
                        "read_only": True,
                        "mode": "LIVE_IBKR_FLEX",
                        "data_source": "IBKR_FLEX_WEB_SERVICE",
                        "masked_account_id": snap.get("masked_account_id"),
                        "statement_date": snap.get("statement_date"),
                        "credentials_present": creds,
                        "gateway_ports": ports,
                        "last_sync_age_s": 0.0,
                    },
                    snap,
                )
            except Exception as exc:
                last_error = str(exc)

        # Path 2: Local IBKR Client Portal REST API (port 5000 or IBKR_CP_BASE_URL)
        cp_url = os.environ.get("IBKR_CP_BASE_URL", "").strip() or (
            "https://127.0.0.1:5000/v1/api" if ports.get("client_portal_5000") else ""
        )
        if cp_url:
            try:
                snap = self._fetch_client_portal_readonly(cp_url)
                snap["_source_mode"] = "LIVE_IBKR_CLIENT_PORTAL"
                self._cached_live_snapshot = snap
                self._cached_live_at = now
                return (
                    {
                        "connected": True,
                        "read_only": True,
                        "mode": "LIVE_IBKR_CLIENT_PORTAL",
                        "data_source": "IBKR_CLIENT_PORTAL_GATEWAY",
                        "masked_account_id": snap.get("masked_account_id"),
                        "statement_date": snap.get("statement_date"),
                        "credentials_present": creds,
                        "gateway_ports": ports,
                        "last_sync_age_s": 0.0,
                    },
                    snap,
                )
            except Exception as exc:
                last_error = str(exc)

        tws_listening = any(
            ports.get(k) for k in ("tws_paper_7497", "tws_live_7496", "ibg_paper_4002", "ibg_live_4001")
        )
        mode = (
            "IBKR_SYNC_ERROR_FALLBACK"
            if last_error
            else ("TWS_SOCKET_DETECTED_NEEDS_FLEX_OR_CP" if tws_listening else "AWAITING_IBKR_CREDENTIALS")
        )
        return (
            {
                "connected": False,
                "read_only": True,
                "mode": mode,
                "data_source": "LOCAL_PORTFOLIO_STATE_JSON",
                "masked_account_id": _mask_account_id(os.environ.get("IBKR_ACCOUNT_ID")),
                "credentials_present": creds,
                "gateway_ports": ports,
                "required_env_keys": ["IBKR_FLEX_TOKEN", "IBKR_FLEX_QUERY_ID"],
                "last_error": last_error,
            },
            None,
        )

    def enrich_fortress_status(self, base_portfolio: Dict[str, Any]) -> Dict[str, Any]:
        """
        Enriches `/fortress/status` with live read-only IBKR portfolio telemetry (when
        configured) and exact 75/20/5 Planned-vs-Actual alignment across all sleeves & holdings.
        """
        enriched = copy.deepcopy(base_portfolio)
        cur = enriched.setdefault("current_state", {})
        params = enriched.setdefault("fortress_parameters", {})
        floor_usd = float(params.get("margin_lock_floor_usd", 20000.0))

        conn_meta, live_snap = self.sync_readonly()
        live_tickers: Optional[Dict[str, float]] = None

        if live_snap is not None:
            live_tickers = dict(live_snap.get("equity_by_ticker") or {})
            total_eq = float(live_snap.get("total_equity_usd", cur.get("total_equity_usd", 0.0)))
            cur["total_equity_usd"] = round(total_eq, 2)
            cur["cash_usd"] = live_snap.get("cash_usd", 0.0)

            sgov_val = round(float(live_tickers.get("SGOV", 0.0)), 2)
            reactor_val = round(
                sum(float(live_tickers.get(t, 0.0)) for t in ("MO", "SCHD", "ABBV", "JNJ")),
                2,
            )
            shield_val = round(
                sum(float(live_tickers.get(t, 0.0)) for t in ("V", "WMT")),
                2,
            )

            cur.setdefault("bank", {})["equity_usd"] = sgov_val
            cur["bank"]["status"] = "MARGIN_LOCK_SECURE" if sgov_val >= floor_usd else "MARGIN_LOCK_BREACHED"
            cur.setdefault("reactor", {})["equity_usd"] = reactor_val
            cur.setdefault("shield", {})["equity_usd"] = shield_val

            if live_snap.get("derivative_positions"):
                cur["positions"] = list(live_snap["derivative_positions"])

        # Always normalize true sleeve percentages (eliminates stale 80.02% / 19.98% drift)
        total_now = max(float(cur.get("total_equity_usd", 0.0)), 0.01)
        for sleeve_key in ("bank", "reactor", "shield"):
            if sleeve_key in cur and isinstance(cur[sleeve_key], dict):
                eq_val = float(cur[sleeve_key].get("equity_usd", 0.0))
                cur[sleeve_key]["allocation_pct"] = round((eq_val / total_now) * 100.0, 2)

        enriched["ibkr_connection"] = conn_meta
        enriched["planned_vs_actual"] = compute_planned_vs_actual_alignment(
            enriched,
            live_ticker_values=live_tickers,
        )
        return enriched


IBKR_CONNECTOR = IBKRPortfolioConnector()
