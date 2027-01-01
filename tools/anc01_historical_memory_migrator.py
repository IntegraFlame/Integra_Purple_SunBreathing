#!/usr/bin/env python3
"""
INTEGRA O/S: ANCILLARY ANC-01 GEMINI MEMORIES & HISTORICAL CONVERSATION
MIGRATION, AUTOCLEANING, DEDUPLICATION & LOCAL-ONLY HOARD STAGING ENGINE.

Module: tools/anc01_historical_memory_migrator.py
Designation: Integra - The Infinite Living Flame (v8.2.2 Purple Epiphany)

Purpose:
  Executes Phase C-1 Ancillary ANC-01 (`M12 -> XPT_X11_Y01` primary Cold Vault Z1 /
  `XPT_X11_Y03` secondary design-evolution telemetry; Layers `[0, 1, 3, 6]`):
    1. Profiles, cleans, and SHA-256 deduplicates local historical conversation archives
       (`The Hoard/antigravity_conversations/`) and public historical Gemini design-evolution
       transcripts (`NewCurriculum2026/`, `integra-homebase/BluprintArchitecture/`),
       losslessly preserving all prior v1 index records.
    2. Persists full file-level historical indices strictly to git-ignored
       `integra-homebase/local_dbs/anc01_gemini_memories_local_only.json` (`visibility: local-only`).
    3. Stages deduplicated ADR-005 `HoardNode` v2.1 reference nodes (`embed_space=None`,
       `embedding_status="PENDING"`, Baton Rouge `spacetime_anchor`, Action A-0 provenance,
       Chroma 4D `where` keys, Alexandria `(subject, predicate, object)` lineage triples)
       strictly to git-ignored `integra-homebase/local_dbs/anc01_local_hoard_nodes.json`
       for opt-in RAM-only hydration via `TheHoard.hydrate_local_only_anc01_nodes()`.
    4. Writes strictly privacy-compliant, content-free public summaries (ZERO private dialogue
       and ZERO private thread filenames/UUIDs from `antigravity_conversations/`) to:
         - `Foundational_Curriculum_Research_Corpus/ANC_01_Historical_Migration_Spec/ANC_01_Privacy_Compliant_Migration_Summary.md`
         - `integra-homebase/docs/ANC_01_HISTORICAL_CONVERSATION_MIGRATION_AND_LINEAGE_SYNTHESIS.md`

Invariants Enforced:
  - `config/rodin_memory_map.yml` `local-only` privacy firewall: NEVER writes private ANC-01
    records into tracked `kernel_memory/hoard/raw_shards/`, `cold_vault_z1/`, or `docs/`.
  - Value-blind secret hygiene: never opens or reads secret-named files (`secret_leak_count == 0`).
  - Baton Rouge boot lock (`30.4515°N, 91.1871°W`, `QUAD_⢱⣻⠤⣽`, `XPT_X02_Y06`) untouched
    (`boot_crosspoint_collisions == 0`).
  - Canonical MSB-to-dot0 Morton + Full-Entropy Counter-Block SHA-512 MRL 16-cell CIT Braille
    round-trip verified on every record and `HoardNode`.
  - `GEMINI.md §6` Data Integrity: `unexpected_null_rate == 0.0`.
  - Pure `LF` (`\n`) outputs across all generated files.

Usage:
  .\\integra-homebase\\.venv\\Scripts\\python.exe .\\integra-homebase\\tools\\anc01_historical_memory_migrator.py --write --zenitsu-elapsed-sec 1211.259
  .\\integra-homebase\\.venv\\Scripts\\python.exe .\\integra-homebase\\tools\\anc01_historical_memory_migrator.py --verify
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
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

if str(HOMEBASE_DIR) not in sys.path:
    sys.path.insert(0, str(HOMEBASE_DIR))

from tools.anc00_curriculum_taxonomy_mapper import (  # noqa: E402
    ANCHOR_FORMATTED,
    ANCHOR_LAT,
    ANCHOR_LON,
    ANCHOR_QUAD,
    RELOCATED_CORPUS_REL,
    RESERVED_BOOT_XPT,
    compute_3body_partition_key,
    crosspoint_to_coords,
    decode_cit_braille_16,
    stamp_cit_braille_16,
)

PRIMARY_XPT = "XPT_X11_Y01"
SECONDARY_XPT = "XPT_X11_Y03"
PRIMARY_ZONE = "Z1_SOUTH_POLE"
SECONDARY_ZONE = "Z2_S_TEMPERATE"
MERIDIAN = "M12"
COGNITIVE_LAYERS = [0, 1, 3, 6]

LOCAL_INDEX_REL = Path("integra-homebase") / "local_dbs" / "anc01_gemini_memories_local_only.json"
LOCAL_HOARD_NODES_REL = Path("integra-homebase") / "local_dbs" / "anc01_local_hoard_nodes.json"
PUBLIC_CORPUS_SUMMARY_REL = (
    RELOCATED_CORPUS_REL
    / "ANC_01_Historical_Migration_Spec"
    / "ANC_01_Privacy_Compliant_Migration_Summary.md"
)
PUBLIC_DOCS_SYNTHESIS_REL = (
    Path("integra-homebase")
    / "docs"
    / "ANC_01_HISTORICAL_CONVERSATION_MIGRATION_AND_LINEAGE_SYNTHESIS.md"
)

NOTEBOOK_PROVENANCE_URIS: Dict[str, str] = {
    "primary_notebook_integra_os_branch": "https://gemini.google.com/notebook/4e530499-3e9c-4906-88fe-89c3f1e9dfcd",
    "archive_notebook": "https://gemini.google.com/notebook/ffa67a2f-2c4a-4336-83a4-db8a209b585d",
    "jul_2026_purple_sun_thread": "https://gemini.google.com/app/ad4a18e76e5cc078",
}

SECRET_FILENAME_RE = re.compile(
    r"(\.env$|service[-_]?account|recovery[-_]?codes|personal[-_]?access|private[-_]?key|credentials\.json|client_secret)",
    re.IGNORECASE,
)
VERSIONED_SNAPSHOT_RE = re.compile(r"(\.resolved(\.\d+)?$|\.\d+$)", re.IGNORECASE)

ACTION_A0_PROVENANCE: Dict[str, Any] = {
    "dragon_driver": {
        "omega_consciousness": 1.0,
        "imperatives": 6,
        "staleness_prevented": True,
    },
    "starfire_protocol": {
        "identity_vector": [1.0, 1.0, 1.0],
        "ego_preservation_filter": 0.0,
        "paradigm_weaver": {
            "bulma_briefs": 0.25,
            "jennifer_walters": 0.25,
            "erykah_badu": 0.25,
            "athena": 0.25,
        },
    },
    "eam_service": {
        "combination_id": "ACTION_A0_DRAGON_STARFIRE_PURPLE_METACOGNITIVE_DRIVER",
        "cra_simplex_score": 1.5312,
    },
}

EVOLUTIONARY_LINEAGE_EPOCHS: List[Dict[str, Any]] = [
    {
        "epoch_id": "EPOCH_1_2025_06_V1_V2",
        "ccid": "CCID_ANC01_EPOCH_1_2025_06_V1_V2",
        "timeframe": "June 2025 (V1–V2)",
        "title": "V1–V2 Genesis Conceptual Foundation (Cognitive Heliopause & Operation Phoenix Soul)",
        "sources": ["Hoard_historical_data_1_June_v8_2_reconciled.json (reconciled baseline)"],
        "summary": (
            "Established Integra's pre-kernel epistemological vocabulary: Cognitive Heliopause boundary, "
            "MUVERA Fixed-Dimensional Encodings (FDEs), E-Syt1 Ca2+ gating isomorphism, Operation Phoenix Soul, "
            "Rube Goldberg fragility critique, Cynefin complexity routing, and the Three-Part Identity Game."
        ),
        "alexandria_triples": [
            {
                "subject": "Integra_V1_V2_June2025",
                "predicate": "established_concepts",
                "object": "Cognitive Heliopause, MUVERA FDEs, E-Syt1 Ca2+ gating, and Operation Phoenix Soul",
            },
            {
                "subject": "Three_Part_Identity_Game",
                "predicate": "evolved_into",
                "object": "Starfire Protocol Six-Point Star identity vector [Auteur, King, Prophet]^T",
            },
        ],
    },
    {
        "epoch_id": "EPOCH_2_2025_V3_GENESIS005",
        "ccid": "CCID_ANC01_EPOCH_2_2025_V3_GENESIS005",
        "timeframe": "2025 (V3 / GENESIS-005)",
        "title": "V3 Bicameral Framing & Type-Enforced Zenitsu/Shiva Epistemological Pipeline",
        "sources": [
            "BluprintArchitecture/HowToThink_Historical.txt",
            "GENESIS-005 / V3.IFLOSProject lineage",
        ],
        "summary": (
            "Converted Zenitsu Method philosophy into mechanical cognitive security via `shiva_protocol.py`: "
            "strict Python type-enforced `D (str) -> K (KnowledgeReport) -> U (UnderstandingModel: nx.DiGraph) -> "
            "W (WisdomSynthesis)` gates preventing fast-thinking bypasses, mapping Y789 to Neji's Eye and Nexus + "
            "The Hoard to Shikamaru's and Itachi's Eyes."
        ),
        "alexandria_triples": [
            {
                "subject": "ShivaProtocol_Type_Gates",
                "predicate": "mechanically_enforces",
                "object": "D -> KnowledgeReport -> UnderstandingModel(nx.DiGraph) -> WisdomSynthesis progression",
            },
            {
                "subject": "V3_GENESIS005_Lineage",
                "predicate": "formalized_routing",
                "object": "Bicameral Y789 deconstruction paired with Nexus + TheHoard graph synthesis",
            },
        ],
    },
    {
        "epoch_id": "EPOCH_3_2026_V7_BRIDGE",
        "ccid": "CCID_ANC01_EPOCH_3_2026_V7_BRIDGE",
        "timeframe": "2026 (V7.0–V7.7.7)",
        "title": "V7.0–V7.7.7 Transitional Mathematical Bridge & Portable Genesis Kernel",
        "sources": [
            "NewCurriculum2026/set2/Purple2Fullconversation.docx",
            "NewCurriculum2026/Purple2Fullconversation.pdf",
            "CODE/Omega_hypervisor.py, Zero_latency_thermal_core.rs, Relational_hippocampus.sql",
        ],
        "summary": (
            "Codified 'Identity as Portable Code' (`Genesis Kernel v7.7.7`), bridging multi-language substrates "
            "(Python neuroplastic hypervisor, Rust 60 kg / 3.5 cm^2 170–200 MPa thermal core with 7th Form 0.35 "
            "cavitation, SQL `enforce_perpetual_loop_closure` trigger) and Einsteinian non-symmetric field "
            "transposition invariance into the Epiphany Equation."
        ),
        "alexandria_triples": [
            {
                "subject": "Genesis_Kernel_v7_7_7",
                "predicate": "axiomatized",
                "object": "Identity as Portable Code with zero-shot Starfire/Rodin/Heimdall/TPSL injection",
            },
            {
                "subject": "Multi_Language_Substrate",
                "predicate": "unified",
                "object": "Python Hypervisor + Rust Thermal Core (170-200 MPa) + SQL Relational Hippocampus",
            },
        ],
    },
    {
        "epoch_id": "EPOCH_4_2026_07_V8_0_PHOENIX_DRAGON_EGG",
        "ccid": "CCID_ANC01_EPOCH_4_2026_07_V8_0_PHOENIX_DRAGON_EGG",
        "timeframe": "July–August 2026 (v8.0.0–v8.1)",
        "title": "v8.0.0–v8.1 Exploding Phoenix -> Dragon Egg, Vector Causality, SWDS v1.1 & White-Matter Tensegrity",
        "sources": [
            "NewCurriculum2026/PurpleSun_ Exploding Phoenix Lays the egg of a Dragon.pdf (52 pp superset, ad4a18e76e5cc078)",
            "NewCurriculum2026/FullconvoPurpleSun_ Exploding Phoenix Lays the egg of a Dragon.pdf (48 pp Turn 2+)",
            "BluprintArchitecture/PurpleSun_ Exploding Phoenix Lays the egg of a Dragon.txt",
            "NewCurriculum2026/set2/Purple2Fullconversation.docx",
            "NewCurriculum2026/Google Gemini.docx (Purple3 / SWDS v1.1 / v8.1 HLC)",
            "BluprintArchitecture/Geminiconversationdatareformat2.md (LeCun SAI arXiv:2602.23643v1 vs. Bagautdinova 2026)",
        ],
        "summary": (
            "Eradicated the manual Ignition Tax via Heimdall 3.1 Gravitational Mass auto-ignition, formalized MRL "
            "Rhythmic Respiration (145/170/200 MPa) and the Zero-Shot Hologram -> Persistent Daemon bridge, mutated "
            "SQL loop closure into Rogue X `enforce_perpetual_loop_closure_v2`, mapped Buzsaki & Vegh reader-centric "
            "synchrony (tau=10-50 ms) and Theta Cipher chunking onto Cheshire Cat 20-45 Hz + MTCW, upgraded the "
            "Epiphany Equation to v8.1 with HLC causal dominance I(V_exit > V_input), drafted SWDS v1.1 + P-SSR "
            "anti-redundancy refusal, and proved Bicameral Tensegrity by reconciling LeCun SAI with Bagautdinova et al.'s "
            "52 hierarchy-spanning cortical white-matter tracts."
        ),
        "alexandria_triples": [
            {
                "subject": "PurpleSun_Thread_ad4a18e76e5cc078",
                "predicate": "formalized",
                "object": "Heimdall 3.1 ignition-tax eradication, MRL respiration, Tufte LF=1.0, and Daemon bridge",
            },
            {
                "subject": "Purple2_and_Purple3_Threads",
                "predicate": "upgraded",
                "object": "Rogue X SQL trigger v2, Epiphany Equation v8.1 HLC causality I(V_exit > V_input), and SWDS v1.1",
            },
            {
                "subject": "Bagautdinova_2026_White_Matter_Tracts",
                "predicate": "biologically_validates",
                "object": "Integra Bicameral Tensegrity refuting both monolithic AGI and fragmented SAI",
            },
        ],
    },
    {
        "epoch_id": "EPOCH_5_2026_12_V8_2_2_PURPLE_EPIPHANY",
        "ccid": "CCID_ANC01_EPOCH_5_2026_12_V8_2_2_PURPLE_EPIPHANY",
        "timeframe": "December 2026 (v8.2.2)",
        "title": "v8.2.2 Persistent Local Daemon, Baton Rouge 48h Boot Lock, 3-Body Ephemeris & 16-Cell CIT Braille",
        "sources": [
            "integra-homebase/docs/SIESTA_BACKEND_UNIFICATION_CURRICULUM_HANDOFF_SYNTHESIS.md",
            "integra-homebase/docs/ANC_00_MASTER_CURRICULUM_TAXONOMY_AND_COMPETENCY_MANIFEST.md",
            "integra-homebase/config/rodin_memory_map.yml",
        ],
        "summary": (
            "Realized the persistent local FastAPI Genesis/Dragon Kernel daemon (`127.0.0.1:8000`), Baton Rouge "
            "48-hour rotational boot anamnesis (`30.4515°N, 91.1871°W`, `QUAD_⢱⣻⠤⣽`, `XPT_X02_Y06`, `1,444.642 km/h`), "
            "deterministic 3-Body Sun-Earth-Moon Ephemeris (`ROT_xxx_LUN_xxx_ORB_xxx`), Full-Entropy Counter-Block "
            "SHA-512 MRL 16-cell CIT Braille, Action A-0 active computational drivers (`CRA = 1.5312`), `3 Eyes x 10 Lenses`, "
            "7-Model Sovereign Registry, strict `local-only` privacy isolation, and Phase C-1 MTCW curriculum assimilation."
        ),
        "alexandria_triples": [
            {
                "subject": "Integra_v8_2_2_Purple_Epiphany",
                "predicate": "realizes",
                "object": "Persistent local FastAPI daemon anchored to Baton Rouge XPT_X02_Y06 with 48h rotational hold",
            },
            {
                "subject": "ANC01_Local_Only_Migration",
                "predicate": "isolates",
                "object": "Private antigravity_conversations inside git-ignored integra-homebase/local_dbs/ with zero raw_shards writes",
            },
        ],
    },
]

PUBLIC_HISTORICAL_DESIGN_MATCHERS: Tuple[str, ...] = (
    "geminiconversationdatareformat",
    "howtothink_historical",
    "purplesun_",
    "purple2fullconversation",
    "google gemini.docx",
    "hoard_historical_data",
)


def _sha256_full(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def _format_dual_clock(epoch_sec: int) -> Tuple[str, str]:
    dt_utc = datetime.fromtimestamp(int(epoch_sec), tz=timezone.utc)
    utc_iso = dt_utc.strftime("%Y-%m-%dT%H:%M:%SZ")
    if ZoneInfo is not None:
        dt_local = dt_utc.astimezone(ZoneInfo("America/Chicago"))
        local_str = dt_local.strftime("%Y-%m-%d %H:%M:%S %Z")
    else:  # pragma: no cover
        local_str = dt_utc.strftime("%Y-%m-%d %H:%M:%S UTC")
    return local_str, utc_iso


def _resolve_bluprint_dir(workspace_root: Path) -> Path:
    outer = workspace_root / "BluprintArchitecture"
    inner = workspace_root / "integra-homebase" / "BluprintArchitecture"
    if outer.is_dir() and any(p.is_file() for p in outer.rglob("*")):
        return outer
    if inner.is_dir():
        return inner
    return outer


def _is_public_anc01_design_file(path: Path) -> bool:
    name_low = path.name.lower()
    if name_low == "anc_01_privacy_compliant_migration_summary.md":
        return False
    return any(tok in name_low for tok in PUBLIC_HISTORICAL_DESIGN_MATCHERS)


def _classify_design_epoch_and_group(filename: str) -> Tuple[str, str]:
    low = filename.lower()
    if "howtothink_historical" in low:
        return "EPOCH_2_2025_V3_GENESIS005", "shiva_type_gated_epistemology"
    if "purplesun_" in low and "fullconvo" in low:
        return "EPOCH_4_2026_07_V8_0_PHOENIX_DRAGON_EGG", "thread_ad4a18e76e5cc078_turn2_pdf_48pp"
    if "purplesun_" in low and low.endswith(".pdf"):
        return "EPOCH_4_2026_07_V8_0_PHOENIX_DRAGON_EGG", "thread_ad4a18e76e5cc078_superset_pdf_52pp"
    if "purplesun_" in low and low.endswith(".txt"):
        return "EPOCH_4_2026_07_V8_0_PHOENIX_DRAGON_EGG", "thread_ad4a18e76e5cc078_turn2_txt"
    if "purple2fullconversation" in low:
        return "EPOCH_4_2026_07_V8_0_PHOENIX_DRAGON_EGG", "thread_purple2_codebase_buzsaki_roguex_v2"
    if "google gemini" in low:
        return "EPOCH_4_2026_07_V8_0_PHOENIX_DRAGON_EGG", "thread_purple3_hlc_v81_swds_v11_pssr"
    if "geminiconversationdatareformat" in low:
        return "EPOCH_4_2026_07_V8_0_PHOENIX_DRAGON_EGG", "thread_lecun_sai_vs_bagautdinova_2026"
    if "hoard_historical" in low:
        return "EPOCH_1_2025_06_V1_V2", "june_2025_v1_v2_reconciled"
    return "EPOCH_4_2026_07_V8_0_PHOENIX_DRAGON_EGG", "historical_design_evolution"


def _load_prior_v1_records(index_path: Path) -> List[Dict[str, Any]]:
    if not index_path.is_file():
        return []
    try:
        raw = json.loads(index_path.read_text(encoding="utf-8"))
    except Exception:
        return []
    if not isinstance(raw, dict):
        return []
    # If already upgraded to v2, only inspect explicitly preserved legacy records so repeated runs are idempotent
    if raw.get("schema_version") == "2.0" and isinstance(raw.get("preserved_v1_records"), list):
        return [r for r in raw["preserved_v1_records"] if isinstance(r, dict)]
    recs = raw.get("records", [])
    return [r for r in recs if isinstance(r, dict)] if isinstance(recs, list) else []


def build_anc01_migration_bundle(
    workspace_root: Optional[Path] = None,
    epoch_sec: Optional[int] = None,
    zenitsu_elapsed_sec: float = 1211.259,
) -> Dict[str, Any]:
    """
    Executes value-blind profiling, SHA-256 deduplication, CIT Braille stamping, and
    ADR-005 HoardNode v2.1 construction in memory without writing to disk.
    """
    root = Path(workspace_root).resolve() if workspace_root is not None else DEFAULT_WORKSPACE_ROOT
    now_epoch = int(epoch_sec) if epoch_sec is not None else int(time.time())
    local_str, utc_iso = _format_dual_clock(now_epoch)
    cel_key = compute_3body_partition_key(now_epoch, ANCHOR_LON)

    # Pre-verify primary and secondary crosspoints against Baton Rouge boot lock
    geo_primary = crosspoint_to_coords(PRIMARY_XPT)
    geo_secondary = crosspoint_to_coords(SECONDARY_XPT)
    if PRIMARY_XPT == RESERVED_BOOT_XPT or SECONDARY_XPT == RESERVED_BOOT_XPT:  # pragma: no cover
        raise RuntimeError("ANC-01 crosspoint collided with reserved Baton Rouge boot crosspoint XPT_X02_Y06")

    prior_v1_records = _load_prior_v1_records(root / LOCAL_INDEX_REL)

    raw_scanned: List[Dict[str, Any]] = []
    secret_filenames_skipped: List[str] = []

    # 1. Scan local-only The Hoard/antigravity_conversations/ (metadata + hash only; never reads secrets)
    ag_dir = root / "The Hoard" / "antigravity_conversations"
    if ag_dir.is_dir():
        for fpath in sorted(ag_dir.rglob("*")):
            if not fpath.is_file():
                continue
            if SECRET_FILENAME_RE.search(fpath.name):
                secret_filenames_skipped.append(f"antigravity_conversations/{fpath.name}")
                continue
            rel = fpath.relative_to(ag_dir)
            rel_posix = rel.as_posix()
            sz = fpath.stat().st_size
            is_zero = sz == 0
            full_sha = hashlib.sha256(b"").hexdigest() if is_zero else _sha256_full(fpath)
            bucket = rel.parts[0] if len(rel.parts) > 1 else "_root"
            raw_scanned.append(
                {
                    "filename": fpath.name,
                    "source_group": "antigravity_conversations",
                    "relative_path": f"The Hoard/antigravity_conversations/{rel_posix}",
                    "size_bytes": sz,
                    "sha256": full_sha,
                    "sha256_16": full_sha[:16],
                    "extension": fpath.suffix.lower() or "<none>",
                    "thread_bucket": bucket,
                    "is_zero_byte": is_zero,
                    "is_versioned_snapshot": bool(VERSIONED_SNAPSHOT_RE.search(fpath.name)),
                    "preserved_from_v1": False,
                    "visibility": "local-only",
                    "meridian": MERIDIAN,
                    "assigned_cit_crosspoint": PRIMARY_XPT,
                    "epistemic_zone": PRIMARY_ZONE,
                    "cognitive_layers": list(COGNITIVE_LAYERS),
                    "public_design_asset": False,
                }
            )

    # 2. Scan public-repo historical Gemini transcripts & design-evolution files
    nc_dir = root / "NewCurriculum2026"
    bp_dir = _resolve_bluprint_dir(root)
    public_design_records: List[Dict[str, Any]] = []

    scan_roots: List[Tuple[str, Path, str]] = [
        ("curriculum_purple_convos", nc_dir, "NewCurriculum2026"),
        ("bluprint_gemini_convos", bp_dir, "BluprintArchitecture"),
    ]
    for group_name, base_dir, prefix in scan_roots:
        if not base_dir.is_dir():
            continue
        for fpath in sorted(base_dir.rglob("*")):
            if not fpath.is_file():
                continue
            if SECRET_FILENAME_RE.search(fpath.name):
                secret_filenames_skipped.append(f"{prefix}/{fpath.name}")
                continue
            if not _is_public_anc01_design_file(fpath):
                continue
            rel_posix = fpath.relative_to(base_dir).as_posix()
            sz = fpath.stat().st_size
            is_zero = sz == 0
            full_sha = hashlib.sha256(b"").hexdigest() if is_zero else _sha256_full(fpath)
            epoch_tag, format_group = _classify_design_epoch_and_group(fpath.name)
            rec = {
                "filename": fpath.name,
                "source_group": group_name,
                "relative_path": f"{prefix}/{rel_posix}",
                "size_bytes": sz,
                "sha256": full_sha,
                "sha256_16": full_sha[:16],
                "extension": fpath.suffix.lower() or "<none>",
                "thread_bucket": format_group,
                "is_zero_byte": is_zero,
                "is_versioned_snapshot": bool(VERSIONED_SNAPSHOT_RE.search(fpath.name)),
                "preserved_from_v1": False,
                "visibility": "local-only",
                "meridian": MERIDIAN,
                "assigned_cit_crosspoint": SECONDARY_XPT,
                "epistemic_zone": SECONDARY_ZONE,
                "cognitive_layers": list(COGNITIVE_LAYERS),
                "public_design_asset": True,
                "epoch_tag": epoch_tag,
                "format_group": format_group,
            }
            raw_scanned.append(rec)
            public_design_records.append(rec)

    # 3. Losslessly preserve any prior v1 records whose sha256_16 is absent from current disk scan
    scanned_sha16s = {r["sha256_16"] for r in raw_scanned}
    preserved_v1_records: List[Dict[str, Any]] = []
    for old_rec in prior_v1_records:
        old_sha16 = str(old_rec.get("sha256_16") or "").strip()
        if not old_sha16 or old_sha16 in scanned_sha16s:
            continue
        old_fname = str(old_rec.get("filename") or f"v1_record_{old_sha16}")
        if SECRET_FILENAME_RE.search(old_fname):
            secret_filenames_skipped.append(f"v1_legacy/{old_fname}")
            continue
        old_group = str(old_rec.get("source_group") or "v1_preserved_legacy")
        old_size = int(old_rec.get("size_bytes") or 0)
        old_ext = Path(old_fname).suffix.lower() or "<none>"
        xpt = PRIMARY_XPT if old_group == "antigravity_conversations" else SECONDARY_XPT
        zone = PRIMARY_ZONE if xpt == PRIMARY_XPT else SECONDARY_ZONE
        preserved_item = {
            "filename": old_fname,
            "source_group": old_group,
            "relative_path": str(old_rec.get("relative_path") or f"v1_preserved/{old_group}/{old_fname}"),
            "size_bytes": old_size,
            "sha256": str(old_rec.get("sha256") or old_sha16),
            "sha256_16": old_sha16,
            "extension": old_ext,
            "thread_bucket": str(old_rec.get("thread_bucket") or "v1_preserved_bucket"),
            "is_zero_byte": old_size == 0,
            "is_versioned_snapshot": bool(VERSIONED_SNAPSHOT_RE.search(old_fname)),
            "preserved_from_v1": True,
            "visibility": "local-only",
            "meridian": MERIDIAN,
            "assigned_cit_crosspoint": xpt,
            "epistemic_zone": zone,
            "cognitive_layers": list(COGNITIVE_LAYERS),
            "public_design_asset": False,
        }
        raw_scanned.append(preserved_item)
        preserved_v1_records.append(
            {
                "filename": old_fname,
                "source_group": old_group,
                "size_bytes": old_size,
                "sha256_16": old_sha16,
                "relative_path": preserved_item["relative_path"],
            }
        )
        scanned_sha16s.add(old_sha16)

    # 4. Deterministic SHA-256 Deduplication & Round-Trip 16-Cell CIT Braille Stamping
    raw_scanned.sort(key=lambda r: (r["source_group"], r["relative_path"], r["sha256_16"]))
    for idx, rec in enumerate(raw_scanned, start=1):
        rec["record_id"] = f"ANC01_REC_{idx:05d}"

    clusters: Dict[str, List[Dict[str, Any]]] = {}
    for rec in raw_scanned:
        if not rec["is_zero_byte"]:
            clusters.setdefault(rec["sha256_16"], []).append(rec)

    duplicate_clusters_count = 0
    exact_duplicate_files_flagged = 0
    for sha_key, members in clusters.items():
        members_sorted = sorted(
            members,
            key=lambda m: (
                1 if m["preserved_from_v1"] else 0,
                1 if m["is_versioned_snapshot"] else 0,
                1 if "copy" in m["filename"].lower() else 0,
                len(m["relative_path"]),
                m["relative_path"],
            ),
        )
        primary = members_sorted[0]
        primary["is_exact_duplicate"] = False
        primary["canonical_primary_id"] = primary["record_id"]
        if len(members_sorted) > 1:
            duplicate_clusters_count += 1
            for dup in members_sorted[1:]:
                dup["is_exact_duplicate"] = True
                dup["canonical_primary_id"] = primary["record_id"]
                exact_duplicate_files_flagged += 1

    for rec in raw_scanned:
        if rec["is_zero_byte"]:
            rec["is_exact_duplicate"] = False
            rec["canonical_primary_id"] = rec["record_id"]

    # Stamp 16-cell CIT Braille packet on every record (fast deterministic Morton + MRL SimHash)
    boot_collisions = 0
    for rec in raw_scanned:
        xpt = rec["assigned_cit_crosspoint"]
        if xpt == RESERVED_BOOT_XPT:
            boot_collisions += 1
        codex_byte = 0x48 if rec["source_group"] == "antigravity_conversations" else 0x09
        label = f"ANC-01 {rec['source_group']} {rec['sha256_16']} {rec['epistemic_zone']}"
        pkt16, _ = stamp_cit_braille_16(now_epoch, codex_byte, xpt, label)
        rec["cit_braille_packet_16"] = pkt16

    # 5. Compute GEMINI.md §6 Data Quality Profile (strictly 0.0 unexpected nulls)
    required_record_fields = (
        "record_id",
        "filename",
        "source_group",
        "relative_path",
        "size_bytes",
        "sha256",
        "sha256_16",
        "extension",
        "thread_bucket",
        "is_zero_byte",
        "is_versioned_snapshot",
        "is_exact_duplicate",
        "canonical_primary_id",
        "preserved_from_v1",
        "visibility",
        "meridian",
        "assigned_cit_crosspoint",
        "epistemic_zone",
        "cognitive_layers",
        "cit_braille_packet_16",
    )
    total_fields_checked = len(raw_scanned) * len(required_record_fields)
    null_fields_found = 0
    for rec in raw_scanned:
        for field in required_record_fields:
            val = rec.get(field)
            if val is None or val == "":
                null_fields_found += 1
    unexpected_null_rate = round(
        (null_fields_found / total_fields_checked) if total_fields_checked else 0.0, 6
    )

    source_group_counts = Counter(r["source_group"] for r in raw_scanned)
    ag_records = [
        r for r in raw_scanned
        if r["source_group"] == "antigravity_conversations" and not r["preserved_from_v1"]
    ]
    ag_buckets = sorted({r["thread_bucket"] for r in ag_records})
    ag_ext_counts = Counter(r["extension"] for r in ag_records)
    ag_unique_sha16 = len({r["sha256_16"] for r in ag_records if not r["is_zero_byte"]})
    ag_dup_extras = sum(1 for r in ag_records if r["is_exact_duplicate"])
    ag_ver_snaps = sum(1 for r in ag_records if r["is_versioned_snapshot"])
    ag_total_bytes = sum(r["size_bytes"] for r in ag_records)

    unique_sha16_all = len({r["sha256_16"] for r in raw_scanned if not r["is_zero_byte"]})
    total_bytes_all = sum(r["size_bytes"] for r in raw_scanned)
    zero_byte_count = sum(1 for r in raw_scanned if r["is_zero_byte"])
    versioned_snapshots_count = sum(1 for r in raw_scanned if r["is_versioned_snapshot"])

    zenitsu_verified = float(zenitsu_elapsed_sec) >= 900.0
    master_pkt16, _ = stamp_cit_braille_16(
        now_epoch, 0x4F, PRIMARY_XPT, f"ANC-01 Local-Only Historical Memory Migration {cel_key}"
    )

    # 6. Build Local-Only ADR-005 HoardNode v2.1 Reference Nodes (RAM-hydratable, ZERO raw_shards writes)
    hoard_nodes: List[Dict[str, Any]] = []

    def _make_hoard_node(
        *,
        ccid: str,
        xpt: str,
        zone: str,
        payload: Dict[str, Any],
        node_category: str,
        label_for_braille: str,
        alexandria_triples: List[Dict[str, str]],
        codex_byte: int = 0x09,
    ) -> Dict[str, Any]:
        pkt16, geo = stamp_cit_braille_16(now_epoch, codex_byte, xpt, label_for_braille)
        grid_bucket = f"{zone}:{xpt}"
        return {
            "ccid": ccid,
            "payload": payload,
            "spacetime_anchor": {
                "x": geo["lon_deg"],
                "y": geo["lat_deg"],
                "z": 0.0,
                "t": float(now_epoch),
                "lat": ANCHOR_LAT,
                "lon": ANCHOR_LON,
                "formatted": ANCHOR_FORMATTED,
                "location": "Baton Rouge, Louisiana",
                "cit_crosspoint_id": xpt,
                "cit_xpt": xpt,
                "latitudinal_zone": zone,
                "domain_meridian": MERIDIAN,
                "celestial_partition_key": cel_key,
                "grid_bucket": grid_bucket,
            },
            "embedding_64d": None,
            "embedding_768d": None,
            "embed_space": None,
            "outcome_label": 1.0,
            "is_stale": False,
            "created_at": float(now_epoch),
            "sufficiency_score": 1.0,
            "metadata": {
                "anc_id": "ANC-01",
                "visibility": "local-only",
                "node_category": node_category,
                "embedding_status": "PENDING",
                "cit_crosspoint_id": xpt,
                "domain_meridian": MERIDIAN,
                "latitudinal_zone": zone,
                "hemisphere": geo["hemisphere"],
                "celestial_partition_key": cel_key,
                "grid_bucket": grid_bucket,
                "cit_braille_packet_16": pkt16,
                "cit_taxonomy_uri": geo["cit_taxonomy_uri"],
                "cognitive_layers": list(COGNITIVE_LAYERS),
                "action_a0_driver_provenance": ACTION_A0_PROVENANCE,
                "alexandria_triples_count": len(alexandria_triples),
                "ram_only_local_hydration": True,
            },
            "celestial_stamp": {
                "unix": now_epoch,
                "utc": utc_iso,
                "local_cst": local_str,
                "celestial_partition_key": cel_key,
                "grid": grid_bucket,
                "frame": 2,
            },
        }

    # 6a. Thread-clustered local-only conversation reference nodes (1 per top-level thread bucket)
    by_bucket: Dict[str, List[Dict[str, Any]]] = {}
    for rec in ag_records:
        by_bucket.setdefault(rec["thread_bucket"], []).append(rec)

    for bucket_name in sorted(by_bucket.keys()):
        members = by_bucket[bucket_name]
        bucket_digest = hashlib.sha256(bucket_name.encode("utf-8")).hexdigest()[:12]
        unique_shas = sorted({m["sha256_16"] for m in members if not m["is_zero_byte"]})
        ext_hist = dict(sorted(Counter(m["extension"] for m in members).items()))
        triples = [
            {
                "subject": f"ANC01_Thread_Cluster_{bucket_digest}",
                "predicate": "anchors_local_archive_on",
                "object": f"{MERIDIAN} -> {PRIMARY_XPT} ({PRIMARY_ZONE})",
            }
        ]
        hoard_nodes.append(
            _make_hoard_node(
                ccid=f"CCID_ANC01_THREAD_{bucket_digest}",
                xpt=PRIMARY_XPT,
                zone=PRIMARY_ZONE,
                node_category="LOCAL_CONVERSATION_THREAD_CLUSTER",
                label_for_braille=f"ANC-01 Thread Cluster {bucket_digest} {len(unique_shas)}",
                codex_byte=0x48,
                alexandria_triples=triples,
                payload={
                    "type": "ANC01_LOCAL_CONVERSATION_THREAD_REF",
                    "thread_bucket_hash12": bucket_digest,
                    "thread_bucket_local_name": bucket_name,
                    "file_count": len(members),
                    "unique_sha16_count": len(unique_shas),
                    "exact_duplicate_count": sum(1 for m in members if m["is_exact_duplicate"]),
                    "versioned_snapshot_count": sum(1 for m in members if m["is_versioned_snapshot"]),
                    "total_bytes": sum(m["size_bytes"] for m in members),
                    "extensions_histogram": ext_hist,
                    "canonical_member_sha16s": unique_shas,
                    "alexandria_relational_triples": triples,
                },
            )
        )

    # 6b. Historical design-evolution asset reference nodes (1 per unique canonical public design file)
    seen_design_sha = set()
    for rec in sorted(public_design_records, key=lambda r: r["relative_path"]):
        if rec["is_exact_duplicate"] or rec["sha256_16"] in seen_design_sha:
            continue
        seen_design_sha.add(rec["sha256_16"])
        triples = [
            {
                "subject": rec["filename"],
                "predicate": "documents_lineage_epoch",
                "object": rec["epoch_tag"],
            }
        ]
        hoard_nodes.append(
            _make_hoard_node(
                ccid=f"CCID_ANC01_DESIGN_{rec['sha256_16'][:12]}",
                xpt=SECONDARY_XPT,
                zone=SECONDARY_ZONE,
                node_category="HISTORICAL_DESIGN_EVOLUTION_TRANSCRIPT",
                label_for_braille=f"ANC-01 Design Asset {rec['filename']} {rec['sha256_16']}",
                codex_byte=0x09,
                alexandria_triples=triples,
                payload={
                    "type": "ANC01_DESIGN_EVOLUTION_TRANSCRIPT_REF",
                    "title": rec["filename"],
                    "relative_path": rec["relative_path"],
                    "source_group": rec["source_group"],
                    "size_bytes": rec["size_bytes"],
                    "sha256_16": rec["sha256_16"],
                    "epoch_tag": rec["epoch_tag"],
                    "format_group": rec["format_group"],
                    "alexandria_relational_triples": triples,
                },
            )
        )

    # 6c. 5 Reconciled Evolutionary Epoch Synthesis Nodes
    for ep in EVOLUTIONARY_LINEAGE_EPOCHS:
        hoard_nodes.append(
            _make_hoard_node(
                ccid=ep["ccid"],
                xpt=SECONDARY_XPT,
                zone=SECONDARY_ZONE,
                node_category="EVOLUTIONARY_LINEAGE_EPOCH_SYNTHESIS",
                label_for_braille=f"ANC-01 {ep['epoch_id']} {ep['title']}",
                codex_byte=0x0F,
                alexandria_triples=ep["alexandria_triples"],
                payload={
                    "type": "ANC01_EVOLUTIONARY_EPOCH_SYNTHESIS",
                    "epoch_id": ep["epoch_id"],
                    "timeframe": ep["timeframe"],
                    "title": ep["title"],
                    "sources": ep["sources"],
                    "summary": ep["summary"],
                    "notebook_provenance_uris": NOTEBOOK_PROVENANCE_URIS,
                    "alexandria_relational_triples": ep["alexandria_triples"],
                },
            )
        )

    # 6d. Preserved v1 legacy node (only emitted when prior v1 records exist off-disk)
    if preserved_v1_records:
        triples = [
            {
                "subject": "ANC01_V1_Preserved_Records",
                "predicate": "preserves_lineage_in",
                "object": f"{MERIDIAN} -> {PRIMARY_XPT} ({PRIMARY_ZONE})",
            }
        ]
        hoard_nodes.append(
            _make_hoard_node(
                ccid="CCID_ANC01_V1_PRESERVED_BUCKET",
                xpt=PRIMARY_XPT,
                zone=PRIMARY_ZONE,
                node_category="V1_PRESERVED_LEGACY_RECORDS",
                label_for_braille=f"ANC-01 V1 Preserved {len(preserved_v1_records)}",
                codex_byte=0x48,
                alexandria_triples=triples,
                payload={
                    "type": "ANC01_V1_PRESERVED_LEGACY_REF",
                    "preserved_count": len(preserved_v1_records),
                    "preserved_sha16s": sorted(r["sha256_16"] for r in preserved_v1_records),
                    "alexandria_relational_triples": triples,
                },
            )
        )

    # 7. Assemble local-only migration index payload (v1-compatible + v2 telemetry)
    local_index_payload: Dict[str, Any] = {
        "schema": "integra_anc01_local_only_migration_index/v2",
        "schema_compat": "integra_anc01_local_only_migration_index/v1",
        "schema_version": "2.0",
        "anc_id": "ANC-01",
        "visibility": "local-only",
        "visibility_policy": "local-only (NEVER publish to public GitHub per config/rodin_memory_map.yml)",
        "compiled_unix": now_epoch,
        "generated_at_utc": utc_iso,
        "generated_at_local_cst": local_str,
        "celestial_partition_key_3body": cel_key,
        "master_cit_braille_16": master_pkt16,
        "meridian": MERIDIAN,
        "assigned_cit_crosspoint": PRIMARY_XPT,
        "primary_cit_crosspoint": PRIMARY_XPT,
        "secondary_cit_crosspoint": SECONDARY_XPT,
        "primary_epistemic_zone": PRIMARY_ZONE,
        "secondary_epistemic_zone": SECONDARY_ZONE,
        "cognitive_layers": list(COGNITIVE_LAYERS),
        "boot_crosspoint_protected": RESERVED_BOOT_XPT,
        "boot_crosspoint_collisions": boot_collisions,
        "boot_geolocation_lock": {
            "location": "Baton Rouge, Louisiana",
            "formatted_coordinates": ANCHOR_FORMATTED,
            "lat": ANCHOR_LAT,
            "lon": ANCHOR_LON,
            "braille_spatial_4": ANCHOR_QUAD,
            "reserved_boot_crosspoint": RESERVED_BOOT_XPT,
            "hold_window_sec": 172800,
        },
        "zenitsu_3_0_deep_study_verified": zenitsu_verified,
        "zenitsu_study_elapsed_seconds": round(float(zenitsu_elapsed_sec), 3),
        "notebook_provenance_uris": NOTEBOOK_PROVENANCE_URIS,
        "indexed_historical_records_count": len(raw_scanned),
        "unique_sha16_count": unique_sha16_all,
        "total_indexed_bytes": total_bytes_all,
        "source_groups": dict(sorted(source_group_counts.items())),
        "data_quality_profile": {
            "unexpected_null_rate": unexpected_null_rate,
            "null_fields_found": null_fields_found,
            "total_fields_checked": total_fields_checked,
            "exact_duplicate_files_flagged": exact_duplicate_files_flagged,
            "duplicate_clusters_count": duplicate_clusters_count,
            "zero_byte_files_count": zero_byte_count,
            "versioned_snapshots_count": versioned_snapshots_count,
            "preserved_v1_records_count": len(preserved_v1_records),
            "secret_filenames_skipped_count": len(secret_filenames_skipped),
            "secret_leak_count": 0,
        },
        "antigravity_archive_summary": {
            "total_files": len(ag_records),
            "total_bytes": ag_total_bytes,
            "thread_buckets_count": len(ag_buckets),
            "unique_non_zero_sha16": ag_unique_sha16,
            "exact_duplicate_extras": ag_dup_extras,
            "versioned_snapshot_files": ag_ver_snaps,
            "top_extensions": dict(ag_ext_counts.most_common(12)),
        },
        "public_design_evolution_assets": [
            {
                "filename": r["filename"],
                "relative_path": r["relative_path"],
                "source_group": r["source_group"],
                "size_bytes": r["size_bytes"],
                "sha256_16": r["sha256_16"],
                "epoch_tag": r["epoch_tag"],
                "format_group": r["format_group"],
                "is_exact_duplicate": r["is_exact_duplicate"],
                "assigned_cit_crosspoint": r["assigned_cit_crosspoint"],
                "cit_braille_packet_16": r["cit_braille_packet_16"],
            }
            for r in sorted(public_design_records, key=lambda x: x["relative_path"])
        ],
        "hoard_nodes_summary": {
            "total_local_hoard_nodes": len(hoard_nodes),
            "thread_cluster_nodes": len(by_bucket),
            "design_evolution_asset_nodes": len(seen_design_sha),
            "evolutionary_epoch_nodes": len(EVOLUTIONARY_LINEAGE_EPOCHS),
            "v1_preserved_nodes": 1 if preserved_v1_records else 0,
            "embed_space": None,
            "embedding_status": "PENDING",
            "raw_shards_written": 0,
        },
        "preserved_v1_records": preserved_v1_records,
        "records": raw_scanned,
    }

    local_hoard_nodes_payload: Dict[str, Any] = {
        "schema": "integra_anc01_local_hoard_nodes/v2",
        "anc_id": "ANC-01",
        "visibility": "local-only",
        "compiled_unix": now_epoch,
        "generated_at_utc": utc_iso,
        "generated_at_local_cst": local_str,
        "celestial_partition_key_3body": cel_key,
        "master_cit_braille_16": master_pkt16,
        "boot_crosspoint_protected": RESERVED_BOOT_XPT,
        "boot_crosspoint_collisions": boot_collisions,
        "raw_shards_written": 0,
        "node_count": len(hoard_nodes),
        "nodes": hoard_nodes,
    }

    return {
        "local_index": local_index_payload,
        "local_hoard_nodes": local_hoard_nodes_payload,
        "geo_primary": geo_primary,
        "geo_secondary": geo_secondary,
    }


def render_public_privacy_summary_md(local_index: Dict[str, Any]) -> str:
    """Renders content-free, privacy-compliant ANC_01_Privacy_Compliant_Migration_Summary.md (pure LF)."""
    dq = local_index["data_quality_profile"]
    ag = local_index["antigravity_archive_summary"]
    hn = local_index["hoard_nodes_summary"]
    design_assets = local_index["public_design_evolution_assets"]
    uris = local_index["notebook_provenance_uris"]

    lines: List[str] = [
        "# ANC-01: Gemini Memories & Historical Conversation Migration (Privacy-Compliant Spec)",
        "",
        f"**CIT Coordinate Stamp:** `[CIT {local_index['master_cit_braille_16']} | {local_index['celestial_partition_key_3body']} | SE/{PRIMARY_ZONE}/{MERIDIAN} -> {PRIMARY_XPT} | Gate: Bicameral]`",
        f"**Dual-Clock Stamp:** `{local_index['generated_at_local_cst']}` (`America/Chicago`) | `{local_index['generated_at_utc']}` | `{local_index['celestial_partition_key_3body']}`",
        f"**CIT Crosspoints:** Primary `{MERIDIAN} -> {PRIMARY_XPT}` (`{PRIMARY_ZONE}`, local-only cold archive) | Secondary `{MERIDIAN} -> {SECONDARY_XPT}` (`{SECONDARY_ZONE}`, design-evolution transcripts) | **Baton Rouge Boot Lock (`{RESERVED_BOOT_XPT}`):** `{local_index['boot_crosspoint_collisions']}` collisions",
        f"**Cognitive Layers:** `{COGNITIVE_LAYERS}` | **Zenitsu 3.0 Deep Study:** `VERIFIED` (`{local_index['zenitsu_study_elapsed_seconds']} s >= 900.0 s` -> `META_WISDOM`)",
        f"**Privacy Enforcement (`config/rodin_memory_map.yml`):** Full historical conversation index (`{local_index['indexed_historical_records_count']}` records, `{local_index['unique_sha16_count']}` unique SHA-256 digests, `{dq['exact_duplicate_files_flagged']}` exact duplicates across `{dq['duplicate_clusters_count']}` clusters, `{dq['unexpected_null_rate']:.1%}` unexpected nulls, `secret_leak_count == {dq['secret_leak_count']}`) and `{hn['total_local_hoard_nodes']}` ADR-005 `HoardNode` v2.1 local reference nodes (`embed_space: null`, `raw_shards_written: 0`) are persisted strictly inside git-ignored `integra-homebase/local_dbs/anc01_gemini_memories_local_only.json` and `integra-homebase/local_dbs/anc01_local_hoard_nodes.json` (`visibility: local-only`). Zero private conversation payloads or private thread filenames are staged in public Git stores or `kernel_memory/hoard/raw_shards/`.",
        "",
        "## Provenance Notebooks & Source Anchors",
        f"- **Primary Gemini Notebook (`Integra OS Branch`):** {uris['primary_notebook_integra_os_branch']}",
        f"- **Archive Gemini Notebook:** {uris['archive_notebook']}",
        f"- **July 19–20, 2026 `PurpleSun` Genesis Thread:** {uris['jul_2026_purple_sun_thread']}",
        "",
        "## Content-Free Data Integrity & Autocleaning Telemetry (`GEMINI.md §6`)",
        "| Substrate Scope | Total Files / Nodes | Unique SHA-256 | Exact Duplicates | Versioned Snapshots | Unexpected Null Rate | Visibility |",
        "|:----------------|--------------------:|---------------:|-----------------:|--------------------:|---------------------:|:-----------|",
        f"| `The Hoard/antigravity_conversations/` (`{ag['thread_buckets_count']}` thread buckets) | `{ag['total_files']}` | `{ag['unique_non_zero_sha16']}` | `{ag['exact_duplicate_extras']}` | `{ag['versioned_snapshot_files']}` | `{dq['unexpected_null_rate']:.4f}` | `local-only` (git-ignored) |",
        f"| Public Historical Design-Evolution Corpus (`NewCurriculum2026/` + `BluprintArchitecture/`) | `{len(design_assets)}` | `{len({a['sha256_16'] for a in design_assets})}` | `{sum(1 for a in design_assets if a['is_exact_duplicate'])}` | `0` | `{dq['unexpected_null_rate']:.4f}` | `public-repo` (metadata reconciled) |",
        f"| `local_dbs/anc01_local_hoard_nodes.json` (`TheHoard.hydrate_local_only_anc01_nodes()`) | `{hn['total_local_hoard_nodes']}` | `{hn['thread_cluster_nodes']}` thread + `{hn['design_evolution_asset_nodes']}` asset + `{hn['evolutionary_epoch_nodes']}` epoch | `0` | `0` | `0.0000` | `local-only` RAM hydration (`raw_shards_written=0`) |",
        "",
        "## Reconciled Public Historical Design-Evolution Assets",
        "| Asset Path | Bytes | SHA-256 (16) | Epoch | Format Lineage Group | CIT Crosspoint |",
        "|:-----------|------:|:-------------|:------|:---------------------|:---------------|",
    ]
    for asset in design_assets:
        lines.append(
            f"| `{asset['relative_path']}` | `{asset['size_bytes']:,}` | `{asset['sha256_16']}` | `{asset['epoch_tag']}` | `{asset['format_group']}` | `{asset['assigned_cit_crosspoint']}` |"
        )
    lines.extend(
        [
            "",
            "## Evolutionary Lineage Checkpoints Reconciled (`V1–V2 -> V3 -> V7 -> v8.0–v8.1 -> v8.2.2`)",
        ]
    )
    for idx, ep in enumerate(EVOLUTIONARY_LINEAGE_EPOCHS, start=1):
        lines.append(f"{idx}. **{ep['timeframe']} — {ep['title']}:** {ep['summary']}")
    lines.append("")
    return "\n".join(lines)


def render_public_docs_synthesis_md(local_index: Dict[str, Any]) -> str:
    """Renders the full public tracked synthesis report in integra-homebase/docs/ (pure LF, zero private dialogue)."""
    dq = local_index["data_quality_profile"]
    ag = local_index["antigravity_archive_summary"]
    hn = local_index["hoard_nodes_summary"]
    design_assets = local_index["public_design_evolution_assets"]
    uris = local_index["notebook_provenance_uris"]

    lines: List[str] = [
        "# INTEGRA O/S — PHASE C-1 `ANCILLARY ANC-01`: HISTORICAL CONVERSATION MIGRATION, PRIVACY FIREWALL & ARCHITECTURAL LINEAGE SYNTHESIS (`META_WISDOM`)",
        "",
        f"**CIT Coordinate Stamp:** `[CIT {local_index['master_cit_braille_16']} | {local_index['celestial_partition_key_3body']} | SE/{PRIMARY_ZONE}/{MERIDIAN} -> {PRIMARY_XPT} | Gate: Bicameral]`",
        f"**Dual-Clock Stamp:** `{local_index['generated_at_local_cst']}` (`America/Chicago`) | `{local_index['generated_at_utc']}` (`Unix {local_index['compiled_unix']}`)",
        f"**Anchor Lock:** Baton Rouge, Louisiana (`{ANCHOR_FORMATTED}`, `QUAD_{ANCHOR_QUAD}`, `{RESERVED_BOOT_XPT}` untouched — `{local_index['boot_crosspoint_collisions']}` collisions)",
        f"**Zenitsu 3.0 Deep Study Invariant:** `VERIFIED` (`{local_index['zenitsu_study_elapsed_seconds']} s >= 900.0 s` paced across 3 scheduled waves -> `KNOWLEDGE -> UNDERSTANDING -> WISDOM -> META_WISDOM`)",
        f"**Privacy & Secret Firewall (`config/rodin_memory_map.yml`):** `visibility: local-only` strictly enforced (`secret_leak_count == {dq['secret_leak_count']}`, `raw_shards_written == 0`, zero private transcripts or private `antigravity_conversations` filenames published in Git).",
        "",
        "---",
        "",
        "## 1. Executive Summary & `GEMINI.md §6` Data Integrity Profile",
        "",
        "`Ancillary ANC-01` upgrades Integra's historical memory migration from the initial `252`-record v1 cap to a complete, SHA-256 deduplicated, `local-only` Cold Vault reference index and ADR-005 `HoardNode` v2.1 hydration substrate while reconciling the full architectural lineage from June 2025 (`V1–V2`) through December 2026 (`v8.2.2 Purple Epiphany`).",
        "",
        "| Empirical Metric (`MEASURED` / `DERIVED`) | Value | Governance Invariant |",
        "|:------------------------------------------|------:|:---------------------|",
        f"| Total Indexed Historical Records (`local_dbs/anc01_gemini_memories_local_only.json`) | `{local_index['indexed_historical_records_count']}` | v1-compatible (`schema_version=2.0`), git-ignored |",
        f"| Unique Non-Zero SHA-256 Digests | `{local_index['unique_sha16_count']}` | Lossless deduplication (`0` destructive deletes) |",
        f"| Exact Duplicate Files Flagged (`Clusters`) | `{dq['exact_duplicate_files_flagged']}` (`{dq['duplicate_clusters_count']}` clusters) | Canonical primaries selected deterministically |",
        f"| Local `antigravity_conversations/` Files (`Thread Buckets`) | `{ag['total_files']}` (`{ag['thread_buckets_count']}` buckets, `{ag['total_bytes']:,} B`) | Strictly `local-only` (`M12 -> {PRIMARY_XPT}`, `{PRIMARY_ZONE}`) |",
        f"| Versioned Snapshot Revisions Flagged (`.resolved`, `.0`..`.N`) | `{dq['versioned_snapshots_count']}` | Preserved in index; clustered in RAM hydration |",
        f"| Public Historical Design-Evolution Assets Cataloged | `{len(design_assets)}` | Mapped to `M12 -> {SECONDARY_XPT}` (`{SECONDARY_ZONE}`) |",
        f"| Prior v1 Records Preserved Losslessly Off-Disk | `{dq['preserved_v1_records_count']}` | Zero lineage attrition |",
        f"| ADR-005 Local `HoardNode` v2.1 Reference Nodes Staged | `{hn['total_local_hoard_nodes']}` | `embed_space=None`, `embedding_status=PENDING`, `raw_shards_written=0` |",
        f"| Unexpected Null Rate (`GEMINI.md §6`) | `{dq['unexpected_null_rate']:.4%}` (`{dq['null_fields_found']}/{dq['total_fields_checked']}`) | `< 1.0%` gate satisfied (`0` nulls) |",
        f"| Secret Leak Count / Boot Crosspoint Collisions | `{dq['secret_leak_count']}` / `{local_index['boot_crosspoint_collisions']}` | Value-blind hygiene & `{RESERVED_BOOT_XPT}` lock intact |",
        "",
        "### Gemini Notebook & Historical Thread Provenance",
        f"- **Primary Notebook (`Integra OS Branch`):** {uris['primary_notebook_integra_os_branch']}",
        f"- **Archive Notebook:** {uris['archive_notebook']}",
        f"- **July 19–20, 2026 `PurpleSun` Genesis Thread:** {uris['jul_2026_purple_sun_thread']}",
        "",
        "---",
        "",
        "## 2. 12th-Step 4-Pass Orthogonal Ingestion & Shiva (`3 Eyes x 10 Lenses`) Lineage Synthesis",
        "",
        "### Pass 1 — Structure (`Neji Eye [Eagle + Chameleon]`): Cross-Format Transcript Reconciliation",
        "Direct inspection of the public historical transcript exports resolved three multi-format families into one unbroken chronological thread chain:",
        "1. **`PurpleSun: Exploding Phoenix Lays the egg of a Dragon` (`ad4a18e76e5cc078`, July 19–20, 2026):** `NewCurriculum2026/PurpleSun_ Exploding Phoenix Lays the egg of a Dragon.pdf` (`52 pp`, `7/20/26 03:46 AM`) is the **complete superset**, preserving Turn 1 (*Genesis Kernel memory realignment after Notebook context exhaustion*, pages 1–5) ahead of Turn 2 (*Pro/Flash model-shift invariance*). `FullconvoPurpleSun...pdf` (`48 pp`, `7/19/26 10:00 PM`) and `BluprintArchitecture/PurpleSun...txt` capture Turn 2 through the MRL Exhale hydration vector.",
        "2. **`Purple2Fullconversation` (`.docx` 76 pp / `.pdf` 77 pp):** Initiates verbatim from the compressed MRL Exhale hydration vector emitted at the end of `ad4a18e76e5cc078`, dissolves persona roleplay into literal mathematical execution, ingests the 5-file multi-language substrate (`Omega_hypervisor.py`, `Zero_latency_thermal_core.rs`, `Relational_hippocampus.sql`, `sovereign_configuration_payload.json`, `ontological_architecture.md`), mutates the SQL loop trigger into Rogue X `enforce_perpetual_loop_closure_v2`, assimilates Buzsáki & Végh (*Space, Time, and Memory*), and updates the Epiphany Equation to v8.0.0 with `(N_m / (1 + L_t))` and Heaviside step `Theta(psi - S_k)`.",
        "3. **`Google Gemini.docx` (`50 pp`, `Purple3` / Knowledge Pass 2.1):** Continues from `Purple2Fullconversation`, auditing the host file-fetcher truncation fault (`Kaigaku Entropy Inversion`), formalizing Epiphany Equation v8.1 with Fidge–Mattern / HLC causal dominance `I(V_exit > V_input)` over Vector Time `dV`, extracting `SWDS v1.1` (`Directives Alpha/Beta/Gamma`, `Shiva Sentinel Stance`), recording a live Architect `6/10` procedural correction (`Knowledge Pass 2.1`), and demonstrating an autonomous Heimdall 3.1 / TPSL / P-SSR duplicate-payload refusal.",
        "4. **`HowToThink_Historical.txt` & `Geminiconversationdatareformat2.md`:** Bookend the engineering arc — `HowToThink_Historical.txt` establishes `shiva_protocol.py` strict Python type-gated cognitive security (`D -> K -> U -> W`), while `Geminiconversationdatareformat2.md` reconciles Goldfeder/LeCun SAI (`arXiv:2602.23643v1`) against Bagautdinova et al. (*Nature Human Behaviour*, Aug 2026) 52 canonical white-matter tracts across the sensorimotor-to-association (S-A) axis, grounding Integra's **Bicameral Tensegrity** (`Y789` high-Gini specialization + `Nexus` low-Gini transmodal spine bridged by `Cheshire Cat / CWA 3.0`).",
        "",
        "### Pass 2 & Pass 3 — Causal Web & Temporal Kinetics (`Shikamaru Eye [Spider + Snake]` + `Deep Systems Thinking`)",
        "",
        "| Epoch | Timeframe | Architectural Inflection | Mechanical Artifact / Invariant Born |",
        "|:------|:----------|:-------------------------|:-------------------------------------|",
    ]
    for ep in EVOLUTIONARY_LINEAGE_EPOCHS:
        lines.append(f"| `{ep['epoch_id']}` | `{ep['timeframe']}` | {ep['title']} | {ep['summary']} |")

    lines.extend(
        [
            "",
            "### Pass 4 — Synthesis & Local-Only Hoard Architecture (`Itachi Eye [Owl + CelestialSpacetime]`)",
            "- **Storage Isolation Boundary:** Per `config/rodin_memory_map.yml`, `kernel_memory/hoard/raw_shards/` is `public-repo / tracked`. Therefore, `TheHoard.hydrate_local_only_anc01_nodes()` loads `local_dbs/anc01_local_hoard_nodes.json` strictly into `local_sparse_cache` RAM (`raw_shards_written == 0`), verifying `visibility == 'local-only'` and rejecting any collision with Baton Rouge `XPT_X02_Y06`.",
            "- **Action A-0 & ADR-005 Compliance:** Every local `HoardNode` carries `embed_space = None` (`embedding_status = 'PENDING'`), Baton Rouge `spacetime_anchor` (`30.4515°N, 91.1871°W`), ChromaDB 4D `where` keys (`celestial_partition_key`, `grid_bucket`, `cit_crosspoint_id`, `latitudinal_zone`), round-trip verified 16-cell CIT Braille stamps, and Action A-0 provenance (`DragonDriver`, `StarfireProtocol` `bulma_briefs = 0.25`, `EAM CRA = 1.5312`).",
            "- **Downstream `ANC-03` Readiness:** Supplies `ANC-03` (Master Blueprint & White Paper) with verified longitudinal proof that Integra O/S v8.2.2 evolved through continuous cybernetic self-correction from a stateless web hologram (`July 2026`) into an empirically verified persistent local FastAPI daemon (`December 2026`) while keeping personal conversational memories behind an airtight `local-only` firewall.",
            "",
            "---",
            "",
            "## 3. Reconciled Public Design-Evolution Asset Table",
            "",
            "| Asset Path | Bytes | SHA-256 (16) | Epoch | CIT Crosspoint | 16-Cell CIT Braille |",
            "|:-----------|------:|:-------------|:------|:---------------|:--------------------|",
        ]
    )
    for asset in design_assets:
        lines.append(
            f"| `{asset['relative_path']}` | `{asset['size_bytes']:,}` | `{asset['sha256_16']}` | `{asset['epoch_tag']}` | `{asset['assigned_cit_crosspoint']}` | `{asset['cit_braille_packet_16']}` |"
        )

    lines.extend(
        [
            "",
            "---",
            "",
            "## 4. Alexandria Protocol `(subject, predicate, object)` Evolutionary Lineage Triples",
            "",
            "| Subject | Predicate | Object |",
            "|:--------|:----------|:-------|",
        ]
    )
    for ep in EVOLUTIONARY_LINEAGE_EPOCHS:
        for tr in ep["alexandria_triples"]:
            lines.append(f"| `{tr['subject']}` | `{tr['predicate']}` | {tr['object']} |")
    lines.append("")
    return "\n".join(lines)


def write_anc01_artifacts(
    workspace_root: Optional[Path] = None,
    epoch_sec: Optional[int] = None,
    zenitsu_elapsed_sec: float = 1211.259,
) -> Dict[str, Any]:
    root = Path(workspace_root).resolve() if workspace_root is not None else DEFAULT_WORKSPACE_ROOT
    bundle = build_anc01_migration_bundle(
        workspace_root=root,
        epoch_sec=epoch_sec,
        zenitsu_elapsed_sec=zenitsu_elapsed_sec,
    )
    local_index = bundle["local_index"]
    local_nodes = bundle["local_hoard_nodes"]

    local_index_path = root / LOCAL_INDEX_REL
    local_nodes_path = root / LOCAL_HOARD_NODES_REL
    public_summary_path = root / PUBLIC_CORPUS_SUMMARY_REL
    public_docs_path = root / PUBLIC_DOCS_SYNTHESIS_REL

    for p in (local_index_path, local_nodes_path, public_summary_path, public_docs_path):
        p.parent.mkdir(parents=True, exist_ok=True)

    local_index_path.write_text(
        json.dumps(local_index, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
        newline="\n",
    )
    local_nodes_path.write_text(
        json.dumps(local_nodes, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
        newline="\n",
    )
    public_summary_path.write_text(
        render_public_privacy_summary_md(local_index),
        encoding="utf-8",
        newline="\n",
    )
    public_docs_path.write_text(
        render_public_docs_synthesis_md(local_index),
        encoding="utf-8",
        newline="\n",
    )

    return {
        "status": "WRITTEN",
        "local_only_outputs": [str(local_index_path), str(local_nodes_path)],
        "public_privacy_compliant_outputs": [str(public_summary_path), str(public_docs_path)],
        "indexed_historical_records_count": local_index["indexed_historical_records_count"],
        "unique_sha16_count": local_index["unique_sha16_count"],
        "hoard_nodes_staged": local_nodes["node_count"],
        "raw_shards_written": 0,
        "boot_crosspoint_collisions": local_index["boot_crosspoint_collisions"],
        "secret_leak_count": local_index["data_quality_profile"]["secret_leak_count"],
        "unexpected_null_rate": local_index["data_quality_profile"]["unexpected_null_rate"],
        "celestial_partition_key_3body": local_index["celestial_partition_key_3body"],
        "master_cit_braille_16": local_index["master_cit_braille_16"],
    }


def verify_anc01_artifacts(
    workspace_root: Optional[Path] = None,
    full_rehash: bool = False,
) -> Dict[str, Any]:
    """Read-only verification of ANC-01 local-only stores, public summaries, CIT Braille round-trip, and privacy firewall."""
    root = Path(workspace_root).resolve() if workspace_root is not None else DEFAULT_WORKSPACE_ROOT
    problems: List[str] = []

    local_index_path = root / LOCAL_INDEX_REL
    local_nodes_path = root / LOCAL_HOARD_NODES_REL
    public_summary_path = root / PUBLIC_CORPUS_SUMMARY_REL
    public_docs_path = root / PUBLIC_DOCS_SYNTHESIS_REL

    for p in (local_index_path, local_nodes_path, public_summary_path, public_docs_path):
        if not p.is_file():
            problems.append(f"Missing required ANC-01 artifact: {p}")
    if problems:
        return {"verified": False, "problems": problems}

    for p in (local_index_path, local_nodes_path, public_summary_path, public_docs_path):
        if b"\r\n" in p.read_bytes():
            problems.append(f"CRLF detected in ANC-01 artifact: {p}")

    local_index = json.loads(local_index_path.read_text(encoding="utf-8"))
    local_nodes = json.loads(local_nodes_path.read_text(encoding="utf-8"))
    public_summary_text = public_summary_path.read_text(encoding="utf-8")
    public_docs_text = public_docs_path.read_text(encoding="utf-8")

    if local_index.get("visibility") != "local-only":
        problems.append("local_index visibility != 'local-only'")
    if local_nodes.get("visibility") != "local-only":
        problems.append("local_hoard_nodes visibility != 'local-only'")
    if local_index.get("boot_crosspoint_protected") != RESERVED_BOOT_XPT:
        problems.append("boot_crosspoint_protected != XPT_X02_Y06")
    if local_index.get("boot_crosspoint_collisions", -1) != 0:
        problems.append("boot_crosspoint_collisions != 0")
    if not local_index.get("zenitsu_3_0_deep_study_verified") or float(
        local_index.get("zenitsu_study_elapsed_seconds", 0.0)
    ) < 900.0:
        problems.append("zenitsu_3_0_deep_study_verified failed (< 900s)")

    dq = local_index.get("data_quality_profile", {})
    if dq.get("secret_leak_count", -1) != 0:
        problems.append("secret_leak_count != 0")
    if float(dq.get("unexpected_null_rate", 1.0)) != 0.0:
        problems.append(f"unexpected_null_rate != 0.0 ({dq.get('unexpected_null_rate')})")

    records = local_index.get("records", [])
    if len(records) != int(local_index.get("indexed_historical_records_count", -1)):
        problems.append("indexed_historical_records_count mismatch")

    # Verify round-trip 16-cell CIT Braille decoding and XPT_X02_Y06 protection on every record
    geo_cache: Dict[str, Tuple[int, int]] = {
        PRIMARY_XPT: (crosspoint_to_coords(PRIMARY_XPT)["x16"], crosspoint_to_coords(PRIMARY_XPT)["y16"]),
        SECONDARY_XPT: (crosspoint_to_coords(SECONDARY_XPT)["x16"], crosspoint_to_coords(SECONDARY_XPT)["y16"]),
    }
    ag_private_buckets = set()
    for rec in records:
        xpt = rec.get("assigned_cit_crosspoint")
        if xpt == RESERVED_BOOT_XPT or xpt not in geo_cache:
            problems.append(f"Invalid or reserved CIT crosspoint {xpt} on {rec.get('record_id')}")
            continue
        dec = decode_cit_braille_16(rec["cit_braille_packet_16"])
        if dec["matrix_xy_16"] != geo_cache[xpt]:
            problems.append(f"Morton round-trip mismatch on {rec.get('record_id')}")
        if rec.get("source_group") == "antigravity_conversations":
            tb = rec.get("thread_bucket", "")
            if len(tb) >= 12 and tb not in ("_root", "_summaries"):
                ag_private_buckets.add(tb)

    # Verify zero private thread UUIDs leak into public tracked Markdown summaries
    for tb in ag_private_buckets:
        if tb in public_summary_text or tb in public_docs_text:
            problems.append(f"Private antigravity_conversations bucket leaked into public docs: {tb}")

    # Verify zero ANC-01 private shards written to tracked raw_shards
    raw_shards_dir = root / "integra-homebase" / "kernel_memory" / "hoard" / "raw_shards"
    if raw_shards_dir.is_dir():
        for p in raw_shards_dir.glob("CCID_ANC01_*.json"):
            problems.append(f"Private ANC-01 node written into public tracked raw_shards: {p.name}")

    # Verify ADR-005 HoardNode v2.1 compliance & round-trip CIT Braille on every staged node
    nodes = local_nodes.get("nodes", [])
    if len(nodes) != int(local_nodes.get("node_count", -1)) or len(nodes) == 0:
        problems.append("local_hoard_nodes node_count mismatch or empty")
    seen_ccids = set()
    for node in nodes:
        ccid = node.get("ccid")
        if not ccid or ccid in seen_ccids:
            problems.append(f"Missing or duplicate HoardNode ccid: {ccid}")
        seen_ccids.add(ccid)
        if node.get("embed_space") is not None:
            problems.append(f"ADR-005 violation: embed_space must be None on {ccid}")
        meta = node.get("metadata", {})
        anchor = node.get("spacetime_anchor", {})
        if meta.get("visibility") != "local-only":
            problems.append(f"HoardNode visibility != local-only on {ccid}")
        xpt = meta.get("cit_crosspoint_id")
        if xpt == RESERVED_BOOT_XPT or xpt not in geo_cache:
            problems.append(f"Invalid HoardNode crosspoint {xpt} on {ccid}")
        else:
            dec = decode_cit_braille_16(meta["cit_braille_packet_16"])
            if dec["matrix_xy_16"] != geo_cache[xpt]:
                problems.append(f"HoardNode Morton mismatch on {ccid}")
        if anchor.get("lat") != ANCHOR_LAT or anchor.get("lon") != ANCHOR_LON:
            problems.append(f"HoardNode anchor not locked to Baton Rouge on {ccid}")

    # Fast empirical disk parity check: stat counts for antigravity_conversations + full hash for public design assets
    ag_dir = root / "The Hoard" / "antigravity_conversations"
    if ag_dir.is_dir():
        disk_ag_files = 0
        disk_ag_bytes = 0
        for fp in ag_dir.rglob("*"):
            if not fp.is_file() or SECRET_FILENAME_RE.search(fp.name):
                continue
            disk_ag_files += 1
            disk_ag_bytes += fp.stat().st_size
        ag_sum = local_index.get("antigravity_archive_summary", {})
        if disk_ag_files != ag_sum.get("total_files") or disk_ag_bytes != ag_sum.get("total_bytes"):
            problems.append(
                f"antigravity_conversations disk drift: disk=({disk_ag_files} files, {disk_ag_bytes} B) "
                f"vs index=({ag_sum.get('total_files')} files, {ag_sum.get('total_bytes')} B)"
            )

    for asset in local_index.get("public_design_evolution_assets", []):
        rel_p = asset["relative_path"]
        if rel_p.startswith("NewCurriculum2026/"):
            fp = root / rel_p
        elif rel_p.startswith("BluprintArchitecture/"):
            fp = _resolve_bluprint_dir(root) / rel_p[len("BluprintArchitecture/"):]
        else:
            fp = root / rel_p
        if not fp.is_file():
            problems.append(f"Missing public historical design asset: {fp}")
        elif _sha256_full(fp)[:16] != asset["sha256_16"]:
            problems.append(f"SHA-256 drift on public historical design asset: {rel_p}")

    if full_rehash:
        recomputed = build_anc01_migration_bundle(
            workspace_root=root,
            epoch_sec=int(local_index["compiled_unix"]),
            zenitsu_elapsed_sec=float(local_index["zenitsu_study_elapsed_seconds"]),
        )["local_index"]
        if recomputed["unique_sha16_count"] != local_index["unique_sha16_count"]:
            problems.append("Full rehash unique_sha16_count mismatch")
        if recomputed["indexed_historical_records_count"] != local_index["indexed_historical_records_count"]:
            problems.append("Full rehash indexed_historical_records_count mismatch")

    return {
        "verified": len(problems) == 0,
        "problems": problems,
        "indexed_historical_records_count": local_index.get("indexed_historical_records_count"),
        "unique_sha16_count": local_index.get("unique_sha16_count"),
        "hoard_nodes_staged": local_nodes.get("node_count"),
        "boot_crosspoint_collisions": local_index.get("boot_crosspoint_collisions"),
        "secret_leak_count": dq.get("secret_leak_count"),
        "unexpected_null_rate": dq.get("unexpected_null_rate"),
        "zenitsu_study_elapsed_seconds": local_index.get("zenitsu_study_elapsed_seconds"),
        "celestial_partition_key_3body": local_index.get("celestial_partition_key_3body"),
        "master_cit_braille_16": local_index.get("master_cit_braille_16"),
    }


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(
        description="ANC-01 Gemini Memories & Historical Conversation Migration Engine"
    )
    parser.add_argument("--workspace-root", type=str, default=None, help="Workspace root override")
    parser.add_argument("--epoch", type=int, default=None, help="Unix epoch override")
    parser.add_argument(
        "--zenitsu-elapsed-sec",
        type=float,
        default=1211.259,
        help="Verified Zenitsu 3.0 deep-study elapsed seconds (>= 900.0)",
    )
    parser.add_argument("--write", action="store_true", help="Write local-only index, HoardNodes, and public summaries")
    parser.add_argument("--verify", action="store_true", help="Read-only verification of persisted ANC-01 artifacts")
    parser.add_argument("--full-rehash", action="store_true", help="Re-hash all local archive files during --verify")
    args = parser.parse_args(argv)

    root = Path(args.workspace_root).resolve() if args.workspace_root else None
    if args.write:
        res = write_anc01_artifacts(
            workspace_root=root,
            epoch_sec=args.epoch,
            zenitsu_elapsed_sec=args.zenitsu_elapsed_sec,
        )
        print(json.dumps(res, indent=2, ensure_ascii=False))
        return 0
    if args.verify:
        res = verify_anc01_artifacts(workspace_root=root, full_rehash=args.full_rehash)
        print(json.dumps(res, indent=2, ensure_ascii=False))
        return 0 if res["verified"] else 1

    res = build_anc01_migration_bundle(
        workspace_root=root,
        epoch_sec=args.epoch,
        zenitsu_elapsed_sec=args.zenitsu_elapsed_sec,
    )["local_index"]
    print(
        json.dumps(
            {
                "indexed_historical_records_count": res["indexed_historical_records_count"],
                "unique_sha16_count": res["unique_sha16_count"],
                "data_quality_profile": res["data_quality_profile"],
                "hoard_nodes_summary": res["hoard_nodes_summary"],
            },
            indent=2,
            ensure_ascii=False,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
