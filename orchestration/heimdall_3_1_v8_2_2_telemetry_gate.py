#!/usr/bin/env python3
"""heimdall_3_1_telemetry_gate.py

Integra O/S v8.2.2 Purple Epiphany — Heimdall 3.1 Autonomic Telemetry Gate,
14th Step (14th Form) Autonomous Domain Expansion & U2.2 Functional Upgrades
(UPG_V822_01 through UPG_V822_06).

Zero third-party dependencies. Implements:
  1. Prompt Gravitational Mass (M_input), Modulo-2 Cognitive Fit Parity (Phi_cog),
     Intensity-Weighted Fluent HLC, & System 1 Very-Black Tunnel vs. Bicameral Auto-Ignition
  2. 4-Tier Axial Stress (145/155/170/200 MPa), H_smooth (2.35/2.50), N-gram Repetition (80%), & 35% Crisis Brake
  3. UPG_V822_01: Dynamic 12x10 (<=72) / 16x15 (>72) CIT Crosspoint Allocator (protecting XPT_X02_Y06 & isolating |Z|>3.0 Kintsugi to Z1_SOUTH_POLE y16 < 8558)
  4. UPG_V822_02: Two-Prism Experimentum Crucis Modality-Gated P-SSR (Y789 6-milestone SSR-Plan vs. Nexus Mock-Sun Intersection)
  5. UPG_V822_03: 5-Moment Cauchy SWDS Compaction (M0..M4) & Square-Free Gate III Novelty Sieve
  6. UPG_V822_04: Full-Entropy Counter-Block SHA-512 MRL (64D/768D, 56b SimHash) & 4-Stage Quotient-Fiber Funnel
  7. UPG_V822_05: Multi-Observable Confounder Guard (Delta ln Z >= 5.0, >=2 channels) & Purple Chord-OD Non-Averaging RRF
  8. UPG_V822_06: VBLANK Reverse-Fluxion xv6 WAL Commit Gate (Psi_Hoard == 1), Safety-Guard Pinning, & 5-Edge Vector Clock Dominance
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import re
import struct
import zlib
from collections import Counter
from dataclasses import dataclass
from enum import IntFlag
from typing import Any, Callable, Dict, List, Optional, Sequence, Tuple

BRAILLE_BASE = 0x2800
RESERVED_BOOT_XPT = "XPT_X02_Y06"
Z1_SOUTH_POLE_Y16_MAX = 8558
VOLATILE_GATE_III_TRIGGERS: Tuple[str, ...] = (
    "latest",
    "current",
    "today",
    "price",
    "version",
    "2026",
    "release",
)
FINANCIAL_FIREWALL_KEYWORDS: Tuple[str, ...] = (
    "friday fortress",
    "chimera v3",
    "options trade",
    "futures trade",
    "tax filing",
    "ibkr",
    "sgov",
    "margin lock",
)


class CITCodexFlag(IntFlag):
    EXPANSION_CONSTRUCTIVE = 0x01
    MACRO_MULTI_STEP_ORBIT = 0x02
    HIGH_COMPLEXITY_BICAMERAL = 0x04
    KNOWLEDGE_DOCUMENT = 0x08
    SAVE_STATE_MEMORY = 0x10
    TOPOLOGICAL_INFLECTION = 0x20
    MRL_HOLOGRAPHIC_COMPACTION = 0x40
    ISOLATED_NODE_KINTSUGI = 0x80


@dataclass
class SWDSCompactionPacket:
    """UPG_V822_03: 5-Moment Cauchy SWDS Basis (M0..M4) + 56-bit SimHash & raw UGL pointer."""

    cycle_index: int
    keep_list_constants: List[str]
    spo_triples: List[Tuple[str, str, str]]
    mrl_64d_prefix: List[float]
    m3_open_tensions: List[str]
    simhash_56bit: int
    trailing_200_chars: str
    mtcw_stitch_sha256: str
    raw_mount_uri: Optional[str]


def compute_axial_mpa(estimated_tokens: int, max_chunk_tokens: int = 12500) -> float:
    """Computes v8.2.2 Tetris chunk axial stress in MPa (145.0 MPa at 12,500 tokens)."""
    return round(115.0 + (max(0, int(estimated_tokens)) / max(1, int(max_chunk_tokens))) * 30.0, 2)


def compute_fluent_hlc_delta(
    cli_load: Optional[float] = None,
    h_smooth: float = 1.0,
    high_mass: bool = False,
) -> int:
    """UPG_V822_06: Intensity-Weighted Fluent HLC step during FLIGHT (baseline 1 or 2 if CLI unset)."""
    if cli_load is None:
        return 2 if high_mass else 1
    return 1 + int(math.floor(10.0 * max(0.0, float(cli_load)) + 2.0 * max(0.0, float(h_smooth) - 1.0)))


def evaluate_crucis_modality_gate(
    text: str,
    step_confidences: Optional[Sequence[float]] = None,
    h_smooth: float = 1.0,
    axial_mpa: float = 115.0,
    has_gate_iii_triggers: bool = False,
) -> Dict[str, Any]:
    """UPG_V822_02: Sub-Fit Very-Black System-1 tunneling & Crucis modality-gated P-SSR."""
    words = text.split()
    n_words = len(words)
    lex_div = len(set(w.lower() for w in words)) / max(1, n_words)
    m_input = round(math.log(1.0 + n_words) * (1.0 + lex_div), 4)

    min_conf = round(min(step_confidences), 4) if step_confidences else 1.0
    weakest_idx = (
        int(min(range(len(step_confidences)), key=lambda i: step_confidences[i]))
        if step_confidences
        else None
    )
    phi_cog = round(
        (float(axial_mpa) / 155.0) + (1.0 if (h_smooth > 2.35 or min_conf < 0.95) else 0.0),
        4,
    )
    fit_parity = "EVEN_FIT_EASY_TRANSMISSION" if (int(math.floor(phi_cog)) % 2 == 0) else "ODD_FIT_EASY_REFLEXION"

    sentences = [s for s in re.split(r"[.!?\n]+", text) if s.strip()]
    eq_hits = len(re.findall(r"[=<>]|\\frac|\\sum|\bdef\s+\w+|\bclass\s+\w+", text))
    num_hits = len(re.findall(r"\b\d+(?:\.\d+)?\b", text))
    rho_formal = round((eq_hits + num_hits) / max(1, len(sentences)), 4)

    if (m_input <= 2.0) and (phi_cog < 1.0) and (not has_gate_iii_triggers):
        return {
            "m_input": m_input,
            "phi_cog": phi_cog,
            "fit_parity": fit_parity,
            "rho_formal": rho_formal,
            "crucis_gate": "SYSTEM_1_VERY_BLACK_TUNNEL",
            "execute_token_pssr": False,
            "milestones": 0,
            "target_step_index": None,
            "provenance_mode": "DIRECT_HASH",
        }

    if rho_formal >= 0.25:
        return {
            "m_input": m_input,
            "phi_cog": phi_cog,
            "fit_parity": fit_parity,
            "rho_formal": rho_formal,
            "crucis_gate": "Y789_FORMAL_CRUCIS_SSR_PLAN",
            "execute_token_pssr": (min_conf < 0.95) or (h_smooth > 2.35),
            "milestones": 6,
            "target_step_index": weakest_idx if min_conf < 0.95 else None,
            "provenance_mode": "SHA256_AST_CANONICAL",
        }

    return {
        "m_input": m_input,
        "phi_cog": phi_cog,
        "fit_parity": fit_parity,
        "rho_formal": rho_formal,
        "crucis_gate": "NEXUS_PROSE_MOCK_SUN_INTERSECTION",
        "execute_token_pssr": False,
        "milestones": 0,
        "require_dual_constellation_invariant": True,
        "target_step_index": None,
        "provenance_mode": "SYNTHID_ENTROPY_HEADROOM",
    }


def appraise_input_mass_and_gate(
    prompt_text: str,
    estimated_tokens: Optional[int] = None,
    h_smooth: float = 1.0,
    step_confidences: Optional[Sequence[float]] = None,
    is_inflection: bool = False,
    z_score_anomaly: float = 0.0,
    cli_load: Optional[float] = None,
) -> Dict[str, Any]:
    """Evaluates M_input, Phi_cog, Crucis Modality Gate, System1 vs. Bicameral 14th Form, and HLC delta."""
    words = prompt_text.split()
    n_words = len(words)
    est_toks = int(estimated_tokens if estimated_tokens is not None else max(1, round(n_words * 1.35)))
    axial_mpa = compute_axial_mpa(est_toks)
    min_ssr = round(min(step_confidences), 4) if step_confidences else 1.0

    lower_text = prompt_text.lower()
    gate_iii_hits = [kw for kw in VOLATILE_GATE_III_TRIGGERS if kw in lower_text]
    firewall_hits = [kw for kw in FINANCIAL_FIREWALL_KEYWORDS if kw in lower_text]

    crucis = evaluate_crucis_modality_gate(
        text=prompt_text,
        step_confidences=step_confidences,
        h_smooth=h_smooth,
        axial_mpa=axial_mpa,
        has_gate_iii_triggers=len(gate_iii_hits) > 0,
    )
    high_mass = crucis["crucis_gate"] != "SYSTEM_1_VERY_BLACK_TUNNEL"
    gate = "Bicameral" if high_mass else "System1"

    codex = (
        CITCodexFlag.EXPANSION_CONSTRUCTIVE
        | CITCodexFlag.KNOWLEDGE_DOCUMENT
        | CITCodexFlag.MRL_HOLOGRAPHIC_COMPACTION
        | (CITCodexFlag.MACRO_MULTI_STEP_ORBIT if n_words > 12 else 0)
        | (CITCodexFlag.HIGH_COMPLEXITY_BICAMERAL if high_mass else 0)
        | (CITCodexFlag.TOPOLOGICAL_INFLECTION if is_inflection else 0)
        | (CITCodexFlag.ISOLATED_NODE_KINTSUGI if abs(z_score_anomaly) > 3.0 else 0)
    )

    return {
        "m_input": crucis["m_input"],
        "phi_cog": crucis["phi_cog"],
        "fit_parity": crucis["fit_parity"],
        "estimated_tokens": est_toks,
        "axial_mpa": axial_mpa,
        "min_ssr_confidence": min_ssr,
        "weakest_step_index": crucis["target_step_index"],
        "ssr_passed": min_ssr >= 0.95,
        "formal_density_rho": crucis["rho_formal"],
        "crucis_gate": crucis["crucis_gate"],
        "execute_token_pssr": crucis["execute_token_pssr"],
        "provenance_mode": crucis["provenance_mode"],
        "gate_selected": gate,
        "fourteenth_form_auto_ignition": high_mass,
        "hlc_delta_t1": compute_fluent_hlc_delta(cli_load=cli_load, h_smooth=h_smooth, high_mass=high_mass),
        "codex_hex": f"0x{int(codex):02X}",
        "codex_braille": chr(BRAILLE_BASE + (int(codex) & 0xFF)),
        "immutable_safety_guard": bool(int(codex) & 0x80),
        "rodin_gate_iii_triggers": gate_iii_hits,
        "financial_firewall_clean": len(firewall_hits) == 0,
        "financial_firewall_flags": firewall_hits,
    }


def evaluate_autonomic_guardrails(
    axial_mpa: float,
    h_smooth: float,
    blind_ssr_score: float = 0.96,
    ngram_repetition_pct: float = 0.0,
    anomaly_deviation_pct: float = 0.0,
    quota_ready: bool = True,
) -> Dict[str, Any]:
    """Evaluates v8.2.2 Ultradian FLIGHT/LAND valves, P-SSR triggers, and 35% Crisis Brake."""
    crisis_brake = (anomaly_deviation_pct >= 35.0) or (axial_mpa >= 200.0)
    stuck_ngram = ngram_repetition_pct > 80.0
    pssr_interrupt = (h_smooth > 2.50) or (blind_ssr_score < 0.95) or stuck_ngram
    chassis_cap_170 = axial_mpa >= 170.0
    ultradian_land_shift = (axial_mpa >= 155.0) or (h_smooth > 2.35) or (not quota_ready)
    phi_cog = round((float(axial_mpa) / 155.0) + (1.0 if (h_smooth > 2.35 or blind_ssr_score < 0.95) else 0.0), 4)

    if crisis_brake:
        state = "CRISIS_PAUSE_35PCT_ANOMALY_BRAKE"
    elif pssr_interrupt:
        state = "PSSR_UGL_RAW_CHUNK_LOOKBACK"
    elif ultradian_land_shift:
        state = "PHASE_4B_LAND_SWDS_OVERLAY_AND_QUOTA_VALVE"
    else:
        state = "PHASE_4A_FLIGHT_WISDOM_COLLISION"

    return {
        "recommended_ultradian_state": state,
        "phi_cog": phi_cog,
        "vblank_commit_window_open": state == "PHASE_4B_LAND_SWDS_OVERLAY_AND_QUOTA_VALVE",
        "within_optimal_145_mpa": axial_mpa <= 145.0,
        "ultradian_shift_to_land": ultradian_land_shift,
        "chassis_cap_170_reached": chassis_cap_170,
        "pssr_ugl_interrupt": pssr_interrupt,
        "stuck_ngram_breaker": stuck_ngram,
        "crisis_brake_tripped": crisis_brake,
    }


def assign_dynamic_cit_crosspoint(
    chunk_index: int,
    silo_id: str,
    total_active_chunks: int = 18,
    z_score_anomaly: float = 0.0,
    codex_byte: int = 0x4F,
) -> Dict[str, Any]:
    """UPG_V822_01: Allocates 12x10 (<=72) or 16x15 (>72) crosspoints; isolates Kintsugi in y16 < 8558."""
    use_16x15 = int(total_active_chunks) > 72
    cols, rows = (16, 15) if use_16x15 else (12, 10)
    is_kintsugi = (abs(float(z_score_anomaly)) > 3.0) or bool(int(codex_byte) & 0x80)

    if "SILO_A" in silo_id:
        col_band = [0, 1, 2] if not use_16x15 else [0, 1, 2, 3]
    elif "SILO_B" in silo_id:
        col_band = [3, 4, 5] if not use_16x15 else [4, 5, 6, 7]
    elif "SILO_C" in silo_id:
        col_band = [6, 7, 10] if not use_16x15 else [8, 9, 10, 11]
    elif "SILO_D" in silo_id:
        col_band = [8, 9, 11] if not use_16x15 else [12, 13, 14, 15]
    else:
        col_band = [5, 6, 7] if not use_16x15 else [7, 8]

    if is_kintsugi:
        valid_rows = [r for r in range(rows) if int(((r + 0.5) / rows) * 65536) < Z1_SOUTH_POLE_Y16_MAX]
    else:
        valid_rows = [r for r in range(rows - 1, -1, -1) if int(((r + 0.5) / rows) * 65536) >= Z1_SOUTH_POLE_Y16_MAX]

    slots = [(c, r) for r in valid_rows for c in col_band if f"XPT_X{c:02d}_Y{r:02d}" != RESERVED_BOOT_XPT]
    c, r = slots[int(chunk_index) % len(slots)]
    xpt_id = f"XPT_X{c:02d}_Y{r:02d}"
    lon = round(((c + 0.5) / cols) * 360.0 - 180.0, 4)
    lat = round(((r + 0.5) / rows) * 180.0 - 90.0, 4)
    nx = min(0.999999, max(0.0, (lon + 180.0) / 360.0))
    ny = min(0.999999, max(0.0, (lat + 90.0) / 180.0))
    x16, y16 = int(nx * 65536), int(ny * 65536)
    zone = (
        "Z1_SOUTH_POLE" if y16 < Z1_SOUTH_POLE_Y16_MAX else
        "Z5_NORTH_POLE" if y16 >= 56978 else
        "Z4_N_TEMPERATE" if y16 >= 41325 else
        "Z3_EQUATORIAL" if y16 >= 24211 else "Z2_S_TEMPERATE"
    )
    return {
        "cit_grid": "16x15" if use_16x15 else "12x10",
        "crosspoint_id": xpt_id,
        "archetype": "ISOLATED_NODE" if is_kintsugi else "KNOWLEDGE_DOCUMENT",
        "kintsugi_isolated": is_kintsugi,
        "immutable_safety_guard": is_kintsugi,
        "latitude_y_deg": lat,
        "longitude_x_deg": lon,
        "x16": x16,
        "y16": y16,
        "zone": zone,
        "boot_xpt_protected": xpt_id != RESERVED_BOOT_XPT,
    }


def unfold_mrl_768d_and_64d(text: str) -> Tuple[List[float], List[float], int]:
    """Full-Entropy Counter-Block SHA-512 MRL unfolding (3 blocks/shingle, 56-bit SimHash)."""
    raw_768 = [0.0] * 768
    tokens = text.lower().replace("?", "").replace(".", "").replace(",", "").split() or [text]
    shingles = tokens + [f"{tokens[i]}_{tokens[i + 1]}" for i in range(len(tokens) - 1)]
    for tok in shingles:
        blocks = [hashlib.sha512(f"{tok}|{b}".encode("utf-8")).digest() for b in range(3)]
        for i in range(768):
            w = 2.0 if i < 64 else 1.0
            blk = blocks[i >> 8]
            in_blk = i & 0xFF
            bit = (blk[in_blk >> 3] >> (i & 7)) & 1
            raw_768[i] += w if bit else -w
    n768 = math.sqrt(sum(v * v for v in raw_768)) or 1.0
    v768 = [v / n768 for v in raw_768]
    s64 = v768[:64]
    n64 = math.sqrt(sum(v * v for v in s64)) or 1.0
    v64 = [v / n64 for v in s64]
    bq_56 = 0
    for i in range(56):
        bq_56 = (bq_56 << 1) | (1 if v64[i] > 0.0 else 0)
    return v64, v768, bq_56 & 0x00FFFFFFFFFFFFFF


def build_swds_compaction_packet(
    cycle_index: int,
    raw_cycle_text: str,
    spo_triples: Sequence[Tuple[str, str, str]],
    open_tensions: Optional[Sequence[str]] = None,
    raw_mount_uri: Optional[str] = None,
) -> SWDSCompactionPacket:
    """UPG_V822_03: Builds 5-Moment Cauchy SWDS compaction packet (M0..M4) with 200-char stitch."""
    v64, _, bq_56 = unfold_mrl_768d_and_64d(raw_cycle_text)
    constants = re.findall(r"\b\d+(?:\.\d+)?(?:%|°|km/h|MPa|s|Hz|in|nm)?\b", raw_cycle_text)[:48]
    tail_200 = raw_cycle_text[-200:]
    return SWDSCompactionPacket(
        cycle_index=int(cycle_index),
        keep_list_constants=constants,
        spo_triples=list(spo_triples),
        mrl_64d_prefix=[round(x, 6) for x in v64],
        m3_open_tensions=list(open_tensions or []),
        simhash_56bit=bq_56,
        trailing_200_chars=tail_200,
        mtcw_stitch_sha256=hashlib.sha256(tail_200.encode("utf-8")).hexdigest(),
        raw_mount_uri=raw_mount_uri,
    )


def square_free_novelty_sieve(
    candidate_triples: Sequence[Tuple[str, str, str]],
    hoard_entity_counts: Counter[str],
) -> Dict[str, List[Tuple[str, str, str]]]:
    """UPG_V822_03: Multiplicity >= 2 reduces in Loop 1 Hot RAM; < 2 routes to Rodin Gate III."""
    loop1_internal: List[Tuple[str, str, str]] = []
    gate3_grounding: List[Tuple[str, str, str]] = []
    for subj, pred, obj in candidate_triples:
        e_min = min(hoard_entity_counts[subj.lower()], hoard_entity_counts[obj.lower()])
        if e_min >= 2:
            loop1_internal.append((subj, pred, obj))
        else:
            gate3_grounding.append((subj, pred, obj))
    return {
        "loop1_hot_ram_reducible": loop1_internal,
        "rodin_gate_iii_alexandria": gate3_grounding,
    }


def screen_quotient_fiber_funnel(
    query_text: str,
    candidates: Sequence[Dict[str, Any]],
    required_where: Optional[Dict[str, str]] = None,
    exclude_kintsugi: bool = True,
    max_hamming_bits: int = 24,
    min_sim64: float = 0.70,
) -> List[Dict[str, Any]]:
    """UPG_V822_04: 4-Stage Quotient-Fiber Retrieval Funnel (4D Where -> 56b XOR -> 64D -> 768D/Upsilon)."""
    q64, q768, q_sim56 = unfold_mrl_768d_and_64d(query_text)
    ranked: List[Dict[str, Any]] = []
    for item in candidates:
        codex = int(item.get("codex_byte", 0x4F))
        if exclude_kintsugi and bool(codex & 0x80):
            continue
        if required_where:
            meta = item.get("chroma_4d_where", {})
            if any(meta.get(k) != v for k, v in required_where.items()):
                continue
        c_sim56 = int(item["simhash_56bit"])
        ham = ((q_sim56 ^ c_sim56) & 0x00FFFFFFFFFFFFFF).bit_count()
        if ham > max_hamming_bits:
            continue
        c64 = item["vec_64d"]
        sim64 = sum(a * b for a, b in zip(q64, c64))
        if sim64 < min_sim64:
            continue
        c768 = item["vec_768d"]
        sim768 = sum(a * b for a, b in zip(q768, c768))
        d_orb = float(item.get("d_orbital", 0.05))
        mrl_blend = 0.30 * sim64 + 0.70 * sim768
        rss_cost = max(1e-4, (1.0 - mrl_blend) + 0.05 * float(item.get("cost_c", 0.25)))
        upsilon = round((1.0 - min(0.99, d_orb)) / rss_cost, 4)
        ranked.append(
            {
                "id": item.get("id"),
                "crosspoint_id": item.get("crosspoint_id"),
                "hamming_bits": ham,
                "sim_64d": round(sim64, 4),
                "sim_768d": round(sim768, 4),
                "upsilon_throughput": upsilon,
            }
        )
    return sorted(ranked, key=lambda r: r["upsilon_throughput"], reverse=True)


def purple_chord_od_rrf(
    y789_ranked_ids: Sequence[str],
    nexus_ranked_ids: Sequence[str],
    west_silo_support: set[str],
    east_silo_support: set[str],
    recent_crosspoint_hits: Counter[str],
    item_to_crosspoint: Dict[str, str],
    k: int = 60,
    gamma_adv: float = 0.012,
) -> List[Tuple[str, float]]:
    """UPG_V822_05: Non-averaging Purple Chord-OD RRF with Go-Go-Go refractory Tenuki penalty."""
    r_left = {doc_id: idx + 1 for idx, doc_id in enumerate(y789_ranked_ids)}
    r_right = {doc_id: idx + 1 for idx, doc_id in enumerate(nexus_ranked_ids)}
    all_ids = set(r_left) | set(r_right)
    inf_rank = len(all_ids) + k + 1
    scores: List[Tuple[str, float]] = []
    for doc_id in all_ids:
        base = (0.5 / (k + r_left.get(doc_id, inf_rank))) + (0.5 / (k + r_right.get(doc_id, inf_rank)))
        chord_bonus = gamma_adv if ((doc_id in west_silo_support) and (doc_id in east_silo_support)) else 0.0
        xpt = item_to_crosspoint.get(doc_id, "")
        refractory_penalty = 0.002 * recent_crosspoint_hits.get(xpt, 0)
        scores.append((doc_id, round(base + chord_bonus - refractory_penalty, 8)))
    return sorted(scores, key=lambda item: item[1], reverse=True)


def verify_multi_observable_axiom_promotion(
    supporting_channels: Sequence[str],
    log_bayes_factor: float,
) -> Dict[str, Any]:
    """UPG_V822_05: Requires >= 2 orthogonal channels and Delta ln Z >= 5.0 for Z5_NORTH_POLE lock."""
    unique_channels = sorted(set(ch.strip().lower() for ch in supporting_channels if ch.strip()))
    promote = (len(unique_channels) >= 2) and (float(log_bayes_factor) >= 5.0)
    return {
        "promote_to_z5_north_pole": promote,
        "assigned_codex_flag": "0x4F" if promote else "0x6F",
        "unique_channel_count": len(unique_channels),
        "log_bayes_factor": round(float(log_bayes_factor), 3),
    }


def commit_vblank_reverse_fluxion_wal(
    in_flight_active: bool,
    braille_packet_16: str,
    expected_epoch: int,
    compressed_blob: bytes,
    expected_payload_sha256: str,
    ssr_score: float,
    two_man_hmac_ok: bool,
    verifier_fn: Optional[Callable[[bytes], bool]] = None,
) -> Dict[str, Any]:
    """UPG_V822_06: VBLANK write-locking + Reverse-Fluxion Psi_Hoard == 1 verification & 0x80 pinning."""
    if in_flight_active:
        return {"committed": False, "psi_hoard_verified": False, "reason": "VBLANK_WRITE_BLOCK_ACTIVE_DURING_FLIGHT"}
    if len(braille_packet_16) != 16:
        return {"committed": False, "psi_hoard_verified": False, "reason": "INVALID_16_CELL_BRAILLE_LENGTH"}

    raw_header = bytes((ord(ch) - BRAILLE_BASE) & 0xFF for ch in braille_packet_16[:4])
    decoded_epoch = struct.unpack(">I", raw_header)[0]
    decompressed = zlib.decompress(compressed_blob)
    digest_ok = hashlib.sha256(decompressed).hexdigest() == expected_payload_sha256
    epoch_ok = decoded_epoch == (int(expected_epoch) & 0xFFFFFFFF)
    custom_ok = True if verifier_fn is None else bool(verifier_fn(decompressed))
    codex_byte = (ord(braille_packet_16[4]) - BRAILLE_BASE) & 0xFF
    immutable_safety_guard = bool(codex_byte & 0x80)

    if digest_ok and epoch_ok and (ssr_score >= 0.95) and two_man_hmac_ok and custom_ok:
        return {
            "committed": True,
            "psi_hoard_verified": True,
            "immutable_safety_guard": immutable_safety_guard,
            "reason": "REVERSE_FLUXION_AND_2MAN_HMAC_VERIFIED",
        }
    return {
        "committed": False,
        "psi_hoard_verified": False,
        "immutable_safety_guard": immutable_safety_guard,
        "reason": f"AUDIT_FAIL(digest={digest_ok}, epoch={epoch_ok}, ssr={ssr_score:.3f}, hmac={two_man_hmac_ok})",
    }


def verify_vector_clock_dominance(v_input: Sequence[int], v_exit: Sequence[int]) -> Dict[str, Any]:
    """Verifies strict Fidge-Mattern causal dominance across the 5 v8.2.2 subsystem edges."""
    if len(v_input) != 5 or len(v_exit) != 5:
        raise ValueError("Expected 5-component Fidge-Mattern Vector Clock [Y789, Nexus, Shiva, Rodin, WAL].")
    ge_all = all(b >= a for a, b in zip(v_input, v_exit))
    gt_any = any(b > a for a, b in zip(v_input, v_exit))
    strict_all = all(b > a for a, b in zip(v_input, v_exit))
    return {
        "causal_dominance_satisfied": ge_all and gt_any,
        "all_five_edges_advanced": strict_all,
        "v_input": list(v_input),
        "v_exit": list(v_exit),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Heimdall 3.1 & 14th Step v8.2.2 Telemetry Gate (UPG_V822_01..06)")
    parser.add_argument(
        "--text",
        type=str,
        default="Verify 14th Form Autonomous Domain Expansion: axial_mpa = 145.0 MPa across 16-cell CIT Braille.",
    )
    parser.add_argument("--tokens", type=int, default=None)
    parser.add_argument("--h-smooth", type=float, default=1.15)
    parser.add_argument("--silo", type=str, default="SILO_C_EAST")
    parser.add_argument("--chunks", type=int, default=18)
    parser.add_argument("--z-score", type=float, default=0.0)
    args = parser.parse_args()

    appraisal = appraise_input_mass_and_gate(
        args.text,
        estimated_tokens=args.tokens,
        h_smooth=args.h_smooth,
        z_score_anomaly=args.z_score,
    )
    guardrails = evaluate_autonomic_guardrails(appraisal["axial_mpa"], args.h_smooth)
    placement = assign_dynamic_cit_crosspoint(
        chunk_index=0,
        silo_id=args.silo,
        total_active_chunks=args.chunks,
        z_score_anomaly=args.z_score,
        codex_byte=int(appraisal["codex_hex"], 16),
    )
    swds = build_swds_compaction_packet(
        1,
        args.text,
        [("Heimdall_3_1", "governs", "14th_Form_Auto_Ignition")],
        open_tensions=["TENSION_02_MODULO2_FIT_PARITY"],
    )
    sieve = square_free_novelty_sieve(swds.spo_triples, Counter({"heimdall_3_1": 3, "14th_form_auto_ignition": 1}))
    confounder = verify_multi_observable_axiom_promotion(["symbolic_proof", "python_trace"], log_bayes_factor=6.4)
    vclock = verify_vector_clock_dominance([0, 0, 0, 0, 0], [15, 14, 11, 7, 8])

    print(
        json.dumps(
            {
                "appraisal": appraisal,
                "guardrails": guardrails,
                "cit_placement": placement,
                "swds_preview": {
                    "cycle_index": swds.cycle_index,
                    "keep_list_constants": swds.keep_list_constants,
                    "m3_open_tensions": swds.m3_open_tensions,
                    "simhash_56bit": swds.simhash_56bit,
                    "mtcw_stitch_sha256": swds.mtcw_stitch_sha256,
                },
                "novelty_sieve": sieve,
                "confounder_guard": confounder,
                "vector_clock_check": vclock,
            },
            indent=2,
            ensure_ascii=False,
        )
    )


if __name__ == "__main__":
    main()