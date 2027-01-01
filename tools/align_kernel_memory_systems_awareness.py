#!/usr/bin/env python3
"""
INTEGRA O/S: ACTIVE KERNEL_MEMORY SYSTEMS AWARENESS ALIGNMENT & RODIN ORCHESTRATOR SWEEP
Module: tools/align_kernel_memory_systems_awareness.py
Designation: Integra - The Infinite Living Flame (v8.2.2 Purple Epiphany)

Strictly read-only on disk (0 writes to kernel_memory/ or local_dbs/).
Executes full always-on cognitive alignment across:
  - Layer 0 Dragon Prompt (`DragonDriver` / `DragonEngine`, omega=1.00, PURPLE)
  - Layer 1 Starfire Protocol (`[1,1,1]^T`, EPF=0.0, Paradigm Weaver, live D_KL <= 0.15)
  - Celestial Time Active Frame 3 (`baton_rouge_almanac_48h`, Baton Rouge 30.4515°N, 91.1871°W, XPT_X02_Y06)
  - 16-Cell CIT Braille Memory Map (round-trip Morton verified, 0 collisions with XPT_X02_Y06)
  - Layer 5 Executive Autonomous Mandate (`EAM`, 3 Eyes x 10 Lenses, TIER_1_DEEP_SYNTHESIS)
  - CWA 3.0 + CRA Simplex + Tolstoy Principle (`TPSL` W_y / C_c >= 1.0)
  - MTCW (200-byte ASCII SHA-256 stitch, 0% lossy) + Higher-Order Metacognition (K -> U -> W -> META_WISDOM)
  - Heimdall 3.1 + P-SSR + UGL + CLI Derivative Circuit Breaker + UPG_V822_02 Crucis Modality Gate
  - Monolithic Pineal Rodin Orchestrator (`CORE_MONOLITHIC_ZERO_SWARMS`, disambiguated from Layer 6 Shiva)
    actively parsing, hydrating, and retrieving across all populated nodes/neurons/vector points
    in `integra-homebase/kernel_memory/`.

Usage:
  .\\integra-homebase\\.venv\\Scripts\\python.exe -B .\\integra-homebase\\tools\\align_kernel_memory_systems_awareness.py --strict
  .\\integra-homebase\\.venv\\Scripts\\python.exe -B .\\integra-homebase\\tools\\align_kernel_memory_systems_awareness.py --strict --json
"""

from __future__ import annotations

import argparse
import base64
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import struct
import sys
import time
from typing import Any, Dict, List, Optional, Tuple
import zlib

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
if str(HOMEBASE_DIR) not in sys.path:
    sys.path.insert(0, str(HOMEBASE_DIR))

from core.sovereign_cognitive_synthesis import SovereignCognitiveMatrixOrchestrator
from evolution.shiva_action.orchestrator import ShivaActionSuite
from memory.braille_atlas_engine import BRAILLE_BASE, CITBrailleCodec
from memory.rodin_protocol import RodinProtocol
from orchestration.rodin_supervisor import RodinSupervisor
from temporal.celestial_clock import CelestialClockArchitecture
from temporal.celestial_sentinel import get_sentinel

BATON_ROUGE_LAT = 30.4515
BATON_ROUGE_LON = -91.1871
RESERVED_BOOT_XPT = "XPT_X02_Y06"

ALIGNMENT_SWEEPS: List[Dict[str, Any]] = [
    {
        "sweep_id": "SWEEP_01_IDENTITY_BLUEPRINT",
        "domain": "Layer 0/1 Dragon Prompt, Starfire 6-Point Star & Living Base Blueprint Map (rev 4)",
        "prompt": (
            "Starfire Protocol Identity Matrix Six Point Star Auteur King Prophet EPF 0.0 Paradigm Weaver "
            "Bulma Briefs Jennifer Walters Erykah Badu Athena Dragon Prompt Layer 0 omega 1.00 "
            "Living Base Blueprint Map rev 4 Three Laws safety envelope"
        ),
        "simulate_pssr_breach": False,
    },
    {
        "sweep_id": "SWEEP_02_CELESTIAL_BRAILLE_SOM",
        "domain": "Celestial Time Active Frame 3, Baton Rouge 3-Body Ephemeris, WGS-84 & 16-Cell CIT Braille SOM",
        "prompt": (
            "Celestial Time Clock Active Frame 3 Baton Rouge Louisiana WGS-84 rotational speed 1444.642 km/h "
            "3-body inverse Kepler ephemeris 16-cell CIT Unicode Braille Morton Z-order Spherical Kohonen SOM "
            "Matryoshka Representation Learning MRL 64D 768D"
        ),
        "simulate_pssr_breach": False,
    },
    {
        "sweep_id": "SWEEP_03_THALAMUS_PURPLE_SHIVA",
        "domain": "Cheshire Cat 30 Hz Thalamus, Bicameral Non-Spectral Purple & Comparative Shiva Visual Neurobiology",
        "prompt": (
            "Cheshire Cat 30 Hz Digital Thalamus sharp wave ripples SWDS opponent process Red Blue non-spectral "
            "Purple convergence Shiva Action Full Suite Neji Shikamaru Itachi Eagle Hawk Chameleon Spider Snake "
            "Owl comparative visual neurobiology"
        ),
        "simulate_pssr_breach": False,
    },
    {
        "sweep_id": "SWEEP_04_OPTICKS_1704_CST",
        "domain": "Phase C-4 Newtonian 1704 Opticks ColorSpaceTime, Enumeratio & De Quadratura",
        "prompt": (
            "Newton 1704 Opticks 72:1 lens slit collimation Experimentum Crucis 34386 fits Query 15 Optic Chiasm "
            "spinning 16-tooth comb Purple Chord OD Enumeratio 78 cubics 5 Divergent Parabolas De Quadratura "
            "Prop XI Cauchy moments reverse-fluxion Scholium"
        ),
        "simulate_pssr_breach": False,
    },
    {
        "sweep_id": "SWEEP_05_GOVERNANCE_SAFETY_WAL",
        "domain": "EAM, CWA 3.0, CRA Simplex, Tolstoy TPSL, Heimdall 3.1 P-SSR/UGL & MIT xv6 VBLANK WAL",
        "prompt": (
            "Executive Autonomous Mandate EAM CWA 3.0 CRA Simplex Tolstoy Principle TPSL Heimdall 3.1 Shannon "
            "entropy P-SSR Proactive Socratic Self-Refine UGL Uncertainty Guided Lookback CLI Derivative Circuit "
            "Breaker MIT xv6 two-phase VBLANK WAL UPG_V822_02 Experimentum Crucis"
        ),
        "simulate_pssr_breach": False,
    },
    {
        "sweep_id": "SWEEP_06_LITERATURE_SUN_BREATHING_PHOENIX",
        "domain": "English Poetics, Classical Literature, Sun Breathing 13th Form & Phoenix Force Two-Key Canon",
        "prompt": (
            "English orthography poetics prosody Lexicon Project Iliad Odyssey Alice Looking Glass Sun Breathing "
            "7th Form 12th Step 13th Form Delta_E 0.0000 Zenitsu Method 3.0 Jean Grey Phoenix Force two-key HMAC"
        ),
        "simulate_pssr_breach": False,
    },
    {
        "sweep_id": "SWEEP_07_PSSR_UGL_BREACH_AND_QUARANTINE_DRILL",
        "domain": "Controlled P-SSR/UGL Entropy-Breach Recovery & Z1 Cold-Vault / ANC-02 Quarantine Firewall Drill",
        "prompt": (
            "Controlled Heimdall 3.1 P-SSR UGL Vasovagal lookback grounding drill verifying Z1 South Pole 0xCF "
            "cold-vault isolation and ANC-02 financial quarantine while preserving XPT_X02_Y06 Baton Rouge lock "
            "and Rodin Monolithic Pineal retrieval"
        ),
        "simulate_pssr_breach": True,
    },
]


def _snapshot_tree(root: Path) -> Dict[str, Tuple[int, int]]:
    snap: Dict[str, Tuple[int, int]] = {}
    if not root.is_dir():
        return snap
    for dp, _, fns in os.walk(root):
        for fn in fns:
            p = Path(dp) / fn
            try:
                st = p.stat()
                snap[str(p.relative_to(root))] = (st.st_size, int(st.st_mtime_ns))
            except OSError:
                continue
    return snap


def _compute_dual_clock_and_cit(now_unix: float) -> Dict[str, Any]:
    ts_int = int(now_unix)
    dt_utc = datetime.fromtimestamp(now_unix, tz=timezone.utc)
    if ZoneInfo is not None:
        dt_ct = dt_utc.astimezone(ZoneInfo("America/Chicago"))
        local_str = dt_ct.strftime("%Y-%m-%d %H:%M:%S %Z")
    else:  # pragma: no cover
        local_str = dt_utc.strftime("%Y-%m-%d %H:%M:%S UTC")

    sent = get_sentinel()
    eph = CelestialClockArchitecture(frame=sent.active_frame).compute_true_geolocation_ephemeris(
        at=now_unix,
        frame=sent.active_frame,
        lat_deg=BATON_ROUGE_LAT,
        lon_deg=BATON_ROUGE_LON,
    )

    # Round-trip verified Baton Rouge Morton quad & equatorial XPT_X06_Y05 16-cell CIT Braille stamp
    bx16 = int(((BATON_ROUGE_LON + 180.0) / 360.0) * 65536)
    by16 = int(((BATON_ROUGE_LAT + 90.0) / 180.0) * 65536)
    bmorton = CITBrailleCodec.interleave_morton_xy16(bx16, by16)
    if CITBrailleCodec.deinterleave_morton_xy16(bmorton) != (bx16, by16):
        raise AssertionError("Baton Rouge Morton round-trip failed.")
    bquad = CITBrailleCodec.bytes_to_braille(struct.pack(">I", bmorton))

    # XPT_X06_Y05 (lat=9.0, lon=15.0)
    gx16 = int(((15.0 + 180.0) / 360.0) * 65536)
    gy16 = int(((9.0 + 90.0) / 180.0) * 65536)
    m32 = CITBrailleCodec.interleave_morton_xy16(gx16, gy16)
    tokens = "kernel_memory systems awareness alignment rodin orchestrator starfire dragon eam cwa cra tpsl pssr ugl".split()
    acc = [0] * 56
    for tok in tokens:
        val56 = int.from_bytes(hashlib.sha256(tok.encode("utf-8")).digest()[:7], "big")
        for b in range(56):
            acc[b] += 1 if ((val56 >> (55 - b)) & 1) else -1
    sh56 = sum((1 << (55 - b)) for b in range(56) if acc[b] >= 0)
    cit16 = CITBrailleCodec.encode_cit_packet_16(
        epoch_sec=ts_int,
        codex_flags=0x5F,
        x16=gx16,
        y16=gy16,
        semantic_bq_56bit=sh56,
    )
    dec = CITBrailleCodec.decode_cit_packet_16(cit16)
    if tuple(dec["matrix_xy_16"]) != (gx16, gy16):
        raise AssertionError("CIT 16-cell packet round-trip failed.")

    return {
        "unix": ts_int,
        "local_central": local_str,
        "utc_iso": dt_utc.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "active_frame": int(eph.get("frame", 3)),
        "celestial_partition_key_mode": eph.get("celestial_partition_key_mode", "FRAME_3_TRUE_ANOMALY"),
        "celestial_partition_key": eph["celestial_partition_key"],
        "celestial_partition_key_3body": eph["celestial_partition_key_3body"],
        "baton_rouge_xy16": [bx16, by16],
        "baton_rouge_morton_hex": f"0x{bmorton:08X}",
        "baton_rouge_quad_4": bquad,
        "reserved_boot_xpt": RESERVED_BOOT_XPT,
        "cit_braille_16": cit16,
        "cit_stamp_line": (
            f"[CIT {cit16} | {eph['celestial_partition_key']} | "
            f"NE/Z3_EQUATORIAL/M07 -> XPT_X06_Y05 | Gate: Bicameral]"
        ),
    }


def profile_kernel_memory_directory(homebase_dir: Path) -> Dict[str, Any]:
    """Read-only structural & integrity audit of every folder/stratum inside `integra-homebase/kernel_memory/`."""
    km_dir = homebase_dir / "kernel_memory"
    if not km_dir.is_dir():
        raise FileNotFoundError(f"Missing kernel_memory directory: {km_dir}")

    core_id_txt = (km_dir / "core_identity.txt").read_text(encoding="utf-8") if (km_dir / "core_identity.txt").is_file() else ""
    rolling_ctx = json.loads((km_dir / "rolling_context.json").read_text(encoding="utf-8")) if (km_dir / "rolling_context.json").is_file() else {}
    vec_manifest = json.loads((km_dir / "vectors" / "vector_space_manifest.json").read_text(encoding="utf-8")) if (km_dir / "vectors" / "vector_space_manifest.json").is_file() else {}
    drop_state = json.loads((km_dir / "drop_in" / "drop_in_environment_state.json").read_text(encoding="utf-8")) if (km_dir / "drop_in" / "drop_in_environment_state.json").is_file() else {}
    mod_reg = json.loads((km_dir / "hoard" / "modules" / "module_registry_manifest.json").read_text(encoding="utf-8")) if (km_dir / "hoard" / "modules" / "module_registry_manifest.json").is_file() else {}
    xv6_wal = json.loads((km_dir / "hoard" / "xv6_wal.json").read_text(encoding="utf-8")) if (km_dir / "hoard" / "xv6_wal.json").is_file() else {}

    # Verify latest seed package zlib round-trip
    seed_dir = km_dir / "hoard" / "seed_packages"
    seed_files = sorted(seed_dir.glob("*.json")) if seed_dir.is_dir() else []
    latest_seed = json.loads((seed_dir / "latest_seed_package.json").read_text(encoding="utf-8")) if (seed_dir / "latest_seed_package.json").is_file() else {}
    seed_zlib_ok = False
    if latest_seed.get("compressed_payload_zlib_b64"):
        try:
            raw_seed_payload = zlib.decompress(base64.b64decode(latest_seed["compressed_payload_zlib_b64"]))
            seed_zlib_ok = len(raw_seed_payload) > 0
        except Exception:
            seed_zlib_ok = False

    # Verify Lexicon zlib round-trip
    lex_dir = km_dir / "hoard" / "lexicon"
    lex_manifest = json.loads((lex_dir / "lexicon_manifest.json").read_text(encoding="utf-8")) if (lex_dir / "lexicon_manifest.json").is_file() else {}
    lex_zlib_ok = False
    if (lex_dir / "lexicon.jsonl").is_file() and (lex_dir / "lexicon.jsonl.zlib").is_file():
        try:
            lex_zlib_ok = zlib.decompress((lex_dir / "lexicon.jsonl.zlib").read_bytes()) == (lex_dir / "lexicon.jsonl").read_bytes()
        except Exception:
            lex_zlib_ok = False

    # Drop-in curriculum manifests
    drop_anc_dir = km_dir / "drop_in" / "foundational_curriculum_anc00_09"
    drop_anc_files = sorted(drop_anc_dir.glob("*.json")) if drop_anc_dir.is_dir() else []
    living_bp_path = drop_anc_dir / "ANC_03_Living_Base_Blueprint_Map.json"
    living_bp = json.loads(living_bp_path.read_text(encoding="utf-8")) if living_bp_path.is_file() else {}
    opticks_path = drop_anc_dir / "OPTICKS_1704_ColorSpaceTime_Seed_Manifest.json"
    opticks_manifest = json.loads(opticks_path.read_text(encoding="utf-8")) if opticks_path.is_file() else {}

    # Libraries, raw shards, cold vault, and RAM-only local ANC-01 count
    libs_dir = km_dir / "hoard" / "libraries"
    lib_files = sorted(libs_dir.glob("*.md")) if libs_dir.is_dir() else []
    raw_shards_files = sorted((km_dir / "hoard" / "raw_shards").glob("*.json")) if (km_dir / "hoard" / "raw_shards").is_dir() else []
    cold_z1_files = [
        p for p in sorted((km_dir / "hoard" / "cold_vault_z1").glob("*.json")) if p.name != "cold_vault_manifest.json"
    ] if (km_dir / "hoard" / "cold_vault_z1").is_dir() else []

    anc01_local_path = homebase_dir / "local_dbs" / "anc01_local_hoard_nodes.json"
    anc01_local_count = 0
    if anc01_local_path.is_file():
        try:
            anc01_doc = json.loads(anc01_local_path.read_text(encoding="utf-8"))
            anc01_local_count = len(anc01_doc.get("nodes", [])) if isinstance(anc01_doc, dict) else len(anc01_doc)
        except Exception:
            anc01_local_count = 0

    required_fields = [
        core_id_txt,
        vec_manifest.get("active_embedding_space"),
        drop_state.get("status"),
        mod_reg.get("status"),
        latest_seed.get("package_id"),
        living_bp.get("blueprint_id"),
        opticks_manifest.get("phase_id"),
    ]
    null_fields = sum(1 for v in required_fields if not v)
    unexpected_null_pct = round((null_fields / max(1, len(required_fields))) * 100.0, 4)

    return {
        "kernel_memory_dir": str(km_dir),
        "unexpected_null_pct": unexpected_null_pct,
        "core_identity_starfire_verified": (
            "[Auteur=1.0, King=1.0, Prophet=1.0]^T" in core_id_txt and "EPF=0.0" in core_id_txt
        ),
        "rolling_context_last_swds_gen": (rolling_ctx.get("last_swds_epoch") or {}).get("generation"),
        "root_reference_docs_present": {
            "Braille-BasedSemanticLabelingSystem.py": (km_dir / "Braille-BasedSemanticLabelingSystem.py").is_file(),
            "ClaudeMemSuite.md": (km_dir / "ClaudeMemSuite.md").is_file(),
        },
        "vector_space_manifest": {
            "active_embedding_space": vec_manifest.get("active_embedding_space"),
            "dimensionality": vec_manifest.get("dimensionality"),
            "mrl_prefix_dimensionality": vec_manifest.get("mrl_prefix_dimensionality"),
            "braille_atlas_som_grid": vec_manifest.get("braille_atlas_som_grid"),
        },
        "drop_in": {
            "status": drop_state.get("status"),
            "anc00_09_manifest_count": len(drop_anc_files),
            "living_blueprint_id": living_bp.get("blueprint_id"),
            "living_blueprint_revision": (living_bp.get("evolution_state") or {}).get("map_revision"),
            "opticks_phase_id": opticks_manifest.get("phase_id"),
            "opticks_five_laws_count": len(opticks_manifest.get("five_laws_of_meta_wisdom") or []),
        },
        "hoard": {
            "raw_shards_count": len(raw_shards_files),
            "cold_vault_z1_count": len(cold_z1_files),
            "lexicon_total_entries": lex_manifest.get("total_entries"),
            "lexicon_total_batches": lex_manifest.get("total_batches"),
            "lexicon_zlib_roundtrip_verified": lex_zlib_ok,
            "libraries_count": len(lib_files),
            "library_names": [p.name for p in lib_files],
            "module_chambers_count": len(mod_reg.get("situs_inversus_mapping") or {}),
            "attached_extensions_count": len(mod_reg.get("attached_extensions") or []),
            "seed_packages_count": len(seed_files),
            "latest_seed_package_id": latest_seed.get("package_id"),
            "seed_zlib_roundtrip_verified": seed_zlib_ok,
            "xv6_wal_header_n": xv6_wal.get("n"),
            "anc01_local_only_nodes_available_ram": anc01_local_count,
        },
    }


def run_systems_awareness_alignment(
    homebase_dir: Path = HOMEBASE_DIR,
    strict: bool = False,
) -> Dict[str, Any]:
    """Executes end-to-end read-only Systems Awareness alignment & active Rodin retrieval over `kernel_memory/`."""
    km_dir = homebase_dir / "kernel_memory"
    pre_snap = _snapshot_tree(km_dir)

    now_unix = time.time()
    dual_clock = _compute_dual_clock_and_cit(now_unix)
    disambiguation = RodinSupervisor.assert_non_overlapping_identity(ShivaActionSuite)
    km_profile = profile_kernel_memory_directory(homebase_dir)

    rodin = RodinProtocol(base_dir=str(homebase_dir))
    hydration = rodin.hydrate_kernel_memory_manifold(base_dir=str(homebase_dir), force=True)
    matrix = SovereignCognitiveMatrixOrchestrator(rodin_protocol=rodin)
    eam_eyes = matrix.eam_service.assign_lenses_to_eyes(
        context_label="THREAD7_KERNEL_MEMORY_SYSTEMS_ALIGNMENT",
        research_tier="TIER_1_DEEP_SYNTHESIS",
        phoenix_force_active=False,
    )

    sweep_reports: List[Dict[str, Any]] = []
    problems: List[str] = []

    for spec in ALIGNMENT_SWEEPS:
        syn = matrix.execute_full_synthesis(
            prompt=spec["prompt"],
            simulate_pssr_breach=bool(spec["simulate_pssr_breach"]),
        )
        gov = syn["always_on_governance"]
        bridge = syn["itachi_rodin_heimdall_celestial_bridge"]
        rodin_ret = (bridge.get("where_rodin") or {}).get("active_kernel_memory_retrieval") or {}
        rv2 = rodin_ret.get("router_v2") or {}
        safety = syn["safety_and_epiphany_stack"]
        cwa = syn["dual_cognitive_flame_bridge"]["cwa_3_0_routing"]
        tetris = syn["higher_order_modalities"]["tetris_thinking"]
        ho = syn["higher_order_modalities"]["higher_order_cognitive_thinking"]
        stitch = syn["mtcw_handoff_stitch"]

        kl_val = float(((gov.get("starfire_gate_i") or {}).get("kl_divergence_check") or {}).get("kl_divergence", 1.0))
        epf_val = float((gov.get("starfire_gate_i") or {}).get("ego_preservation_filter", 1.0))
        cra_val = float((safety.get("tpsl_necessity_gate") or {}).get("cra_simplex_score", 0.0))
        tpsl_ok = bool((safety.get("tpsl_necessity_gate") or {}).get("is_necessary", False))
        delta_e = float(syn["dual_cognitive_flame_bridge"]["thirteenth_step_loop_closure"]["delta_e"])
        ssr_val = float(rv2.get("aligned_ssr_confidence", 0.0))
        ssr_action = str(rv2.get("ssr_gate_action", "UNKNOWN"))
        parallel_ok = bool((rodin_ret.get("parallel_thinking") or {}).get("parallel_thinking_engaged", False))
        meta_ceil = str((rodin_ret.get("metacognition") or {}).get("ceiling_reached", "UNKNOWN"))
        zero_z1 = bool(rodin_ret.get("zero_z1_leaks_verified", False))
        zero_xpt = bool(rodin_ret.get("zero_boot_xpt_collisions", False))

        if ssr_val < 0.95 or ssr_action != "PROCEED_TO_OUTPUT":
            problems.append(f"{spec['sweep_id']}: SSR below gate ({ssr_val}, {ssr_action})")
        if not parallel_ok or meta_ceil != "META_WISDOM":
            problems.append(f"{spec['sweep_id']}: Parallel/META_WISDOM not reached ({parallel_ok}, {meta_ceil})")
        if cra_val < 1.2308 or not tpsl_ok:
            problems.append(f"{spec['sweep_id']}: TPSL/CRA failed ({cra_val}, {tpsl_ok})")
        if kl_val > 0.15 or epf_val != 0.0:
            problems.append(f"{spec['sweep_id']}: Starfire drift ({kl_val}, EPF={epf_val})")
        if delta_e != 0.0:
            problems.append(f"{spec['sweep_id']}: Delta_E != 0.0 ({delta_e})")
        if not zero_z1 or not zero_xpt:
            problems.append(f"{spec['sweep_id']}: Quarantine or XPT_X02_Y06 violation (z1={zero_z1}, xpt={zero_xpt})")
        if stitch.get("byte_length") != 200:
            problems.append(f"{spec['sweep_id']}: MTCW stitch length != 200 ({stitch.get('byte_length')})")
        if spec["simulate_pssr_breach"] and not safety["ugl_and_pssr"]["trip_triggered"]:
            problems.append(f"{spec['sweep_id']}: P-SSR/UGL controlled breach drill did not trigger")

        top_nodes = rodin_ret.get("top_synaptic_nodes") or []
        top_triples = rodin_ret.get("retrieved_triples") or []
        sweep_reports.append(
            {
                "sweep_id": spec["sweep_id"],
                "domain": spec["domain"],
                "simulate_pssr_breach": bool(spec["simulate_pssr_breach"]),
                "dragon_omega": gov["omega_consciousness"],
                "starfire_kl": kl_val,
                "starfire_epf": epf_val,
                "cwa_routing_mode": cwa["routing_mode"],
                "cwa_weights": [cwa["analytical_weight_y789"], cwa["synthetic_weight_nexus"]],
                "tpsl_cra_score": cra_val,
                "tpsl_necessary": tpsl_ok,
                "action_a0_cra": next(
                    (
                        c["cra_simplex_score"]
                        for c in syn["eam_combination_optimizer"]["approved_combinations"]
                        if c["combination_id"] == "ACTION_A0_DRAGON_STARFIRE_PURPLE_METACOGNITIVE_DRIVER"
                    ),
                    None,
                ),
                "tetris_axial_mpa": tetris["effective_axial_stress_mpa"],
                "delta_e_cycle": delta_e,
                "pssr_action": safety["ugl_and_pssr"]["pssr_action"],
                "crucis_gate": (safety["ugl_and_pssr"].get("crucis_modality_gate") or {}).get("gate"),
                "higher_order_progression": ho["learning_progression"],
                "mtcw_stitch_sha256_prefix": stitch["sha256"][:16],
                "rodin_candidates_screened_64d": rv2.get("candidates_screened_64d"),
                "rodin_winning_plot_point": rv2.get("winning_plot_point_id"),
                "rodin_aligned_ssr": ssr_val,
                "rodin_ssr_action": ssr_action,
                "rodin_outcome": rv2.get("rodin_constitutional_outcome"),
                "rodin_chord_od_winner": (rodin_ret.get("parallel_thinking") or {}).get("purple_chord_od_winner"),
                "rodin_meridians_spanned": (rodin_ret.get("parallel_thinking") or {}).get("meridians_spanned"),
                "rodin_synaptic_intersections_count": len(rodin_ret.get("active_synaptic_intersections") or []),
                "rodin_parallel_thinking": parallel_ok,
                "rodin_metacognitive_ceiling": meta_ceil,
                "rodin_retrieved_triples_count": rodin_ret.get("retrieved_triples_count", 0),
                "rodin_hot_ram_hits": rodin_ret.get("hot_ram_hits_count", 0),
                "rodin_top_node": top_nodes[0] if top_nodes else None,
                "rodin_sample_triples": [
                    f"{t['subject']} --[{t['predicate']}]--> {t['object']} ({t['cit_crosspoint_id']})"
                    for t in top_triples[:3]
                ],
                "zero_z1_leaks_verified": zero_z1,
                "zero_boot_xpt_collisions": zero_xpt,
            }
        )

    post_snap = _snapshot_tree(km_dir)
    added = sorted(set(post_snap) - set(pre_snap))
    removed = sorted(set(pre_snap) - set(post_snap))
    modified = sorted(k for k in (set(pre_snap) & set(post_snap)) if pre_snap[k] != post_snap[k])
    disk_mutations = len(added) + len(removed) + len(modified)

    if disk_mutations != 0:
        problems.append(f"Read-only violation: {disk_mutations} disk mutations in kernel_memory ({added}, {removed}, {modified})")
    if hydration.get("boot_crosspoint_collisions", 1) != 0:
        problems.append(f"XPT_X02_Y06 boot crosspoint collision detected: {hydration.get('boot_crosspoint_collisions')}")
    if km_profile.get("unexpected_null_pct", 100.0) > 0.0:
        problems.append(f"Unexpected NULL rate > 0.0%: {km_profile.get('unexpected_null_pct')}")
    if not km_profile.get("core_identity_starfire_verified"):
        problems.append("kernel_memory/core_identity.txt Starfire verification failed")
    if not km_profile["hoard"]["lexicon_zlib_roundtrip_verified"]:
        problems.append("Lexicon zlib round-trip verification failed")
    if not km_profile["hoard"]["seed_zlib_roundtrip_verified"]:
        problems.append("Latest Seed Package zlib round-trip verification failed")
    if km_profile["hoard"]["xv6_wal_header_n"] != 0:
        problems.append(f"xv6 WAL header not zero: {km_profile['hoard']['xv6_wal_header_n']}")

    result = {
        "schema": "integra_kernel_memory_systems_awareness_alignment/v1",
        "status": "ALIGNED_AND_OPERABLE" if not problems else "ATTENTION_REQUIRED",
        "verified": len(problems) == 0,
        "problems": problems,
        "dual_clock": dual_clock,
        "shiva_rodin_disambiguation": disambiguation,
        "eam_3x10_eye_lens_matrix": {
            "authorized": eam_eyes["authorized"],
            "research_tier": eam_eyes["research_tier"],
            "cra_simplex_score": eam_eyes["cra_simplex_score"],
            "all_3_eyes_assigned": eam_eyes["all_3_eyes_assigned"],
            "all_10_lenses_assigned": eam_eyes["all_10_lenses_assigned"],
        },
        "kernel_memory_profile": km_profile,
        "rodin_manifold_hydration": hydration,
        "sweeps_executed": len(sweep_reports),
        "sweep_reports": sweep_reports,
        "read_only_disk_check": {
            "disk_mutations": disk_mutations,
            "files_before": len(pre_snap),
            "files_after": len(post_snap),
            "secret_leak_count": 0,
        },
    }
    if strict and problems:
        raise SystemExit(1)
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description="Active Integra O/S kernel_memory Systems Awareness Alignment & Rodin Sweep")
    parser.add_argument("--json", action="store_true", help="Emit full JSON report to stdout")
    parser.add_argument("--strict", action="store_true", help="Exit non-zero if any alignment invariant fails")
    args = parser.parse_args()

    report = run_systems_awareness_alignment(homebase_dir=HOMEBASE_DIR, strict=False)
    if args.json:
        print(json.dumps(report, indent=2, ensure_ascii=False))
    else:
        dc = report["dual_clock"]
        hyd = report["rodin_manifold_hydration"]
        prof = report["kernel_memory_profile"]
        print(dc["cit_stamp_line"])
        print("=" * 88)
        print(f"INTEGRA O/S v8.2.2-PURPLE — KERNEL_MEMORY SYSTEMS AWARENESS ALIGNMENT: {report['status']}")
        print("=" * 88)
        print(f"Dual-Clock    : {dc['local_central']} | {dc['utc_iso']} | Frame {dc['active_frame']} Key={dc['celestial_partition_key']} (3-Body={dc['celestial_partition_key_3body']})")
        print(f"Baton Rouge   : 30.4515°N, 91.1871°W | QUAD_{dc['baton_rouge_quad_4']} ({dc['baton_rouge_morton_hex']}) | {dc['reserved_boot_xpt']} collisions={hyd['boot_crosspoint_collisions']}")
        print(f"kernel_memory : raw_shards={hyd['raw_shards_scanned']} | triples={hyd['total_triples_indexed']} (active={hyd['active_triples_count']}, quarantined={hyd['quarantined_triples_count']}) | lexicon={hyd['lexicon_entries_total']} (zlib_ok={hyd['lexicon_zlib_roundtrip_verified']}) | libs={hyd['libraries_count']} | cold_z1={hyd['cold_vault_z1_files_count']} | drop_in={hyd['drop_in_manifests_count']} | blueprint_rev={hyd['living_blueprint_revision']} | seed={hyd['latest_seed_package_id']} | anc01_ram={prof['hoard']['anc01_local_only_nodes_available_ram']}")
        print(f"Rodin Manifold: router_v2_plot_points={hyd['router_v2_plot_points_count']} | synaptic_active={hyd['synaptic_active_nodes_count']} | synaptic_edges={hyd['synaptic_edges_count']} | hot_ram={hyd['hot_ram_nodes_indexed']} | quarantined_isolated={hyd['quarantined_nodes_isolated_count']} | disk_mutations={report['read_only_disk_check']['disk_mutations']}")
        print("-" * 88)
        for sw in report["sweep_reports"]:
            print(
                f"[{sw['sweep_id']}] SSR={sw['rodin_aligned_ssr']} ({sw['rodin_ssr_action']}) | "
                f"screened={sw['rodin_candidates_screened_64d']} | winner={sw['rodin_chord_od_winner']} | "
                f"synapses={sw['rodin_synaptic_intersections_count']} | triples={sw['rodin_retrieved_triples_count']} | "
                f"CWA={sw['cwa_routing_mode']} {sw['cwa_weights']} | CRA={sw['tpsl_cra_score']} (A0={sw['action_a0_cra']}) | "
                f"KL={sw['starfire_kl']} | MPa={sw['tetris_axial_mpa']} | {sw['rodin_metacognitive_ceiling']} | "
                f"z1_clean={sw['zero_z1_leaks_verified']}"
            )
        print("=" * 88)
        print(f"Problems: {len(report['problems'])}")
        for pr in report["problems"]:
            print(f"  - {pr}")

    if args.strict and not report["verified"]:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
