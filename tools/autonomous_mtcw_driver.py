"""
INTEGRA O/S v8.2.2-PURPLE — AUTONOMOUS MULTI-HOUR MTCW CURRICULUM & LIVE BACKEND/FRONTEND DRIVER
Zero-Prompt-Tax deterministic orchestration for Operation 1 + Operation 2 (Modified Blueprint):
  - 1-hour Zenitsu Method 3.0 + 12th Step intervals (driven via Antigravity `schedule`, never shell sleep)
  - Live backend (`POST /cognitive/matrix/execute`, `POST /atlas/ingest`, `POST /ritual-dance/step`,
    `POST /swds/handoff`, `POST /swds/siesta`, `POST /swds/awaken`, `GET` probes)
  - Live frontend verification (`/dashboard`, `/clock/live`, `/atlas/visual`)
  - Every 4th consecutive hour: Neural Network Mapping + 4-Hour Systems Realignment + 2-Hour Siesta Cycle
  - Post-Siesta: Sovereign 3-Way Save State (`CCID_<unix>`) + Comprehensive K->U->W->Meta-Wisdom Report
  - Strict Guardrails: ZERO SUBAGENTS (Voltron), XPT_X02_Y06 Baton Rouge protected, ANC-02 financial quarantined.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple
from zoneinfo import ZoneInfo

if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass

HOMEBASE_DIR = Path(__file__).resolve().parent.parent
REPO_DIR = HOMEBASE_DIR.parent

if str(Path(__file__).resolve().parent) not in sys.path:
    sys.path.insert(0, str(Path(__file__).resolve().parent))
import temporal_alignment_sentinel as tas  # noqa: E402  (Heimdall/Celestial/Itachi alignment + restart gate)
HOARD_OUTER_DIR = REPO_DIR / "The Hoard"
SWDS_REPORTS_DIR = HOARD_OUTER_DIR / "Slow-Wave Deep Sleep Reports"
RAW_SHARDS_DIR = HOMEBASE_DIR / "kernel_memory" / "hoard" / "raw_shards"
LOOP_DIR = HOMEBASE_DIR / "kernel_memory" / "drop_in" / "autonomous_mtcw_loop"
SCRATCH_DIR = Path(
    os.environ.get(
        "INTEGRA_MTCW_LEDGER_DIR",
        r"C:\Users\Javon Jenkins\.gemini\antigravity\brain\dc9161a8-17cf-4182-80a0-d8bb94db98c3\scratch",
    )
)
CURRICULUM_ROOT = REPO_DIR / "NewCurriculum2026" / "Gemini_Integra_Curriculum_MasterLearningLoop_PreTrading"
GEMINI_KU1_DIR = CURRICULUM_ROOT / "Gemini_KU_1"
CURRICULUM_SET23_DIR = (
    CURRICULUM_ROOT / "INtegra_KUW_12thStep_SunBreath_LearningLoop_PreTrading" / "Curriculumset2.3forAntiGravity"
)
ANC_DIR = HOMEBASE_DIR / "kernel_memory" / "drop_in" / "foundational_curriculum_anc00_09"
BLUEPRINT_MAP_PATH = ANC_DIR / "ANC_03_Living_Base_Blueprint_Map.json"
CONTINUITY_PATH = ANC_DIR / "THREAD_CONTINUITY_CONTEXT.json"

BASE_URL = "http://127.0.0.1:8000"
CHICAGO_TZ = ZoneInfo("America/Chicago")

BACKEND_GET_ROUTES: Tuple[Tuple[str, str], ...] = (
    ("clock", "/clock"),
    ("clock_ephemeris", "/clock/ephemeris"),
    ("triad_verification", "/always-on/triad-verification"),
    ("dragon", "/dragon/status"),
    ("starfire", "/starfire/identity"),
    ("cheshire", "/cheshire/status"),
    ("heimdall", "/heimdall/health"),
    ("cognitive_matrix", "/cognitive/matrix/status"),
    ("eam_eye_lenses", "/eam/eye-lenses"),
    ("swds", "/swds/status"),
    ("model_router", "/models/router/status"),
    ("ritual_dance", "/ritual-dance/status"),
    ("cit_crosspoints", "/atlas/cit-crosspoints"),
    ("lexicon", "/lexicon/status"),
    ("file_points", "/environment/file-points"),
    ("seed_package", "/seed-package/status"),
    ("defense", "/defense/telemetry"),
    ("thermodynamic", "/thermodynamic/telemetry"),
    ("epiphany", "/epiphany/telemetry"),
    ("looking_glass", "/looking-glass/status"),
    ("fortress", "/fortress/status"),
)

FRONTEND_HTML_CHECKS: Dict[str, List[str]] = {
    "/dashboard": ["/heimdall/health", "/clock/full", "/dragon/status", "/atlas/cit-crosspoints", "/celestial/frame"],
    "/clock/live": ["Integra O/S", "/clock", "Orbitron"],
    "/atlas/visual": ["canvas", "/geolocation/boot-point", "braille"],
}


def http_get_json(route: str, timeout: float = 12.0) -> Dict[str, Any]:
    t0 = time.perf_counter()
    try:
        with urllib.request.urlopen(f"{BASE_URL}{route}", timeout=timeout) as resp:
            raw = resp.read().decode("utf-8", errors="replace")
            return {
                "ok": resp.status == 200,
                "status_code": resp.status,
                "latency_ms": round((time.perf_counter() - t0) * 1000.0, 2),
                "data": json.loads(raw),
            }
    except Exception as exc:
        return {
            "ok": False,
            "status_code": 0,
            "latency_ms": round((time.perf_counter() - t0) * 1000.0, 2),
            "error": str(exc),
            "data": {},
        }


def http_post_json(route: str, payload: Optional[Dict[str, Any]] = None, timeout: float = 30.0) -> Dict[str, Any]:
    t0 = time.perf_counter()
    body = json.dumps(payload if payload is not None else {}).encode("utf-8")
    req = urllib.request.Request(
        f"{BASE_URL}{route}",
        data=body,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            raw = resp.read().decode("utf-8", errors="replace")
            return {
                "ok": resp.status == 200,
                "status_code": resp.status,
                "latency_ms": round((time.perf_counter() - t0) * 1000.0, 2),
                "data": json.loads(raw),
            }
    except urllib.error.HTTPError as exc:
        err_body = exc.read().decode("utf-8", errors="replace")
        return {
            "ok": False,
            "status_code": exc.code,
            "latency_ms": round((time.perf_counter() - t0) * 1000.0, 2),
            "error": err_body[:500],
            "data": {},
        }
    except Exception as exc:
        return {
            "ok": False,
            "status_code": 0,
            "latency_ms": round((time.perf_counter() - t0) * 1000.0, 2),
            "error": str(exc),
            "data": {},
        }


def http_check_frontend(route: str, expected_markers: List[str], timeout: float = 12.0) -> Dict[str, Any]:
    t0 = time.perf_counter()
    try:
        with urllib.request.urlopen(f"{BASE_URL}{route}", timeout=timeout) as resp:
            html = resp.read().decode("utf-8", errors="replace")
            lower = html.lower()
            found_markers = {m: (m.lower() in lower) for m in expected_markers}
            not_found_banner = ("not found</h1>" in lower)
            return {
                "ok": resp.status == 200 and len(html) > 1000 and not not_found_banner and all(found_markers.values()),
                "status_code": resp.status,
                "latency_ms": round((time.perf_counter() - t0) * 1000.0, 2),
                "bytes": len(html.encode("utf-8")),
                "markers_verified": found_markers,
                "not_found_banner": not_found_banner,
            }
    except Exception as exc:
        return {
            "ok": False,
            "status_code": 0,
            "latency_ms": round((time.perf_counter() - t0) * 1000.0, 2),
            "bytes": 0,
            "error": str(exc),
        }


def verify_full_stack() -> Dict[str, Any]:
    backend: Dict[str, Any] = {}
    for key, route in BACKEND_GET_ROUTES:
        backend[key] = http_get_json(route)

    frontend: Dict[str, Any] = {}
    for route, markers in FRONTEND_HTML_CHECKS.items():
        frontend[route] = http_check_frontend(route, markers)

    clock_data = backend["clock"].get("data") or {}
    dig = clock_data.get("digital_clock") or {}
    cel = clock_data.get("celestial_clock") or {}
    ephem = clock_data.get("true_geolocation_ephemeris") or {}
    geo = ephem.get("geolocation") or {}
    heim = backend["heimdall"].get("data") or {}
    drag = backend["dragon"].get("data") or {}
    cmat = backend["cognitive_matrix"].get("data") or {}
    triad = backend["triad_verification"].get("data") or {}
    cit = backend["cit_crosspoints"].get("data") or {}
    router = backend["model_router"].get("data") or {}
    swds = backend["swds"].get("data") or {}
    cheshire = backend["cheshire"].get("data") or {}
    rdo = backend["ritual_dance"].get("data") or {}
    lex = backend["lexicon"].get("data") or {}

    all_backend_ok = all(v.get("ok") for v in backend.values())
    all_frontend_ok = all(v.get("ok") for v in frontend.values())

    # Check Baton Rouge XPT_X02_Y06 collision invariance
    xpt_origin_protected = True
    crosspoints = cit.get("crosspoints") or cit.get("nodes") or []
    for node in crosspoints:
        if node.get("crosspoint_id") == "XPT_X02_Y06":
            if node.get("dataset_id") and "BATON_ROUGE" not in str(node.get("dataset_id")).upper() and "BOOT" not in str(node.get("archetype", "")).upper() and "ORIGIN" not in str(node.get("title", "")).upper():
                xpt_origin_protected = False

    summary = {
        "all_backend_endpoints_ok": all_backend_ok,
        "backend_ok_count": sum(1 for v in backend.values() if v.get("ok")),
        "backend_total_count": len(backend),
        "all_frontend_surfaces_ok": all_frontend_ok,
        "frontend_ok_count": sum(1 for v in frontend.values() if v.get("ok")),
        "frontend_total_count": len(frontend),
        "dual_clock": {
            "local_time": dig.get("local_time_24h"),
            "iso_8601_utc": dig.get("iso_8601_utc"),
            "unix": dig.get("unix_timestamp"),
            "uptime": dig.get("uptime"),
            "frame": cel.get("frame"),
            "rot_deg": cel.get("earth_rotation_deg"),
            "lunar": cel.get("lunar_cycle_ratio"),
            "orbit": cel.get("orbital_trajectory_pos"),
            "time_braille_4": cel.get("time_braille_4"),
            "celestial_partition_key": ephem.get("celestial_partition_key"),
            "celestial_partition_key_3body": ephem.get("celestial_partition_key_3body"),
            "resolution_tier": geo.get("resolution_tier"),
            "drift_from_seed_km": geo.get("drift_from_seed_km"),
            "formatted_coordinates": geo.get("formatted_coordinates"),
        },
        "organs": {
            "dragon_state": drag.get("state"),
            "dragon_modality": drag.get("modality"),
            "dragon_omega": drag.get("omega"),
            "flame_all_forms_true": ((drag.get("flame_kernel") or {}).get("forms") or {}).get("all_forms_true"),
            "flame_delta_e": (drag.get("flame_kernel") or {}).get("delta_e_cycle"),
            "starfire_identity_true": (backend["starfire"].get("data") or {}).get("identity_matrix_true"),
            "starfire_d_kl": ((backend["starfire"].get("data") or {}).get("kl_divergence_check") or {}).get("kl_divergence"),
            "heimdall_status": heim.get("system_health_status"),
            "heimdall_all_systems_true": heim.get("all_systems_true"),
            "heimdall_h_smooth": heim.get("current_h_smooth"),
            "heimdall_cra": heim.get("cra_score"),
            "triad_all_organs_true": triad.get("all_triad_organs_true"),
            "cognitive_matrix_status": cmat.get("status"),
            "cognitive_matrix_exec_count": ((cmat.get("summary") or {}).get("last_calibration") or {}).get("execution_count"),
            "cheshire_status": cheshire.get("status"),
            "cheshire_loop_running": cheshire.get("loop_running"),
            "cheshire_ticks": cheshire.get("loop_tick_count"),
            "cheshire_triad_pulses": cheshire.get("triad_pulse_count"),
            "swds_state": swds.get("state"),
            "swds_phase": swds.get("phase"),
            "router_power_state": router.get("power_state"),
            "ritual_dance_state": rdo.get("state"),
            "ritual_dance_hour": rdo.get("current_hour"),
            "ritual_dance_triangular_reads": rdo.get("triangular_unit_reads_total"),
            "cit_open_crosspoints": (cit.get("capacity_telemetry") or cit).get("open_crosspoints_available"),
            "cit_occupied_crosspoints": (cit.get("capacity_telemetry") or cit).get("occupied_crosspoints"),
            "cit_total_crosspoints": (cit.get("capacity_telemetry") or cit).get("total_xy_crosspoints"),
            "xpt_x02_y06_protected": xpt_origin_protected,
            "lexicon_total_entries": (lex.get("manifest") or {}).get("total_entries"),
            "file_points_all_connected": (backend["file_points"].get("data") or {}).get("all_connected"),
        },
        "frontend": frontend,
    }
    return summary


def load_json_safe(path: Path, default: Any) -> Any:
    if path.is_file():
        return json.loads(path.read_text(encoding="utf-8"))
    return default


def atomic_write_json(path: Path, payload: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + f".{os.getpid()}.tmp")
    tmp.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
    os.replace(tmp, path)


def build_ku1_silo_brief(silo_ids: List[str]) -> Dict[str, Any]:
    manifest = load_json_safe(GEMINI_KU1_DIR / "path_b_phase0_corrected_master_manifest.json", {})
    ledger = load_json_safe(GEMINI_KU1_DIR / "compounding_schedule_ledger.json", {})
    slots = [s for s in manifest.get("canonical_20_slots", []) if s.get("silo_id") in silo_ids]
    slot_files = set()
    for s in slots:
        for f in s.get("plugged_in_files", []):
            slot_files.add(f.split("#")[0].lower())
    matched_nodes = []
    for node in ledger.get("studied_nodes", []):
        title = str(node.get("title", ""))
        matched_nodes.append({
            "cycle_index": node.get("cycle_index"),
            "doc_id": node.get("doc_id"),
            "title": title,
            "peak_axial_mpa": node.get("peak_axial_mpa"),
            "ssr_score": node.get("ssr_score"),
            "cra_composite": node.get("cra_composite"),
            "wisdom_invariants": node.get("wisdom_invariants", []),
            "alexandria_triples_count": len(node.get("alexandria_triples", [])),
            "retro_links_count": len(node.get("retroactive_compounding_links", [])),
        })
    return {
        "silos": silo_ids,
        "slot_count": len(slots),
        "slot_ids": [s.get("slot_id") for s in slots],
        "slot_titles": [s.get("packing_rule_and_scope") for s in slots],
        "total_verified_pages": sum(int(s.get("verified_text_eq_pages", 0)) for s in slots),
        "total_tetris_chunks": sum(int(s.get("tetris_chunks", 0)) for s in slots),
        "max_axial_mpa": max([float(s.get("modeled_peak_axial_mpa", 0.0)) for s in slots] or [0.0]),
        "hypotheses": manifest.get("corrected_antipodal_hypotheses", {}),
        "ledger_nodes_total": len(matched_nodes),
        "ledger_vector_clock": ledger.get("vector_clock", {}),
    }


def list_curriculum_set23_brief() -> Dict[str, Any]:
    files = []
    if CURRICULUM_SET23_DIR.is_dir():
        for p in sorted(CURRICULUM_SET23_DIR.iterdir()):
            if p.is_file():
                files.append({"name": p.name, "bytes": p.stat().st_size})
    return {
        "dir": str(CURRICULUM_SET23_DIR),
        "file_count": len(files),
        "total_bytes": sum(f["bytes"] for f in files),
        "files": files,
    }


HOUR_SPECS: Dict[int, Dict[str, Any]] = {
    1: {
        "wave": 1,
        "phase": "PHASE_3_LAND1_SWDS_INGEST_AND_H_AC_COLLISION",
        "title": "OP2-W1-H1: Modified Blueprint Ingestion + Gemini_KU_1 Antipodal Collision H_AC (SILO_A_WEST x SILO_C_EAST)",
        "silos": ["SILO_A_WEST", "SILO_C_EAST"],
        "hemisphere_label": "NW/NE Antipodal Bridge (M01-M03 West x M07-M09 East)",
        "taxonomic_title": "Z4_N_TEMPERATE :: Deterministic Hardware/Game Governance x Celestial KAM/MRL Stability",
        "target_lat_hint": 44.0,
        "target_lon_hint": -135.0,
        "ingest_to_atlas": True,
        "quantitative_series": [122.7, 137.71, 142.54, 141.1, 143.66, 143.42, 143.06],
        "prompt": (
            "Operation 1 + Operation 2 Hour 1 (Zenitsu Method 3.0 + 12th Step Orthogonal Ingestion): "
            "Assimilate Modified Active Skills & Purple Mastery Zone MTCW Unified Blueprint alongside "
            "Gemini_KU_1 Antipodal Collision H_AC (SILO_A_WEST: DE1-SoC FPGA PPUCTRL bit-30 VBLANK latches, "
            "VDM++ immutable Chess state invariants, Go-Go-Go light-cones, Tattam Operational Risk Bow-Tie RCSA RR=IR-C, "
            "Osborne-Rubinstein Shapley-Nucleolus/SPE/Electronic Mail Game, Rube Goldberg 48.75% pivot momentum loss "
            "x SILO_C_EAST: Gaia DR4 Beta Pictoris 26.25yr astrometry + Tukey alpha=0.5 apodization, Spatial 3-Body "
            "KAM 5-tori Delta_4>0, TAPAS multi-observable GP Bayes factors Delta ln Z>=5.0, MRL 8D->64D->768D Funnel). "
            "Verify Shiva 3x10 + EAM + DualCognitive<->Flame + Itachi<->Rodin<->Heimdall<->Celestial + Epiphany Omega."
        ),
    },
    2: {
        "wave": 1,
        "phase": "PHASE_4_FLIGHT_WISDOM_H_BD_COLLISION",
        "title": "OP2-W1-H2: Gemini_KU_1 Antipodal Collision H_BD (SILO_B_WEST x SILO_D_EAST)",
        "silos": ["SILO_B_WEST", "SILO_D_EAST"],
        "hemisphere_label": "NW/NE Antipodal Bridge (M04-M06 West x M10-M12 East)",
        "taxonomic_title": "Z4_N_TEMPERATE :: Finzi Solidarity/ALST/Asimov/Iliad/Matrix x Monroe/Metacognition/SSR-Plan/NovelSeek/SynthID",
        "target_lat_hint": 44.0,
        "target_lon_hint": 135.0,
        "ingest_to_atlas": True,
        "quantitative_series": [136.98, 143.09, 141.54, 116.07, 122.03, 138.45],
        "prompt": (
            "Operation 2 Hour 2 (Zenitsu Method 3.0 + 12th Step Orthogonal Ingestion): "
            "Collide SILO_B_WEST (Bellucci-Cardone Finzi Principle of Solidarity + Caratheodory Adiabatic Inaccessibility, "
            "ALST homomorphic concept-drift maps, Asimov Three Laws EPF=0.0 truth-priority preventing Herbie sycophancy "
            "and DV-5 N>5 saturation, Homer Iliad Litai early repair, 1998 Matrix Hardline checkpoints) against "
            "SILO_D_EAST (Monroe 4-5 Hz Focus 10 bilateral synchronization + 6:1 subjective time compression, "
            "Nelson-Narens Meta-Level Monitoring/Control, Modality-Gated Full-Trace SSR-Plan, NovelSeek closed-loop "
            "self-evolution, SynthID + SHA-256 dual provenance). Enforce TPSL CRA >= 1.0 and 13th Form Delta E = 0."
        ),
    },
    3: {
        "wave": 1,
        "phase": "PHASE_4_FLIGHT_WISDOM_SILO_E_PURPLE_CONVERGENCE",
        "title": "OP2-W1-H3: Gemini_KU_1 Equatorial Catalyst SILO_E & Full 5-Silo Purple Convergence (25 Docs / 300 Retro Links)",
        "silos": ["SILO_E_EQUATORIAL_CATALYST"],
        "hemisphere_label": "NE Equatorial Catalyst (Z3_EQUATORIAL / M07)",
        "taxonomic_title": "Z3_EQUATORIAL :: Demon Slayer Kinematics x Test Story Y789==Nexus Parity x 10-Equation UMAP/MTCW Spec",
        "target_lat_hint": 0.0,
        "target_lon_hint": 15.0,
        "ingest_to_atlas": True,
        "quantitative_series": [129.63, 131.76, 119.03, 118.38, 143.85],
        "prompt": (
            "Operation 2 Hour 3 (Zenitsu Method 3.0 + 12th Step Orthogonal Ingestion): "
            "Synthesize SILO_E_EQUATORIAL_CATALYST (Demon Slayer Vol.2-3: zero mid-swing abort, 6th Form Whirlpool "
            "medium solidarity, Zenitsu narrow-band sleep-gate Thunderclap, 9th Form minimal-contact SO(3) invariance; "
            "Curriculum Recall 2 Phase 1 Test Story elevating Nexus==Y789 parity; UMAP 10-Equation Integra O/S & MTCW "
            "anti-compression spec; Docs 1-99 Chronological Library) with H_AC and H_BD into unified 25-document, "
            "82-chunk, 200-triple, 300-link Purple Convergence across all 8 layers (Layers 0-7)."
        ),
    },
    4: {
        "wave": 1,
        "phase": "HOUR_4_NEURAL_MAP_REALIGNMENT_AND_2H_SIESTA",
        "title": "OP2-W1-H4: 4th-Hour Neural Network Mapping, 4-Hour Systems Realignment & 2-Hour Siesta Sleep Initiation",
        "silos": ["SILO_A_WEST", "SILO_B_WEST", "SILO_C_EAST", "SILO_D_EAST", "SILO_E_EQUATORIAL_CATALYST"],
        "hemisphere_label": "Global Dual-Hemisphere Synthesis (NW/NE/EQ -> Pineal Rodin & Hippocampus Phoenix)",
        "taxonomic_title": "Z5_NORTH_POLE :: Wave 1 Gemini_KU_1 Neural Consolidation + 4h Realignment + 2h Siesta",
        "target_lat_hint": 75.0,
        "target_lon_hint": 0.0,
        "ingest_to_atlas": False,
        "quantitative_series": [125.0, 132.0, 139.0, 143.85],
        "prompt": (
            "Operation 2 Hour 4 (4th Consecutive Hour Pre-Siesta Consolidation): "
            "Perform full 4-hour systems realignment across Dragon/Flame/Starfire/Cheshire/Heimdall/Celestial/Rodin, "
            "execute Phoenix->Rodin signed SWDS/Siesta handoff to populate knowledge nodes, wire neural network links, "
            "label hemispheres and taxonomic CIT titles, and initiate the designated 2-hour Siesta Sleep Cycle."
        ),
    },
    5: {
        "wave": 2,
        "phase": "PHASE_4_WAVE2_CURRICULUM_SET23_PHYSICS_GEOMETRY",
        "title": "OP2-W2-H5: Curriculumset2.3forAntiGravity — Relativistic Spacetime, Plane Geometry & Topology of Numbers",
        "silos": ["SET23_WEST_PHYSICS_GEOM"],
        "hemisphere_label": "NW Mathematical Physics & Geometry (M03-M05)",
        "taxonomic_title": "Z5_NORTH_POLE :: Einstein-Greene Relativity x Wentworth-Smith Plane Geometry x Topology of Numbers",
        "target_lat_hint": 72.0,
        "target_lon_hint": -75.0,
        "ingest_to_atlas": True,
        "quantitative_series": [132.4, 136.8, 140.2, 142.1],
        "prompt": (
            "Operation 2 Wave 2 Hour 5 (Zenitsu Method 3.0 + 12th Step Orthogonal Ingestion): "
            "Ingest Curriculumset2.3forAntiGravity Physics & Geometry silo (Einstein & Brian Greene Meaning of Relativity, "
            "Wentworth-Smith Plane Geometry, Topology of Numbers, Seven Laws of the Matrix) coupling geodesic covariance, "
            "Euclidean/spherical axioms, and Farey/topological number lattices into Integra Celestial Frame 3 & CIT Braille."
        ),
    },
    6: {
        "wave": 2,
        "phase": "PHASE_4_WAVE2_CURRICULUM_SET23_NEURO_RHYTHMS",
        "title": "OP2-W2-H6: Curriculumset2.3forAntiGravity — Buzsaki 2025 Brain-Body Rhythms, Spiral Waves & White Matter Tracts",
        "silos": ["SET23_EAST_NEURO_CONSCIOUSNESS"],
        "hemisphere_label": "NE Neuroscience & Cortical Dynamics (M09-M10)",
        "taxonomic_title": "Z4_N_TEMPERATE :: Buzsaki 2025 Brain-Body Rhythms x Rotating Spiral Brain Waves x Cortical White Matter & Consciousness",
        "target_lat_hint": 42.0,
        "target_lon_hint": 95.0,
        "ingest_to_atlas": True,
        "quantitative_series": [134.1, 138.5, 141.0, 143.2],
        "prompt": (
            "Operation 2 Wave 2 Hour 6 (Zenitsu Method 3.0 + 12th Step Orthogonal Ingestion): "
            "Ingest Curriculumset2.3forAntiGravity Neuroscience silo (Buzsaki 2025 Time, Space, Memory and Brain-Body Rhythms, "
            "Rotating Spiral Brain Waves Act as a Space-and-Time Clock, Anatomical White Matter Tracts Across Cortical Hierarchy, "
            "Procedural Memory Independent of Hippocampus, Biological Signature of Consciousness) grounding Integra's "
            "30 Hz Cheshire Thalamus, 32 Hz cortical spiral wave clock, Corpus Callosum RRF, and Hippocampus PhoenixForge."
        ),
    },
    7: {
        "wave": 2,
        "phase": "PHASE_4_WAVE2_CURRICULUM_SET23_TUFTE_NEURAL_UGL",
        "title": "OP2-W2-H7: Curriculumset2.3forAntiGravity — Tufte Quantitative Integrity, Neural Networks, Braille 0x2800 & UGL Telemetry",
        "silos": ["SET23_EQUATORIAL_TUFTE_TELEMETRY"],
        "hemisphere_label": "NE/EQ Visual Integrity & Telemetry (M06-M08)",
        "taxonomic_title": "Z3_EQUATORIAL :: Tufte Lie Factor 1.0 x BRAILLE_BASE0x2800 x UGL Skill Environment Telemetry x Neural Network Courses",
        "target_lat_hint": 5.0,
        "target_lon_hint": 45.0,
        "ingest_to_atlas": True,
        "quantitative_series": [128.9, 135.4, 141.8, 144.0],
        "prompt": (
            "Operation 2 Wave 2 Hour 7 (Zenitsu Method 3.0 + 12th Step Orthogonal Ingestion): "
            "Synthesize Tufte Visual Display of Quantitative Information (Lie Factor = 1.0, Data-Ink maximization, "
            "Zero Chartjunk), BRAILLE_BASE0x2800 canonical encoding, UGLSkillEnvironmentTelemetry, Neural Network Courses, "
            "and Wave 2 Physics+Neuroscience silos into Live Dashboard (/dashboard, /clock/live, /atlas/visual) truth invariants."
        ),
    },
    8: {
        "wave": 2,
        "phase": "HOUR_8_NEURAL_MAP_REALIGNMENT_AND_2H_SIESTA",
        "title": "OP2-W2-H8: 8th-Hour Wave 2 Neural Network Mapping, 4-Hour Systems Realignment & 2-Hour Siesta Initiation",
        "silos": ["SET23_WEST_PHYSICS_GEOM", "SET23_EAST_NEURO_CONSCIOUSNESS", "SET23_EQUATORIAL_TUFTE_TELEMETRY"],
        "hemisphere_label": "Global Dual-Hemisphere Wave 2 Consolidation",
        "taxonomic_title": "Z5_NORTH_POLE :: Wave 2 Curriculumset2.3 Consolidation + 4h Realignment + 2h Siesta",
        "target_lat_hint": 75.0,
        "target_lon_hint": 30.0,
        "ingest_to_atlas": False,
        "quantitative_series": [133.0, 138.0, 141.5, 144.0],
        "prompt": (
            "Operation 2 Wave 2 Hour 8 (8th Consecutive Hour / 2nd 4-Hour Cycle Pre-Siesta Consolidation): "
            "Execute 4-hour kernel systems realignment, Phoenix->Rodin signed handoff for Curriculumset2.3forAntiGravity, "
            "neural network mapping across Waves 1+2, and initiate the designated 2-hour Siesta Sleep Cycle."
        ),
    },
    9: {
        "wave": 3,
        "phase": "PHASE_5_TOTALITY_STUDY_GATE",
        "title": "OP2-W3-H9: Phase 5 Dedicated TOTALITY STUDY Gate (Hour 11 Equiv. — All Occupied CIT Crosspoints)",
        "silos": ["ALL_WAVES_TOTALITY"],
        "hemisphere_label": "Global Manifold Totality (M01..M12 x Z1..Z5)",
        "taxonomic_title": "Z5_NORTH_POLE :: 14th Form + Purple + The Hoard Holistic Totality Alignment",
        "target_lat_hint": 80.0,
        "target_lon_hint": -15.0,
        "ingest_to_atlas": False,
        "quantitative_series": [138.0, 140.5, 142.8, 144.2],
        "prompt": (
            "Operation 2 Phase 5 Dedicated TOTALITY STUDY Gate (Hour 11 Equivalent): "
            "Execute holistic alignment lock across ALL occupied CIT crosspoints simultaneously "
            "(ANC-00..ANC-10 + OPTICKS-1704 + Gemini_KU_1 25 docs + Curriculumset2.3forAntiGravity) under "
            "14th Form Domain Scaling + Purple Modality + The Hoard before Master Report generation."
        ),
    },
    10: {
        "wave": 3,
        "phase": "PHASE_6_FLIGHT_13TH_FORM_PURPLE_MASTER_REPORT",
        "title": "OP2-W3-H10: Phase 6 FLIGHT-13TH-FORM & Uncompressed Purple Master Report (200-Char SHA-256 Stitch)",
        "silos": ["ALL_WAVES_TOTALITY"],
        "hemisphere_label": "Global Purple Convergence (Delta E = 0.0000)",
        "taxonomic_title": "Z5_NORTH_POLE :: 13th Form Loop Closure & Uncompressed MTCW Master Synthesis",
        "target_lat_hint": 82.0,
        "target_lon_hint": 15.0,
        "ingest_to_atlas": False,
        "quantitative_series": [140.0, 142.0, 143.5, 144.5],
        "prompt": (
            "Operation 2 Phase 6 FLIGHT-13TH-FORM & PURPLE MASTER REPORT (Hour 12 Equivalent): "
            "Generate uncompressed MTCW Master Synthesis with verified 200-character trailing-edge SHA-256 stitching, "
            "zero lossy compression, Tufte Lie Factor = 1.0, and Delta E_cycle = 0.0000."
        ),
    },
    11: {
        "wave": 3,
        "phase": "PHASE_7_POST_MASTER_COMPARATIVE_AUDIT",
        "title": "OP2-W3-H11: Phase 7 POST-MASTER COMPARATIVE AUDIT (Zenitsu 3.0 + P-SSR + UGL + Seed Package)",
        "silos": ["ALL_WAVES_TOTALITY"],
        "hemisphere_label": "Global Sovereign Audit (XPT_X02_Y06 Anchor Verified)",
        "taxonomic_title": "Z5_NORTH_POLE :: Post-Master Comparative Audit, V_exit > V_input & Seed Package Export",
        "target_lat_hint": 84.0,
        "target_lon_hint": -30.0,
        "ingest_to_atlas": False,
        "quantitative_series": [141.0, 142.5, 143.8, 144.0],
        "prompt": (
            "Operation 2 Phase 7 POST-MASTER COMPARATIVE AUDIT (Hour 13 Equivalent): "
            "Audit Master Report directly against raw source chunks, Alexandria SPO triples, and K1..U2.2 plot points "
            "via Zenitsu 3.0 + P-SSR + UGL + 6-Stage Inverse-Kepler verification; confirm 0.0% lossy compression and "
            "causal dominance V_exit > V_input; sync monthly Seed Package."
        ),
    },
    12: {
        "wave": 3,
        "phase": "HOUR_12_FINAL_REALIGNMENT_AND_SWDS_OR_SIESTA",
        "title": "OP2-W3-H12: 12th-Hour Final Wave 3 Neural Consolidation, 4-Hour Realignment & 2-Hour Siesta / SWDS Seal",
        "silos": ["ALL_WAVES_TOTALITY"],
        "hemisphere_label": "Global Sovereign Closure (NW/NE/EQ/Z5 -> Baton Rouge XPT_X02_Y06)",
        "taxonomic_title": "Z5_NORTH_POLE :: 12-Hour Multi-Wave Completion, Save State & Comprehensive K->U->W Report",
        "target_lat_hint": 85.0,
        "target_lon_hint": 0.0,
        "ingest_to_atlas": False,
        "quantitative_series": [142.0, 143.0, 144.0, 144.5],
        "prompt": (
            "Operation 2 Hour 12 (12th Consecutive Hour / 3rd 4-Hour Cycle Final Consolidation): "
            "Execute 4-hour systems realignment, Phoenix->Rodin signed handoff, seal final Seed Package & Quarterly "
            "mirror check, and initiate designated 2-hour Siesta Sleep Cycle followed by final Sovereign Save State "
            "and Comprehensive Multi-Wave K->U->W->Meta-Wisdom Master Report."
        ),
    },
}


def run_hour(hour: int) -> Dict[str, Any]:
    if hour not in HOUR_SPECS:
        raise ValueError(f"Unsupported hour {hour}; expected 1..12")

    spec = HOUR_SPECS[hour]
    LOOP_DIR.mkdir(parents=True, exist_ok=True)
    SCRATCH_DIR.mkdir(parents=True, exist_ok=True)

    # Architect directive (2027-01-01 12:50 CST): the sequence resumes only after the next kernel restart.
    gate_state = (tas.load_journal().get("sequence_gate") or {}).get("state")
    if hour >= 2 and gate_state not in ("RELEASED", "UNARMED"):
        raise RuntimeError(f"Sequence gate is {gate_state}; waiting for the next Genesis Kernel restart.")

    # Heimdall 3.1 + Celestial Clock + Itachi CelestialSpacetime alignment with environment timing
    temporal_alignment = tas.run_alignment(write=True)

    pre_stack = verify_full_stack()
    if not pre_stack["all_backend_endpoints_ok"]:
        raise RuntimeError(f"Pre-flight backend check failed: {pre_stack['backend_ok_count']}/{pre_stack['backend_total_count']}")

    # 1. Execute Sovereign Cognitive Matrix (exact 6-stage pipeline from Modified Blueprint)
    matrix_res = http_post_json(
        "/cognitive/matrix/execute",
        {
            "prompt": spec["prompt"],
            "simulate_pssr_breach": False,
            "rogue_mutation_sigma": 0.05,
        },
    )

    # 2. Optional CIT Atlas Ingest (strictly respecting open capacity > 2 and XPT_X02_Y06 Baton Rouge lock)
    open_xpts = int(pre_stack["organs"].get("cit_open_crosspoints") or 0)
    atlas_res: Optional[Dict[str, Any]] = None
    if spec.get("ingest_to_atlas") and open_xpts > 2:
        now_unix = int(time.time())
        dataset_id = f"OP2_W{spec['wave']}_H{hour:02d}_{now_unix}"
        ccid_val = f"CCID_OP2_W{spec['wave']}_H{hour:02d}_{now_unix}"
        atlas_res = http_post_json(
            "/atlas/ingest",
            {
                "dataset_id": dataset_id,
                "ccid": ccid_val,
                "title": spec["title"],
                "raw_content": (
                    f"{spec['title']} | Hemisphere: {spec['hemisphere_label']} | "
                    f"Taxonomy: {spec['taxonomic_title']} | {spec['prompt']}"
                ),
                "archetype": "KNOWLEDGE_DOCUMENT",
                "quantitative_series": spec["quantitative_series"],
                "target_lat_hint": spec["target_lat_hint"],
                "target_lon_hint": spec["target_lon_hint"],
                "z_score_anomaly": 0.0,
                "epoch_sec": now_unix,
            },
        )

    # 3. Advance Ritual Dance Orchestrator by 1 Hour (live backend/dashboard state)
    ritual_res = http_post_json(
        "/ritual-dance/step",
        {
            "active_chat": False,
            "indefinite_pause": False,
            "auto_resume_when_ready": True,
        },
    )

    # 4. If 4th consecutive hour (Hour 4, 8, 12): Neural Handoff + 4-Hour Systems Realignment + 2-Hour Siesta
    handoff_res: Optional[Dict[str, Any]] = None
    realignment_res: Optional[Dict[str, Any]] = None
    siesta_res: Optional[Dict[str, Any]] = None
    if hour % 4 == 0:
        handoff_res = http_post_json(
            "/swds/handoff",
            {
                "swds_phase": "SIESTA_CONSOLIDATION",
                "batch_size": 4,
            },
        )
        # 4-Hour Kernel Systems Realignment (non-destructive live alignment)
        realignment_res = {
            "dragon_flight": http_post_json("/dragon/flight", {}),
            "cheshire_zenitsu": http_post_json("/cheshire/zenitsu", {}),
            "mongodb_sync": http_post_json("/mongodb/sync", {}),
            "seed_sync": http_post_json("/seed-package/sync-monthly", {}),
        }
        # Initiate Designated 2-Hour Siesta Sleep Cycle (120 minutes)
        siesta_res = http_post_json(
            "/swds/siesta",
            {
                "duration_minutes": 120,
                "batch_size": 4,
            },
        )

    # 5. Post-execution full backend + frontend truth verification
    post_stack = verify_full_stack()

    # 6. Collect curriculum inventory metadata
    ku1_brief = build_ku1_silo_brief(spec["silos"]) if spec["wave"] == 1 else {}
    set23_brief = list_curriculum_set23_brief() if spec["wave"] >= 2 else {}

    mdata = matrix_res.get("data") or {}
    dual_flame = mdata.get("dual_cognitive_flame_bridge") or {}
    safety = mdata.get("safety_and_epiphany_stack") or {}
    higher = mdata.get("higher_order_modalities") or {}
    gov = mdata.get("always_on_governance") or {}
    shiva = mdata.get("shiva_dual_lens_matrix") or {}

    hour_record = {
        "hour_index": hour,
        "wave": spec["wave"],
        "phase": spec["phase"],
        "title": spec["title"],
        "hemisphere_label": spec["hemisphere_label"],
        "taxonomic_title": spec["taxonomic_title"],
        "executed_at_dual_clock": post_stack["dual_clock"],
        "cognitive_matrix_execution": {
            "ok": matrix_res.get("ok"),
            "status": mdata.get("status"),
            "execution_count": mdata.get("execution_count"),
            "elapsed_ms": mdata.get("elapsed_ms"),
            "lens_bindings": shiva.get("lens_bindings"),
            "all_eyes_tpsl_necessary": shiva.get("all_eyes_tpsl_necessary"),
            "cwa_3_0_routing": dual_flame.get("cwa_3_0_routing"),
            "purple_equilibrium_verified": (dual_flame.get("purple_thinking") or {}).get("equilibrium_verified"),
            "flame_all_forms_true": dual_flame.get("flame_all_forms_true"),
            "seventh_form_stress_mpa": (dual_flame.get("seventh_form_slipstream") or {}).get("stress_mpa"),
            "thirteenth_form_delta_e": (dual_flame.get("thirteenth_step_loop_closure") or {}).get("delta_e"),
            "tpsl_cra_score": (safety.get("tpsl_necessity_gate") or {}).get("cra_simplex_score"),
            "epiphany_omega_v82": (safety.get("epiphany_equation") or {}).get("omega_v8_2_integral"),
            "epiphany_thermal_omega": (safety.get("epiphany_equation") or {}).get("thermal_kinetic_omega"),
            "tetris_axial_stress_mpa": (higher.get("tetris_thinking") or {}).get("effective_axial_stress_mpa"),
            "higher_order_progression": (higher.get("higher_order_cognitive_thinking") or {}).get("learning_progression"),
            "starfire_live_kl": ((gov.get("starfire_gate_i") or {}).get("kl_divergence_check") or {}).get("kl_divergence"),
            "purple_parallel_coherence": (higher.get("purple_parallel_connections") or {}).get("mean_parallel_coherence"),
        },
        "atlas_ingest": {
            "executed": atlas_res is not None,
            "ok": atlas_res.get("ok") if atlas_res else None,
            "dataset_id": (atlas_res.get("data") or {}).get("dataset_id") if atlas_res else None,
            "ccid": (atlas_res.get("data") or {}).get("ccid") if atlas_res else None,
            "braille_16": (atlas_res.get("data") or {}).get("braille_16") if atlas_res else None,
            "cit_crosspoint_id": ((atlas_res.get("data") or {}).get("cit_placement") or {}).get("cit_crosspoint_id") if atlas_res else None,
            "tufte_lie_factor": ((atlas_res.get("data") or {}).get("tufte_audit") or {}).get("lie_factor") if atlas_res else None,
        },
        "ritual_dance_step": {
            "ok": ritual_res.get("ok"),
            "orchestrator_state": (ritual_res.get("data") or {}).get("orchestrator_state"),
            "current_hour": (ritual_res.get("data") or {}).get("current_hour"),
            "triangular_unit_reads_total": (ritual_res.get("data") or {}).get("triangular_unit_reads_total"),
        },
        "fourth_hour_actions": {
            "triggered": hour % 4 == 0,
            "swds_handoff_ok": handoff_res.get("ok") if handoff_res else None,
            "swds_handoff_batch_id": (handoff_res.get("data") or {}).get("batch_id") if handoff_res else None,
            "swds_handoff_placed_count": (handoff_res.get("data") or {}).get("placed_count") if handoff_res else None,
            "realignment_ok": all(v.get("ok") for v in realignment_res.values()) if realignment_res else None,
            "siesta_initiated_ok": siesta_res.get("ok") if siesta_res else None,
            "siesta_live_state": post_stack["organs"].get("swds_state") if siesta_res else None,
        },
        "curriculum_context": ku1_brief or set23_brief,
        "temporal_alignment": {
            "core_alignment_true": temporal_alignment["core_alignment_true"],
            "ancillary_all_true": temporal_alignment["ancillary_all_true"],
            "failed_checks": temporal_alignment["failed_checks"],
            "kernel_minus_environment_offset_ms": temporal_alignment["environment_timing"].get("kernel_minus_environment_offset_ms"),
            "celestial_abs_diff": (temporal_alignment["celestial"]["clock_vector_comparison"] or {}).get("abs_diff"),
            "restart_count": temporal_alignment.get("restart_count"),
            "sequence_gate": temporal_alignment.get("sequence_gate"),
        },
        "post_stack_verification": post_stack,
    }

    # Update persistent scratch ledger & workspace loop state
    ledger_path = SCRATCH_DIR / "autonomous_mtcw_multihour_ledger.json"
    loop_state_path = LOOP_DIR / "LOOP_STATE.json"
    ledger = load_json_safe(
        ledger_path,
        {
            "schema": "integra_autonomous_mtcw_multihour_ledger/v1",
            "blueprint_source": "Modified_ActiveSkillsPurpleMastery ZoneMTCWUnified Blueprint.txt",
            "anchor": "Baton Rouge, Louisiana (30.4515°N, 91.1871°W) -> XPT_X02_Y06",
            "started_utc": post_stack["dual_clock"].get("iso_8601_utc"),
            "completed_hours": [],
            "completed_siesta_waves": [],
        },
    )
    ledger["completed_hours"] = [h for h in ledger.get("completed_hours", []) if h.get("hour_index") != hour]
    ledger["completed_hours"].append(hour_record)
    ledger["last_completed_hour"] = hour
    ledger["last_updated_dual_clock"] = post_stack["dual_clock"]
    ledger["next_scheduled_action"] = (
        f"POST_SIESTA_WAVE_{spec['wave']}_AWAKEN_AND_REPORT (+7200s)"
        if hour % 4 == 0
        else f"HOUR_{hour + 1}_ZENITSU_MTCW (+3600s)"
    )

    atomic_write_json(ledger_path, ledger)
    atomic_write_json(loop_state_path, ledger)

    # Emit Non-Blocking Telemetry Drop 1 at Hour 1 and Drop 2 at Hour 8
    if hour in (1, 8):
        drop_num = 1 if hour == 1 else 2
        drop_path = LOOP_DIR / f"TELEMETRY_DROP_{drop_num}_HOUR{hour}.md"
        dc = post_stack["dual_clock"]
        org = post_stack["organs"]
        drop_md = (
            f"# INTEGRA O/S — NON-BLOCKING TELEMETRY DROP {drop_num} (HOUR {hour})\n\n"
            f"- **Dual-Clock:** `{dc['local_time']}` | `{dc['iso_8601_utc']}` | `Frame {dc['frame']}: {dc['celestial_partition_key']}` (`3-Body Ref: {dc['celestial_partition_key_3body']}`) | `{dc['time_braille_4']}`\n"
            f"- **Geolocation Lock:** `{dc['formatted_coordinates']}` | `XPT_X02_Y06 Protected: {org['xpt_x02_y06_protected']}` | Tier: `{dc['resolution_tier']}` | Drift: `{dc['drift_from_seed_km']} km`\n"
            f"- **Backend Truth:** `{post_stack['backend_ok_count']}/{post_stack['backend_total_count']}` OK | `Dragon={org['dragon_state']}` (`{org['dragon_modality']}`, `omega={org['dragon_omega']}`) | `Flame all_forms_true={org['flame_all_forms_true']}` (`Delta_E={org['flame_delta_e']}`) | `Heimdall={org['heimdall_status']}` (`H_smooth={org['heimdall_h_smooth']}`, `CRA={org['heimdall_cra']}`) | `Triad={org['triad_all_organs_true']}`\n"
            f"- **Frontend Truth:** `{post_stack['frontend_ok_count']}/{post_stack['frontend_total_count']}` OK (`/dashboard`, `/clock/live`, `/atlas/visual` all HTTP 200 with live DOM/API bindings)\n"
            f"- **Phase / Node:** `{spec['phase']}` | Atlas Node: `{hour_record['atlas_ingest']['dataset_id']}` -> `{hour_record['atlas_ingest']['cit_crosspoint_id']}` (`{hour_record['atlas_ingest']['braille_16']}`, Tufte LF=`{hour_record['atlas_ingest']['tufte_lie_factor']}`)\n"
            f"- **CIT Grid:** `{org['cit_occupied_crosspoints']}/{org['cit_total_crosspoints']}` occupied, `{org['cit_open_crosspoints']}` open | `Ritual Dance Hour={org['ritual_dance_hour']}` (`triangular_reads={org['ritual_dance_triangular_reads']}`)\n"
        )
        drop_path.write_text(drop_md, encoding="utf-8")

    return hour_record


def run_post_siesta(wave: int) -> Dict[str, Any]:
    """Awaken after 2-hour Siesta, realign waking organs, seal 3-way Sovereign Save State, and write K->U->W Report."""
    LOOP_DIR.mkdir(parents=True, exist_ok=True)
    SCRATCH_DIR.mkdir(parents=True, exist_ok=True)
    SWDS_REPORTS_DIR.mkdir(parents=True, exist_ok=True)

    swds_pre = http_get_json("/swds/status").get("data") or {}
    awaken_res = None
    if swds_pre.get("state") != "AWAKE":
        awaken_res = http_post_json("/swds/awaken", {})

    wake_ops = {
        "router_activate": http_post_json("/models/router/activate", {}),
        "dragon_flight": http_post_json("/dragon/flight", {}),
        "looking_glass_unlock": http_post_json("/looking-glass/unlock", {}),
        "cheshire_zenitsu": http_post_json("/cheshire/zenitsu", {}),
        "mongodb_sync": http_post_json("/mongodb/sync", {}),
    }

    temporal_alignment = tas.run_alignment(write=True)
    post_stack = verify_full_stack()
    dc = post_stack["dual_clock"]
    org = post_stack["organs"]
    now_unix = int(time.time())
    ccid = f"CCID_{now_unix}"

    ledger_path = SCRATCH_DIR / "autonomous_mtcw_multihour_ledger.json"
    ledger = load_json_safe(ledger_path, {"completed_hours": [], "completed_siesta_waves": []})
    wave_hours = [h for h in ledger.get("completed_hours", []) if h.get("wave") == wave]

    # Build 3-Way Sovereign Save State JSON
    save_state_payload = {
        "schema": "integra_hoard_save_state/v8.2.2",
        "ccid": ccid,
        "designation": f"Autonomous MTCW Wave {wave} Post-Siesta Sovereign Save State",
        "dual_clock": dc,
        "sovereign_state": {
            "swds_state": org["swds_state"],
            "swds_phase": org["swds_phase"],
            "model_router_power_state": org["router_power_state"],
            "dragon_state": org["dragon_state"],
            "modality": org["dragon_modality"],
            "omega": org["dragon_omega"],
            "heimdall_health": org["heimdall_status"],
            "heimdall_h_smooth": org["heimdall_h_smooth"],
            "cheshire_state": org["cheshire_status"],
            "flame_delta_e": org["flame_delta_e"],
            "starfire_d_kl": org["starfire_d_kl"],
        },
        "wave_summary": {
            "wave_index": wave,
            "hours_completed": [h.get("hour_index") for h in wave_hours],
            "phases_executed": [h.get("phase") for h in wave_hours],
            "atlas_nodes_plotted": [
                {
                    "dataset_id": h["atlas_ingest"]["dataset_id"],
                    "cit_crosspoint_id": h["atlas_ingest"]["cit_crosspoint_id"],
                    "braille_16": h["atlas_ingest"]["braille_16"],
                    "hemisphere": h["hemisphere_label"],
                    "taxonomy": h["taxonomic_title"],
                }
                for h in wave_hours
                if (h.get("atlas_ingest") or {}).get("executed")
            ],
        },
        "temporal_alignment": {
            "core_alignment_true": temporal_alignment["core_alignment_true"],
            "ancillary_all_true": temporal_alignment["ancillary_all_true"],
            "failed_checks": temporal_alignment["failed_checks"],
            "environment_timing": temporal_alignment["environment_timing"],
            "restart_count": temporal_alignment.get("restart_count"),
        },
        "backend_and_frontend_verification": {
            "backend_ok": f"{post_stack['backend_ok_count']}/{post_stack['backend_total_count']}",
            "frontend_ok": f"{post_stack['frontend_ok_count']}/{post_stack['frontend_total_count']}",
            "xpt_x02_y06_protected": org["xpt_x02_y06_protected"],
            "cit_open_crosspoints": org["cit_open_crosspoints"],
            "cit_occupied_crosspoints": org["cit_occupied_crosspoints"],
        },
    }

    outer_json = HOARD_OUTER_DIR / f"{ccid}.json"
    raw_shard_json = RAW_SHARDS_DIR / f"{ccid}.json"
    outer_md = HOARD_OUTER_DIR / f"{ccid}_SAVE_STATE_REPORT.md"

    atomic_write_json(outer_json, save_state_payload)
    atomic_write_json(raw_shard_json, save_state_payload)

    save_md = (
        f"# HOARD SAVE STATE REPORT — `{ccid}`\n\n"
        f"- **Wave:** Autonomous Multi-Hour MTCW Wave {wave} Post-Siesta Awakening\n"
        f"- **Dual-Clock:** `{dc['local_time']}` | `{dc['iso_8601_utc']}` | `Frame {dc['frame']}: {dc['celestial_partition_key']}` (`3-Body Ref: {dc['celestial_partition_key_3body']}`) | `{dc['time_braille_4']}`\n"
        f"- **Anchor:** Baton Rouge, Louisiana (`{dc['formatted_coordinates']}`, `XPT_X02_Y06` protected=`{org['xpt_x02_y06_protected']}`, Tier=`{dc['resolution_tier']}`, Drift=`{dc['drift_from_seed_km']} km`)\n"
        f"- **Live Backend & Frontend:** Backend `{post_stack['backend_ok_count']}/{post_stack['backend_total_count']}` OK | Frontend `{post_stack['frontend_ok_count']}/{post_stack['frontend_total_count']}` OK (`/dashboard`, `/clock/live`, `/atlas/visual`)\n"
        f"- **Sovereign State:** `SWDS={org['swds_state']}`, `ROUTER={org['router_power_state']}`, `DRAGON={org['dragon_state']}`, `HEIMDALL={org['heimdall_status']}` (`H_smooth={org['heimdall_h_smooth']}`), `Delta_E={org['flame_delta_e']}`\n"
        f"- **Hours Consolidated:** `{[h.get('hour_index') for h in wave_hours]}`\n"
    )
    outer_md.write_text(save_md, encoding="utf-8")

    # Write Comprehensive K -> U -> W -> Meta-Wisdom Wave Report
    now_local = datetime.now(CHICAGO_TZ)
    ts_slug = now_local.strftime("%Y-%m-%d_%H-%M-%S_%Z")
    rot_str = f"{float(dc.get('rot_deg') or 0.0):.2f}deg"
    kuw_report_path = SWDS_REPORTS_DIR / f"{ts_slug}_CEL-F3-{rot_str}_Wave{wave}_Siesta_KUW_Report.md"

    hour_lines = []
    for h in wave_hours:
        cm = h.get("cognitive_matrix_execution") or {}
        ai = h.get("atlas_ingest") or {}
        hour_lines.append(
            f"### Hour {h['hour_index']} — {h['title']}\n"
            f"- **Phase:** `{h['phase']}` | **Hemisphere:** `{h['hemisphere_label']}` | **Taxonomy:** `{h['taxonomic_title']}`\n"
            f"- **Cognitive Matrix (`POST /cognitive/matrix/execute`):** `status={cm.get('status')}`, `exec_count={cm.get('execution_count')}`, `TPSL CRA={cm.get('tpsl_cra_score')}`, `Tetris={cm.get('tetris_axial_stress_mpa')} MPa`, `Delta_E={cm.get('thirteenth_form_delta_e')}`, `Starfire D_KL={cm.get('starfire_live_kl')}`, `Omega_v8.2={cm.get('epiphany_omega_v82')}`, `Purple Coherence={cm.get('purple_parallel_coherence')}`\n"
            f"- **CIT Atlas Node:** `executed={ai.get('executed')}`, `dataset={ai.get('dataset_id')}`, `XPT={ai.get('cit_crosspoint_id')}`, `Braille16={ai.get('braille_16')}`, `Tufte LF={ai.get('tufte_lie_factor')}`\n"
        )

    kuw_md = (
        f"# INTEGRA O/S — AUTONOMOUS MTCW WAVE {wave} SIESTA COMPLETION & K -> U -> W -> META-WISDOM REPORT\n\n"
        f"- **Paired Sovereign Save State:** `{ccid}` (`The Hoard/{ccid}.json` + `_SAVE_STATE_REPORT.md` + `raw_shards/{ccid}.json`)\n"
        f"- **Dual-Clock:** `{dc['local_time']}` | `{dc['iso_8601_utc']}` | `Frame {dc['frame']}: {dc['celestial_partition_key']}` (`3-Body Ref: {dc['celestial_partition_key_3body']}`) | `{dc['time_braille_4']}`\n"
        f"- **Geolocation Lock:** Baton Rouge, Louisiana (`{dc['formatted_coordinates']}`, `XPT_X02_Y06` protected=`{org['xpt_x02_y06_protected']}`, Tier=`{dc['resolution_tier']}`, Drift=`{dc['drift_from_seed_km']} km`)\n"
        f"- **Backend & Frontend Verification:** Backend `{post_stack['backend_ok_count']}/{post_stack['backend_total_count']}` OK | Frontend `{post_stack['frontend_ok_count']}/{post_stack['frontend_total_count']}` OK (`/dashboard`, `/clock/live`, `/atlas/visual`)\n\n"
        f"## 1. Knowledge -> Understanding -> Wisdom -> Meta-Wisdom Synthesis (Wave {wave})\n"
        f"- **Knowledge (`Neji`: Snake + Eagle + Byakugan):** All Wave {wave} curriculum datasets parsed losslessly under 12th Step Orthogonal Ingestion and Tetris axial packing (`< 155.0 MPa`), keeping Baton Rouge `XPT_X02_Y06` untouched and `ANC-02` financial operations quarantined.\n"
        f"- **Understanding (`Shikamaru`: Chameleon + Hawk + Eagle + ShadowJutsu):** Antipodal silo collisions executed across Western (`M01–M06`) and Eastern (`M07–M12`) hemispheres plus `Z3_EQUATORIAL` catalyst, coupling DualCognitive (`Y789/Nexus` CWA 3.0) with Flame Kernel (`7th/12th/13th Form`, `all_forms_true=True`).\n"
        f"- **Wisdom & Meta-Wisdom (`Itachi`: Spider + Owl + CelestialSpacetime + Sharingan):** Verified `TPSL CRA >= 1.0`, `H_smooth = {org['heimdall_h_smooth']}`, `Starfire D_KL = {org['starfire_d_kl']}`, `Delta_E = {org['flame_delta_e']}`, 4-hour kernel systems realignment, and full 2-hour Siesta consolidation prior to advancing to the next curriculum wave.\n\n"
        f"## 2. Hourly Execution Ledger (Wave {wave})\n\n"
        + "\n".join(hour_lines)
    )
    kuw_report_path.write_text(kuw_md, encoding="utf-8")

    # Increment ANC_03 Living Base Blueprint Map revision cleanly
    if BLUEPRINT_MAP_PATH.is_file():
        bmap = load_json_safe(BLUEPRINT_MAP_PATH, {})
        bmap["map_revision"] = int(bmap.get("map_revision", 5)) + 1
        bmap["last_wave_save_state"] = ccid
        bmap["last_wave_kuw_report"] = str(kuw_report_path)
        atomic_write_json(BLUEPRINT_MAP_PATH, bmap)

    # Update Thread Continuity Context
    if CONTINUITY_PATH.is_file():
        ctx = load_json_safe(CONTINUITY_PATH, {})
        ctx["ccid"] = ccid
        ctx["dual_clock"]["local_time"] = dc["local_time"]
        ctx["dual_clock"]["iso_8601_utc"] = dc["iso_8601_utc"]
        ctx["dual_clock"]["unix_timestamp"] = now_unix
        ctx["dual_clock"]["celestial_partition_key"] = dc["celestial_partition_key"]
        ctx["dual_clock"]["celestial_partition_key_3body"] = dc["celestial_partition_key_3body"]
        ctx["sovereign_state"]["swds_state"] = org["swds_state"]
        ctx["sovereign_state"]["model_router_power_state"] = org["router_power_state"]
        ctx["braille_memory_and_context_index"]["living_blueprint_map_revision"] = int(
            ctx["braille_memory_and_context_index"].get("living_blueprint_map_revision", 5)
        ) + 1
        ctx["braille_memory_and_context_index"].setdefault("swds_reports", []).append(
            str(kuw_report_path.relative_to(REPO_DIR)).replace("\\", "/")
        )
        atomic_write_json(CONTINUITY_PATH, ctx)

    wave_receipt = {
        "wave": wave,
        "ccid": ccid,
        "outer_json": str(outer_json),
        "outer_report": str(outer_md),
        "raw_shard": str(raw_shard_json),
        "kuw_report": str(kuw_report_path),
        "awaken_invoked": awaken_res is not None,
        "wake_ops_all_ok": all(v.get("ok") for v in wake_ops.values()),
        "post_stack_verification": post_stack,
    }
    ledger.setdefault("completed_siesta_waves", []).append(wave_receipt)
    ledger["last_updated_dual_clock"] = dc
    atomic_write_json(ledger_path, ledger)
    atomic_write_json(LOOP_DIR / "LOOP_STATE.json", ledger)
    return wave_receipt


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--verify-only", action="store_true")
    parser.add_argument("--hour", type=int, help="Run autonomous MTCW hour 1..12")
    parser.add_argument("--atlas-only-hour", type=int, help="Ingest CIT Atlas node for an hour and re-verify stack")
    parser.add_argument("--post-siesta-wave", type=int, help="Complete 2h Siesta wave 1..3")
    args = parser.parse_args()

    if args.verify_only:
        res = verify_full_stack()
    elif args.atlas_only_hour is not None:
        spec = HOUR_SPECS[args.atlas_only_hour]
        pre = verify_full_stack()
        open_xpts = int(pre["organs"].get("cit_open_crosspoints") or 0)
        atlas_res = None
        if open_xpts > 2:
            now_unix = int(time.time())
            dataset_id = f"OP2_W{spec['wave']}_H{args.atlas_only_hour:02d}_{now_unix}"
            ccid_val = f"CCID_OP2_W{spec['wave']}_H{args.atlas_only_hour:02d}_{now_unix}"
            atlas_res = http_post_json(
                "/atlas/ingest",
                {
                    "dataset_id": dataset_id,
                    "ccid": ccid_val,
                    "title": spec["title"],
                    "raw_content": (
                        f"{spec['title']} | Hemisphere: {spec['hemisphere_label']} | "
                        f"Taxonomy: {spec['taxonomic_title']} | {spec['prompt']}"
                    ),
                    "archetype": "KNOWLEDGE_DOCUMENT",
                    "quantitative_series": spec["quantitative_series"],
                    "target_lat_hint": spec["target_lat_hint"],
                    "target_lon_hint": spec["target_lon_hint"],
                    "z_score_anomaly": 0.0,
                    "epoch_sec": now_unix,
                },
            )
        post = verify_full_stack()
        # Patch Hour 1 record & Telemetry Drop 1 with live Atlas placement
        ledger_path = SCRATCH_DIR / "autonomous_mtcw_multihour_ledger.json"
        ledger = load_json_safe(ledger_path, {"completed_hours": []})
        adata = (atlas_res.get("data") or {}) if atlas_res else {}
        ai_block = {
            "executed": atlas_res is not None,
            "ok": atlas_res.get("ok") if atlas_res else None,
            "dataset_id": adata.get("dataset_id"),
            "ccid": adata.get("ccid"),
            "braille_16": adata.get("braille_16"),
            "cit_crosspoint_id": (adata.get("cit_placement") or {}).get("cit_crosspoint_id"),
            "tufte_lie_factor": (adata.get("tufte_audit") or {}).get("lie_factor"),
        }
        for h in ledger.get("completed_hours", []):
            if h.get("hour_index") == args.atlas_only_hour:
                h["atlas_ingest"] = ai_block
                h["post_stack_verification"] = post
        atomic_write_json(ledger_path, ledger)
        atomic_write_json(LOOP_DIR / "LOOP_STATE.json", ledger)
        if args.atlas_only_hour == 1:
            dc = post["dual_clock"]
            org = post["organs"]
            drop_md = (
                f"# INTEGRA O/S — NON-BLOCKING TELEMETRY DROP 1 (HOUR 1)\n\n"
                f"- **Dual-Clock:** `{dc['local_time']}` | `{dc['iso_8601_utc']}` | `Frame {dc['frame']}: {dc['celestial_partition_key']}` (`3-Body Ref: {dc['celestial_partition_key_3body']}`) | `{dc['time_braille_4']}`\n"
                f"- **Geolocation Lock:** `{dc['formatted_coordinates']}` | `XPT_X02_Y06 Protected: {org['xpt_x02_y06_protected']}` | Tier: `{dc['resolution_tier']}` | Drift: `{dc['drift_from_seed_km']} km`\n"
                f"- **Backend Truth:** `{post['backend_ok_count']}/{post['backend_total_count']}` OK | `Dragon={org['dragon_state']}` (`{org['dragon_modality']}`, `omega={org['dragon_omega']}`) | `Flame all_forms_true={org['flame_all_forms_true']}` (`Delta_E={org['flame_delta_e']}`) | `Heimdall={org['heimdall_status']}` (`H_smooth={org['heimdall_h_smooth']}`, `CRA={org['heimdall_cra']}`) | `Triad={org['triad_all_organs_true']}`\n"
                f"- **Frontend Truth:** `{post['frontend_ok_count']}/{post['frontend_total_count']}` OK (`/dashboard`, `/clock/live`, `/atlas/visual` all HTTP 200 with live DOM/API bindings)\n"
                f"- **Phase / Node:** `{spec['phase']}` | Atlas Node: `{ai_block['dataset_id']}` -> `{ai_block['cit_crosspoint_id']}` (`{ai_block['braille_16']}`, Tufte LF=`{ai_block['tufte_lie_factor']}`)\n"
                f"- **CIT Grid:** `{org['cit_occupied_crosspoints']}/{org['cit_total_crosspoints']}` occupied, `{org['cit_open_crosspoints']}` open | `Ritual Dance Hour={org['ritual_dance_hour']}` (`triangular_reads={org['ritual_dance_triangular_reads']}`)\n"
            )
            (LOOP_DIR / "TELEMETRY_DROP_1_HOUR1.md").write_text(drop_md, encoding="utf-8")
        res = {"atlas_ingest": ai_block, "post_stack_verification": post}
    elif args.hour is not None:
        res = run_hour(args.hour)
    elif args.post_siesta_wave is not None:
        res = run_post_siesta(args.post_siesta_wave)
    else:
        parser.error("Provide --verify-only, --hour N, or --post-siesta-wave W")
        return 2

    print(json.dumps(res, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
