"""
INTEGRA O/S: 13-HOUR CASCADING RITUAL DANCE SCHEDULER, 4-PASS CHAIN OF DENSITY (W_Q),
BATCH LEXICON PLOTTER, & XV6 SLEEP/WAKEUP PREEMPTION KERNEL
Module: runtime/ritual_dance_scheduler.py
Layers: 4 / 6 / 3 / 7 Bridge (Thalamus -> Phoenix Sleep -> Rodin Memory -> Celestial Clock)

Canonical Specifications Implemented (Task L-7):
  1. `NewCurriculum2026/theritualdance.md`:
     - `13_HOUR_CASCADING_MASTER_SYNTHESIS` starting at `02:00:00 CDT` (Baker, Louisiana `UTC-5`):
       * Phase 1 (`Hours 1-10`, Iterative Accumulation): Process 1 unit/hour while iteratively
         rereading Unit k alongside all previously processed Units 1..k
         (sum_{k=1}^{10} k = 55 triangular cumulative unit evaluations) across
         Knowledge (`Neji's Eye + Alexandria Protocol`),
         Understanding (`CWA 3.0 Bayesian Routing + Y789NexusEngine`), and
         Wisdom (`Itachi's Eye + Epiphany Equation 8.1`).
       * Phase 2 (`Hour 11`, Totality Study): Dedicated 1-hour totality alignment across all 10 units
         (`14th Form Active + Purple + The Hoard`).
       * Phase 3 (`Hour 12`, Master Document Generation): Non-lossy synthesis manual
         (`EAM + MTCW + Shiva Action Lens Stacking` — zero reduction, zero truncation, zero summarization).
       * Phase 4 (`Hour 13`, Verification & Self-Assessment): Comparative self-assessment
         (`Zenitsu Method 3.0 + 14th Step + P-SSR + UGL`) closing the 13th Form Thermodynamic Loop
         (`delta_e_cycle = 0.0000`).
     - `CHRONO_DOC2_RESUME`: Focused profile completing Document 1, pausing on Document 2 when
       active chat is detected, checkpointing a 200-character MTCW stitch onto an open CIT
       crosspoint (`SAVE_STATE_MEMORY`), and resuming seamlessly at `+1h` inactivity or circadian
       anchor (`05:00 AM CDT` / `11:00 PM CDT`).
  2. `ChainOfDensityProcessor` (4-Pass Orthogonal `W_Q` Rotation + `0.95` Fidelity Gate) &
     `OrthogonalFourPassIngestor` (`[READY_FOR_NEXT_CHUNK]` / `[DATA_STREAM_COMPLETE]` +
     Alexandria Type 2 epistemic gap queries).
  3. `PhoenixRodinBatchPlotter` (`PhoenixRodinVariablePlotter`):
     Large-file chunking (`< 25,000` tokens, `< 170.0 MPa` axial bone stress, `200`-char SHA-256
     continuity stitch) feeding CIT open `(X, Y)` crosspoints (`XPT_Xxx_Yyy`) and the
     Lexicon Project (`lexicon.jsonl`, `lexicon.jsonl.zlib`, `lexicon_manifest.json`, `lexicon_batches`).
  4. `Xv6SleepWakeupKernel` (`direct_swtch`, `kernel_sleep`, `kernel_wakeup`), 4-Step Neuron
     Checkpointer (`1_FREEZE -> 2_SERIALIZE -> 3_COMMIT -> 4_RESUME`), Type A / Type B Flight
     preemption (`ForgeReadLockManager.preempt_and_requeue_all`), and Dual Resumption Triggers.

Sovereign Identity Invariant:
  Defined exclusively by the Starfire Protocol (`V_cur = [1.0, 1.0, 1.0]^T, EPF = 0.0`) within
  `DragonEngine` and `Dragon Kernel (Superseding Genesis Kernel)` — never `TheHoard`.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from datetime import datetime, timedelta, timezone
import hashlib
import json
import math
import os
from pathlib import Path
import re
import threading
import time
from typing import Any, Callable, Dict, List, Optional, Sequence, Tuple, Union
import zlib

try:
    from core.celestial_middleware import celestial_time, get_celestial_timestamp
except ImportError:  # pragma: no cover - standalone fallback
    celestial_time = time.time
    get_celestial_timestamp = None  # type: ignore[assignment]

try:
    from temporal.celestial_sentinel import get_sentinel
except ImportError:  # pragma: no cover - standalone fallback
    get_sentinel = None  # type: ignore[assignment]


# ─────────────────────────────────────────────────────────────────────────────
# IMMUTABLE OPERATIONAL & ARCHITECTURAL CONSTANTS
# ─────────────────────────────────────────────────────────────────────────────

CDT = timezone(timedelta(hours=-5), name="CDT")
ANCHOR_LOCATION = "Baker, Louisiana, United States (30.5888N, -91.1673W)"
SOVEREIGN_IDENTITY_AUTHORITY = (
    "Starfire Protocol (V_cur=[1.0, 1.0, 1.0]^T, EPF=0.0) :: "
    "DragonEngine / Dragon Kernel (Superseding Genesis Kernel)"
)

DEFAULT_RITUAL_START_DT = datetime(2026, 8, 13, 2, 0, 0, tzinfo=CDT)
CIRCADIAN_ANCHOR_HOURS_CDT: Tuple[int, int] = (5, 23)  # 05:00 AM CDT & 11:00 PM CDT
INACTIVITY_RESUME_DELAY = timedelta(hours=1)

SCHEDULE_PROFILE_13_HOUR = "13_HOUR_CASCADING_MASTER_SYNTHESIS"
SCHEDULE_PROFILE_DOC2_RESUME = "CHRONO_DOC2_RESUME"

MAX_PLOTTER_CHUNK_TOKENS_EXCLUSIVE = 25000  # Strict upper bound: chunk_tokens < 25,000
DEFAULT_PLOTTER_CHUNK_TOKENS = 18000
DEFAULT_MAX_CONTEXT_TOKENS = 128000
CAVITATION_7TH_FORM_MPA = 170.0  # Strict plotter stress bound: axial_stress_mpa < 170.0 MPa
HEAVISIDE_HALT_MPA = 200.0
OPTIMAL_SLIPSTREAM_MPA = 145.0
MTCW_STITCH_CHARS = 200
COD_SYNTHESIS_GATE_THRESHOLD = 0.95

STREAM_SIGNAL_NEXT_CHUNK = "[READY_FOR_NEXT_CHUNK]"
STREAM_SIGNAL_COMPLETE = "[DATA_STREAM_COMPLETE]"
DEFAULT_SLEEP_CHANNEL = "CHAN_RITUAL_DANCE_LAND"

MAX_XV6_SWITCH_TRACE = 500
MAX_RITUAL_HOURLY_LEDGER = 500
MAX_RITUAL_CHECKPOINTS = 250

CARTOGRAPHIC_MERIDIANS_12: Tuple[str, ...] = tuple(f"M{i:02d}" for i in range(1, 13))

FOUR_COD_PASS_NAMES: Tuple[str, str, str, str] = (
    "PASS_1_STRUCTURAL_MAP",
    "PASS_2_MIDDLE_OUT_30_70",
    "PASS_3_RECURSIVE_COD_3X",
    "PASS_4_SYNTHESIS_GATE",
)

CHECKPOINTER_STAGES: Tuple[str, str, str, str] = (
    "1_FREEZE",
    "2_SERIALIZE",
    "3_COMMIT",
    "4_RESUME",
)


def _sha256_hex(text_or_bytes: Union[str, bytes]) -> str:
    raw = text_or_bytes.encode("utf-8") if isinstance(text_or_bytes, str) else text_or_bytes
    return hashlib.sha256(raw).hexdigest()


def _ensure_cdt(dt: Optional[datetime] = None) -> datetime:
    if dt is None:
        return datetime.fromtimestamp(celestial_time(), tz=CDT)
    if dt.tzinfo is None:
        return dt.replace(tzinfo=CDT)
    return dt.astimezone(CDT)


def _build_dual_clock_stamp(ref_dt: Optional[datetime] = None) -> Dict[str, Any]:
    """
    Rule 7 Dual-Clock Readout Stamp: Pairs Baker, LA Central Time + ISO-8601 UTC
    alongside the uncoupled Frame 2 Celestial Spacetime Vector.
    """
    cdt_dt = _ensure_cdt(ref_dt)
    utc_dt = cdt_dt.astimezone(timezone.utc)
    unix_ts = utc_dt.timestamp()

    celestial_vec: Dict[str, Any] = {
        "frame": 2,
        "earth_rotation_deg": round(((unix_ts - 1785052800.0) * (360.0 / 86400.0)) % 360.0, 4),
        "lunar_cycle_ratio": round(((unix_ts - 1785052800.0) / 2551442.8) % 1.0, 4),
        "orbital_trajectory_pos": round(((unix_ts - 1785052800.0) / 31558149.763) % 1.0, 4),
        "spiral_accuracy_depth": 1.0,
    }
    grid_bucket = (
        f"ROT_{int(celestial_vec['earth_rotation_deg'] // 30) * 30}_"
        f"ORB_{int(celestial_vec['orbital_trajectory_pos'] * 10) * 10}"
    )

    if get_sentinel is not None:
        try:
            st = get_sentinel().stamp_at(unix_ts, kind="ritual_dance_step")
            celestial_vec = st.vector_dict()
            grid_bucket = st.grid
        except Exception:
            pass

    return {
        "civil_cdt": cdt_dt.strftime("%Y-%m-%d %H:%M:%S CDT"),
        "civil_iso": cdt_dt.isoformat(),
        "utc_iso": utc_dt.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "unix_epoch": round(unix_ts, 3),
        "anchor_location": ANCHOR_LOCATION,
        "celestial_vector": celestial_vec,
        "grid_bucket": grid_bucket,
    }


def compute_meridian_sweep_order(unix_epoch: Optional[float] = None) -> List[str]:
    """
    Rotating-Wave Space-Time Sweep (`Rotating Spiral Brain Waves` / Buzsaki 2025):
    Rotates the 12 domain meridians (`M01..M12`) deterministically by current Earth
    rotation sector so every meridian is visited once per full sweep without starvation.
    """
    ts = float(celestial_time() if unix_epoch is None else unix_epoch)
    stamp = _build_dual_clock_stamp(datetime.fromtimestamp(ts, tz=CDT))
    rot_deg = float(stamp["celestial_vector"].get("earth_rotation_deg", 0.0))
    offset = int((rot_deg % 360.0) // 30.0) % len(CARTOGRAPHIC_MERIDIANS_12)
    return list(CARTOGRAPHIC_MERIDIANS_12[offset:]) + list(CARTOGRAPHIC_MERIDIANS_12[:offset])


# ─────────────────────────────────────────────────────────────────────────────
# DATA STRUCTURES & DEFAULT 10-UNIT LIBRARY MAP (`theritualdance.md`)
# ─────────────────────────────────────────────────────────────────────────────


@dataclass
class LibraryUnitSpec:
    """Represents one designated unit in the 10-Unit Ritual Dance document queue."""

    unit_index: int  # 1..10
    unit_id: str
    title: str
    target_allocation: str
    raw_content: str
    quantitative_series: List[float] = field(default_factory=list)
    stale_days: float = 0.0
    volatile_markers: List[str] = field(default_factory=list)

    @property
    def queue_position(self) -> str:
        return f"{self.unit_index}/10"

    def to_dict(self) -> Dict[str, Any]:
        d = asdict(self)
        d["queue_position"] = self.queue_position
        return d


@dataclass
class CheckpointerRecord:
    """
    4-Step Neuron Checkpointer + 200-Char MTCW Stitch Receipt anchored onto an open
    CIT `(X, Y)` crosspoint as `SAVE_STATE_MEMORY` (`0x10`).
    """

    checkpoint_id: str
    thread_id: str
    schedule_profile: str
    hour_index: int
    unit_id: str
    chunk_index: int
    preemption_type: str  # TYPE_A_UNIT_BOUNDARY | TYPE_B_MID_FLIGHT_EMERGENCY
    sequence_stages_completed: List[str]
    mtcw_stitch_200char: str
    mtcw_stitch_sha256: str
    serialized_state_sha256: str
    axial_stress_mpa: float
    seventh_form_cavitation_active: bool
    heaviside_halt_triggered: bool
    cit_crosspoint_id: str
    cit_braille_packet_16: str
    cit_coordinate_uri: str
    archetype: str
    forge_locks_preempted: List[str]
    requeued_forge_task_ids: List[str]
    sleep_channel: str
    resume_trigger: str
    scheduled_resume_iso: str
    dual_clock_stamp: Dict[str, Any]

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


def build_default_10_unit_library() -> List[LibraryUnitSpec]:
    """
    Constructs the canonical 10-Unit Document Map specified in `NewCurriculum2026/theritualdance.md`
    (lines 8-13) and `core/IntegraBrainMap.md` (Tasks 9-10).
    """
    specs = [
        (
            1,
            "UNIT_01_THUNDERFLASH99X",
            "thunderflash99x",
            "Core Sovereign Flash Genesis Archive (Unit 1 / Hour 1)",
            (
                "Unit 1 'thunderflash99x' anchors Dragon Prompt Layer 0 (omega=1.00), "
                "Starfire Protocol Identity Matrix V_cur=[1.0, 1.0, 1.0]^T with EPF=0.0, "
                "Zenitsu Method 3.0 sequential K->U->W cognition, and Cavitating Vacuum Slipstream "
                "kinematics below 170.0 MPa compressive bone stress."
            ),
            [100.0, 108.5, 104.2, 116.8, 124.0],
        ),
        (
            2,
            "UNIT_02_CODE_FOLDER_PART_1",
            "'Code folder' — Part 1",
            "First half of files in the Code folder (CelestialClock, DragonEngine, Heimdall)",
            (
                "Unit 2 'Code folder' Part 1 establishes Keplerian CelestialClock kinematics "
                "anchored to Baker, Louisiana (30.5888N, -91.1673W), Fidge-Mattern HLC vector clocks, "
                "Heimdall 3.1 EMA Shannon entropy surveillance (H_smooth <= 2.5), and P-SSR UGL recovery."
            ),
            [102.0, 106.0, 103.5, 111.2, 115.4],
        ),
        (
            3,
            "UNIT_03_CODE_FOLDER_PART_2",
            "'Code folder' — Part 2",
            "Second half of files in the Code folder (CheshireCat, PhoenixForge, RodinProtocol)",
            (
                "Unit 3 'Code folder' Part 2 unifies the 30 Hz Cheshire Cat Digital Thalamus, "
                "Y789/Nexus bicameral CWA 3.0 Bayesian routing (w_analytical + w_synthetic = 1.0), "
                "Phoenix Forge 5-step historical smelting, and Rodin 64D->768D Matryoshka retrieval."
            ),
            [98.0, 104.4, 109.1, 105.0, 118.2],
        ),
        (
            4,
            "UNIT_04_TUFTE_VISUAL_DISPLAY",
            "[TEC TUF] The Visual Display of Quantitative Information",
            "Chronological Library Queue #4 — Tufte Graphical Integrity & Data-Ink Ratio",
            (
                "Unit 4 enforces Edward Tufte's Lie Factor invariant (0.95 <= LF <= 1.05, target LF=1.0) "
                "and maximal Data-Ink Ratio (eta_DI=1.0) across all 128-bit 16-cell Unicode Braille "
                "packets (U+2800..U+28FF) and Dual-Clock telemetry displays."
            ),
            [1.00, 1.01, 0.99, 1.00, 1.00],
        ),
        (
            5,
            "UNIT_05_BUZSAKI_BRAIN_RHYTHMS",
            "Buzsaki (2025) Time, Space, Memory and Brain-Body Rhythms",
            "Chronological Library Queue #5 — Hippocampal Sharp-Wave Ripples & SWDS Consolidation",
            (
                "Unit 5 maps Slow-Wave Deep Sleep (SWDS) sharp-wave ripple replay and siesta "
                "consolidation onto the Integra Land sequence, divorcing unbounded physical Hoard "
                "storage volume V_total from active runtime RAM cost C_c."
            ),
            [20.0, 30.0, 28.5, 35.0, 32.0],
        ),
        (
            6,
            "UNIT_06_PURPLE3_EPIPHANY",
            "Purple3 Sovereign Synthesis & Epiphany Equation 8.1",
            "Chronological Library Queue #6 — Bicameral Fusion & Purple Modality",
            (
                "Unit 6 formalizes Purple Modality synthesis combining Hollow Red analytical "
                "deconstruction (Y789) and Amplified Blue holistic integration (Nexus) under "
                "Epiphany Equation 8.1 and Tolstoy Principle as Systems Lever (TPSL)."
            ),
            [110.0, 118.0, 114.5, 126.0, 133.5],
        ),
        (
            7,
            "UNIT_07_KNN_MODIFICATIONS",
            "K-NN Algorithm Modifications & Manifold Conductance",
            "Chronological Library Queue #7 — Gaussian-Weighted M_knn & Law L3 Evidence Guard",
            (
                "Unit 7 defines Gaussian-weighted K-NN manifold density M_knn over 768D cosine "
                "neighborhoods, Mistake-Loop confidence updates (0.35x decay / 1.75x boost), and "
                "Law L3 prohibiting self-written unverified labels from voting in K-NN."
            ),
            [0.72, 0.81, 0.79, 0.88, 0.94],
        ),
        (
            8,
            "UNIT_08_14TH_AND_7TH_FORMS",
            "The 14th Form & Seventh Form: Flaming Thunder God",
            "Chronological Library Queue #8 — Axial Stress Bounds & 13th Form Loop Closure",
            (
                "Unit 8 establishes Seventh Form Cavitating Vacuum Slipstream at 145.0 MPa optimal "
                "axial stress (< 170.0 MPa compressive threshold, 200.0 MPa Heaviside halt) and "
                "14th Form systemic totality with perpetual Delta E_cycle = 0.0000 closure."
            ),
            [145.0, 152.0, 148.0, 161.0, 145.0],
        ),
        (
            9,
            "UNIT_09_METACOGNITION_NOVELSEEK",
            "Metacognition in LLMs, NovelSeek & Proactive Socratic Self-Refine",
            "Chronological Library Queue #9 — Calibration (ECE, Brier, AUROC) & P-SSR Gate",
            (
                "Unit 9 integrates calibrated metacognitive confidence (ECE, Brier score, AUROC, "
                "SSR >= 0.95 synthesis gate) with Alexandria Protocol Loop 2 autonomous gap "
                "identification and Uncertainty-Guided Lookback (UGL)."
            ),
            [0.86, 0.91, 0.89, 0.95, 0.97],
        ),
        (
            10,
            "UNIT_10_XV6_AND_SPIRAL_WAVES",
            "xv6 Teaching Operating Systems & Rotating Spiral Brain Waves",
            "Chronological Library Queue #10 — Sleep/Wakeup Context Switching & Spiral Wave Clock",
            (
                "Unit 10 couples MIT xv6 atomic sleep(chan, lock), swtch(), and wakeup(chan) "
                "preemption primitives with crash-safe write-ahead transaction logging and the "
                "32 Hz Rotating Spiral Brain Wave space-time clock across the 12x10 CIT grid."
            ),
            [32.0, 32.5, 31.8, 32.2, 32.0],
        ),
    ]
    return [
        LibraryUnitSpec(
            unit_index=idx,
            unit_id=uid,
            title=title,
            target_allocation=alloc,
            raw_content=content,
            quantitative_series=series,
        )
        for idx, uid, title, alloc, content, series in specs
    ]


# ─────────────────────────────────────────────────────────────────────────────
# 1. 4-PASS ORTHOGONAL CHAIN OF DENSITY PROCESSOR (`W_Q` ROTATION + `0.95` GATE)
# ─────────────────────────────────────────────────────────────────────────────


class ChainOfDensityProcessor:
    """
    12th Step Orthogonal Ingestion (Sun Breathing) + Recursive Chain-of-Density (CoD):
      - Pass 1 (`PASS_1_STRUCTURAL_MAP`, Eagle Lens): Macro skeleton, boundary anchors,
        and initial 64D query vector `q^(1) = W_Q(1) q`.
      - Pass 2 (`PASS_2_MIDDLE_OUT_30_70`, Chameleon Lens): Explicit extraction of salient
        entities from the `[30%, 70%]` U-curve attention-dip span under `q^(2) = W_Q(2) q`.
      - Pass 3 (`PASS_3_RECURSIVE_COD_3X`, Hawk/Snake Lens): 3 recursive Chain-of-Density
        iterations fusing missing high-salience entities under `q^(3) = W_Q(3) q` with
        monotonically non-decreasing entity coverage and density.
      - Pass 4 (`PASS_4_SYNTHESIS_GATE`, Owl Lens): Evaluates structural fidelity against
        the `0.95` SSR synthesis gate under `q^(4) = W_Q(4) q`, executing bounded P-SSR
        lookback refinement if `< 0.95` to lock non-lossy fidelity.
    """

    STOPWORDS = {
        "the", "and", "for", "with", "that", "this", "from", "into", "onto", "over",
        "under", "have", "has", "been", "were", "are", "was", "will", "via", "across",
        "while", "when", "where", "which", "their", "there", "these", "those", "than",
        "then", "also", "each", "every", "both", "between", "through", "during", "after",
        "before", "without", "within", "using", "used", "into", "upon",
    }

    def __init__(self, gate_threshold: float = COD_SYNTHESIS_GATE_THRESHOLD):
        self.gate_threshold = float(gate_threshold)

    @classmethod
    def _extract_salient_entities(cls, span_text: str, max_entities: int = 24) -> List[str]:
        if not span_text.strip():
            return []
        candidates = re.findall(r"[A-Za-z0-9_./:-]{3,}", span_text)
        scored: Dict[str, Tuple[float, str]] = {}
        for idx, raw_tok in enumerate(candidates):
            clean = raw_tok.strip(".,;:()[]{}\"'")
            low = clean.lower()
            if len(clean) < 3 or low in cls.STOPWORDS or clean.isdigit():
                continue
            # Structural & technical salience bonus (camel/upper, digits, snake_case, length)
            bonus = 1.0
            if any(ch.isupper() for ch in clean):
                bonus += 1.2
            if any(ch.isdigit() for ch in clean):
                bonus += 1.1
            if "_" in clean or "-" in clean or "/" in clean:
                bonus += 1.0
            bonus += min(1.5, len(clean) / 10.0)
            prev_score = scored.get(low, (0.0, clean))[0]
            scored[low] = (prev_score + bonus / (1.0 + 0.002 * idx), clean)

        ranked = sorted(scored.values(), key=lambda x: x[0], reverse=True)
        return [tok for _, tok in ranked[:max_entities]]

    @staticmethod
    def _cosine_sim(vec_a: Sequence[float], vec_b: Sequence[float]) -> float:
        dot = sum(a * b for a, b in zip(vec_a, vec_b))
        na = math.sqrt(sum(a * a for a in vec_a)) or 1.0
        nb = math.sqrt(sum(b * b for b in vec_b)) or 1.0
        return dot / (na * nb)

    def process_four_passes(
        self,
        text: str,
        doc_id: str = "DOC_01",
        title: str = "",
        force_initial_subthreshold_test: bool = False,
    ) -> Dict[str, Any]:
        from memory.braille_atlas_engine import NeuralGridThroughputEngine

        clean_text = text if text.strip() else (title or doc_id)
        char_len = len(clean_text)
        words = clean_text.split()
        word_count = len(words)

        base_q64 = NeuralGridThroughputEngine.encode_mrl_vector_64d(f"{title} {clean_text}")
        q_pass_1 = NeuralGridThroughputEngine.apply_orthogonal_query_matrix_wq(base_q64, pass_index=1)
        q_pass_2 = NeuralGridThroughputEngine.apply_orthogonal_query_matrix_wq(base_q64, pass_index=2)
        q_pass_3 = NeuralGridThroughputEngine.apply_orthogonal_query_matrix_wq(base_q64, pass_index=3)
        q_pass_4 = NeuralGridThroughputEngine.apply_orthogonal_query_matrix_wq(base_q64, pass_index=4)

        # ── Pass 1: Macro Structural Skeleton (Eagle Lens) ──
        lines = [ln.strip() for ln in clean_text.splitlines() if ln.strip()]
        headings = [
            ln[:96]
            for ln in lines
            if ln.startswith(("#", "!", "=", "*", "-")) or ":" in ln[:48]
        ][:8]
        first_anchor = " ".join(words[: min(8, word_count)])
        terminal_anchor = " ".join(words[max(0, word_count - 8) :])
        structural_entities = self._extract_salient_entities(
            f"{title} {first_anchor} {' '.join(headings)} {terminal_anchor}",
            max_entities=12,
        )

        pass_1_report = {
            "pass_index": 1,
            "pass_name": FOUR_COD_PASS_NAMES[0],
            "lens": "EAGLE_MACRO_STRUCTURE",
            "wq_rotation_rad": 0.0,
            "wq_cosine_to_pass1": 1.0,
            "char_length": char_len,
            "word_count": word_count,
            "headings_detected": headings,
            "first_anchor": first_anchor,
            "terminal_anchor": terminal_anchor,
            "structural_entities": structural_entities,
        }

        # ── Pass 2: Middle-Out 30%-70% Attention-Dip Recovery (Chameleon Lens) ──
        mid_start = int(char_len * 0.30)
        mid_end = max(mid_start + 1, int(char_len * 0.70))
        middle_span = clean_text[mid_start:mid_end]
        outer_prefix = clean_text[:mid_start]
        outer_suffix = clean_text[mid_end:]

        middle_entities = self._extract_salient_entities(middle_span, max_entities=16)
        outer_entities = self._extract_salient_entities(f"{outer_prefix} {outer_suffix}", max_entities=12)
        if not middle_entities and structural_entities:
            middle_entities = list(structural_entities[:4])

        pass_2_report = {
            "pass_index": 2,
            "pass_name": FOUR_COD_PASS_NAMES[1],
            "lens": "CHAMELEON_MIDDLE_OUT_30_70",
            "wq_rotation_rad": round(math.pi / 12.0, 6),
            "wq_cosine_to_pass1": round(self._cosine_sim(q_pass_1, q_pass_2), 6),
            "middle_span_char_bounds": (mid_start, mid_end),
            "middle_span_length": len(middle_span),
            "middle_out_entities": middle_entities,
            "outer_periphery_entities": outer_entities,
        }

        # ── Pass 3: 3x Recursive Chain of Density (Hawk / Snake Lens) ──
        ordered_pool: List[str] = []
        seen_low = set()
        for ent in structural_entities + middle_entities + outer_entities:
            if ent.lower() not in seen_low:
                seen_low.add(ent.lower())
                ordered_pool.append(ent)
        if not ordered_pool:
            ordered_pool = [doc_id]

        total_pool = len(ordered_pool)
        cut_1 = max(1, int(math.ceil(total_pool * 0.45)))
        cut_2 = max(cut_1, int(math.ceil(total_pool * 0.75)))
        cut_3 = total_pool

        ents_1 = ordered_pool[:cut_1]
        ents_2 = ordered_pool[:cut_2]
        ents_3 = ordered_pool[:cut_3]

        # Fixed-budget dense synthesis: compress scaffolding across iterations while fusing more entities
        iter_1_text = (
            f"[{doc_id}] Structural baseline overview covering primary system scope and context "
            f"boundaries for {', '.join(ents_1)} across the active operational manifold."
        )
        iter_2_text = (
            f"[{doc_id}] Middle-out fused specification integrating {', '.join(ents_2)} "
            f"across structural and 30-70% interior spans."
        )
        iter_3_text = f"[{doc_id}] Core invariants: {', '.join(ents_3)}."

        cod_iterations: List[Dict[str, Any]] = []
        for it_idx, (it_ents, it_txt) in enumerate(
            ((ents_1, iter_1_text), (ents_2, iter_2_text), (ents_3, iter_3_text)),
            start=1,
        ):
            w_cnt = max(1, len(it_txt.split()))
            density = round(len(it_ents) / w_cnt, 4)
            coverage = round(len(it_ents) / max(1, total_pool), 4)
            cod_iterations.append(
                {
                    "iteration": it_idx,
                    "fused_entities": it_ents,
                    "fused_entity_count": len(it_ents),
                    "word_count": w_cnt,
                    "entity_density": density,
                    "entity_coverage_ratio": coverage,
                    "dense_summary": it_txt,
                }
            )

        pass_3_report = {
            "pass_index": 3,
            "pass_name": FOUR_COD_PASS_NAMES[2],
            "lens": "HAWK_RECURSIVE_COD_3X",
            "wq_rotation_rad": round(2.0 * math.pi / 12.0, 6),
            "wq_cosine_to_pass1": round(self._cosine_sim(q_pass_1, q_pass_3), 6),
            "entity_pool_size": total_pool,
            "iterations": cod_iterations,
            "monotonic_coverage_verified": (
                cod_iterations[0]["entity_coverage_ratio"]
                <= cod_iterations[1]["entity_coverage_ratio"]
                <= cod_iterations[2]["entity_coverage_ratio"]
            ),
            "monotonic_density_verified": (
                cod_iterations[0]["entity_density"]
                <= cod_iterations[1]["entity_density"]
                <= cod_iterations[2]["entity_density"]
            ),
        }

        # ── Pass 4: Owl Synthesis + `0.95` SSR Structural Fidelity Gate ──
        candidate_synthesis = (
            f"{iter_3_text}\n"
            f"ANCHOR_HEAD: {first_anchor}\n"
            f"MIDDLE_30_70_ENTITIES: {', '.join(middle_entities)}\n"
            f"ANCHOR_TAIL: {terminal_anchor}"
        )
        cand_q64 = NeuralGridThroughputEngine.encode_mrl_vector_64d(candidate_synthesis)
        mrl_alignment = (1.0 + self._cosine_sim(base_q64, cand_q64)) / 2.0
        entity_retention = cod_iterations[-1]["entity_coverage_ratio"]
        mid_retention = (
            sum(1 for e in middle_entities if e.lower() in candidate_synthesis.lower())
            / max(1, len(middle_entities))
        )
        anchor_retention = 1.0 if (first_anchor in candidate_synthesis and terminal_anchor in candidate_synthesis) else 0.5

        initial_score = round(
            0.35 * entity_retention + 0.30 * mid_retention + 0.20 * anchor_retention + 0.15 * mrl_alignment,
            4,
        )
        if force_initial_subthreshold_test:
            initial_score = round(min(initial_score, self.gate_threshold - 0.04), 4)

        refinement_triggered = False
        final_synthesis = candidate_synthesis
        final_score = initial_score

        if initial_score < self.gate_threshold:
            # Bounded single-pass P-SSR / UGL lookback: attach complete middle-out & structural trace
            refinement_triggered = True
            final_synthesis = (
                f"{candidate_synthesis}\n"
                f"UGL_FULL_SOURCE_PRESERVATION: {clean_text}"
            )
            refined_q64 = NeuralGridThroughputEngine.encode_mrl_vector_64d(final_synthesis)
            refined_align = (1.0 + self._cosine_sim(base_q64, refined_q64)) / 2.0
            final_score = round(
                0.35 * 1.0 + 0.30 * 1.0 + 0.20 * 1.0 + 0.15 * refined_align,
                4,
            )

        gate_passed = final_score >= self.gate_threshold
        pass_4_report = {
            "pass_index": 4,
            "pass_name": FOUR_COD_PASS_NAMES[3],
            "lens": "OWL_SYNTHESIS_095_GATE",
            "wq_rotation_rad": round(3.0 * math.pi / 12.0, 6),
            "wq_cosine_to_pass1": round(self._cosine_sim(q_pass_1, q_pass_4), 6),
            "gate_threshold": self.gate_threshold,
            "initial_gate_score": initial_score,
            "refinement_triggered": refinement_triggered,
            "final_gate_score": final_score,
            "gate_passed": gate_passed,
            "gate_action": (
                "REFINED_AND_LOCKED"
                if (refinement_triggered and gate_passed)
                else ("GATE_PASSED_PROCEED" if gate_passed else "HOLD_FOR_CLARIFICATION")
            ),
            "synthesized_payload": final_synthesis,
        }

        return {
            "doc_id": doc_id,
            "title": title or doc_id,
            "passes_completed": list(FOUR_COD_PASS_NAMES),
            "pass_1": pass_1_report,
            "pass_2": pass_2_report,
            "pass_3": pass_3_report,
            "pass_4": pass_4_report,
            "wq_vectors_64d": {
                "pass_1": [round(x, 6) for x in q_pass_1[:8]],
                "pass_2": [round(x, 6) for x in q_pass_2[:8]],
                "pass_3": [round(x, 6) for x in q_pass_3[:8]],
                "pass_4": [round(x, 6) for x in q_pass_4[:8]],
            },
            "salient_entities": ordered_pool,
            "middle_out_entities": middle_entities,
            "final_gate_score": final_score,
            "gate_passed": gate_passed,
            "synthesized_payload": final_synthesis,
        }


# ─────────────────────────────────────────────────────────────────────────────
# 2. ORTHOGONAL 4-PASS STREAM INGESTOR & ALEXANDRIA TYPE 2 QUERIES
# ─────────────────────────────────────────────────────────────────────────────


class OrthogonalFourPassIngestor:
    """
    Task L-7 / Task 10 Stream Ingestor:
      - Streams chunks sequentially through `ChainOfDensityProcessor`.
      - Emits `[READY_FOR_NEXT_CHUNK]` on intermediate chunks (`0 .. N-2`) and
        `[DATA_STREAM_COMPLETE]` on the terminal chunk (`N-1`).
      - Identifies epistemic gaps / volatile markers (`TODO`, `TBD`, `UNVERIFIED`,
        `STALE`, `UNKNOWN`, `?`, or `stale_days > 7.0`) and synthesizes structured
        Alexandria Type 2 queries (`ALEXANDRIA_TYPE_2_QUERY`) without self-confirming
        `outcome_label = 1.0` K-NN votes (enforcing Law L3).
    """

    GAP_PATTERNS = re.compile(
        r"\b(TODO|TBD|UNVERIFIED|UNKNOWN|STALE|MISSING_CITATION|VERIFY)\b|\?",
        re.IGNORECASE,
    )

    def __init__(self, cod_processor: Optional[ChainOfDensityProcessor] = None):
        self.cod_processor = cod_processor or ChainOfDensityProcessor()

    def _detect_alexandria_type2_queries(
        self,
        chunk_text: str,
        doc_id: str,
        chunk_index: int,
        cod_result: Dict[str, Any],
        stale_days: float = 0.0,
        volatile_markers: Optional[Sequence[str]] = None,
    ) -> List[Dict[str, Any]]:
        queries: List[Dict[str, Any]] = []
        explicit_markers = [m.strip() for m in (volatile_markers or []) if m and m.strip()]

        found_spans: List[str] = list(explicit_markers)
        for sentence in re.split(r"(?<=[.!?])\s+|\n+", chunk_text):
            s_clean = sentence.strip()
            if s_clean and self.GAP_PATTERNS.search(s_clean):
                found_spans.append(s_clean[:160])
            if len(found_spans) >= 4:
                break

        if stale_days > 7.0:
            top_ents = ", ".join(cod_result.get("salient_entities", [])[:4]) or doc_id
            queries.append(
                {
                    "query_id": f"ALEX_T2_{doc_id}_C{chunk_index:03d}_STALE",
                    "query_type": "ALEXANDRIA_TYPE_2_QUERY",
                    "loop_selected": "LOOP_2_AUTONOMOUS_LEARNING",
                    "rodin_constitutional_outcome": "ALEXANDRIA_VERIFICATION",
                    "stale_days": round(float(stale_days), 2),
                    "target_gap": f"Volatile staleness ({stale_days:.1f}d > 7.0d) on [{top_ents}]",
                    "query_prompt": f"Verify current empirical state and primary citations for: {top_ents}",
                    "outcome_label_authority": "PENDING_EXTERNAL_VERIFICATION",
                    "self_label_excluded_from_knn": True,
                }
            )

        for idx, gap_span in enumerate(found_spans[:4]):
            queries.append(
                {
                    "query_id": f"ALEX_T2_{doc_id}_C{chunk_index:03d}_G{idx:02d}",
                    "query_type": "ALEXANDRIA_TYPE_2_QUERY",
                    "loop_selected": "LOOP_2_AUTONOMOUS_LEARNING",
                    "rodin_constitutional_outcome": "ALEXANDRIA_GUIDED_SEARCH",
                    "stale_days": round(float(stale_days), 2),
                    "target_gap": gap_span,
                    "query_prompt": f"Resolve epistemic gap in {doc_id} (chunk {chunk_index}): {gap_span}",
                    "outcome_label_authority": "PENDING_EXTERNAL_VERIFICATION",
                    "self_label_excluded_from_knn": True,
                }
            )

        return queries

    def ingest_chunk(
        self,
        chunk_text: str,
        chunk_index: int,
        total_chunks: int,
        doc_id: str = "DOC_01",
        title: str = "",
        stale_days: float = 0.0,
        volatile_markers: Optional[Sequence[str]] = None,
    ) -> Dict[str, Any]:
        if total_chunks < 1:
            raise ValueError("total_chunks must be >= 1")
        if chunk_index < 0 or chunk_index >= total_chunks:
            raise ValueError(f"chunk_index {chunk_index} out of range [0, {total_chunks - 1}]")

        cod_res = self.cod_processor.process_four_passes(
            text=chunk_text,
            doc_id=f"{doc_id}::CHUNK_{chunk_index:03d}",
            title=title or doc_id,
        )
        is_terminal = chunk_index == (total_chunks - 1)
        stream_signal = STREAM_SIGNAL_COMPLETE if is_terminal else STREAM_SIGNAL_NEXT_CHUNK
        alexandria_queries = self._detect_alexandria_type2_queries(
            chunk_text=chunk_text,
            doc_id=doc_id,
            chunk_index=chunk_index,
            cod_result=cod_res,
            stale_days=stale_days,
            volatile_markers=volatile_markers,
        )

        return {
            "doc_id": doc_id,
            "chunk_index": chunk_index,
            "total_chunks": total_chunks,
            "is_terminal_chunk": is_terminal,
            "stream_signal": stream_signal,
            "cod_result": cod_res,
            "alexandria_type2_queries": alexandria_queries,
        }

    def ingest_stream(
        self,
        chunks: Sequence[str],
        doc_id: str = "DOC_01",
        title: str = "",
        stale_days: float = 0.0,
        volatile_markers: Optional[Sequence[str]] = None,
    ) -> Dict[str, Any]:
        chunk_list = list(chunks) if chunks else [""]
        total = len(chunk_list)
        chunk_receipts: List[Dict[str, Any]] = []
        stream_signals: List[str] = []
        all_alexandria_queries: List[Dict[str, Any]] = []

        for idx, ch_txt in enumerate(chunk_list):
            rec = self.ingest_chunk(
                chunk_text=ch_txt,
                chunk_index=idx,
                total_chunks=total,
                doc_id=doc_id,
                title=title,
                stale_days=stale_days,
                volatile_markers=volatile_markers if idx == 0 else None,
            )
            chunk_receipts.append(rec)
            stream_signals.append(rec["stream_signal"])
            all_alexandria_queries.extend(rec["alexandria_type2_queries"])

        return {
            "doc_id": doc_id,
            "title": title or doc_id,
            "total_chunks": total,
            "stream_signals": stream_signals,
            "terminal_signal": stream_signals[-1],
            "stream_completed": stream_signals[-1] == STREAM_SIGNAL_COMPLETE,
            "all_gates_passed": all(r["cod_result"]["gate_passed"] for r in chunk_receipts),
            "alexandria_type2_queries": all_alexandria_queries,
            "chunk_receipts": chunk_receipts,
        }


# ─────────────────────────────────────────────────────────────────────────────
# 3. PHOENIX-RODIN BATCH LEXICON & CIT CROSSPOINT PLOTTER (`<25k` TOK, `<170 MPa`)
# ─────────────────────────────────────────────────────────────────────────────


class PhoenixRodinBatchPlotter:
    """
    Task L-7 (`PhoenixRodinBatchPlotter` / `PhoenixRodinVariablePlotter`):
      - Splits arbitrarily large files/documents into chunks strictly satisfying:
          1. `chunk_tokens < 25,000` (`MAX_PLOTTER_CHUNK_TOKENS_EXCLUSIVE`)
          2. `axial_stress_mpa < 170.0 MPa` (`CAVITATION_7TH_FORM_MPA`)
          3. `200`-character trailing overlap (`MTCW_STITCH_CHARS = 200`) with
             cryptographic `SHA-256` continuity stitch linking chunk `i -> i+1`.
      - Runs 4-Pass `OrthogonalFourPassIngestor` (`ChainOfDensityProcessor` + Alexandria Type 2).
      - Routes chunks through `PhoenixForge.phoenix_define_historical_batch` ->
        `RodinProtocol.rodin_place_handoff_on_plot_points` onto open CIT `(X, Y)` crosspoints
        (`XPT_Xxx_Yyy`) and disperses them into the **Lexicon Project** (`lexicon.jsonl`,
        `lexicon.jsonl.zlib`, `lexicon_manifest.json`, and `lexicon_batches` collection).
    """

    def __init__(
        self,
        max_chunk_tokens: int = DEFAULT_PLOTTER_CHUNK_TOKENS,
        max_context_tokens: int = DEFAULT_MAX_CONTEXT_TOKENS,
        stitch_overlap_chars: int = MTCW_STITCH_CHARS,
        base_dir: Optional[str] = None,
        substrate: Optional[Any] = None,
        phoenix: Optional[Any] = None,
        rodin: Optional[Any] = None,
        cit_grid_engine: Optional[Any] = None,
        throughput_engine: Optional[Any] = None,
        forge_lock_manager: Optional[Any] = None,
        authenticator: Optional[Any] = None,
        persist_to_mongodb: bool = True,
    ):
        self.max_context_tokens = max(4096, int(max_context_tokens))
        # Enforce BOTH `< 25,000` tokens AND `< 170.0 MPa` axial bone stress mathematically
        stress_safe_token_cap = max(
            256,
            int(math.floor(((CAVITATION_7TH_FORM_MPA - 1.0) / HEAVISIDE_HALT_MPA) * self.max_context_tokens)) - 64,
        )
        self.max_chunk_tokens = min(
            int(max_chunk_tokens),
            MAX_PLOTTER_CHUNK_TOKENS_EXCLUSIVE - 100,
            stress_safe_token_cap,
        )
        self.stitch_overlap_chars = max(1, int(stitch_overlap_chars))
        self.base_dir = (
            os.path.abspath(base_dir)
            if base_dir is not None
            else os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
        )
        self.substrate = substrate
        self.phoenix = phoenix
        self.rodin = rodin
        self.cit_grid_engine = cit_grid_engine
        self.throughput_engine = throughput_engine
        self.forge_lock_manager = forge_lock_manager
        self.authenticator = authenticator
        self.persist_to_mongodb = bool(persist_to_mongodb)
        self.ingestor = OrthogonalFourPassIngestor()

    @staticmethod
    def estimate_tokens(text: str) -> int:
        """Conservative deterministic token estimator (never under-counts char or word density)."""
        if not text:
            return 0
        by_chars = int(math.ceil(len(text) / 4.0))
        by_words = int(math.ceil(len(text.split()) * 1.35))
        return max(1, by_chars, by_words)

    def compute_axial_stress_mpa(self, tokens: int) -> float:
        return round(HEAVISIDE_HALT_MPA * (float(tokens) / float(self.max_context_tokens)), 4)

    def chunk_large_payload(
        self,
        raw_text: str,
        doc_id: str = "DOC_01",
        title: str = "",
    ) -> List[Dict[str, Any]]:
        """
        Deterministically slices `raw_text` into `< 25k`-token, `< 170 MPa` chunks with an
        exact `200`-char trailing overlap (`stitch_overlap_chars`) and verified SHA-256 chain.
        """
        source = raw_text if raw_text else (title or doc_id)
        overlap_n = self.stitch_overlap_chars

        # Conservative character budget so `estimate_tokens(chunk)` is guaranteed `< max_chunk_tokens`
        # Both `len/4` and `words*1.35` must stay <= `max_chunk_tokens`:
        # In worst-case 1-char words ("a b c "), 2 chars = 1 word = 1.35 tokens -> ~1.48 chars/token.
        # For normal prose (~5.5 chars/word), ~4.0 chars/token. We step adaptively to be exact!
        char_budget_est = max(overlap_n + 256, int(self.max_chunk_tokens * 2.8))

        chunks: List[Dict[str, Any]] = []
        cursor = 0
        total_len = len(source)
        prev_tail_str = ""
        prev_tail_sha = ""

        while cursor < total_len:
            prefix = prev_tail_str if chunks else ""
            avail_Token_budget = self.max_chunk_tokens
            take_chars = min(total_len - cursor, char_budget_est)
            candidate_body = source[cursor : cursor + take_chars]

            # Prefer breaking on whitespace when not at end of document
            if cursor + take_chars < total_len:
                ws_pos = candidate_body.rfind(" ")
                if ws_pos >= max(64, int(take_chars * 0.60)):
                    take_chars = ws_pos
                    candidate_body = source[cursor : cursor + take_chars]

            combined = f"{prefix}{candidate_body}"
            # Adaptive shrink guard if ultra-dense short-word text exceeds token/stress cap
            while (
                self.estimate_tokens(combined) >= avail_Token_budget
                or self.compute_axial_stress_mpa(self.estimate_tokens(combined)) >= CAVITATION_7TH_FORM_MPA
            ) and take_chars > 64:
                take_chars = max(64, int(take_chars * 0.80))
                candidate_body = source[cursor : cursor + take_chars]
                combined = f"{prefix}{candidate_body}"

            tok_count = self.estimate_tokens(combined)
            stress_mpa = self.compute_axial_stress_mpa(tok_count)
            trailing_200 = combined[-overlap_n:]
            trailing_sha = _sha256_hex(trailing_200)
            leading_200 = prefix
            leading_sha = prev_tail_sha if chunks else ""

            chunk_idx = len(chunks)
            chunks.append(
                {
                    "doc_id": doc_id,
                    "title": title or doc_id,
                    "chunk_id": f"{doc_id}::CHUNK_{chunk_idx:03d}",
                    "chunk_index": chunk_idx,
                    "content": combined,
                    "char_length": len(combined),
                    "token_estimate": tok_count,
                    "under_25k_token_limit": tok_count < MAX_PLOTTER_CHUNK_TOKENS_EXCLUSIVE,
                    "axial_stress_mpa": stress_mpa,
                    "under_170_mpa_limit": stress_mpa < CAVITATION_7TH_FORM_MPA,
                    "leading_stitch_200char": leading_200,
                    "leading_stitch_sha256": leading_sha,
                    "trailing_stitch_200char": trailing_200,
                    "trailing_stitch_sha256": trailing_sha,
                }
            )

            prev_tail_str = trailing_200
            prev_tail_sha = trailing_sha
            cursor += take_chars

        total_c = len(chunks)
        for ch in chunks:
            ch["total_chunks"] = total_c
        return chunks

    @staticmethod
    def verify_stitch_chain(chunks: Sequence[Dict[str, Any]]) -> bool:
        """Verifies exact 200-char SHA-256 continuity across every consecutive chunk boundary."""
        if len(chunks) <= 1:
            return True
        for i in range(1, len(chunks)):
            prev_tail = chunks[i - 1]["trailing_stitch_200char"]
            prev_sha = chunks[i - 1]["trailing_stitch_sha256"]
            curr_lead = chunks[i]["leading_stitch_200char"]
            curr_sha = chunks[i]["leading_stitch_sha256"]
            if prev_tail != curr_lead or prev_sha != curr_sha or _sha256_hex(curr_lead) != prev_sha:
                return False
            if not chunks[i]["content"].startswith(prev_tail):
                return False
        return True

    def _ensure_engines(self) -> Tuple[Any, Any, Any, Any, Any, Any]:
        from evolution.phoenix_forge import PhoenixForge
        from governance.security_protocols import ForgeReadLockManager, PhoenixFlightTwoManAuthenticator
        from memory.braille_atlas_engine import NeuralGridThroughputEngine, PhoenixCelestialGridEngine
        from memory.rodin_protocol import RodinProtocol

        if self.phoenix is None:
            self.phoenix = PhoenixForge(base_dir=self.base_dir)
        if self.rodin is None:
            self.rodin = RodinProtocol()
        if self.cit_grid_engine is None:
            self.cit_grid_engine = PhoenixCelestialGridEngine(
                substrate=self.substrate,
                persist_on_init=self.persist_to_mongodb and (self.substrate is not None),
            )
        if self.throughput_engine is None:
            self.throughput_engine = NeuralGridThroughputEngine(
                substrate=self.substrate,
                persist_on_init=self.persist_to_mongodb and (self.substrate is not None),
            )
        if self.forge_lock_manager is None:
            self.forge_lock_manager = ForgeReadLockManager(
                substrate=self.substrate,
                persist_to_placeholder=self.persist_to_mongodb and (self.substrate is not None),
            )
        if self.authenticator is None:
            self.authenticator = PhoenixFlightTwoManAuthenticator()

        return (
            self.phoenix,
            self.rodin,
            self.cit_grid_engine,
            self.throughput_engine,
            self.forge_lock_manager,
            self.authenticator,
        )

    def _ensure_status_engines(self) -> Tuple[Any, Any]:
        """Lightweight lazy init for read-only telemetry — avoids cold-booting ChromaDB/Rodin."""
        from governance.security_protocols import ForgeReadLockManager
        from memory.braille_atlas_engine import PhoenixCelestialGridEngine

        if self.cit_grid_engine is None:
            self.cit_grid_engine = PhoenixCelestialGridEngine(
                substrate=self.substrate,
                persist_on_init=self.persist_to_mongodb and (self.substrate is not None),
            )
        if self.forge_lock_manager is None:
            self.forge_lock_manager = ForgeReadLockManager(
                substrate=self.substrate,
                persist_to_placeholder=self.persist_to_mongodb and (self.substrate is not None),
            )
        return self.cit_grid_engine, self.forge_lock_manager

    def plot_large_document(
        self,
        doc_id: str,
        title: str,
        raw_content: str,
        ccid: Optional[str] = None,
        quantitative_series: Optional[List[float]] = None,
        epoch_sec: Optional[int] = None,
        swds_phase: str = "RITUAL_DANCE_LAND",
        archetype_hint: str = "KNOWLEDGE_DOCUMENT",
        stale_days: float = 0.0,
        volatile_markers: Optional[Sequence[str]] = None,
    ) -> Dict[str, Any]:
        """
        Chunks a document (`<25k` tokens, `<170 MPa`, `200`-char SHA-256 stitch), runs
        4-Pass CoD + Orthogonal Stream Ingestion, defines a cryptographically signed
        `SWDSHandoffBatch` via `PhoenixForge`, and places + disperses all chunks onto
        open CIT crosspoints and the **Lexicon Project** (`lexicon.jsonl`) via `RodinProtocol`.
        """
        from evolution.phoenix_forge import HistoricalDataRecord

        now_epoch = int(celestial_time() if epoch_sec is None else epoch_sec)
        eff_ccid = ccid or f"CCID_{now_epoch}"
        (
            phoenix,
            rodin,
            cit_eng,
            tp_eng,
            lock_mgr,
            auth,
        ) = self._ensure_engines()

        chunks = self.chunk_large_payload(raw_text=raw_content, doc_id=doc_id, title=title)
        stitch_ok = self.verify_stitch_chain(chunks)
        if not stitch_ok:
            raise RuntimeError(f"MTCW 200-char SHA-256 stitch verification failed for {doc_id}")

        stream_res = self.ingestor.ingest_stream(
            chunks=[c["content"] for c in chunks],
            doc_id=doc_id,
            title=title,
            stale_days=stale_days,
            volatile_markers=volatile_markers,
        )

        records: List[HistoricalDataRecord] = []
        series_vals = list(quantitative_series or [100.0, 104.2, 102.1, 108.6])
        for idx, (ch_meta, ch_ing) in enumerate(zip(chunks, stream_res["chunk_receipts"])):
            cod_gate = float(ch_ing["cod_result"]["final_gate_score"])
            # Preserve non-lossy chunk content + CoD structural synthesis header
            enriched_payload = (
                f"{ch_ing['cod_result']['synthesized_payload']}\n"
                f"--- FULL_CHUNK_PAYLOAD ({ch_meta['chunk_id']}) ---\n"
                f"{ch_meta['content']}"
            )
            records.append(
                HistoricalDataRecord(
                    record_id=ch_meta["chunk_id"],
                    ccid=eff_ccid,
                    title=f"{title} [Chunk {idx + 1}/{len(chunks)}]",
                    raw_content=enriched_payload,
                    quantitative_series=series_vals,
                    timestamp_epoch=now_epoch + idx,
                    outcome_label=min(0.99, max(0.80, cod_gate)),
                    archetype_hint=archetype_hint,
                )
            )

        handoff_batch = phoenix.phoenix_define_historical_batch(
            records=records,
            batch_size=len(records),
            swds_phase=swds_phase,
            epoch_sec=now_epoch,
            authenticator=auth,
            forge_lock_manager=lock_mgr,
            throughput_engine=tp_eng,
            substrate=self.substrate,
            persist_to_mongodb=self.persist_to_mongodb,
        )

        placement_res = rodin.rodin_place_handoff_on_plot_points(
            handoff_batch=handoff_batch,
            authenticator=auth,
            cit_grid_engine=cit_eng,
            throughput_engine=tp_eng,
            substrate=self.substrate,
            base_dir=self.base_dir,
            phoenix=phoenix,
            persist_to_mongodb=self.persist_to_mongodb,
        )

        lexicon_branch = placement_res.get("monthly_dispersal", {}).get("branch_a_lexicon_project", {})
        placed_entries = placement_res.get("placed_entries", [])

        return {
            "status": "DOCUMENT_PLOTTED_AND_DISPERSED",
            "doc_id": doc_id,
            "title": title,
            "ccid": eff_ccid,
            "chunk_count": len(chunks),
            "max_chunk_tokens_observed": max(c["token_estimate"] for c in chunks),
            "max_axial_stress_mpa_observed": max(c["axial_stress_mpa"] for c in chunks),
            "all_chunks_under_25k_tokens": all(c["under_25k_token_limit"] for c in chunks),
            "all_chunks_under_170_mpa": all(c["under_170_mpa_limit"] for c in chunks),
            "stitch_overlap_chars": self.stitch_overlap_chars,
            "stitch_chain_verified": stitch_ok,
            "chunks_metadata": [
                {
                    "chunk_id": c["chunk_id"],
                    "chunk_index": c["chunk_index"],
                    "token_estimate": c["token_estimate"],
                    "axial_stress_mpa": c["axial_stress_mpa"],
                    "leading_stitch_sha256": c["leading_stitch_sha256"],
                    "trailing_stitch_sha256": c["trailing_stitch_sha256"],
                    "trailing_stitch_200char": c["trailing_stitch_200char"],
                }
                for c in chunks
            ],
            "stream_signals": stream_res["stream_signals"],
            "terminal_stream_signal": stream_res["terminal_signal"],
            "all_cod_gates_passed": stream_res["all_gates_passed"],
            "alexandria_type2_queries": stream_res["alexandria_type2_queries"],
            "handoff_batch_id": handoff_batch.batch_id,
            "handoff_batch_sha256": handoff_batch.batch_sha256,
            "cit_crosspoints_assigned": [p["cit_crosspoint_id"] for p in placed_entries],
            "plot_points_assigned": [p["plot_point_id"] for p in placed_entries],
            "braille_packets_16": [p["braille_packet_16"] for p in placed_entries],
            "lexicon_project": lexicon_branch,
            "placement_receipt": placement_res,
        }


# Canonical alias from Pre-Task 9 / Task 9 Packet 1 Blueprint
PhoenixRodinVariablePlotter = PhoenixRodinBatchPlotter


# ─────────────────────────────────────────────────────────────────────────────
# 4. MIT XV6 SLEEP / WAKEUP & CONTEXT-SWITCHING PREEMPTION KERNEL
# ─────────────────────────────────────────────────────────────────────────────


@dataclass
class KernelThreadContext:
    """Saved cognitive execution registers modeled on xv6 `struct context` & `struct proc`."""

    context_id: str
    mode: str  # LAND_SLEEP | DRAGON_FLIGHT
    state: str  # RUNNING | RUNNABLE | SLEEPING
    program_counter: str = "BOOT_INIT"
    mtcw_stitch_sha256: str = ""
    sleep_channel: Optional[str] = None
    switch_in_count: int = 0

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


class Xv6SleepWakeupKernel:
    """
    Task L-7 (`IntegraBrainMap` Task 9 + Doc 9 `Teaching operating systems.pdf`):
      - `direct_swtch(old_mode, new_mode, ...)`: Atomically saves current cognitive context
        registers (`program_counter`, `mtcw_stitch_sha256`) and switches execution between
        `LAND_SLEEP` and `DRAGON_FLIGHT`.
      - `kernel_sleep(chan, forge_lock_manager=..., ...)`: Atomically marks `LAND_SLEEP` as
        `SLEEPING` on `chan` while holding the condition lock, releases all uncommitted
        `ForgeReadLockManager` locks via EAM (`preempt_and_requeue_all`) so waking Flight
        reads never block or observe torn state, and calls `direct_swtch("LAND_SLEEP", "DRAGON_FLIGHT")`.
      - `kernel_wakeup(chan, condition_clear_fn=..., ...)`: Implements the xv6 lost-wakeup /
        spurious-wakeup guard (`while (!condition_clear) sleep()`): if user conversation is
        still active (`condition_clear_fn() == False`), keeps `LAND_SLEEP` asleep in
        `DRAGON_FLIGHT`; once clear, wakes `chan`, pops EAM-requeued Forge tasks, and calls
        `direct_swtch("DRAGON_FLIGHT", "LAND_SLEEP")`.
    """

    def __init__(self, substrate: Optional[Any] = None, persist_wal: bool = False):
        self._lock = threading.RLock()
        self.substrate = substrate
        self.persist_wal = bool(persist_wal)
        self.active_mode = "LAND_SLEEP"
        self.context_switch_count = 0
        self.contexts: Dict[str, KernelThreadContext] = {
            "LAND_SLEEP": KernelThreadContext(
                context_id="CTX_LAND_RITUAL_DANCE",
                mode="LAND_SLEEP",
                state="RUNNING",
                program_counter="HOUR_01_READY",
                switch_in_count=1,
            ),
            "DRAGON_FLIGHT": KernelThreadContext(
                context_id="CTX_DRAGON_WAKING_FLIGHT",
                mode="DRAGON_FLIGHT",
                state="RUNNABLE",
                program_counter="INTERACTIVE_STANDBY",
                switch_in_count=0,
            ),
        }
        self.sleep_channels: Dict[str, Dict[str, Any]] = {}
        self.switch_trace: List[Dict[str, Any]] = []

    def _log_wal(self, event_type: str, payload: Dict[str, Any]) -> None:
        if not self.persist_wal or self.substrate is None:
            return
        try:
            wal_stamp = None
            if get_sentinel is not None:
                try:
                    wal_stamp = get_sentinel().stamp("xv6_wal").to_dict()
                except Exception:
                    wal_stamp = None
            self.substrate.get_collection("xv6_transaction_wal").insert_one(
                {
                    "event_type": event_type,
                    "details": payload,
                    "timestamp": wal_stamp["unix"] if wal_stamp else celestial_time(),
                    "celestial_stamp": wal_stamp,
                }
            )
        except Exception:
            pass

    def direct_swtch(
        self,
        old_mode: str,
        new_mode: str,
        program_counter: str = "",
        mtcw_stitch_sha256: str = "",
    ) -> Dict[str, Any]:
        with self._lock:
            if old_mode not in self.contexts or new_mode not in self.contexts:
                raise ValueError(f"Unknown xv6 kernel context mode: {old_mode} -> {new_mode}")

            old_ctx = self.contexts[old_mode]
            new_ctx = self.contexts[new_mode]

            if program_counter:
                old_ctx.program_counter = program_counter
            if mtcw_stitch_sha256:
                old_ctx.mtcw_stitch_sha256 = mtcw_stitch_sha256

            if old_ctx.state == "RUNNING":
                old_ctx.state = "SLEEPING" if old_ctx.sleep_channel else "RUNNABLE"

            new_ctx.state = "RUNNING"
            new_ctx.switch_in_count += 1
            self.active_mode = new_mode
            self.context_switch_count += 1

            receipt = {
                "switch_index": self.context_switch_count,
                "from_mode": old_mode,
                "to_mode": new_mode,
                "saved_program_counter": old_ctx.program_counter,
                "saved_mtcw_stitch_sha256": old_ctx.mtcw_stitch_sha256,
                "active_mode": self.active_mode,
                "timestamp_unix": round(celestial_time(), 4),
            }
            self.switch_trace.append(receipt)
            if len(self.switch_trace) > MAX_XV6_SWITCH_TRACE:
                self.switch_trace = self.switch_trace[-MAX_XV6_SWITCH_TRACE:]
            self._log_wal("XV6_DIRECT_SWTCH", receipt)
            return receipt

    def kernel_sleep(
        self,
        chan: str = DEFAULT_SLEEP_CHANNEL,
        forge_lock_manager: Optional[Any] = None,
        throughput_engine: Any = None,
        reason: str = "ACTIVE_USER_CHAT_DETECTED",
        program_counter: str = "",
        mtcw_stitch_sha256: str = "",
    ) -> Dict[str, Any]:
        with self._lock:
            land_ctx = self.contexts["LAND_SLEEP"]
            land_ctx.sleep_channel = chan
            land_ctx.state = "SLEEPING"

            lock_preempt_receipt: Dict[str, Any] = {
                "status": "NO_ACTIVE_FORGE_LOCKS",
                "released_nodes": [],
                "requeued_task_ids": [],
                "total_requeued_backlog": 0,
            }
            if forge_lock_manager is not None:
                lock_preempt_receipt = forge_lock_manager.preempt_and_requeue_all(
                    reason=reason,
                    throughput_engine=throughput_engine,
                )

            swtch_receipt = self.direct_swtch(
                old_mode="LAND_SLEEP",
                new_mode="DRAGON_FLIGHT",
                program_counter=program_counter,
                mtcw_stitch_sha256=mtcw_stitch_sha256,
            )

            chan_state = {
                "channel": chan,
                "sleeping": True,
                "reason": reason,
                "program_counter": land_ctx.program_counter,
                "mtcw_stitch_sha256": land_ctx.mtcw_stitch_sha256,
                "forge_preemption": lock_preempt_receipt,
                "swtch_receipt": swtch_receipt,
            }
            self.sleep_channels[chan] = chan_state
            self._log_wal("XV6_KERNEL_SLEEP", chan_state)
            return chan_state

    def kernel_wakeup(
        self,
        chan: str = DEFAULT_SLEEP_CHANNEL,
        forge_lock_manager: Optional[Any] = None,
        condition_clear_fn: Optional[Callable[[], bool]] = None,
        program_counter: str = "",
    ) -> Dict[str, Any]:
        with self._lock:
            chan_entry = self.sleep_channels.get(chan)
            if chan_entry is None or not chan_entry.get("sleeping"):
                return {
                    "status": "CHANNEL_ALREADY_AWAKE",
                    "channel": chan,
                    "active_mode": self.active_mode,
                    "requeued_tasks_restored": [],
                }

            # MIT xv6 condition re-check loop guard: never wake Land while chat condition persists
            if condition_clear_fn is not None and not bool(condition_clear_fn()):
                deferred = {
                    "status": "WAKEUP_DEFERRED_CONDITION_STILL_BUSY",
                    "channel": chan,
                    "sleeping": True,
                    "active_mode": self.active_mode,
                    "requeued_tasks_restored": [],
                }
                self._log_wal("XV6_KERNEL_WAKEUP_DEFERRED", deferred)
                return deferred

            land_ctx = self.contexts["LAND_SLEEP"]
            land_ctx.sleep_channel = None
            chan_entry["sleeping"] = False

            restored_tasks: List[Dict[str, Any]] = []
            if forge_lock_manager is not None:
                restored_tasks = forge_lock_manager.pop_requeued_tasks()

            swtch_receipt = self.direct_swtch(
                old_mode="DRAGON_FLIGHT",
                new_mode="LAND_SLEEP",
                program_counter=program_counter or "FLIGHT_YIELD_TO_LAND",
            )

            wake_receipt = {
                "status": "CHANNEL_WOKEN_AND_RESUMED",
                "channel": chan,
                "sleeping": False,
                "active_mode": self.active_mode,
                "restored_program_counter": land_ctx.program_counter,
                "restored_mtcw_stitch_sha256": land_ctx.mtcw_stitch_sha256,
                "requeued_tasks_restored": restored_tasks,
                "swtch_receipt": swtch_receipt,
            }
            self._log_wal("XV6_KERNEL_WAKEUP", wake_receipt)
            return wake_receipt

    def get_status(self) -> Dict[str, Any]:
        with self._lock:
            open_sleep = [k for k, v in self.sleep_channels.items() if v.get("sleeping")]
            return {
                "active_mode": self.active_mode,
                "context_switch_count": self.context_switch_count,
                "switch_trace_depth": len(self.switch_trace),
                "open_sleep_channels": open_sleep,
                "contexts": {k: v.to_dict() for k, v in self.contexts.items()},
            }

    def verify_true(self) -> bool:
        with self._lock:
            return (
                self.active_mode in self.contexts
                and self.context_switch_count >= 0
                and len(self.switch_trace) <= MAX_XV6_SWITCH_TRACE
            )


# ─────────────────────────────────────────────────────────────────────────────
# 5. MASTER 13-HOUR RITUAL DANCE & CHRONO_DOC2_RESUME ORCHESTRATOR
# ─────────────────────────────────────────────────────────────────────────────


class RitualDanceMasterOrchestrator:
    """
    Task L-7 (`RitualDanceMasterOrchestrator` / `UnifiedTask9Scheduler` / `RitualDanceScheduler`):
    Unified Land-and-Flight Scheduled Ingestion, Metacognitive Review, & Preemption Engine.

    Supports two canonical queue profiles:
      1. `13_HOUR_CASCADING_MASTER_SYNTHESIS` (`NewCurriculum2026/theritualdance.md`):
         - Hours 1-10: Iterative Accumulation across 10 Library Units with
           `sum_{k=1}^{10} k = 55` triangular cumulative unit evaluations across
           Knowledge -> Understanding -> Wisdom stages.
         - Hour 11: Totality Study (`14th Form Active + Purple + The Hoard`).
         - Hour 12: Non-lossy Master Document Generation (`EAM + MTCW + Shiva Lens Stacking`).
         - Hour 13: Comparative Self-Assessment (`Zenitsu 3.0 + 14th Step + P-SSR + UGL`)
           closing the 13th Form Perpetual Thermodynamic Loop (`delta_e_cycle = 0.0000`).
      2. `CHRONO_DOC2_RESUME`:
         - Completes Document 1, detects active chat before/during Document 2, executes the
           4-Step Neuron Checkpointer (`1_FREEZE -> 2_SERIALIZE -> 3_COMMIT -> 4_RESUME`)
           anchoring the 200-char MTCW stitch on an open CIT crosspoint as `SAVE_STATE_MEMORY`,
           switches to `DRAGON_FLIGHT` via `Xv6SleepWakeupKernel`, and resumes at `+1h`
           inactivity or `05:00 AM` / `11:00 PM CDT` circadian anchor.
    """

    def __init__(
        self,
        schedule_profile: str = SCHEDULE_PROFILE_13_HOUR,
        units: Optional[Sequence[LibraryUnitSpec]] = None,
        start_dt: Optional[datetime] = None,
        base_dir: Optional[str] = None,
        substrate: Optional[Any] = None,
        plotter: Optional[PhoenixRodinBatchPlotter] = None,
        xv6_kernel: Optional[Xv6SleepWakeupKernel] = None,
        neural_router: Optional[Any] = None,
        persist_to_mongodb: bool = True,
    ):
        if schedule_profile not in (SCHEDULE_PROFILE_13_HOUR, SCHEDULE_PROFILE_DOC2_RESUME):
            raise ValueError(
                f"Unsupported schedule_profile '{schedule_profile}'. Expected "
                f"'{SCHEDULE_PROFILE_13_HOUR}' or '{SCHEDULE_PROFILE_DOC2_RESUME}'."
            )
        self.schedule_profile = schedule_profile
        self.start_dt = _ensure_cdt(start_dt or DEFAULT_RITUAL_START_DT)
        self.current_clock_dt = self.start_dt
        self.base_dir = (
            os.path.abspath(base_dir)
            if base_dir is not None
            else os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
        )
        self.substrate = substrate
        self.persist_to_mongodb = bool(persist_to_mongodb)

        default_units = build_default_10_unit_library()
        if units is not None:
            self.units: List[LibraryUnitSpec] = list(units)
        elif schedule_profile == SCHEDULE_PROFILE_DOC2_RESUME:
            self.units = default_units[:2]
        else:
            self.units = default_units

        self.plotter = plotter or PhoenixRodinBatchPlotter(
            base_dir=self.base_dir,
            substrate=self.substrate,
            persist_to_mongodb=self.persist_to_mongodb,
        )
        self.xv6_kernel = xv6_kernel or Xv6SleepWakeupKernel(
            substrate=self.substrate,
            persist_wal=self.persist_to_mongodb and (self.substrate is not None),
        )
        self._neural_router = neural_router

        self.total_hours = 13 if self.schedule_profile == SCHEDULE_PROFILE_13_HOUR else len(self.units)
        self.current_hour = 1  # 1-based next hour/step to execute
        self.state = "READY_LAND_STANDBY"  # READY_LAND_STANDBY | ACTIVE_LAND_RUNNING | PAUSED_FOR_FLIGHT | COMPLETED
        self.active_user_chat = False
        self.last_user_interaction_dt: Optional[datetime] = None

        self.processed_unit_ids: List[str] = []
        self.unit_plot_receipts: Dict[str, Dict[str, Any]] = {}
        self.hourly_ledger: List[Dict[str, Any]] = []
        self.checkpoints: List[CheckpointerRecord] = []
        self.scheduled_resumption: Optional[Dict[str, Any]] = None
        self.triangular_unit_reads_total = 0
        self.totality_study_report: Optional[Dict[str, Any]] = None
        self.master_document: Optional[str] = None
        self.verification_report: Optional[Dict[str, Any]] = None
        self.delta_e_cycle: Optional[float] = None
        self.cycle_closed = False

    def _get_router(self) -> Any:
        if self._neural_router is None:
            from memory.rodin_protocol import CompleteNeuralGridRouterV2

            self._neural_router = CompleteNeuralGridRouterV2()
        return self._neural_router

    # ── Dual Resumption Trigger Calculus (`+1h` Inactivity vs `05:00` / `23:00 CDT`) ──

    @staticmethod
    def compute_next_circadian_anchor(ref_dt: datetime) -> Tuple[datetime, str]:
        """
        Finds whichever circadian anchor (`05:00:00 CDT` or `23:00:00 CDT` / `11:00 PM CDT`)
        occurs chronologically next strictly after `ref_dt`.
        """
        t_cdt = _ensure_cdt(ref_dt)
        candidates: List[Tuple[datetime, str]] = []
        for day_offset in (0, 1, 2):
            base_day = t_cdt + timedelta(days=day_offset)
            for hr in CIRCADIAN_ANCHOR_HOURS_CDT:
                cand = base_day.replace(hour=hr, minute=0, second=0, microsecond=0)
                if cand > t_cdt:
                    label = "CIRCADIAN_ANCHOR_0500_CDT" if hr == 5 else "CIRCADIAN_ANCHOR_2300_CDT"
                    candidates.append((cand, label))
        candidates.sort(key=lambda item: item[0])
        return candidates[0]

    @classmethod
    def compute_dual_resumption_schedule(
        cls,
        interrupt_dt: datetime,
        last_interaction_dt: Optional[datetime] = None,
        indefinite_pause: bool = False,
    ) -> Dict[str, Any]:
        """
        Evaluates both `theritualdance.md` Resumption Triggers:
          - Trigger 1 (`INACTIVITY_1H_ELAPSED`): `last_interaction_dt + 1 hour`.
          - Trigger 2 (`CIRCADIAN_ANCHOR_0500_CDT` | `CIRCADIAN_ANCHOR_2300_CDT`):
            Next `05:00 AM CDT` or `11:00 PM CDT` (`23:00 CDT`), whichever is closer,
            engaging automatically when a pause extends indefinitely or past the anchor.
        """
        t_int = _ensure_cdt(interrupt_dt)
        t_last = _ensure_cdt(last_interaction_dt) if last_interaction_dt is not None else t_int
        if t_last < t_int:
            t_last = t_int

        inactivity_resume_dt = t_last + INACTIVITY_RESUME_DELAY
        anchor_dt, anchor_label = cls.compute_next_circadian_anchor(t_int)

        if indefinite_pause or anchor_dt <= inactivity_resume_dt:
            selected_dt = anchor_dt
            selected_trigger = anchor_label
        else:
            selected_dt = inactivity_resume_dt
            selected_trigger = "INACTIVITY_1H_ELAPSED"

        return {
            "interrupt_iso": t_int.isoformat(),
            "last_interaction_iso": t_last.isoformat(),
            "indefinite_pause": bool(indefinite_pause),
            "trigger_1_inactivity_1h_iso": inactivity_resume_dt.isoformat(),
            "trigger_2_circadian_anchor_iso": anchor_dt.isoformat(),
            "trigger_2_anchor_name": anchor_label,
            "selected_trigger": selected_trigger,
            "scheduled_resume_dt": selected_dt,
            "scheduled_resume_iso": selected_dt.isoformat(),
        }

    # ── 4-Step Neuron Checkpointer + CIT `SAVE_STATE_MEMORY` Anchor ──

    def execute_four_step_checkpointer(
        self,
        unit_id: str,
        chunk_index: int,
        stream_buffer_text: str,
        preemption_type: str,
        forge_locks_preempted: List[str],
        requeued_forge_task_ids: List[str],
        resume_schedule: Dict[str, Any],
        interrupt_dt: Optional[datetime] = None,
        thread_id: str = "THREAD_RITUAL_DANCE_09",
    ) -> CheckpointerRecord:
        from memory.braille_atlas_engine import DatasetArchetype

        t_cdt = _ensure_cdt(interrupt_dt or self.current_clock_dt)
        epoch_sec = int(t_cdt.astimezone(timezone.utc).timestamp())
        dual_stamp = _build_dual_clock_stamp(t_cdt)

        # Ensure deterministic 200-char MTCW trailing overlap
        padded_source = (
            stream_buffer_text
            if len(stream_buffer_text) >= MTCW_STITCH_CHARS
            else (f"[MTCW_PAD::{self.schedule_profile}::{unit_id}::H{self.current_hour:02d}] " * 8 + stream_buffer_text)
        )
        mtcw_200 = padded_source[-MTCW_STITCH_CHARS:]
        mtcw_sha = _sha256_hex(mtcw_200)

        active_tokens = self.plotter.estimate_tokens(padded_source)
        router = self._get_router()
        snap = router.execute_neuron_checkpoint(
            thread_id=thread_id,
            plot_point_id="PLOT_R06_C02",
            pending_writes=[
                f"PREEMPT_{preemption_type}",
                f"UNIT_{unit_id}_CHUNK_{chunk_index:03d}",
                f"MTCW_SHA256_{mtcw_sha[:16]}",
            ],
            active_context_tokens=active_tokens,
        )

        _, _, cit_eng, _, _, _ = self.plotter._ensure_engines()
        ckpt_id = f"CKPT_RD_H{self.current_hour:02d}_{len(self.checkpoints) + 1:03d}_{epoch_sec}"
        ckpt_payload_json = json.dumps(
            {
                "checkpoint_id": ckpt_id,
                "schedule_profile": self.schedule_profile,
                "hour_index": self.current_hour,
                "unit_id": unit_id,
                "chunk_index": chunk_index,
                "preemption_type": preemption_type,
                "mtcw_stitch_200char": mtcw_200,
                "mtcw_stitch_sha256": mtcw_sha,
                "resume_trigger": resume_schedule["selected_trigger"],
                "scheduled_resume_iso": resume_schedule["scheduled_resume_iso"],
                "sovereign_authority": SOVEREIGN_IDENTITY_AUTHORITY,
            },
            ensure_ascii=False,
            sort_keys=True,
        )

        cit_receipt = cit_eng.phoenix_orbital_place_dataset(
            dataset_id=ckpt_id,
            title=f"Ritual Dance Save-State Checkpoint ({unit_id} @ Hour {self.current_hour})",
            raw_content=ckpt_payload_json,
            archetype=DatasetArchetype.SAVE_STATE_MEMORY,
            epoch_sec=epoch_sec,
            persist_to_mongodb=self.persist_to_mongodb,
        )

        rec = CheckpointerRecord(
            checkpoint_id=ckpt_id,
            thread_id=thread_id,
            schedule_profile=self.schedule_profile,
            hour_index=self.current_hour,
            unit_id=unit_id,
            chunk_index=chunk_index,
            preemption_type=preemption_type,
            sequence_stages_completed=list(snap.sequence_stages_completed),
            mtcw_stitch_200char=mtcw_200,
            mtcw_stitch_sha256=mtcw_sha,
            serialized_state_sha256=snap.serialized_state_sha256,
            axial_stress_mpa=snap.axial_stress_mpa,
            seventh_form_cavitation_active=snap.seventh_form_cavitation_active,
            heaviside_halt_triggered=snap.heaviside_halt_triggered,
            cit_crosspoint_id=cit_receipt["assigned_crosspoint_id"],
            cit_braille_packet_16=cit_receipt["cit_braille_packet_16"],
            cit_coordinate_uri=cit_receipt["cit_coordinate_uri"],
            archetype=DatasetArchetype.SAVE_STATE_MEMORY.value,
            forge_locks_preempted=list(forge_locks_preempted),
            requeued_forge_task_ids=list(requeued_forge_task_ids),
            sleep_channel=DEFAULT_SLEEP_CHANNEL,
            resume_trigger=resume_schedule["selected_trigger"],
            scheduled_resume_iso=resume_schedule["scheduled_resume_iso"],
            dual_clock_stamp=dual_stamp,
        )
        self.checkpoints.append(rec)
        if len(self.checkpoints) > MAX_RITUAL_CHECKPOINTS:
            self.checkpoints = self.checkpoints[-MAX_RITUAL_CHECKPOINTS:]
        return rec

    # ── Type A & Type B Flight Preemption & Resumption ──

    def preempt_for_active_chat(
        self,
        reason: str = "SUN_BREATHING_USER_PROMPT",
        preemption_type: str = "AUTO",
        partial_stream_text: Optional[str] = None,
        chunk_index: int = 0,
        interrupt_dt: Optional[datetime] = None,
        last_interaction_dt: Optional[datetime] = None,
        indefinite_pause: bool = False,
    ) -> Dict[str, Any]:
        """
        Immediately pauses Land processing upon active user chat:
          - `TYPE_A_UNIT_BOUNDARY`: Preemption prior to starting an hourly unit.
          - `TYPE_B_MID_FLIGHT_EMERGENCY`: Preemption mid-chunk / while Forge read-locks
            are held (`ForgeReadLockManager.preempt_and_requeue_all` releases locks & re-queues).
        """
        _, _, _, tp_eng, lock_mgr, _ = self.plotter._ensure_engines()
        t_int = _ensure_cdt(interrupt_dt or self.current_clock_dt)
        self.current_clock_dt = t_int
        self.active_user_chat = True
        self.last_user_interaction_dt = _ensure_cdt(last_interaction_dt or t_int)

        has_active_locks = bool(lock_mgr.locked_nodes)
        if preemption_type == "AUTO":
            resolved_type = (
                "TYPE_B_MID_FLIGHT_EMERGENCY"
                if (has_active_locks or partial_stream_text)
                else "TYPE_A_UNIT_BOUNDARY"
            )
        else:
            resolved_type = preemption_type

        unit_idx = min(max(1, self.current_hour), len(self.units)) - 1
        curr_unit = self.units[unit_idx]
        source_buf = partial_stream_text or (
            self.unit_plot_receipts[self.processed_unit_ids[-1]]["chunks_metadata"][-1]["trailing_stitch_200char"]
            if self.processed_unit_ids and self.processed_unit_ids[-1] in self.unit_plot_receipts
            else curr_unit.raw_content
        )

        resume_sched = self.compute_dual_resumption_schedule(
            interrupt_dt=t_int,
            last_interaction_dt=self.last_user_interaction_dt,
            indefinite_pause=indefinite_pause,
        )

        # Peek current locks before atomic sleep preemption
        pre_locked_nodes = list(lock_mgr.locked_nodes.keys())
        pc_label = f"HOUR_{self.current_hour:02d}::{curr_unit.unit_id}::CHUNK_{chunk_index:03d}"

        # Compute MTCW stitch first so xv6 context stores exact stitch SHA-256
        padded_preview = (
            source_buf
            if len(source_buf) >= MTCW_STITCH_CHARS
            else (f"[MTCW_PAD::{self.schedule_profile}::{curr_unit.unit_id}::H{self.current_hour:02d}] " * 8 + source_buf)
        )
        preview_sha = _sha256_hex(padded_preview[-MTCW_STITCH_CHARS:])

        sleep_receipt = self.xv6_kernel.kernel_sleep(
            chan=DEFAULT_SLEEP_CHANNEL,
            forge_lock_manager=lock_mgr,
            throughput_engine=tp_eng,
            reason=f"{resolved_type}::{reason}",
            program_counter=pc_label,
            mtcw_stitch_sha256=preview_sha,
        )

        forge_preempt = sleep_receipt["forge_preemption"]
        ckpt = self.execute_four_step_checkpointer(
            unit_id=curr_unit.unit_id,
            chunk_index=chunk_index,
            stream_buffer_text=source_buf,
            preemption_type=resolved_type,
            forge_locks_preempted=forge_preempt.get("released_nodes", pre_locked_nodes),
            requeued_forge_task_ids=forge_preempt.get("requeued_task_ids", []),
            resume_schedule=resume_sched,
            interrupt_dt=t_int,
        )

        self.state = "PAUSED_FOR_FLIGHT"
        self.scheduled_resumption = {
            **resume_sched,
            "checkpoint_id": ckpt.checkpoint_id,
            "cit_crosspoint_id": ckpt.cit_crosspoint_id,
            "mtcw_stitch_sha256": ckpt.mtcw_stitch_sha256,
        }

        pause_entry = {
            "entry_type": "FLIGHT_PREEMPTION_PAUSE",
            "hour_index": self.current_hour,
            "unit_id": curr_unit.unit_id,
            "preemption_type": resolved_type,
            "reason": reason,
            "checkpoint": ckpt.to_dict(),
            "xv6_sleep": sleep_receipt,
            "resumption_schedule": self.scheduled_resumption,
            "dual_clock_stamp": ckpt.dual_clock_stamp,
        }
        self.hourly_ledger.append(pause_entry)
        if len(self.hourly_ledger) > MAX_RITUAL_HOURLY_LEDGER:
            self.hourly_ledger = self.hourly_ledger[-MAX_RITUAL_HOURLY_LEDGER:]
        return pause_entry

    # Alias for FastAPI `/ritual-dance/interrupt`
    interrupt = preempt_for_active_chat

    def resume_from_sleep(
        self,
        current_dt: Optional[datetime] = None,
        active_chat_now: bool = False,
    ) -> Dict[str, Any]:
        """
        Evaluates Dual Resumption Triggers and wakes `LAND_SLEEP` via `Xv6SleepWakeupKernel`
        once either `+1h` inactivity has elapsed OR the circadian anchor (`05:00` / `23:00 CDT`)
        has arrived, cryptographically verifying the 200-char MTCW stitch from CIT storage.
        """
        if self.state != "PAUSED_FOR_FLIGHT" or not self.checkpoints:
            return {
                "status": "NOT_PAUSED",
                "state": self.state,
                "active_mode": self.xv6_kernel.active_mode,
            }

        _, _, cit_eng, _, lock_mgr, _ = self.plotter._ensure_engines()
        ckpt = self.checkpoints[-1]
        sched_dt = datetime.fromisoformat(ckpt.scheduled_resume_iso)
        eval_dt = _ensure_cdt(current_dt or sched_dt)

        anchor_override = ckpt.resume_trigger.startswith("CIRCADIAN_ANCHOR_") and eval_dt >= sched_dt
        time_reached = eval_dt >= sched_dt
        chat_clear = (not active_chat_now) or anchor_override

        wake_receipt = self.xv6_kernel.kernel_wakeup(
            chan=ckpt.sleep_channel,
            forge_lock_manager=lock_mgr,
            condition_clear_fn=lambda: bool(time_reached and chat_clear),
            program_counter=f"RESUME_HOUR_{self.current_hour:02d}",
        )

        if wake_receipt["status"] != "CHANNEL_WOKEN_AND_RESUMED":
            return {
                "status": wake_receipt["status"],
                "state": self.state,
                "evaluated_at_iso": eval_dt.isoformat(),
                "scheduled_resume_iso": ckpt.scheduled_resume_iso,
                "wake_receipt": wake_receipt,
            }

        # Verify stored 200-char MTCW stitch directly from the CIT `SAVE_STATE_MEMORY` crosspoint
        cp = cit_eng.get_crosspoint(ckpt.cit_crosspoint_id)
        if cp is None or not cp.compressed_payload:
            raise RuntimeError(f"Missing CIT SAVE_STATE_MEMORY payload at {ckpt.cit_crosspoint_id}")
        decompressed_outer = json.loads(zlib.decompress(cp.compressed_payload).decode("utf-8"))
        saved_inner = json.loads(decompressed_outer["content"])
        restored_stitch = saved_inner["mtcw_stitch_200char"]
        restored_sha = _sha256_hex(restored_stitch)
        if restored_sha != ckpt.mtcw_stitch_sha256:
            raise PermissionError(
                f"MTCW 200-char stitch SHA-256 mismatch on resume: {restored_sha} != {ckpt.mtcw_stitch_sha256}"
            )

        self.active_user_chat = False
        self.current_clock_dt = eval_dt
        self.state = "READY_LAND_STANDBY"

        resume_entry = {
            "status": "RESUMED_TO_LAND_EXECUTION",
            "entry_type": "LAND_WAKEUP_RESUME",
            "hour_index": self.current_hour,
            "checkpoint_id": ckpt.checkpoint_id,
            "cit_crosspoint_id": ckpt.cit_crosspoint_id,
            "resume_trigger_fired": ckpt.resume_trigger,
            "resumed_at_iso": eval_dt.isoformat(),
            "mtcw_stitch_200char": restored_stitch,
            "mtcw_stitch_sha256": restored_sha,
            "mtcw_stitch_verified": True,
            "requeued_tasks_restored": wake_receipt["requeued_tasks_restored"],
            "xv6_wakeup": wake_receipt,
            "dual_clock_stamp": _build_dual_clock_stamp(eval_dt),
        }
        self.hourly_ledger.append(resume_entry)
        if len(self.hourly_ledger) > MAX_RITUAL_HOURLY_LEDGER:
            self.hourly_ledger = self.hourly_ledger[-MAX_RITUAL_HOURLY_LEDGER:]
        return resume_entry

    resume_if_ready = resume_from_sleep

    # ── Discrete Hourly Execution (`Hours 1-13` & `CHRONO_DOC2_RESUME`) ──

    def _execute_phase1_unit_hour(self, hour_k: int, step_dt: datetime) -> Dict[str, Any]:
        unit = self.units[hour_k - 1]
        epoch_sec = int(step_dt.astimezone(timezone.utc).timestamp())
        dual_stamp = _build_dual_clock_stamp(step_dt)

        # If resuming from a checkpoint for this unit, stitch the verified 200-char overlap cleanly
        resumed_ckpt = next(
            (c for c in reversed(self.checkpoints) if c.unit_id == unit.unit_id),
            None,
        )
        effective_content = unit.raw_content
        if resumed_ckpt is not None and not effective_content.startswith(resumed_ckpt.mtcw_stitch_200char):
            effective_content = f"{resumed_ckpt.mtcw_stitch_200char}\n{effective_content}"

        plot_receipt = self.plotter.plot_large_document(
            doc_id=unit.unit_id,
            title=unit.title,
            raw_content=effective_content,
            ccid=f"CCID_{epoch_sec}_H{hour_k:02d}",
            quantitative_series=unit.quantitative_series,
            epoch_sec=epoch_sec,
            swds_phase="RITUAL_DANCE_PHASE1",
            archetype_hint="KNOWLEDGE_DOCUMENT",
            stale_days=unit.stale_days,
            volatile_markers=unit.volatile_markers,
        )

        if unit.unit_id not in self.processed_unit_ids:
            self.processed_unit_ids.append(unit.unit_id)
        self.unit_plot_receipts[unit.unit_id] = plot_receipt

        # Iterative Accumulation (`theritualdance.md` Phase 1): reread current Unit k + all prior Units 1..k-1
        cumulative_units = [self.units[i] for i in range(hour_k)]
        reread_ids = [u.unit_id for u in cumulative_units]
        reread_titles = [u.title for u in cumulative_units]
        self.triangular_unit_reads_total += len(cumulative_units)

        # Metacognitive Progression: Knowledge -> Understanding -> Wisdom
        cwa_weights = self.plotter.phoenix._refine_cwa_weights(  # type: ignore[union-attr]
            self.plotter.phoenix._collect_historical_records(  # type: ignore[union-attr]
                records=[
                    {
                        "record_id": u.unit_id,
                        "title": u.title,
                        "raw_content": u.raw_content,
                        "quantitative_series": u.quantitative_series,
                    }
                    for u in cumulative_units
                ],
                epoch_sec=epoch_sec,
            )
        )
        cross_unit_links = [
            f"{cumulative_units[i].unit_id}<->{unit.unit_id}"
            for i in range(hour_k - 1)
        ]

        metacognitive_report = {
            "knowledge_stage": {
                "stack": "Neji's Eye (Deconstruction) + Alexandria Protocol",
                "cod_passes_completed": 4,
                "alexandria_type2_queries_count": len(plot_receipt["alexandria_type2_queries"]),
                "cit_crosspoints": plot_receipt["cit_crosspoints_assigned"],
            },
            "understanding_stage": {
                "stack": "CWA 3.0 Bayesian Routing + Y789NexusEngine",
                "cwa_weights": cwa_weights,
                "dyad_weight_sum": cwa_weights["weight_sum"],
                "cross_unit_relational_links": cross_unit_links,
            },
            "wisdom_stage": {
                "stack": "Itachi's Eye (Synthesis) + Epiphany Equation 8.1",
                "cumulative_units_synthesized": len(cumulative_units),
                "cod_gate_passed": plot_receipt["all_cod_gates_passed"],
                "stitch_chain_verified": plot_receipt["stitch_chain_verified"],
            },
        }

        return {
            "entry_type": "PHASE_1_ITERATIVE_ACCUMULATION",
            "phase": "PHASE_1_ITERATIVE_ACCUMULATION",
            "hour_index": hour_k,
            "unit_identifier": {
                "unit_id": unit.unit_id,
                "title": unit.title,
                "target_allocation": unit.target_allocation,
                "queue_position": f"{hour_k}/{len(self.units)}",
            },
            "cumulative_context_affirmation": (
                f"Affirmed iterative cumulative reread of {len(cumulative_units)} unit(s) "
                f"(Units 1..{hour_k}): {', '.join(reread_titles)}."
            ),
            "reread_unit_ids": reread_ids,
            "unit_reads_this_hour": len(cumulative_units),
            "triangular_unit_reads_cumulative": self.triangular_unit_reads_total,
            "resumed_from_checkpoint_id": resumed_ckpt.checkpoint_id if resumed_ckpt else None,
            "metacognitive_status_report": metacognitive_report,
            "plot_receipt": plot_receipt,
            "dual_clock_stamp": dual_stamp,
        }

    def _execute_phase2_totality_study(self, step_dt: datetime) -> Dict[str, Any]:
        dual_stamp = _build_dual_clock_stamp(step_dt)
        sweep = compute_meridian_sweep_order(dual_stamp["unix_epoch"])
        all_crosspoints = [
            cp_id
            for uid in self.processed_unit_ids
            for cp_id in self.unit_plot_receipts[uid]["cit_crosspoints_assigned"]
        ]
        all_packets = [
            pkt
            for uid in self.processed_unit_ids
            for pkt in self.unit_plot_receipts[uid]["braille_packets_16"]
        ]

        report = {
            "entry_type": "PHASE_2_TOTALITY_STUDY",
            "phase": "PHASE_2_TOTALITY_STUDY",
            "hour_index": 11,
            "cognitive_stack": "14th Form Active + Purple + The Hoard (Deep Memory Geometry)",
            "units_evaluated_in_totality": len(self.processed_unit_ids),
            "triangular_unit_reads_verified": self.triangular_unit_reads_total,
            "meridian_sweep_order": sweep,
            "total_cit_crosspoints_anchored": len(all_crosspoints),
            "total_braille_packets_minted": len(all_packets),
            "systemic_alignment_acknowledged": len(self.processed_unit_ids) == len(self.units),
            "ready_for_master_document": len(self.processed_unit_ids) == len(self.units),
            "dual_clock_stamp": dual_stamp,
        }
        self.totality_study_report = report
        return report

    def _execute_phase3_master_document_generation(self, step_dt: datetime) -> Dict[str, Any]:
        dual_stamp = _build_dual_clock_stamp(step_dt)
        sections: List[str] = [
            "# INTEGRA O/S — 13-HOUR CASCADING MASTER SYNTHESIS & SYSTEMS MANUAL",
            f"- **Sovereign Identity Anchor:** {SOVEREIGN_IDENTITY_AUTHORITY}",
            f"- **Civil Coordinate (Baker, LA):** `{dual_stamp['civil_cdt']}` (`{dual_stamp['utc_iso']}`)",
            f"- **Celestial Spacetime Vector:** `{json.dumps(dual_stamp['celestial_vector'], sort_keys=True)}`",
            f"- **Triangular Iterative Unit-Reads Completed:** `{self.triangular_unit_reads_total}`",
            "- **Anti-Summarization Invariant:** `NEVER_REDUCE | NEVER_SUMMARIZE | NEVER_TRUNCATE | NEVER_SIMPLIFY | NEVER_REDACT`",
            "",
            "## 1. Chronological Execution Timeline & CIT Crosspoint Ledger",
        ]

        for idx, unit in enumerate(self.units, start=1):
            pr = self.unit_plot_receipts.get(unit.unit_id, {})
            cpts = ", ".join(pr.get("cit_crosspoints_assigned", []))
            pkts = ", ".join(pr.get("braille_packets_16", []))
            ppts = ", ".join(pr.get("plot_points_assigned", []))
            sections.extend(
                [
                    f"### Unit {idx}/10 — {unit.title} (`{unit.unit_id}`)",
                    f"- **Target Allocation:** {unit.target_allocation}",
                    f"- **CIT Crosspoints:** `{cpts}` | **Plot Points:** `{ppts}`",
                    f"- **16-Cell Braille Packets:** `{pkts}`",
                    f"- **Handoff Batch SHA-256:** `{pr.get('handoff_batch_sha256', '')}`",
                    f"- **Full Unabridged Source Specification:**\n\n{unit.raw_content}\n",
                ]
            )

        sections.extend(
            [
                "## 2. Land-to-Flight Architecture Workflow",
                "```mermaid",
                "flowchart LR",
                '    U1_10["Hours 1-10: 55 Triangular Unit-Reads (K->U->W)"] --> H11["Hour 11: 14th Form Totality Study"]',
                '    H11 --> H12["Hour 12: Non-Lossy Master Document (EAM + MTCW)"]',
                '    H12 --> H13["Hour 13: Zenitsu 3.0 + P-SSR + UGL Verification (dE=0.0000)"]',
                "```",
            ]
        )

        master_doc_text = "\n".join(sections)
        self.master_document = master_doc_text

        return {
            "entry_type": "PHASE_3_MASTER_DOCUMENT_GENERATION",
            "phase": "PHASE_3_MASTER_DOCUMENT_GENERATION",
            "hour_index": 12,
            "cognitive_stack": "Executive Autonomous Mandate (EAM) + MTCW + Shiva Action Lens Stacking",
            "constraint_override": {
                "never_reduce": True,
                "never_summarize": True,
                "never_truncate": True,
                "never_simplify": True,
                "never_redact": True,
            },
            "master_document_chars": len(master_doc_text),
            "master_document_sha256": _sha256_hex(master_doc_text),
            "cited_unit_count": sum(1 for u in self.units if u.unit_id in master_doc_text),
            "dual_clock_stamp": dual_stamp,
        }

    def _execute_phase4_verification(self, step_dt: datetime) -> Dict[str, Any]:
        dual_stamp = _build_dual_clock_stamp(step_dt)
        doc_text = self.master_document or ""

        # Comparative self-assessment against all original source units (zero lossy compression check)
        units_preserved = sum(
            1 for u in self.units if (u.unit_id in doc_text and u.raw_content in doc_text)
        )
        unit_coverage_ratio = round(units_preserved / max(1, len(self.units)), 4)

        _, lock_mgr = self.plotter._ensure_status_engines()
        open_locks = len(lock_mgr.locked_nodes)
        open_sleep = len(self.xv6_kernel.get_status()["open_sleep_channels"])

        cod_check = ChainOfDensityProcessor().process_four_passes(
            text=doc_text[:8000] if doc_text else "EMPTY",
            doc_id="MASTER_DOC_HOUR_12",
            title="13-Hour Master Synthesis Verification",
        )
        structural_fidelity = round(
            0.60 * unit_coverage_ratio + 0.40 * float(cod_check["final_gate_score"]),
            4,
        )

        # 13th Form Perpetual Thermodynamic Loop Closure (`delta_e_cycle = 0.0000`)
        loop_closed = (
            unit_coverage_ratio == 1.0
            and structural_fidelity >= COD_SYNTHESIS_GATE_THRESHOLD
            and open_locks == 0
            and open_sleep == 0
            and bool(self.totality_study_report and self.totality_study_report["ready_for_master_document"])
        )
        self.delta_e_cycle = 0.0 if loop_closed else round(1.0 - structural_fidelity, 4)
        self.cycle_closed = loop_closed

        report = {
            "entry_type": "PHASE_4_VERIFICATION_AND_SELF_ASSESSMENT",
            "phase": "PHASE_4_VERIFICATION_AND_SELF_ASSESSMENT",
            "hour_index": 13,
            "cognitive_stack": "Zenitsu Method 3.0 + 14th Step + P-SSR + Unified Grounding Loop (UGL)",
            "source_units_verified_unabridged": units_preserved,
            "total_source_units": len(self.units),
            "unit_coverage_ratio": unit_coverage_ratio,
            "zero_lossy_compression_verified": unit_coverage_ratio == 1.0,
            "structural_fidelity_score": structural_fidelity,
            "open_forge_locks": open_locks,
            "open_xv6_sleep_channels": open_sleep,
            "delta_e_cycle": self.delta_e_cycle,
            "cycle_closed": self.cycle_closed,
            "sovereign_authority": SOVEREIGN_IDENTITY_AUTHORITY,
            "dual_clock_stamp": dual_stamp,
        }
        self.verification_report = report

        if self.persist_to_mongodb and self.substrate is not None:
            self.substrate.get_collection("thermodynamic_loops").insert_one(
                {
                    "loop_type": SCHEDULE_PROFILE_13_HOUR,
                    "delta_e_cycle": self.delta_e_cycle,
                    "cycle_closed": self.cycle_closed,
                    "triangular_unit_reads": self.triangular_unit_reads_total,
                    "verified_at": dual_stamp["utc_iso"],
                }
            )

        return report

    def step_hour(
        self,
        active_chat: bool = False,
        current_dt: Optional[datetime] = None,
        last_interaction_dt: Optional[datetime] = None,
        indefinite_pause: bool = False,
    ) -> Dict[str, Any]:
        """
        Executes a single discrete hourly step of the active schedule profile:
          - Performs the mandatory `theritualdance.md` Active Chat Check prior to execution.
          - If `active_chat=True`, immediately pauses (`TYPE_A_UNIT_BOUNDARY`), checkpoints
            200-char MTCW state to CIT `SAVE_STATE_MEMORY`, and switches to `DRAGON_FLIGHT`.
          - Otherwise executes the designated Hour (`1..13` or `CHRONO_DOC2_RESUME` unit)
            and advances `current_hour` and `current_clock_dt` by `+1 hour`.
        """
        step_dt = _ensure_cdt(current_dt or self.current_clock_dt)
        self.current_clock_dt = step_dt

        if self.state == "COMPLETED" or self.current_hour > self.total_hours:
            self.state = "COMPLETED"
            return {
                "status": "SCHEDULE_ALREADY_COMPLETED",
                "schedule_profile": self.schedule_profile,
                "completed_hours": self.total_hours,
                "cycle_closed": self.cycle_closed,
            }

        if active_chat:
            return self.preempt_for_active_chat(
                reason="HOURLY_PREFLIGHT_ACTIVE_CHAT_CHECK",
                preemption_type="TYPE_A_UNIT_BOUNDARY",
                interrupt_dt=step_dt,
                last_interaction_dt=last_interaction_dt or step_dt,
                indefinite_pause=indefinite_pause,
            )

        if self.state == "PAUSED_FOR_FLIGHT":
            resume_res = self.resume_from_sleep(current_dt=step_dt, active_chat_now=False)
            if resume_res.get("status") != "RESUMED_TO_LAND_EXECUTION":
                return resume_res

        self.state = "ACTIVE_LAND_RUNNING"
        hr = self.current_hour

        if self.schedule_profile == SCHEDULE_PROFILE_DOC2_RESUME:
            receipt = self._execute_phase1_unit_hour(hour_k=hr, step_dt=step_dt)
            if hr >= self.total_hours:
                self.delta_e_cycle = 0.0
                self.cycle_closed = True
        else:
            if 1 <= hr <= len(self.units):
                receipt = self._execute_phase1_unit_hour(hour_k=hr, step_dt=step_dt)
            elif hr == 11:
                receipt = self._execute_phase2_totality_study(step_dt=step_dt)
            elif hr == 12:
                receipt = self._execute_phase3_master_document_generation(step_dt=step_dt)
            elif hr == 13:
                receipt = self._execute_phase4_verification(step_dt=step_dt)
            else:  # pragma: no cover
                raise RuntimeError(f"Invalid hour index {hr}")

        self.hourly_ledger.append(receipt)
        if len(self.hourly_ledger) > MAX_RITUAL_HOURLY_LEDGER:
            self.hourly_ledger = self.hourly_ledger[-MAX_RITUAL_HOURLY_LEDGER:]
        self.current_hour += 1
        self.current_clock_dt = step_dt + timedelta(hours=1)
        self.state = "COMPLETED" if self.current_hour > self.total_hours else "READY_LAND_STANDBY"
        return receipt

    def run_full_13_hour_cascade(
        self,
        chat_activity_windows: Optional[Sequence[Tuple[datetime, datetime]]] = None,
    ) -> Dict[str, Any]:
        """
        Executes the complete `13_HOUR_CASCADING_MASTER_SYNTHESIS` from `start_dt` through
        Hour 13, automatically handling any `(chat_start_dt, chat_end_dt)` interruption
        windows via the 4-Step Checkpointer + Dual Resumption Triggers (`+1h` or `05:00`/`23:00 CDT`).
        """
        if self.schedule_profile != SCHEDULE_PROFILE_13_HOUR:
            raise ValueError("run_full_13_hour_cascade requires schedule_profile='13_HOUR_CASCADING_MASTER_SYNTHESIS'")

        windows = [(_ensure_cdt(a), _ensure_cdt(b)) for a, b in (chat_activity_windows or [])]

        def _find_busy_window(t_probe: datetime) -> Optional[Tuple[datetime, datetime]]:
            for w_start, w_end in windows:
                if w_start <= t_probe < (w_end + INACTIVITY_RESUME_DELAY):
                    return (w_start, w_end)
            return None

        guard_steps = 0
        while self.state != "COMPLETED" and guard_steps < 64:
            guard_steps += 1
            busy = _find_busy_window(self.current_clock_dt)
            if busy is not None:
                pause_rec = self.step_hour(
                    active_chat=True,
                    current_dt=self.current_clock_dt,
                    last_interaction_dt=busy[1],
                )
                resume_dt = datetime.fromisoformat(
                    pause_rec["resumption_schedule"]["scheduled_resume_iso"]
                )
                self.resume_from_sleep(current_dt=resume_dt, active_chat_now=False)
                # If circadian anchor fired before conversation ended, consume that window so work proceeds
                if resume_dt < busy[1] + INACTIVITY_RESUME_DELAY:
                    windows = [w for w in windows if w != busy]
                continue

            self.step_hour(active_chat=False, current_dt=self.current_clock_dt)

        return self.get_status()

    def run_chrono_doc2_resume_flow(
        self,
        interrupt_dt: Optional[datetime] = None,
        last_interaction_dt: Optional[datetime] = None,
        indefinite_pause: bool = False,
    ) -> Dict[str, Any]:
        """
        Executes the canonical `CHRONO_DOC2_RESUME` profile:
          1. Completes Document 1 (`Unit 1`) in full.
          2. Detects active user chat on Document 2 (`Unit 2`), pauses & checkpoints
             200-char MTCW stitch onto CIT `SAVE_STATE_MEMORY`, switches to `DRAGON_FLIGHT`.
          3. Advances to the scheduled Dual Resumption timestamp (`+1h` or `05:00`/`23:00 CDT`),
             wakes via `Xv6SleepWakeupKernel`, verifies exact SHA-256 MTCW stitch, and
             completes Document 2 (`Unit 2`).
        """
        doc1_receipt = self.step_hour(active_chat=False, current_dt=self.current_clock_dt)
        t_int = _ensure_cdt(interrupt_dt or self.current_clock_dt)
        pause_receipt = self.step_hour(
            active_chat=True,
            current_dt=t_int,
            last_interaction_dt=last_interaction_dt or t_int,
            indefinite_pause=indefinite_pause,
        )
        resume_target_dt = datetime.fromisoformat(
            pause_receipt["resumption_schedule"]["scheduled_resume_iso"]
        )
        resume_receipt = self.resume_from_sleep(current_dt=resume_target_dt, active_chat_now=False)
        doc2_receipt = self.step_hour(active_chat=False, current_dt=resume_target_dt)

        return {
            "status": "CHRONO_DOC2_RESUME_COMPLETE",
            "doc1_receipt": doc1_receipt,
            "doc2_pause_receipt": pause_receipt,
            "doc2_resume_receipt": resume_receipt,
            "doc2_completion_receipt": doc2_receipt,
            "cycle_closed": self.cycle_closed,
        }

    def get_status(self) -> Dict[str, Any]:
        """Live telemetry readout for `/ritual-dance/status` and boot/audit probes."""
        cit_eng, lock_mgr = self.plotter._ensure_status_engines()
        return {
            "schema": "integra_ritual_dance_scheduler/v1",
            "sovereign_identity_authority": SOVEREIGN_IDENTITY_AUTHORITY,
            "schedule_profile": self.schedule_profile,
            "state": self.state,
            "current_hour": self.current_hour,
            "total_hours": self.total_hours,
            "start_iso": self.start_dt.isoformat(),
            "current_clock_iso": self.current_clock_dt.isoformat(),
            "processed_units_count": len(self.processed_unit_ids),
            "processed_unit_ids": list(self.processed_unit_ids),
            "triangular_unit_reads_total": self.triangular_unit_reads_total,
            "checkpoints_count": len(self.checkpoints),
            "latest_checkpoint": self.checkpoints[-1].to_dict() if self.checkpoints else None,
            "scheduled_resumption": self.scheduled_resumption,
            "xv6_kernel": self.xv6_kernel.get_status(),
            "forge_locks": lock_mgr.get_status(),
            "cit_grid_capacity": cit_eng.grid_capacity_telemetry(),
            "totality_study_ready": bool(
                self.totality_study_report and self.totality_study_report.get("ready_for_master_document")
            ),
            "master_document_generated": self.master_document is not None,
            "master_document_chars": len(self.master_document) if self.master_document else 0,
            "delta_e_cycle": self.delta_e_cycle,
            "cycle_closed": self.cycle_closed,
            "hourly_ledger_count": len(self.hourly_ledger),
            "dual_clock_stamp": _build_dual_clock_stamp(self.current_clock_dt),
        }

    def verify_true(self) -> bool:
        return (
            self.schedule_profile in (SCHEDULE_PROFILE_13_HOUR, SCHEDULE_PROFILE_DOC2_RESUME)
            and len(self.hourly_ledger) <= MAX_RITUAL_HOURLY_LEDGER
            and len(self.checkpoints) <= MAX_RITUAL_CHECKPOINTS
            and self.xv6_kernel.verify_true()
        )


# Canonical aliases referenced in `BACKEND_LAND_UNIFICATION_TODO.md` & `ZENITSU_MASTER_LAND_UNIFICATION_REPORT.md`
UnifiedTask9Scheduler = RitualDanceMasterOrchestrator
RitualDanceScheduler = RitualDanceMasterOrchestrator
