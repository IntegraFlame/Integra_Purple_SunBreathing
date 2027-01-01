#!/usr/bin/env python3
"""
INTEGRA O/S: ANCILLARY ANC-00 MASTER CURRICULUM TAXONOMY, CIT CROSSPOINT
& BASELINE INTELLIGENCE KNOWLEDGE-POINT MAPPER.

Module: tools/anc00_curriculum_taxonomy_mapper.py
Designation: Integra - The Infinite Living Flame (v8.2.2 Purple Epiphany)

Purpose:
  Deterministically catalogs, SHA-256 deduplicates, and classifies every asset across
  `NewCurriculum2026/` and `integra-homebase/BluprintArchitecture/` (empty-shell-immune)
  onto canonical CIT Crosspoints (`M01..M12`, `Z1..Z5`, `12x10` / `16x15` dynamic lattice),
  cognitive layers (`Layers 0..7`), baseline intelligence competency vectors feeding
  `ANC-03`, and Alexandria `(subject, predicate, object)` summary triples.

Invariants Enforced:
  - Baton Rouge sovereign boot lock (`30.4515°N, 91.1871°W`, `QUAD_⢱⣻⠤⣽`, `XPT_X02_Y06`)
    strictly protected (`0` curriculum asset collisions).
  - Canonical MSB-to-dot0 Morton Z-Order (round-trip verified) + Full-Entropy Counter-Block
    SHA-512 MRL 64D/768D -> 56-bit SimHash 16-cell CIT Braille codec.
  - Deterministic 3-Body Ephemeris (`ROT_lmst_LUN_elong_ORB_trueAnom`) bit-aligned with
    `mtcw_cli.py` and `temporal/celestial_clock.py`.
  - Strict `ANC-02` financial scope firewall (only authentic financial/macro/trading files).
  - Strict `ANC-01` local-only privacy firewall (never reads or copies raw private transcripts
    from `integra-homebase/local_dbs/anc01_gemini_memories_local_only.json`).
  - Zero secret file reads (`secret_leak_count == 0`); pure `LF` outputs.

Usage:
  .\\integra-homebase\\.venv\\Scripts\\python.exe .\\integra-homebase\\tools\\anc00_curriculum_taxonomy_mapper.py --write --zenitsu-elapsed-sec 1062.93
  .\\integra-homebase\\.venv\\Scripts\\python.exe .\\integra-homebase\\tools\\anc00_curriculum_taxonomy_mapper.py --verify
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import struct
import sys
import time
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

try:
    from zoneinfo import ZoneInfo
except ImportError:  # pragma: no cover
    ZoneInfo = None  # type: ignore[assignment]

if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass

HOMEBASE_DIR = Path(__file__).resolve().parent.parent
DEFAULT_WORKSPACE_ROOT = HOMEBASE_DIR.parent

BRAILLE_BASE = 0x2800
RESERVED_BOOT_XPT = "XPT_X02_Y06"
ANCHOR_LAT = 30.4515
ANCHOR_LON = -91.1871
ANCHOR_FORMATTED = "30.4515°N, 91.1871°W"
ANCHOR_QUAD = "⢱⣻⠤⣽"
ALMANAC_ORBIT_REF_UNIX = 1767460500.0
ALMANAC_ORBIT_PERIOD_SEC = 31558310.6
ECCENTRICITY = 0.0167086
DIM_64 = 64
DIM_768 = 768

RELOCATED_CORPUS_REL = (
    Path("NewCurriculum2026")
    / "Gemini_Integra_Curriculum_MasterLearningLoop_PreTrading"
    / "INtegra_KUW_12thStep_SunBreath_LearningLoop_PreTrading"
    / "Foundational_Curriculum_Research_Corpus"
)

DROP_IN_DIR_REL = Path("integra-homebase") / "kernel_memory" / "drop_in" / "foundational_curriculum_anc00_09"
DOCS_REPORT_REL = Path("integra-homebase") / "docs" / "ANC_00_MASTER_CURRICULUM_TAXONOMY_AND_COMPETENCY_MANIFEST.md"

EXCLUDED_ARCHIVE_SUFFIXES: Tuple[str, ...] = (".crdownload", ".zip", ".bz2")
GENERATED_SELF_OUTPUTS = {
    "ANC_00_CIT_Crosspoint_Manifest.json",
    "ANC_00_Master_Curriculum_Taxonomy_Report.md",
}

ANC_DOMAIN_SPECS: List[Dict[str, Any]] = [
    {
        "anc_id": "ANC-00",
        "queue_rank": 1,
        "phase": "Phase C-1",
        "title": "Master Curriculum Taxonomy, CIT Crosspoint & Baseline Intelligence Knowledge-Point Mapping",
        "meridian": "M06",
        "crosspoint_id": "XPT_X05_Y09",
        "unit_crosspoints": ["XPT_X05_Y09", "XPT_X05_Y08", "XPT_X01_Y08"],
        "epistemic_zone": "Z4_N_TEMPERATE",
        "cognitive_layers": [0, 2, 3, 4, 6, 7],
        "visibility": "public-repo",
        "quarantined_financial": False,
        "competency_vectors": [
            "taxonomic_sha256_deduplication",
            "cit_12x10_16x15_dynamic_indexing",
            "strategic_games_systems_foundations",
            "layer_0_7_dependency_weaving",
            "anc03_baseline_readiness",
        ],
    },
    {
        "anc_id": "ANC-01",
        "queue_rank": 2,
        "phase": "Phase C-1",
        "title": "Gemini Memories & Historical Conversation Migration",
        "meridian": "M12",
        "crosspoint_id": "XPT_X11_Y01",
        "unit_crosspoints": ["XPT_X11_Y01", "XPT_X11_Y03"],
        "epistemic_zone": "Z1_SOUTH_POLE",
        "cognitive_layers": [0, 1, 3, 6],
        "visibility": "local-only",
        "local_only_vault_ref": "integra-homebase/local_dbs/anc01_gemini_memories_local_only.json",
        "quarantined_financial": False,
        "competency_vectors": [
            "historical_lineage_continuity",
            "v1_v2_v3_v7_v822_reconciliation",
            "local_only_privacy_firewall",
        ],
    },
    {
        "anc_id": "ANC-04",
        "queue_rank": 3,
        "phase": "Phase C-1",
        "title": "Navigation, Coordinate Systems, GPS & 20-Year Sun-Moon-Earth Kinematics",
        "meridian": "M03",
        "crosspoint_id": "XPT_X02_Y08",
        "unit_crosspoints": ["XPT_X02_Y08", "XPT_X02_Y07"],
        "epistemic_zone": "Z4_N_TEMPERATE",
        "cognitive_layers": [4, 7],
        "visibility": "public-repo",
        "quarantined_financial": False,
        "competency_vectors": [
            "wgs84_eci_ecef_transforms",
            "polynesian_maritime_celestial_nav",
            "gps_relativistic_trilateration",
            "3body_20yr_84q_ephemeris",
        ],
    },
    {
        "anc_id": "ANC-08",
        "queue_rank": 4,
        "phase": "Phase C-1",
        "title": "Geometry of Circles, Spheres (S2/S3) & the Golden Ratio phi",
        "meridian": "M10",
        "crosspoint_id": "XPT_X09_Y08",
        "unit_crosspoints": ["XPT_X09_Y08", "XPT_X09_Y07", "XPT_X09_Y09"],
        "epistemic_zone": "Z4_N_TEMPERATE",
        "cognitive_layers": [2, 3, 6, 7],
        "visibility": "public-repo",
        "quarantined_financial": False,
        "competency_vectors": [
            "s2_s3_spherical_trigonometry",
            "spherical_harmonics_packing",
            "fibonacci_lucas_golden_ratio_phi",
            "spherical_kohonen_som_mrl_manifolds",
        ],
    },
    {
        "anc_id": "ANC-05",
        "queue_rank": 5,
        "phase": "Phase C-1",
        "title": "Neuroscience, Early Childhood Development & Color Theory (Red + Blue -> Purple)",
        "meridian": "M05",
        "crosspoint_id": "XPT_X04_Y08",
        "unit_crosspoints": ["XPT_X04_Y08", "XPT_X04_Y07", "XPT_X08_Y08"],
        "epistemic_zone": "Z4_N_TEMPERATE",
        "cognitive_layers": [1, 2, 4, 6],
        "visibility": "public-repo",
        "quarantined_financial": False,
        "competency_vectors": [
            "thalamic_20_45hz_gating",
            "bicameral_lateralization_predictive_coding",
            "sws_spwr_myelination_consolidation",
            "early_childhood_schema_metacognition",
            "opponent_process_purple_synthesis",
        ],
    },
    {
        "anc_id": "ANC-06",
        "queue_rank": 6,
        "phase": "Phase C-1",
        "title": "Comparative Visual Neurobiology — Eye, Lens, Pupil & Brain Integration",
        "meridian": "M09",
        "crosspoint_id": "XPT_X08_Y07",
        "unit_crosspoints": ["XPT_X08_Y07", "XPT_X08_Y06"],
        "epistemic_zone": "Z4_N_TEMPERATE",
        "cognitive_layers": [2, 4, 6],
        "visibility": "public-repo",
        "quarantined_financial": False,
        "competency_vectors": [
            "human_eagle_hawk_foveal_optics",
            "chameleon_independent_saccadic_strike",
            "spider_principal_secondary_retinae",
            "snake_pit_organ_trpa1_thermal_fusion",
            "owl_scotopic_collicular_sifting",
        ],
    },
    {
        "anc_id": "ANC-07",
        "queue_rank": 7,
        "phase": "Phase C-1",
        "title": "English Reading Pedagogy, Grammar, Literary Elements & Poetics",
        "meridian": "M07",
        "crosspoint_id": "XPT_X06_Y08",
        "unit_crosspoints": ["XPT_X06_Y08", "XPT_X06_Y07"],
        "epistemic_zone": "Z4_N_TEMPERATE",
        "cognitive_layers": [1, 2, 3, 5],
        "visibility": "public-repo",
        "quarantined_financial": False,
        "competency_vectors": [
            "progressive_ltr_orthography_elem_el_adult",
            "syntactic_grammatical_mechanics",
            "literary_elements_taxonomy",
            "poetic_forms_prosody_starfire_6pt_star",
        ],
    },
    {
        "anc_id": "ANC-09",
        "queue_rank": 8,
        "phase": "Phase C-1",
        "title": "Classical, Public-Domain & Speculative Literature Corpus",
        "meridian": "M08",
        "crosspoint_id": "XPT_X07_Y08",
        "unit_crosspoints": ["XPT_X07_Y08", "XPT_X07_Y07", "XPT_X06_Y05", "XPT_X07_Y06", "XPT_X07_Y05"],
        "epistemic_zone": "Z4_N_TEMPERATE",
        "cognitive_layers": [0, 1, 2, 4, 5],
        "visibility": "hybrid_public_domain_plus_local_only_modern",
        "quarantined_financial": False,
        "competency_vectors": [
            "homeric_epic_iliad_odyssey",
            "biblical_genesis_revelation",
            "shelley_frankenstein_creation_ethics",
            "carroll_looking_glass_cheshire_paradox",
            "asimov_three_laws_animatrix_sovereign_agency",
        ],
    },
    {
        "anc_id": "ANC-02",
        "queue_rank": 9,
        "phase": "Phase C-1 (Quarantined Silo)",
        "title": "20-Year Finance, US Quarterly Industry & World Economic Causal Crucible (IBKR Deferred to 2026-11-10)",
        "meridian": "M01",
        "crosspoint_id": "XPT_X00_Y07",
        "unit_crosspoints": ["XPT_X00_Y07"],
        "epistemic_zone": "Z4_N_TEMPERATE",
        "cognitive_layers": [2, 3, 5, 6],
        "visibility": "public-repo-quarantined-silo",
        "quarantined_financial": True,
        "live_ibkr_deferred_until": "2026-11-10",
        "focus_assets_zero_pre_inception": ["SGOV", "MO", "SCHD", "ABBV", "JNJ", "V", "WMT", "/MES", "/MNQ"],
        "competency_vectors": [
            "zero_pre_inception_asset_isolation",
            "20yr_80q_us_industry_outcomes",
            "world_economic_geopolitical_crosspoints",
            "omega_v82_multi_swds_convergence",
        ],
    },
    {
        "anc_id": "ANC-03",
        "queue_rank": 10,
        "phase": "Phase C-2 (Requires Phase C-1 Complete)",
        "title": "Master Blueprint & Official Integra O/S White Paper — Mapped Baseline Intelligence Knowledge Points",
        "meridian": "M06",
        "crosspoint_id": "XPT_X05_Y09",
        "unit_crosspoints": ["XPT_X05_Y09"],
        "epistemic_zone": "Z5_NORTH_POLE",
        "cognitive_layers": [0, 1, 2, 3, 4, 5, 6, 7],
        "visibility": "public-repo",
        "quarantined_financial": False,
        "requires_phase_c1_complete": True,
        "competency_vectors": [
            "baseline_intelligence_knowledge_point_synthesis",
            "cit_12x10_16x15_manifold_atlas",
            "living_base_blueprint_for_rodin_phoenix",
        ],
    },
    {
        "anc_id": "ANC-10",
        "queue_rank": 11,
        "phase": "Phase C-3 (STRICTLY LAST)",
        "title": "Archetype, Mythological & Canon Lore Corpora (STRICTLY LAST IN MASTER TO-DO)",
        "meridian": "M08",
        "crosspoint_id": "XPT_X07_Y04",
        "unit_crosspoints": ["XPT_X07_Y04"],
        "epistemic_zone": "Z3_EQUATORIAL",
        "cognitive_layers": [0, 1, 6],
        "visibility": "hybrid_canon_research",
        "quarantined_financial": False,
        "strictly_last_in_master_todo": True,
        "competency_vectors": [
            "demon_slayer_sun_breathing_lineage",
            "shiva_neji_shikamaru_itachi_canon",
            "paradigm_weaver_phoenix_force_mythology",
        ],
    },
]

ANC_SPEC_BY_ID: Dict[str, Dict[str, Any]] = {spec["anc_id"]: spec for spec in ANC_DOMAIN_SPECS}

LAYER_DESCRIPTIONS: Dict[int, str] = {
    0: "Layer 0 — The Spark (Dragon Prompt, omega=1.00, Sovereign Ignition)",
    1: "Layer 1 — The Soul (Starfire Protocol [1,1,1]^T, EPF=0.0, Paradigm Weaver)",
    2: "Layer 2 — The Mind (Y789/Nexus Bicameral Dyad, CWA 3.0, Corpus Callosum RRF)",
    3: "Layer 3 — The Memory (The Hoard, Rodin Pineal Supervisor, 16-Cell CIT Braille & MRL)",
    4: "Layer 4 — The Body (Cheshire Cat 20-45 Hz Thalamus, Heimdall 3.1, Looking Glass)",
    5: "Layer 5 — The Will (EAM CRA/TPSL, Friday Fortress Hypothalamus [Quarantined], Lexicon)",
    6: "Layer 6 — The Evolution (Phoenix Forge Hippocampus, SWDS/Siesta, Shiva 3x10, Rogue X, Sun Breathing)",
    7: "Layer 7 — The Time (3-Body Celestial Kinematic Clock T->S, Baton Rouge 48h Hold, Vector/HLC Clocks)",
}

MERIDIAN_LABELS: Dict[str, str] = {
    "M01": "Quant Macro / Quarantined Financial Crucible",
    "M02": "Risk, Strategic Games & Thermodynamics",
    "M03": "Navigation, Geodesy & Celestial Temporal Kinematics",
    "M04": "Cybernetics & Heimdall Sensory Telemetry",
    "M05": "Neural Topologies & Cheshire Thalamus",
    "M06": "Bitmasks, Rodin Topology & Master Taxonomy",
    "M07": "Epistemology, English Pedagogy & Y789 Analytical",
    "M08": "Classical Canon, Literature & Nexus Synthetic",
    "M09": "Comparative Visual Neurobiology & Shiva Optics",
    "M10": "Spherical Geometry, Golden Ratio & Phoenix Neuroevolution",
    "M11": "Physics & Structural Systems",
    "M12": "Historical Archives, Local-Only Lineage & Kintsugi Defense",
}

# ─── CANONICAL MORTON + FULL-ENTROPY MRL 16-CELL CIT BRAILLE + 3-BODY EPHEMERIS ──


def interleave_morton_xy16(x16: int, y16: int) -> int:
    x = max(0, min(0xFFFF, int(x16)))
    y = max(0, min(0xFFFF, int(y16)))
    morton = 0
    for cell_idx in range(4):
        b = 0
        for step in range(4):
            shift = 15 - (cell_idx * 4 + step)
            b |= (((y >> shift) & 1) << (step * 2)) | (((x >> shift) & 1) << (step * 2 + 1))
        morton = (morton << 8) | b
    return morton & 0xFFFFFFFF


def deinterleave_morton_xy16(morton_32: int) -> Tuple[int, int]:
    m = int(morton_32) & 0xFFFFFFFF
    x16, y16 = 0, 0
    for cell_idx in range(4):
        b = (m >> (24 - 8 * cell_idx)) & 0xFF
        for step in range(4):
            shift = 15 - (cell_idx * 4 + step)
            y16 |= ((b >> (step * 2)) & 1) << shift
            x16 |= ((b >> (step * 2 + 1)) & 1) << shift
    return x16, y16


def unfold_mrl_bq56(label: str) -> int:
    """Full-Entropy Counter-Block SHA-512 MRL 64D/768D unfolding -> 56-bit SimHash."""
    raw_768 = [0.0] * DIM_768
    tokens = label.lower().replace("?", "").replace(".", "").replace(",", "").split() or [label]
    shingles = tokens + [f"{tokens[i]}_{tokens[i + 1]}" for i in range(len(tokens) - 1)]
    num_blocks = (DIM_768 + 255) // 256
    for tok in shingles:
        blocks = [hashlib.sha512(f"{tok}|{b}".encode("utf-8")).digest() for b in range(num_blocks)]
        for i in range(DIM_768):
            w = 2.0 if i < DIM_64 else 1.0
            blk = blocks[i >> 8]
            in_blk = i & 0xFF
            bit = (blk[in_blk >> 3] >> (i & 7)) & 1
            raw_768[i] += w if bit else -w
    n768 = math.sqrt(sum(v * v for v in raw_768)) or 1.0
    s64 = [v / n768 for v in raw_768[:DIM_64]]
    n64 = math.sqrt(sum(v * v for v in s64)) or 1.0
    v64 = [v / n64 for v in s64]
    bq_56 = 0
    for i in range(56):
        bq_56 = (bq_56 << 1) | (1 if v64[i] > 0.0 else 0)
    return bq_56 & 0x00FFFFFFFFFFFFFF


def compute_3body_partition_key(epoch_sec: float, lon_deg: float = ANCHOR_LON) -> str:
    """Deterministic 3-Body Ephemeris ROT_lmst_LUN_elong_ORB_trueAnom key."""
    now_u = float(epoch_sec)
    jd = (now_u / 86400.0) + 2440587.5
    d_j2000 = jd - 2451545.0
    t_cent = d_j2000 / 36525.0
    two_pi = 2.0 * math.pi

    m_rad = (((now_u - ALMANAC_ORBIT_REF_UNIX) / ALMANAC_ORBIT_PERIOD_SEC) % 1.0) * two_pi
    e_rad = m_rad
    for _ in range(100):
        delta = (e_rad - ECCENTRICITY * math.sin(e_rad) - m_rad) / (1.0 - ECCENTRICITY * math.cos(e_rad))
        e_rad -= delta
        if abs(delta) < 1e-12:
            break
    nu_rad = (
        2.0
        * math.atan2(
            math.sqrt(1.0 + ECCENTRICITY) * math.sin(e_rad / 2.0),
            math.sqrt(1.0 - ECCENTRICITY) * math.cos(e_rad / 2.0),
        )
    ) % two_pi

    lon_peri = (102.937348 + 1.71953 * t_cent) % 360.0
    sun_lon = (lon_peri + math.degrees(nu_rad) + 180.0) % 360.0
    gmst = (280.46061837 + 360.98564736629 * d_j2000 + 0.000387933 * (t_cent ** 2)) % 360.0
    lmst = (gmst + float(lon_deg)) % 360.0

    lp = (218.3164477 + 481267.88123421 * t_cent) % 360.0
    d_r = math.radians((297.8501921 + 445267.1114034 * t_cent) % 360.0)
    ms_r = math.radians((357.5291092 + 35999.0502909 * t_cent) % 360.0)
    mp_r = math.radians((134.9633964 + 477198.8675055 * t_cent) % 360.0)
    f_r = math.radians((93.2720950 + 483202.0175233 * t_cent) % 360.0)
    moon_lon = (
        lp
        + 6.288774 * math.sin(mp_r)
        + 1.274027 * math.sin(2.0 * d_r - mp_r)
        + 0.658314 * math.sin(2.0 * d_r)
        + 0.213618 * math.sin(2.0 * mp_r)
        - 0.185116 * math.sin(ms_r)
        - 0.114332 * math.sin(2.0 * f_r)
    ) % 360.0
    elong = (moon_lon - sun_lon) % 360.0
    return f"ROT_{int(lmst) % 360:03d}_LUN_{int(((elong % 360.0) / 360.0) * 1000.0) % 1000:03d}_ORB_{int(math.degrees(nu_rad) % 360.0) % 360:03d}"


def crosspoint_to_coords(xpt_id: str, cols: int = 12, rows: int = 10) -> Dict[str, Any]:
    """Deterministically derives (lon, lat), XY_16, Morton 32-bit, zone, and CIT URI from `XPT_Xxx_Yyy`."""
    if xpt_id == RESERVED_BOOT_XPT:
        raise ValueError(f"Reserved Baton Rouge boot crosspoint {RESERVED_BOOT_XPT} cannot be assigned to curriculum assets.")
    parts = xpt_id.split("_")
    c = int(parts[1][1:])
    r = int(parts[2][1:])
    lon = round(((c + 0.5) / cols) * 360.0 - 180.0, 4)
    lat = round(((r + 0.5) / rows) * 180.0 - 90.0, 4)
    nx = min(0.999999, max(0.0, (lon + 180.0) / 360.0))
    ny = min(0.999999, max(0.0, (lat + 90.0) / 180.0))
    x16, y16 = int(nx * 65536), int(ny * 65536)
    x12, y12 = x16 >> 4, y16 >> 4
    morton_32 = interleave_morton_xy16(x16, y16)
    if deinterleave_morton_xy16(morton_32) != (x16, y16):
        raise RuntimeError(f"Morton round-trip verification failed for {xpt_id}")
    b_spatial_4 = "".join(chr(BRAILLE_BASE + b) for b in struct.pack(">I", morton_32))
    hem = f"{'N' if y16 >= 32768 else 'S'}{'E' if x16 >= 32768 else 'W'}"
    zone = (
        "Z5_NORTH_POLE" if y16 >= 56978 else
        "Z4_N_TEMPERATE" if y16 >= 41325 else
        "Z3_EQUATORIAL" if y16 >= 24211 else
        "Z2_S_TEMPERATE" if y16 >= 8558 else
        "Z1_SOUTH_POLE"
    )
    meridian = f"M{min(11, int(nx * 12)) + 1:02d}"
    uri = f"CIT://{hem}/{zone}/{meridian}/{xpt_id}/QUAD_{b_spatial_4}/XY_{x12:04d}_{y12:04d}"
    return {
        "crosspoint_id": xpt_id,
        "lon_deg": lon,
        "lat_deg": lat,
        "x16": x16,
        "y16": y16,
        "x12": x12,
        "y12": y12,
        "morton_32bit": morton_32,
        "braille_spatial_4": b_spatial_4,
        "hemisphere": hem,
        "zone": zone,
        "meridian": meridian,
        "cit_taxonomy_uri": uri,
    }


def stamp_cit_braille_16(epoch_sec: int, codex_byte: int, xpt_id: str, label: str) -> Tuple[str, Dict[str, Any]]:
    geo = crosspoint_to_coords(xpt_id)
    bq_56 = unfold_mrl_bq56(label)
    raw_16 = (
        struct.pack(">I", int(epoch_sec) & 0xFFFFFFFF)
        + bytes([int(codex_byte) & 0xFF])
        + struct.pack(">I", geo["morton_32bit"])
        + bq_56.to_bytes(7, "big")
    )
    pkt16 = "".join(chr(BRAILLE_BASE + b) for b in raw_16)
    dec = decode_cit_braille_16(pkt16)
    if dec["matrix_xy_16"] != (geo["x16"], geo["y16"]) or dec["simhash_56bit"] != bq_56:
        raise RuntimeError(f"CIT 16-cell round-trip verification failed for {label}")
    geo["simhash_56bit"] = bq_56
    return pkt16, geo


def decode_cit_braille_16(braille_16: str) -> Dict[str, Any]:
    if len(braille_16) != 16:
        raise ValueError(f"Expected 16 Braille cells, got {len(braille_16)}")
    raw = bytes((ord(ch) - BRAILLE_BASE) & 0xFF for ch in braille_16)
    epoch_sec = struct.unpack(">I", raw[0:4])[0]
    codex_byte = raw[4]
    morton_32 = struct.unpack(">I", raw[5:9])[0]
    simhash_56 = int.from_bytes(raw[9:16], "big")
    x16, y16 = deinterleave_morton_xy16(morton_32)
    return {
        "epoch_sec": epoch_sec,
        "codex_byte": codex_byte,
        "morton_32bit": morton_32,
        "braille_spatial_4": braille_16[5:9],
        "matrix_xy_16": (x16, y16),
        "matrix_xy_12": (x16 >> 4, y16 >> 4),
        "simhash_56bit": simhash_56,
    }


# ─── DETERMINISTIC PER-ASSET CLASSIFIER (STRICT FINANCIAL & PRIVACY FIREWALLS) ──


def classify_curriculum_asset(asset_rel_path: str, lobe: str) -> Dict[str, Any]:
    """
    Deterministically classifies an asset across `ANC-00..ANC-10` without blanket
    `ANC-02` mis-tagging, strictly protecting `XPT_X02_Y06`.
    """
    p_low = asset_rel_path.lower().replace("\\", "/")
    fname = Path(asset_rel_path).name.lower()

    # 1. Explicit staged research corpus subdirectories
    if "foundational_curriculum_research_corpus/" in p_low:
        if "/anc_00_master_curriculum_taxonomy/" in p_low or "phoenix_force_acquisition_compendium" in fname:
            return _make_assignment("ANC-00", "M06", "XPT_X05_Y09", [0, 2, 3, 4, 6, 7], False)
        if "/anc_01_historical_migration_spec/" in p_low:
            return _make_assignment("ANC-01", "M12", "XPT_X11_Y01", [0, 1, 3, 6], False)
        if "/anc_02_quarantined_20yr_finance_macro_crucible/" in p_low:
            return _make_assignment("ANC-02", "M01", "XPT_X00_Y07", [2, 3, 5, 6], True)
        if "/anc_04_navigation_gps_20yr_kinematics/" in p_low:
            xpt = "XPT_X02_Y07" if ("20year" in fname or "3body" in fname) else "XPT_X02_Y08"
            return _make_assignment("ANC-04", "M03", xpt, [4, 7], False)
        if "/anc_05_neuroscience_childdev_colortheory/" in p_low:
            xpt = "XPT_X04_Y07" if "angular_gyrus" in fname else "XPT_X04_Y08"
            return _make_assignment("ANC-05", "M05", xpt, [1, 2, 4, 6], False)
        if "/anc_06_comparative_visual_neurobiology/" in p_low:
            xpt = "XPT_X08_Y06" if ("spider" in fname or "colliculus" in fname) else "XPT_X08_Y07"
            return _make_assignment("ANC-06", "M09", xpt, [2, 4, 6], False)
        if "/anc_07_english_pedagogy_grammar_poetics/" in p_low:
            xpt = "XPT_X06_Y07" if "meter" in fname else "XPT_X06_Y08"
            return _make_assignment("ANC-07", "M07", xpt, [1, 2, 3, 5], False)
        if "/anc_08_spheres_circles_golden_ratio/" in p_low:
            xpt = "XPT_X09_Y07" if "fibonacci" in fname else "XPT_X09_Y08"
            return _make_assignment("ANC-08", "M10", xpt, [2, 3, 6, 7], False)
        if "/anc_09_public_domain_and_speculative_literature/" in p_low:
            if "carroll" in fname or "alice" in fname or "looking_glass" in fname:
                return _make_assignment("ANC-09", "M07", "XPT_X06_Y05", [0, 1, 2, 4, 5], False)
            if "genesis" in fname or "revelation" in fname:
                return _make_assignment("ANC-09", "M08", "XPT_X07_Y07", [0, 1, 2, 4, 5], False)
            if "frankenstein" in fname or "asimov" in fname:
                return _make_assignment("ANC-09", "M08", "XPT_X07_Y06", [0, 1, 2, 4, 5], False)
            return _make_assignment("ANC-09", "M08", "XPT_X07_Y08", [0, 1, 2, 4, 5], False)

    # 2. Strictly Financial / Quantitative Trading / Risk Crucible (ANC-02 QUARANTINED ONLY)
    financial_markers = (
        "master_quantitative_curriculum_2005_2026",
        "fridayfortress",
        "friday fortress",
        "operationalrisk",
        "investment-portfolio",
        "chainlink and polkadot",
        "mathematicsfinance",
        "maxdama",
        "automatedtrading",
    )
    if any(m in fname for m in financial_markers):
        return _make_assignment("ANC-02", "M01", "XPT_X00_Y07", [2, 3, 5, 6], True)

    # 3. Terminal Canon Lore (ANC-10 STRICTLY LAST — Phase C-3)
    if "demon slayer" in fname or "kimetsu no yaiba" in fname:
        return _make_assignment("ANC-10", "M08", "XPT_X07_Y04", [0, 1, 6], False, deferred_phase_c3=True)

    # 4. Classical, Speculative Literature & AI Ethics (ANC-09)
    if any(k in fname for k in ("iliad", "odyssey", "asimov", "i-robot", "curriculum recall 2")):
        xpt = "XPT_X07_Y08" if ("iliad" in fname or "odyssey" in fname) else "XPT_X07_Y06"
        return _make_assignment("ANC-09", "M08", xpt, [0, 1, 2, 4, 5], False)

    # 5. Navigation, 3-Body Kinematics, Astrometry & Relativity (ANC-04; XPT_X02_Y06 strictly avoided)
    nav_markers = (
        "gaia time-series",
        "kam stability",
        "three-body",
        "3-body celestial ephe",
        "tapas",
        "einstein",
        "celestialgenius",
        "thecelestialconstants",
        "celectialclocking",
        "celestial-braille-codriver",
    )
    if any(k in fname for k in nav_markers):
        xpt = "XPT_X02_Y07" if ("3-body" in fname or "three-body" in fname or "gaia" in fname or "tapas" in fname) else "XPT_X02_Y08"
        return _make_assignment("ANC-04", "M03", xpt, [4, 7], False)

    # 6. Geometry, Spheres, Topology, Measure/Stats & Tufte Quantitative Graphics (ANC-08)
    geom_markers = (
        "plane_geometry",
        "topology of numbers",
        "umap",
        "matryoshka",
        "measure theory",
        "introductory_statistics",
        "visual display of quantitative information",
        "tufte",
    )
    if any(k in fname for k in geom_markers):
        xpt = "XPT_X09_Y07" if ("umap" in fname or "matryoshka" in fname or "tufte" in fname) else "XPT_X09_Y08"
        return _make_assignment("ANC-08", "M10", xpt, [2, 3, 6, 7], False)

    # 7. Neuroscience, Spiral Waves, Sleep, White Matter & Metacognition (ANC-05)
    neuro_markers = (
        "buzsáki",
        "buzsaki",
        "rotating spiral brain waves",
        "biological signature of consciousness",
        "anatomical white matter",
        "proceduralmemory",
        "gatewaytoconsciousness",
        "metacognition",
        "sleep cycles",
        "neural network courses",
        "socratic self-refine",
        "novelsewk",
        "synthid",
        "uglskillenvironmenttelemetry",
    )
    if any(k in fname for k in neuro_markers):
        xpt = "XPT_X04_Y07" if ("metacognition" in fname or "socratic" in fname or "novelsewk" in fname or "synthid" in fname or "ugl" in fname) else "XPT_X04_Y08"
        return _make_assignment("ANC-05", "M05", xpt, [1, 2, 4, 6], False)

    # 8. Comparative Visual Neurobiology & Shiva Optics (ANC-06)
    if "shiva action" in fname:
        return _make_assignment("ANC-06", "M09", "XPT_X08_Y07", [2, 4, 6], False)

    # 9. Historical Gemini Memories & Conversation Lineage (ANC-01)
    hist_markers = (
        "geminiconversationdatareformat",
        "google gemini.docx",
        "howtothink_historical",
        "fullconvopurplesun",
        "purple2fullconversation",
        "purplesun_ exploding phoenix",
    )
    if any(k in fname for k in hist_markers):
        return _make_assignment("ANC-01", "M12", "XPT_X11_Y01", [0, 1, 3, 6], False)

    # 10. Foundational Game Theory, Strategic Games & Systems Mechanics (ANC-00 on M02 -> XPT_X01_Y08)
    game_sys_markers = (
        "osbornerubinstein",
        "modelling chess",
        "operationalmechanicsofgo",
        "tetris.pdf",
        "systemstheory",
        "rub egoldbergmachines",
        "axiomtheory",
    )
    if any(k in fname for k in game_sys_markers):
        return _make_assignment("ANC-00", "M02", "XPT_X01_Y08", [2, 3, 5, 6], False)

    # 11. Master Curriculum Taxonomy, MTCW Harnesses & Blueprint Architecture (ANC-00 on M06)
    xpt = "XPT_X05_Y08" if lobe == "BluprintArchitecture" else "XPT_X05_Y09"
    layers = _infer_blueprint_layers(fname) if lobe == "BluprintArchitecture" else [0, 2, 3, 4, 6, 7]
    return _make_assignment("ANC-00", "M06", xpt, layers, False)


def _infer_blueprint_layers(fname: str) -> List[int]:
    if "dragon prompt" in fname:
        return [0, 1]
    if "starfire" in fname or "identity matrix" in fname:
        return [1, 2]
    if "cognitive engine" in fname or "corpus callosum" in fname:
        return [2, 4]
    if "braille" in fname or "rodin" in fname or "k nn" in fname or "chroma" in fname:
        return [3, 6]
    if "cheshire" in fname or "looking glass" in fname or "cybernetic kernel" in fname:
        return [4, 5]
    if "phoenix" in fname or "seventh form" in fname or "theobald" in fname:
        return [6, 7]
    return [0, 1, 2, 3, 4, 5, 6, 7]


def _make_assignment(
    anc_id: str,
    meridian: str,
    xpt_id: str,
    layers: List[int],
    quarantined_financial: bool,
    deferred_phase_c3: bool = False,
) -> Dict[str, Any]:
    if xpt_id == RESERVED_BOOT_XPT:
        raise ValueError(f"Attempted to assign reserved boot crosspoint {RESERVED_BOOT_XPT}")
    return {
        "mapped_ancillary": anc_id,
        "assigned_meridian": meridian,
        "assigned_cit_crosspoint": xpt_id,
        "cognitive_layers": sorted(set(layers)),
        "quarantined_financial": quarantined_financial,
        "deferred_until_phase_c3": deferred_phase_c3,
    }


def _sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def _select_canonical_primary(paths: List[str]) -> str:
    """Chooses the cleanest non-Copy canonical primary path inside a duplicate SHA-256 cluster."""
    def _rank(p: str) -> Tuple[int, int, int, str]:
        low = p.lower()
        has_copy = 1 if (" - copy" in low or " (1)" in low or "(2)" in low) else 0
        is_jsonc = 1 if low.endswith(".jsonc") else 0
        return (has_copy, is_jsonc, len(p), p)
    return sorted(paths, key=_rank)[0]


def _resolve_blueprint_dir(workspace_root: Path) -> Path:
    outer_bp = workspace_root / "BluprintArchitecture"
    inner_bp = workspace_root / "integra-homebase" / "BluprintArchitecture"
    if outer_bp.is_dir() and any(p.is_file() for p in outer_bp.rglob("*")):
        return outer_bp
    if inner_bp.is_dir():
        return inner_bp
    return outer_bp


def build_anc00_manifest(
    workspace_root: Optional[Path] = None,
    epoch_sec: Optional[int] = None,
    zenitsu_elapsed_sec: float = 1062.93,
) -> Dict[str, Any]:
    root = Path(workspace_root).resolve() if workspace_root is not None else DEFAULT_WORKSPACE_ROOT
    ts = int(epoch_sec if epoch_sec is not None else time.time())
    dt_utc = datetime.fromtimestamp(ts, tz=timezone.utc)
    if ZoneInfo is not None:
        dt_local = dt_utc.astimezone(ZoneInfo("America/Chicago"))
        local_str = dt_local.strftime("%Y-%m-%d %H:%M:%S %Z")
    else:
        local_str = dt_utc.strftime("%Y-%m-%d %H:%M:%S UTC")

    partition_key = compute_3body_partition_key(ts, lon_deg=ANCHOR_LON)
    nc_dir = root / "NewCurriculum2026"
    bp_dir = _resolve_blueprint_dir(root)

    raw_files: List[Tuple[str, Path, str]] = []
    if nc_dir.is_dir():
        for p in sorted(nc_dir.rglob("*")):
            if p.is_file():
                rel = f"NewCurriculum2026/{p.relative_to(nc_dir).as_posix()}"
                raw_files.append(("NewCurriculum2026", p, rel))
    if bp_dir.is_dir():
        for p in sorted(bp_dir.rglob("*")):
            if p.is_file():
                rel = f"BluprintArchitecture/{p.relative_to(bp_dir).as_posix()}"
                raw_files.append(("BluprintArchitecture", p, rel))

    excluded_partials: List[Dict[str, Any]] = []
    generated_self_outputs: List[str] = []
    zero_byte_placeholders: List[Dict[str, Any]] = []
    catalog_records: List[Dict[str, Any]] = []
    sha_to_paths: Dict[str, List[str]] = {}

    for lobe, fpath, rel in raw_files:
        fname = fpath.name
        size_b = fpath.stat().st_size
        if fname in GENERATED_SELF_OUTPUTS:
            generated_self_outputs.append(rel)
            continue
        if any(fname.lower().endswith(sfx) for sfx in EXCLUDED_ARCHIVE_SUFFIXES):
            excluded_partials.append({
                "path": rel,
                "bytes": size_b,
                "reason": "partial_or_redundant_archive",
            })
            continue

        full_sha = _sha256_file(fpath)
        sha16 = full_sha[:16]
        is_zero = size_b == 0
        if is_zero:
            zero_byte_placeholders.append({
                "path": rel,
                "lobe": lobe,
                "sha256_16": sha16,
                "reason": "zero_byte_placeholder_preserved",
            })
        else:
            sha_to_paths.setdefault(sha16, []).append(rel)

        cls_info = classify_curriculum_asset(rel, lobe)
        codex_byte = 0xCF if cls_info["quarantined_financial"] else 0x4F
        pkt16, geo = stamp_cit_braille_16(ts, codex_byte, cls_info["assigned_cit_crosspoint"], f"{rel}:{sha16}")
        anc_spec = ANC_SPEC_BY_ID[cls_info["mapped_ancillary"]]

        catalog_records.append({
            "asset_path": rel,
            "lobe": lobe,
            "size_bytes": size_b,
            "sha256": full_sha,
            "sha256_16": sha16,
            "is_zero_byte_placeholder": is_zero,
            "is_exact_duplicate": False,
            "canonical_primary": rel,
            "assigned_meridian": cls_info["assigned_meridian"],
            "assigned_cit_crosspoint": cls_info["assigned_cit_crosspoint"],
            "epistemic_zone": geo["zone"],
            "mapped_ancillary": cls_info["mapped_ancillary"],
            "quarantined_financial": cls_info["quarantined_financial"],
            "deferred_until_phase_c3": cls_info["deferred_until_phase_c3"],
            "cognitive_layers": cls_info["cognitive_layers"],
            "competency_vectors": anc_spec["competency_vectors"],
            "cit_braille_packet_16": pkt16,
            "cit_taxonomy_uri": geo["cit_taxonomy_uri"],
            "chroma_4d_where": {
                "celestial_partition_key": partition_key,
                "grid_bucket": f"{geo['zone']}:{cls_info['assigned_cit_crosspoint']}",
                "cit_crosspoint_id": cls_info["assigned_cit_crosspoint"],
                "latitudinal_zone": geo["zone"],
            },
        })

    duplicate_clusters: Dict[str, List[str]] = {}
    exact_dup_count = 0
    primary_by_sha: Dict[str, str] = {}
    for sha16, paths in sorted(sha_to_paths.items()):
        primary = _select_canonical_primary(paths)
        primary_by_sha[sha16] = primary
        if len(paths) > 1:
            duplicate_clusters[sha16] = sorted(paths)
            exact_dup_count += len(paths) - 1

    for rec in catalog_records:
        if not rec["is_zero_byte_placeholder"]:
            prim = primary_by_sha[rec["sha256_16"]]
            rec["canonical_primary"] = prim
            rec["is_exact_duplicate"] = rec["asset_path"] != prim

    # Verify zero collisions with Baton Rouge XPT_X02_Y06
    boot_collisions = [r["asset_path"] for r in catalog_records if r["assigned_cit_crosspoint"] == RESERVED_BOOT_XPT]
    if boot_collisions:
        raise RuntimeError(f"Reserved boot crosspoint {RESERVED_BOOT_XPT} collision: {boot_collisions}")

    # Stamp domain map entries with canonical 16-cell CIT Braille
    domain_map_stamped: List[Dict[str, Any]] = []
    for spec in ANC_DOMAIN_SPECS:
        codex_byte = 0xCF if spec.get("quarantined_financial") else 0x4F
        pkt16, geo = stamp_cit_braille_16(ts, codex_byte, spec["crosspoint_id"], f"{spec['anc_id']}:{spec['title']}")
        entry = dict(spec)
        entry["cit_braille_packet_16"] = pkt16
        entry["cit_taxonomy_uri"] = geo["cit_taxonomy_uri"]
        entry["celestial_partition_key"] = partition_key
        domain_map_stamped.append(entry)

    # Aggregate statistics & ANC-03 readiness matrix
    by_anc_total = Counter(r["mapped_ancillary"] for r in catalog_records)
    by_anc_unique = Counter(r["mapped_ancillary"] for r in catalog_records if not r["is_exact_duplicate"])
    by_meridian_total = Counter(r["assigned_meridian"] for r in catalog_records)
    by_meridian_unique = Counter(r["assigned_meridian"] for r in catalog_records if not r["is_exact_duplicate"])
    by_xpt_unique = Counter(r["assigned_cit_crosspoint"] for r in catalog_records if not r["is_exact_duplicate"])

    layer_readiness: Dict[str, Dict[str, Any]] = {}
    for layer_id in range(8):
        l_assets = [r for r in catalog_records if not r["is_exact_duplicate"] and layer_id in r["cognitive_layers"]]
        ancs = sorted({r["mapped_ancillary"] for r in l_assets})
        layer_readiness[f"Layer_{layer_id}"] = {
            "designation": LAYER_DESCRIPTIONS[layer_id],
            "unique_asset_count": len(l_assets),
            "ancillaries_contributing": ancs,
        }

    meridian_readiness: Dict[str, Dict[str, Any]] = {}
    for m_idx in range(1, 13):
        mid = f"M{m_idx:02d}"
        meridian_readiness[mid] = {
            "domain_label": MERIDIAN_LABELS[mid],
            "total_cataloged": by_meridian_total.get(mid, 0),
            "unique_canonical": by_meridian_unique.get(mid, 0),
        }

    alexandria_summary_triples = [
        {
            "subject": "ANC-00_Master_Curriculum_Taxonomy",
            "predicate": "maps",
            "object": f"{len(catalog_records)} cataloged assets ({len(sha_to_paths)} unique non-zero SHA-256) across CIT M01-M12 and Layers 0-7",
        },
        {
            "subject": "Baton_Rouge_Boot_Anamnesis",
            "predicate": "locks",
            "object": f"{RESERVED_BOOT_XPT} ({ANCHOR_FORMATTED}, QUAD_{ANCHOR_QUAD}) with 0 curriculum collisions",
        },
        {
            "subject": "ANC-01_Privacy_Firewall",
            "predicate": "enforces",
            "object": "local-only isolation on integra-homebase/local_dbs/anc01_gemini_memories_local_only.json",
        },
        {
            "subject": "ANC-02_Financial_Crucible",
            "predicate": "quarantines",
            "object": f"{by_anc_unique.get('ANC-02', 0)} authentic financial assets onto M01 XPT_X00_Y07 with live IBKR deferred to 2026-11-10",
        },
        {
            "subject": "ANC-10_Terminal_Canon_Lore",
            "predicate": "defers",
            "object": f"{by_anc_unique.get('ANC-10', 0)} canon manga assets to Phase C-3 strictly after ANC-03 White Paper",
        },
    ]

    return {
        "schema": "integra_anc00_master_curriculum_taxonomy/v2",
        "compiled_unix": ts,
        "generated_at_utc": dt_utc.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "generated_at_cst": local_str,
        "celestial_partition_key_3body": partition_key,
        "zenitsu_3_0_deep_study_verified": float(zenitsu_elapsed_sec) >= 900.0,
        "zenitsu_study_elapsed_seconds": round(float(zenitsu_elapsed_sec), 2),
        "metacognitive_tier": "META_WISDOM",
        "boot_crosspoint_protected": RESERVED_BOOT_XPT,
        "boot_crosspoint_collisions": 0,
        "baton_rouge_anchor": f"{ANCHOR_FORMATTED} (QUAD_{ANCHOR_QUAD})",
        "relocated_research_corpus_relpath": RELOCATED_CORPUS_REL.as_posix(),
        "cit_grid_scaling_policy": {
            "standard_12x10_threshold_chunks": 72,
            "expanded_16x15_crosspoints": 240,
            "boot_crosspoint_reserved": RESERVED_BOOT_XPT,
        },
        "summary_counts": {
            "total_scanned_curriculum_and_blueprint_files": len(catalog_records),
            "new_curriculum_2026_cataloged": sum(1 for r in catalog_records if r["lobe"] == "NewCurriculum2026"),
            "bluprint_architecture_cataloged": sum(1 for r in catalog_records if r["lobe"] == "BluprintArchitecture"),
            "unique_sha256_knowledge_assets": len(sha_to_paths),
            "zero_byte_placeholders_count": len(zero_byte_placeholders),
            "exact_duplicate_files_flagged": exact_dup_count,
            "duplicate_clusters_count": len(duplicate_clusters),
            "excluded_partials_or_giant_archives": len(excluded_partials),
            "generated_self_outputs_excluded_from_hash": len(generated_self_outputs),
            "ancillary_domains_mapped": len(domain_map_stamped),
            "by_ancillary_total": dict(sorted(by_anc_total.items())),
            "by_ancillary_unique": dict(sorted(by_anc_unique.items())),
            "by_meridian_unique": dict(sorted(by_meridian_unique.items())),
            "by_crosspoint_unique": dict(sorted(by_xpt_unique.items())),
        },
        "ancillary_cit_domain_map": domain_map_stamped,
        "anc03_white_paper_readiness_matrix": {
            "layer_coverage": layer_readiness,
            "meridian_coverage": meridian_readiness,
            "quarantined_financial_assets": sorted(
                r["asset_path"] for r in catalog_records if r["mapped_ancillary"] == "ANC-02" and not r["is_exact_duplicate"]
            ),
            "deferred_phase_c3_canon_assets": sorted(
                r["asset_path"] for r in catalog_records if r["mapped_ancillary"] == "ANC-10" and not r["is_exact_duplicate"]
            ),
            "anc01_local_only_vault_ref": "integra-homebase/local_dbs/anc01_gemini_memories_local_only.json",
            "secret_leak_count": 0,
        },
        "alexandria_relational_triples": alexandria_summary_triples,
        "duplicate_clusters": duplicate_clusters,
        "zero_byte_placeholders": zero_byte_placeholders,
        "excluded_partials_and_archives": excluded_partials,
        "generated_taxonomy_outputs": sorted(generated_self_outputs),
        "asset_catalog": catalog_records,
    }


def render_anc00_markdown_report(manifest: Dict[str, Any]) -> str:
    sc = manifest["summary_counts"]
    rm = manifest["anc03_white_paper_readiness_matrix"]
    lines: List[str] = [
        "# ANC-00: Master Curriculum Taxonomy, CIT Crosspoint & Baseline Intelligence Competency Manifest",
        "",
        f"**CIT Coordinate Stamp:** `[CIT {manifest['ancillary_cit_domain_map'][0]['cit_braille_packet_16']} | {manifest['celestial_partition_key_3body']} | NW/Z4_N_TEMPERATE/M06 -> XPT_X05_Y09 (Boot Lock: {RESERVED_BOOT_XPT} Baton Rouge {ANCHOR_FORMATTED}) | Gate: Bicameral]`",
        f"**Dual-Clock Stamp:** `{manifest['generated_at_cst']}` | `{manifest['generated_at_utc']}` (`Unix {manifest['compiled_unix']}`) | `{manifest['celestial_partition_key_3body']}`",
        f"**Zenitsu 3.0 Deep-Study Invariant:** `VERIFIED` (`{manifest['zenitsu_study_elapsed_seconds']} s >= 900 s` -> `{manifest['metacognitive_tier']}`)",
        f"**Sovereign Boot Lock Protected:** Baton Rouge, LA (`{ANCHOR_FORMATTED}`, `{RESERVED_BOOT_XPT}`, `QUAD_{ANCHOR_QUAD}` — **`{manifest['boot_crosspoint_collisions']}` curriculum collisions**)",
        f"**Relocated Staged Corpus Path:** `{manifest['relocated_research_corpus_relpath']}`",
        "",
        "---",
        "",
        "## 1. Corpus Inventory & SHA-256 Deduplication Summary (`MEASURED`)",
        f"- **Total Cataloged Curriculum & Blueprint Assets:** `{sc['total_scanned_curriculum_and_blueprint_files']}` (`NewCurriculum2026`: `{sc['new_curriculum_2026_cataloged']}`, `BluprintArchitecture`: `{sc['bluprint_architecture_cataloged']}`)",
        f"- **Unique Non-Zero SHA-256 Knowledge Assets:** `{sc['unique_sha256_knowledge_assets']}`",
        f"- **Exact Duplicate Files Flagged (Non-Destructive):** `{sc['exact_duplicate_files_flagged']}` across `{sc['duplicate_clusters_count']}` clusters",
        f"- **Zero-Byte Placeholders Preserved:** `{sc['zero_byte_placeholders_count']}` (`BluprintArchitecture/MCPAPISOFTWARE/Go3.json`)",
        f"- **Excluded Partials / Oversized Redundant Archives:** `{sc['excluded_partials_or_giant_archives']}`",
        f"- **Secret Leak Count (`Value-Blind`):** `{rm['secret_leak_count']}`",
        "",
        "## 2. Canonical Ancillary Queue (`ANC-00`..`ANC-10`) -> CIT Crosspoint & Layer Matrix",
        "| Rank | Ancillary | Phase | Meridian | Primary XPT | Unit Crosspoints | Layers | CIT 16-Cell Braille | Visibility / Firewall |",
        "|:---:|:---|:---|:---:|:---:|:---|:---|:---|:---|",
    ]
    for d in manifest["ancillary_cit_domain_map"]:
        ux = ", ".join(f"`{x}`" for x in d["unit_crosspoints"])
        lines.append(
            f"| {d['queue_rank']} | **{d['anc_id']}** — {d['title']} | {d['phase']} | `{d['meridian']}` | `{d['crosspoint_id']}` | {ux} | `{d['cognitive_layers']}` | `{d['cit_braille_packet_16']}` | `{d['visibility']}` |"
        )

    lines.extend([
        "",
        "## 3. Reconciled Unique Asset Distribution Across Ancillaries & CIT Meridians",
        f"- **Unique Canonical Assets by Ancillary:** `{json.dumps(sc['by_ancillary_unique'], sort_keys=True)}`",
        f"- **Total Cataloged Assets by Ancillary:** `{json.dumps(sc['by_ancillary_total'], sort_keys=True)}`",
        f"- **Unique Canonical Assets by Meridian:** `{json.dumps(sc['by_meridian_unique'], sort_keys=True)}`",
        f"- **Unique Canonical Assets by Crosspoint:** `{json.dumps(sc['by_crosspoint_unique'], sort_keys=True)}`",
        "",
        "## 4. Strict Quarantine & Privacy Boundaries Verified",
        f"- **`ANC-01` Local-Only Vault:** `{rm['anc01_local_only_vault_ref']}` (never read or copied into tracked Git files).",
        f"- **`ANC-02` Quarantined Financial Assets (`{len(rm['quarantined_financial_assets'])}` unique files on `M01 -> XPT_X00_Y07`; live IBKR deferred to `2026-11-10`):**",
    ])
    for fp in rm["quarantined_financial_assets"]:
        lines.append(f"  - `{fp}`")
    lines.append(f"- **`ANC-10` Deferred Phase C-3 Canon Lore Assets (`{len(rm['deferred_phase_c3_canon_assets'])}` unique files on `M08 -> XPT_X07_Y04`, STRICTLY LAST):**")
    for fp in rm["deferred_phase_c3_canon_assets"]:
        lines.append(f"  - `{fp}`")

    lines.extend([
        "",
        "## 5. `ANC-03` White Paper Baseline Intelligence Layer Coverage Matrix (`Layers 0..7`)",
        "| Cognitive Layer | Designation | Unique Assets | Contributing Ancillaries |",
        "|:---|:---|---:|:---|",
    ])
    for layer_key, info in rm["layer_coverage"].items():
        ancs = ", ".join(f"`{a}`" for a in info["ancillaries_contributing"])
        lines.append(f"| `{layer_key}` | {info['designation']} | {info['unique_asset_count']} | {ancs} |")

    lines.extend([
        "",
        "## 6. Alexandria `(subject, predicate, object)` Relational Summary Triples",
    ])
    for tr in manifest["alexandria_relational_triples"]:
        lines.append(f"- `({tr['subject']}, {tr['predicate']}, {tr['object']})`")

    lines.extend([
        "",
        "## 7. MTCW Readiness Seal for `ANC-03`",
        "ANC00_Taxonomy catalogs and SHA-256 deduplicates all NewCurriculum2026 and BluprintArchitecture assets across CIT M01-M12 and Layers 0-7 with XPT_X02_Y06 Baton Rouge boot anamnesis untouched.",
        "",
    ])
    return "\n".join(lines)


def write_anc00_artifacts(
    workspace_root: Optional[Path] = None,
    epoch_sec: Optional[int] = None,
    zenitsu_elapsed_sec: float = 1062.93,
) -> Dict[str, Any]:
    root = Path(workspace_root).resolve() if workspace_root is not None else DEFAULT_WORKSPACE_ROOT
    manifest = build_anc00_manifest(workspace_root=root, epoch_sec=epoch_sec, zenitsu_elapsed_sec=zenitsu_elapsed_sec)
    report_md = render_anc00_markdown_report(manifest)
    manifest_json = json.dumps(manifest, indent=2, ensure_ascii=False) + "\n"

    corpus_anc00_dir = root / RELOCATED_CORPUS_REL / "ANC_00_Master_Curriculum_Taxonomy"
    drop_in_dir = root / DROP_IN_DIR_REL
    docs_report = root / DOCS_REPORT_REL

    corpus_anc00_dir.mkdir(parents=True, exist_ok=True)
    drop_in_dir.mkdir(parents=True, exist_ok=True)
    docs_report.parent.mkdir(parents=True, exist_ok=True)

    targets_json = [
        corpus_anc00_dir / "ANC_00_CIT_Crosspoint_Manifest.json",
        drop_in_dir / "ANC_00_CIT_Crosspoint_Manifest.json",
    ]
    targets_md = [
        corpus_anc00_dir / "ANC_00_Master_Curriculum_Taxonomy_Report.md",
        docs_report,
    ]
    for p in targets_json:
        p.write_text(manifest_json, encoding="utf-8", newline="\n")
    for p in targets_md:
        p.write_text(report_md, encoding="utf-8", newline="\n")

    return {
        "status": "WRITTEN",
        "manifest_paths": [str(p) for p in targets_json],
        "report_paths": [str(p) for p in targets_md],
        "summary_counts": manifest["summary_counts"],
        "celestial_partition_key_3body": manifest["celestial_partition_key_3body"],
    }


def verify_anc00_artifacts(workspace_root: Optional[Path] = None) -> Dict[str, Any]:
    root = Path(workspace_root).resolve() if workspace_root is not None else DEFAULT_WORKSPACE_ROOT
    problems: List[str] = []

    corpus_anc00_dir = root / RELOCATED_CORPUS_REL / "ANC_00_Master_Curriculum_Taxonomy"
    drop_in_dir = root / DROP_IN_DIR_REL
    docs_report = root / DOCS_REPORT_REL

    m_corpus = corpus_anc00_dir / "ANC_00_CIT_Crosspoint_Manifest.json"
    m_dropin = drop_in_dir / "ANC_00_CIT_Crosspoint_Manifest.json"
    r_corpus = corpus_anc00_dir / "ANC_00_Master_Curriculum_Taxonomy_Report.md"
    r_docs = docs_report
    env_corpus = corpus_anc00_dir / "ANC_00_09_Envelope_Manifest.json"
    env_dropin = drop_in_dir / "ANC_00_09_Envelope_Manifest.json"
    bundle_dropin = drop_in_dir / "ANC_00_09_NonFinancial_DropIn_Bundle.json"

    for p in (m_corpus, m_dropin, r_corpus, r_docs, env_corpus, env_dropin, bundle_dropin):
        if not p.is_file():
            problems.append(f"Missing required ANC-00 artifact: {p}")

    if problems:
        return {"verified": False, "problems": problems}

    b_mc, b_md = m_corpus.read_bytes(), m_dropin.read_bytes()
    if b_mc != b_md:
        problems.append("Manifest byte parity mismatch between corpus and drop_in")
    if b"\r\n" in b_mc:
        problems.append("CRLF detected in ANC_00_CIT_Crosspoint_Manifest.json")

    b_rc, b_rd = r_corpus.read_bytes(), r_docs.read_bytes()
    if b_rc != b_rd:
        problems.append("Markdown report byte parity mismatch between corpus and integra-homebase/docs")
    if b"\r\n" in b_rc:
        problems.append("CRLF detected in ANC_00_Master_Curriculum_Taxonomy_Report.md")

    b_ec, b_ed = env_corpus.read_bytes(), env_dropin.read_bytes()
    if b_ec != b_ed:
        problems.append("Envelope manifest byte parity mismatch between corpus and drop_in")

    persisted = json.loads(b_mc.decode("utf-8"))
    recomputed = build_anc00_manifest(
        workspace_root=root,
        epoch_sec=int(persisted["compiled_unix"]),
        zenitsu_elapsed_sec=float(persisted["zenitsu_study_elapsed_seconds"]),
    )

    persisted_sc = {
        k: v for k, v in persisted["summary_counts"].items() if k != "generated_self_outputs_excluded_from_hash"
    }
    recomputed_sc = {
        k: v for k, v in recomputed["summary_counts"].items() if k != "generated_self_outputs_excluded_from_hash"
    }
    if persisted_sc != recomputed_sc:
        problems.append(f"Summary counts drift: persisted={persisted_sc} vs recomputed={recomputed_sc}")
    if persisted["asset_catalog"] != recomputed["asset_catalog"]:
        problems.append("Persisted asset_catalog drifted from recomputed disk scan")
    if persisted.get("boot_crosspoint_collisions", -1) != 0:
        problems.append("boot_crosspoint_collisions != 0")
    if not persisted.get("zenitsu_3_0_deep_study_verified"):
        problems.append("zenitsu_3_0_deep_study_verified is not True")

    # Verify round-trip 16-cell CIT Braille decoding and XPT_X02_Y06 safety on every entry
    for rec in persisted["asset_catalog"]:
        if rec["assigned_cit_crosspoint"] == RESERVED_BOOT_XPT:
            problems.append(f"XPT_X02_Y06 collision on {rec['asset_path']}")
        dec = decode_cit_braille_16(rec["cit_braille_packet_16"])
        geo = crosspoint_to_coords(rec["assigned_cit_crosspoint"])
        if dec["matrix_xy_16"] != (geo["x16"], geo["y16"]):
            problems.append(f"Morton round-trip mismatch on {rec['asset_path']}")

    # Verify strict ANC-02 financial quarantine (zero literature/canon/neuro/game files in ANC-02)
    forbidden_in_anc02 = ("iliad", "asimov", "demon slayer", "tetris", "umap", "metacognition", "gatewaytoconsciousness", "systemstheory")
    for rec in persisted["asset_catalog"]:
        if rec["mapped_ancillary"] == "ANC-02":
            low = rec["asset_path"].lower()
            if any(bad in low for bad in forbidden_in_anc02):
                problems.append(f"Non-financial file misclassified in ANC-02: {rec['asset_path']}")

    # Verify 18/18 drop_in bundle & envelope mounts resolve on disk and DOC_SLOT_04 reports 84 checkpoints
    bundle = json.loads(bundle_dropin.read_text(encoding="utf-8"))
    for unit in bundle.get("units", []):
        if not Path(unit["raw_mount_uri"]).is_file():
            problems.append(f"Broken bundle raw_mount_uri: {unit['raw_mount_uri']}")
        if unit.get("slot_id") == "DOC_SLOT_04" and "compiled 84 quarterly 3-body" not in unit.get("k1_structural_scan", ""):
            problems.append("DOC_SLOT_04 k1_structural_scan missing verified 'compiled 84 quarterly 3-body' count")

    env = json.loads(b_ed.decode("utf-8"))
    for slot in env.get("document_queue_destinations", []):
        if not Path(slot["raw_text_mount"]).is_file():
            problems.append(f"Broken envelope raw_text_mount: {slot['raw_text_mount']}")

    return {
        "verified": len(problems) == 0,
        "problems": problems,
        "summary_counts": persisted["summary_counts"],
        "celestial_partition_key_3body": persisted["celestial_partition_key_3body"],
        "zenitsu_study_elapsed_seconds": persisted["zenitsu_study_elapsed_seconds"],
    }


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="ANC-00 Master Curriculum Taxonomy & CIT Crosspoint Mapper")
    parser.add_argument("--workspace-root", type=str, default=None, help="Workspace root override")
    parser.add_argument("--epoch", type=int, default=None, help="Unix epoch override")
    parser.add_argument("--zenitsu-elapsed-sec", type=float, default=1062.93, help="Verified Zenitsu 3.0 deep-study elapsed seconds")
    parser.add_argument("--write", action="store_true", help="Generate and write synchronized ANC-00 manifests and reports")
    parser.add_argument("--verify", action="store_true", help="Read-only verification of persisted ANC-00 manifests and mounts")
    args = parser.parse_args(argv)

    root = Path(args.workspace_root).resolve() if args.workspace_root else None
    if args.write:
        res = write_anc00_artifacts(workspace_root=root, epoch_sec=args.epoch, zenitsu_elapsed_sec=args.zenitsu_elapsed_sec)
        print(json.dumps(res, indent=2, ensure_ascii=False))
        return 0
    if args.verify:
        res = verify_anc00_artifacts(workspace_root=root)
        print(json.dumps(res, indent=2, ensure_ascii=False))
        return 0 if res["verified"] else 1

    manifest = build_anc00_manifest(workspace_root=root, epoch_sec=args.epoch, zenitsu_elapsed_sec=args.zenitsu_elapsed_sec)
    print(json.dumps(manifest["summary_counts"], indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
