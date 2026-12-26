code_text = r'''#!/usr/bin/env python3
"""
Integra O/S v8.2.2 — Totality Upgrade Reference Core
====================================================
Executable Python reference module compiling the cross-corpus v8.2.2 upgrades
across Layers 0–6 (20-document Batch 1 + Batch 2 Totality Synthesis):

1. Modality-Gated SSR-Plan + CWA 3.0 Correlated Equilibrium Router
   - Bayesian posterior P(Nexus | Prompt) + Aumann Correlated Equilibrium routing
   - O(log2 N) divide-and-conquer RRF tournament tree (k=60)
   - Non-destructive Heimdall EMA entropy & UMAP curvature TTP logging
   - Two-stage SSR-Plan (high-level plan check + SSR-Ada C == C_max fallback
     over 6–7 Socratic milestones with context-isolated M-rollout confidence
     and full-trace natural reflection; bypassed on abstract conceptual prose)
   - Dual provenance tagging (SHA-256 AST hash vs. SynthID tournament config)

2. Immutable Functional Hoard Checkpointer with VBLANK Write-Locking
   - Pure set-algebraic immutable snapshots (VDM++ FP pattern, zero aliasing)
   - DE1-SoC Tetris PPUCTRL bit-30 non-VBLANK write-blocking + 2-phase
     PPUDATA_HIGH / PPUDATA_LOW atomic commit latch
   - MRL logarithmic Funnel Retrieval (8D -> 16D -> 32D -> 64D)
   - Go-Go-Go distance-coupled shrinking refractory field (Tenuki diversity +
     Ko booking prioritization)
   - Multi-observable Bayes-factor (Delta ln Z) axiom promotion gate

3. Shapley-Nucleolus CRA Allocator & Automaton Complexity Pruner
   - Exact Shapley Value (balanced contributions + SYM/DUM/ADD verification)
   - Exact sequential-LP Nucleolus (unique lexicographic minimax-excess vector)
   - Hybrid Shapley-Nucleolus compute budgeting + non-inverted Omega_v8.2 metric
   - Osborne & Rubinstein Ch. 9 Machine Game off-path state pruner
"""

from __future__ import annotations

import hashlib
import itertools
import json
import math
import time
import zlib
from collections import Counter
from dataclasses import dataclass, field
from enum import Enum, IntFlag
from typing import Any, Callable, Dict, FrozenSet, Iterable, List, Optional, Sequence, Tuple

import numpy as np
from scipy.optimize import linprog


# =============================================================================
# SUBSYSTEM 1: MODALITY-GATED SSR-PLAN + CWA 3.0 CORRELATED ROUTER
# =============================================================================

class TaskModality(str, Enum):
    QUANTITATIVE_CODE = "Y789_QUANTITATIVE_CODE"
    BICAMERAL_HYBRID = "BICAMERAL_HYBRID"
    CONCEPTUAL_PROSE = "NEXUS_CONCEPTUAL_PROSE"


class HemisphereRoute(str, Enum):
    Y789_ANALYTICAL = "Y789"
    NEXUS_SYNTHETIC = "NEXUS"
    BICAMERAL_CORRELATED = "BICAMERAL_CORRELATED_EQUILIBRIUM"


@dataclass(frozen=True)
class ProvenanceStamp:
    scheme: str
    digest_or_config: Dict[str, Any]
    rationale: str


@dataclass(frozen=True)
class SocraticStep:
    index: int
    sub_question: str
    sub_answer: str
    reference_rollouts: Tuple[str, ...] = ()
    isolated_confidence: float = 5.0  # 0..5 scale


@dataclass(frozen=True)
class HeimdallTelemetry:
    ema_entropy_series: Tuple[float, ...]
    curvature_series: Tuple[float, ...]
    ttp_indices: Tuple[int, ...]
    max_ema_entropy: float


@dataclass(frozen=True)
class RouterDecision:
    posterior_nexus: float
    route: HemisphereRoute
    modality: TaskModality
    enable_ssr_plan: bool
    rrf_merged_candidates: Tuple[Tuple[str, float], ...]
    rrf_tree_depth: int


def divide_and_conquer_rrf(
    ranked_lists: Sequence[Sequence[str]],
    k: int = 60,
) -> Tuple[List[Tuple[str, float]], int]:
    """
    Merges multiple ranked candidate lists using Reciprocal Rank Fusion (k=60)
    via a balanced O(log2 N) divide-and-conquer reduction tree (Tetris PPU
    depth-compression pattern: N sources -> ceil(log2(N)) reduction levels).
    """
    if not ranked_lists:
        return [], 0

    def _to_score_map(ranking: Sequence[str]) -> Dict[str, float]:
        return {doc_id: 1.0 / (k + rank) for rank, doc_id in enumerate(ranking, start=1)}

    def _merge_two(a: Dict[str, float], b: Dict[str, float]) -> Dict[str, float]:
        merged = dict(a)
        for doc_id, score in b.items():
            merged[doc_id] = merged.get(doc_id, 0.0) + score
        return merged

    level: List[Dict[str, float]] = [_to_score_map(rl) for rl in ranked_lists]
    depth = 0
    while len(level) > 1:
        next_level: List[Dict[str, float]] = []
        for i in range(0, len(level), 2):
            if i + 1 < len(level):
                next_level.append(_merge_two(level[i], level[i + 1]))
            else:
                next_level.append(level[i])
        level = next_level
        depth += 1

    fused = sorted(level[0].items(), key=lambda kv: (-kv[1], kv[0]))
    return fused, max(depth, 1)


class HeimdallManifoldMonitor:
    """
    Non-destructive in-flight telemetry monitor (UMAP curvature TTPs + EMA
    Shannon entropy). Logs milestone markers without mid-trace truncation so
    full-trace SSR-Plan reflection retains complete reasoning context.
    """

    def __init__(self, ema_alpha: float = 0.3, z_threshold: float = 1.5) -> None:
        self.ema_alpha = ema_alpha
        self.z_threshold = z_threshold

    def analyze_trace(
        self,
        token_entropies: Sequence[float],
        manifold_coords: Sequence[Sequence[float]],
    ) -> HeimdallTelemetry:
        ema_vals: List[float] = []
        for idx, h in enumerate(token_entropies):
            if idx == 0:
                ema_vals.append(float(h))
            else:
                ema_vals.append(self.ema_alpha * float(h) + (1.0 - self.ema_alpha) * ema_vals[-1])

        coords = np.asarray(manifold_coords, dtype=float)
        curvatures: List[float] = []
        if len(coords) >= 3:
            velocities = np.diff(coords, axis=0)
            accelerations = np.diff(velocities, axis=0)
            curvatures = [float(np.linalg.norm(a)) for a in accelerations]
        elif len(coords) > 0:
            curvatures = [0.0]

        if len(curvatures) >= 2:
            mean_c = float(np.mean(curvatures))
            std_c = float(np.std(curvatures))
            thresh = mean_c + self.z_threshold * std_c
            ttps = tuple(i + 2 for i, c in enumerate(curvatures) if std_c > 1e-12 and c > thresh)
        else:
            ttps = ()

        return HeimdallTelemetry(
            ema_entropy_series=tuple(round(v, 5) for v in ema_vals),
            curvature_series=tuple(round(c, 5) for c in curvatures),
            ttp_indices=ttps,
            max_ema_entropy=max(ema_vals) if ema_vals else 0.0,
        )


class CWA30CorrelatedRouter:
    """
    Bayesian Cognitive Weighting Algorithm (CWA 3.0) with Aumann Correlated
    Equilibrium arbitration over Y789 (AST/formal partition) and Nexus
    (MRL/semantic partition) retrieval lists.
    """

    def __init__(
        self,
        prior_nexus: float = 0.5,
        y789_threshold: float = 0.30,
        nexus_threshold: float = 0.70,
        rrf_k: int = 60,
    ) -> None:
        self.prior_nexus = prior_nexus
        self.y789_threshold = y789_threshold
        self.nexus_threshold = nexus_threshold
        self.rrf_k = rrf_k

    def compute_posterior(self, likelihood_given_nexus: float, likelihood_given_y789: float) -> float:
        num = likelihood_given_nexus * self.prior_nexus
        den = num + likelihood_given_y789 * (1.0 - self.prior_nexus)
        if den <= 0.0:
            return 0.5
        return max(0.0, min(1.0, num / den))

    def route(
        self,
        likelihood_nexus: float,
        likelihood_y789: float,
        verifiable_quant_signal: bool,
        partition_rankings: Sequence[Sequence[str]],
    ) -> RouterDecision:
        p_nexus = self.compute_posterior(likelihood_nexus, likelihood_y789)
        fused, tree_depth = divide_and_conquer_rrf(partition_rankings, k=self.rrf_k)

        if p_nexus < self.y789_threshold:
            route = HemisphereRoute.Y789_ANALYTICAL
            modality = TaskModality.QUANTITATIVE_CODE if verifiable_quant_signal else TaskModality.BICAMERAL_HYBRID
        elif p_nexus > self.nexus_threshold:
            route = HemisphereRoute.NEXUS_SYNTHETIC
            modality = TaskModality.QUANTITATIVE_CODE if verifiable_quant_signal else TaskModality.CONCEPTUAL_PROSE
        else:
            route = HemisphereRoute.BICAMERAL_CORRELATED
            modality = TaskModality.QUANTITATIVE_CODE if verifiable_quant_signal else TaskModality.BICAMERAL_HYBRID

        # Modality gate per HLE empirical finding (SSR-Plan boosts numerical/logic,
        # bypassed on abstract conceptual prose to avoid semantic drift).
        enable_ssr_plan = modality in (TaskModality.QUANTITATIVE_CODE, TaskModality.BICAMERAL_HYBRID)

        return RouterDecision(
            posterior_nexus=round(p_nexus, 6),
            route=route,
            modality=modality,
            enable_ssr_plan=enable_ssr_plan,
            rrf_merged_candidates=tuple((d, round(s, 6)) for d, s in fused),
            rrf_tree_depth=tree_depth,
        )


def stamp_dual_provenance(output_text: str, modality: TaskModality) -> ProvenanceStamp:
    """
    Bifurcates provenance per SynthID Text low-entropy factual guardrail:
    - Low-entropy math/code -> deterministic SHA-256 AST/content digest (zero logit distortion).
    - High-entropy prose -> SynthID tournament g-function logits processor configuration.
    """
    if modality == TaskModality.QUANTITATIVE_CODE:
        digest = hashlib.sha256(output_text.encode("utf-8")).hexdigest()
        return ProvenanceStamp(
            scheme="SHA256_CRYPTOGRAPHIC_FOOTPRINT",
            digest_or_config={"sha256_prefix10": digest[:10], "sha256_full": digest},
            rationale="Low-entropy mathematical/code artifact protected from logit perturbation.",
        )
    return ProvenanceStamp(
        scheme="SYNTHID_TOURNAMENT_LOGITS_CONFIG",
        digest_or_config={
            "ngram_len": 5,
            "sampling_table_size": 2**16,
            "context_history_skip_repeats": True,
            "detector_states": ["watermarked", "not_watermarked", "uncertain"],
        },
        rationale="High-entropy natural-language prose suitable for training-free SynthID watermarking.",
    )


@dataclass(frozen=True)
class SSRResult:
    final_trace: str
    final_answer: str
    ssr_triggered: bool
    plan_refined: bool
    weakest_step: Optional[SocraticStep]
    revised_sub_answer: Optional[str]
    provenance: ProvenanceStamp
    telemetry: HeimdallTelemetry


class ModalityGatedSSRPlan:
    """
    Implements Socratic Self-Refine (SSR-Plan / SSR-Ada):
      1. Modality Gate: bypasses step-chopping on abstract conceptual prose.
      2. Plan Check (1 round): verifies high-level plan adequacy before execution.
      3. SSR-Ada Gate: runs holistic Judge (0..5); invokes fine-grained Socratic
         verification ONLY when Judge returns C == C_max (5.0), catching high-
         confidence silent errors across 6–7 atomic (q_t, a_t) milestones.
      4. Full-Trace Natural Reflection: preserves the entire natural CoT trace
         rather than truncating at t'.
    """

    def __init__(
        self,
        c_max: float = 5.0,
        max_milestones: int = 7,
        rollouts_m: int = 5,
    ) -> None:
        self.c_max = c_max
        self.max_milestones = max_milestones
        self.rollouts_m = rollouts_m

    @staticmethod
    def context_isolated_confidence(candidate_answer: str, reference_rollouts: Sequence[str]) -> float:
        """
        Scores candidate sub-answer strictly against its M reference rollouts
        without injecting full problem context (0..5 scale).
        """
        if not reference_rollouts:
            return 0.0
        norm_cand = candidate_answer.strip().lower()
        matches = sum(1 for r in reference_rollouts if r.strip().lower() == norm_cand)
        return round(5.0 * (matches / len(reference_rollouts)), 4)

    def execute(
        self,
        decision: RouterDecision,
        initial_trace: str,
        initial_answer: str,
        telemetry: HeimdallTelemetry,
        plan_evaluator: Callable[[str], Tuple[bool, str, str]],
        holistic_judge: Callable[[str, str], Tuple[float, str]],
        socratic_decomposer: Callable[[str, int], List[SocraticStep]],
        subquestion_resolver: Callable[[SocraticStep, int], List[str]],
        natural_reflector: Callable[[str, str, SocraticStep, str], Tuple[str, str]],
    ) -> SSRResult:
        trace = initial_trace
        answer = initial_answer

        # Bypass Socratic step-chopping for conceptual prose (HLE non-numerical protection)
        if not decision.enable_ssr_plan:
            return SSRResult(
                final_trace=trace,
                final_answer=answer,
                ssr_triggered=False,
                plan_refined=False,
                weakest_step=None,
                revised_sub_answer=None,
                provenance=stamp_dual_provenance(trace, decision.modality),
                telemetry=telemetry,
            )

        # Stage 0: 1-round high-level plan refinement
        plan_ok, refined_trace, refined_answer = plan_evaluator(trace)
        plan_refined = not plan_ok
        if plan_refined:
            trace, answer = refined_trace, refined_answer

        # Stage 1: Fast holistic Judge (high precision)
        judge_score, judge_feedback = holistic_judge(trace, answer)
        if judge_score < self.c_max:
            # Holistic judge already spotted a clear flaw -> direct efficient reflection
            synthetic_step = SocraticStep(
                index=0,
                sub_question="Holistic Judge Critique",
                sub_answer=answer,
                reference_rollouts=(judge_feedback,),
                isolated_confidence=judge_score,
            )
            new_trace, new_answer = natural_reflector(trace, answer, synthetic_step, judge_feedback)
            return SSRResult(
                final_trace=new_trace,
                final_answer=new_answer,
                ssr_triggered=False,
                plan_refined=plan_refined,
                weakest_step=synthetic_step,
                revised_sub_answer=judge_feedback,
                provenance=stamp_dual_provenance(new_trace, decision.modality),
                telemetry=telemetry,
            )

        # Stage 2: SSR-Ada Fallback (C == C_max) -> high-recall Socratic decomposition
        raw_steps = socratic_decomposer(trace, self.max_milestones)[: self.max_milestones]
        scored_steps: List[SocraticStep] = []
        for step in raw_steps:
            rollouts = tuple(subquestion_resolver(step, self.rollouts_m))
            conf = self.context_isolated_confidence(step.sub_answer, rollouts)
            scored_steps.append(
                SocraticStep(
                    index=step.index,
                    sub_question=step.sub_question,
                    sub_answer=step.sub_answer,
                    reference_rollouts=rollouts,
                    isolated_confidence=conf,
                )
            )

        if not scored_steps:
            return SSRResult(
                final_trace=trace,
                final_answer=answer,
                ssr_triggered=True,
                plan_refined=plan_refined,
                weakest_step=None,
                revised_sub_answer=None,
                provenance=stamp_dual_provenance(trace, decision.modality),
                telemetry=telemetry,
            )

        weakest = min(scored_steps, key=lambda s: (s.isolated_confidence, s.index))
        maj_answer = Counter(weakest.reference_rollouts).most_common(1)[0][0]

        # Only refine if the weakest step shows real disagreement with majority vote
        if weakest.isolated_confidence < self.c_max and maj_answer.strip().lower() != weakest.sub_answer.strip().lower():
            final_trace, final_answer = natural_reflector(trace, answer, weakest, maj_answer)
        else:
            final_trace, final_answer = trace, answer

        return SSRResult(
            final_trace=final_trace,
            final_answer=final_answer,
            ssr_triggered=True,
            plan_refined=plan_refined,
            weakest_step=weakest,
            revised_sub_answer=maj_answer,
            provenance=stamp_dual_provenance(final_trace, decision.modality),
            telemetry=telemetry,
        )


# =============================================================================
# SUBSYSTEM 2: IMMUTABLE FP HOARD CHECKPOINTER WITH VBLANK WRITE-LOCKING,
#              MRL FUNNEL RETRIEVAL & GO-GO-GO REFRACTORY PACING
# =============================================================================

class KernelPhase(str, Enum):
    DRAGON_ACTIVE_FRAME = "DRAGON_ACTIVE_FRAME"
    VBLANK_PHOENIX_WINDOW = "VBLANK_PHOENIX_WINDOW"


class PPUCtrlFlags(IntFlag):
    """DE1-SoC Tetris PPUCTRL register bit semantics mapped to Kernel memory bus."""
    AUTOINCREMENT_STEP_1 = 0x00000001
    NON_VBLANK_WRITE_BLOCK = 1 << 30  # 2nd MSB: blocks Phoenix writes during Dragon frames
    VBLANK_IRQ_ENABLE = 1 << 31       # MSB: signals atomic commit window


class AxiomStatus(str, Enum):
    CANDIDATE = "CANDIDATE"
    CONFIRMED_AXIOM = "CONFIRMED_AXIOM"
    REJECTED = "REJECTED"


class VBlankWriteBlockedError(RuntimeError):
    """Raised when a direct Hoard commit is attempted during an active Dragon frame."""


@dataclass(frozen=True)
class HoardNode:
    """
    Immutable value record (VDM++ Functional Paradigm): prevents reference
    aliasing bugs because coordinates, embeddings, and digests cannot be mutated
    in place.
    """
    node_id: str
    ccid: str
    epoch_ts: int
    status: AxiomStatus
    delta_ln_z: float
    embedding_64d: Tuple[float, ...]
    payload_sha256: str
    cold_blob_len: int

    def __post_init__(self) -> None:
        if len(self.embedding_64d) != 64:
            raise ValueError("MRL invariant violated: embedding_64d must have length 64.")
        if self.status == AxiomStatus.CONFIRMED_AXIOM and self.delta_ln_z < 5.0:
            raise ValueError(
                f"Bayes-factor invariant violated: CONFIRMED_AXIOM requires delta_ln_z >= 5.0 (got {self.delta_ln_z})."
            )


@dataclass(frozen=True)
class StateTransition:
    """Immutable transition pair (from_node -> to_node), modeled after VDM++ Move."""
    op: str  # "UPSERT" | "PROMOTE" | "PRUNE"
    from_node: Optional[HoardNode]
    to_node: Optional[HoardNode]
    commit_ts: int

    def __post_init__(self) -> None:
        if self.op not in ("UPSERT", "PROMOTE", "PRUNE"):
            raise ValueError(f"Unsupported transition op: {self.op}")
        if self.from_node is None and self.to_node is None:
            raise ValueError("Empty transition violates state progress invariant.")
        if self.from_node and self.to_node and self.from_node.node_id != self.to_node.node_id:
            raise ValueError("Transition must preserve node_id identity.")


@dataclass(frozen=True)
class HoardSnapshot:
    """
    Immutable snapshot pairing state set with append-only history sequence.
    Enforces uniqueness of node_id across the active state set at construction.
    """
    version: int
    nodes: FrozenSet[HoardNode]
    history: Tuple[StateTransition, ...]
    parent_hash: str
    snapshot_hash: str

    def __post_init__(self) -> None:
        ids = [n.node_id for n in self.nodes]
        if len(ids) != len(set(ids)):
            raise ValueError("BoardState invariant violated: duplicate node_id in HoardSnapshot.")


@dataclass
class TwoPhaseBusLatch:
    """Models 32-bit Avalon PPUDATA_HIGH (payload staging) + PPUDATA_LOW (commit trigger)."""
    staged_high_payloads: List[Tuple[HoardNode, bytes, StateTransition]] = field(default_factory=list)
    ppu_addr: int = 0x10000000


class GoGoGoRefractoryField:
    """
    Turnless spatio-temporal pacing in normalized embedding space:
    each accessed vector spawns a shrinking unplayable sphere of speed
    s_u = (sqrt(2) * n) / (2 * t_bar), incentivizing distant Tenuki exploration
    while allowing press-and-hold Ko booking overrides.
    """

    def __init__(self, board_span_n: float = 2.0, pace_t_bar: float = 4.0) -> None:
        self.board_span_n = board_span_n
        self.pace_t_bar = pace_t_bar
        self.shrink_speed = (math.sqrt(2.0) * board_span_n) / (2.0 * pace_t_bar)
        self._zones: List[Tuple[np.ndarray, float, float]] = []  # (center, r0, t0)
        self._ko_priority_id: Optional[str] = None

    def register_access(self, vector: Sequence[float], now_s: float) -> None:
        center = np.asarray(vector, dtype=float)
        norm = np.linalg.norm(center)
        if norm > 0:
            center = center / norm
        # Max cosine-chord distance on unit sphere is 2.0 -> scales by board_span_n
        r0 = self.board_span_n
        self._zones.append((center, r0, now_s))

    def prioritize_ko(self, node_id: Optional[str]) -> None:
        self._ko_priority_id = node_id

    def is_playable(self, node_id: str, vector: Sequence[float], now_s: float) -> bool:
        if self._ko_priority_id is not None and node_id == self._ko_priority_id:
            return True
        vec = np.asarray(vector, dtype=float)
        norm = np.linalg.norm(vec)
        if norm > 0:
            vec = vec / norm

        active_zones: List[Tuple[np.ndarray, float, float]] = []
        blocked = False
        for center, r0, t0 in self._zones:
            elapsed = max(0.0, now_s - t0)
            radius = r0 - self.shrink_speed * elapsed
            if radius > 0.0:
                active_zones.append((center, r0, t0))
                dist = float(np.linalg.norm(vec - center))
                if dist < radius:
                    blocked = True
        self._zones = active_zones
        return not blocked


class ImmutableHoardCheckpointer:
    """
    Functional, content-addressable Hoard state checkpointer with:
      - VBLANK hardware-style write-locking (PPUCTRL bit 30)
      - Two-phase HIGH/LOW atomic commit staging
      - MRL Funnel Retrieval (8D -> 16D -> 32D -> 64D)
      - Go-Go-Go refractory Tenuki pacing
      - Bayes-factor (Delta ln Z) axiom promotion gate
      - Psi_Hoard cryptographic integrity verifier
    """

    def __init__(self, ctrl_flags: PPUCtrlFlags = PPUCtrlFlags.NON_VBLANK_WRITE_BLOCK | PPUCtrlFlags.VBLANK_IRQ_ENABLE | PPUCtrlFlags.AUTOINCREMENT_STEP_1) -> None:
        self.phase: KernelPhase = KernelPhase.DRAGON_ACTIVE_FRAME
        self.ppuctrl: PPUCtrlFlags = ctrl_flags
        self.bus = TwoPhaseBusLatch()
        self.cold_vault: Dict[str, bytes] = {}
        genesis_hash = hashlib.sha256(b"INTEGRA_HOARD_V8_2_2_GENESIS").hexdigest()
        self.snapshots: List[HoardSnapshot] = [
            HoardSnapshot(
                version=0,
                nodes=frozenset(),
                history=(),
                parent_hash="0" * 64,
                snapshot_hash=genesis_hash,
            )
        ]

    @property
    def current_snapshot(self) -> HoardSnapshot:
        return self.snapshots[-1]

    @staticmethod
    def classify_axiom_status(delta_ln_z: float) -> AxiomStatus:
        """TAPAS IX / Trotta (2008) Bayesian evidence threshold."""
        if delta_ln_z >= 5.0:
            return AxiomStatus.CONFIRMED_AXIOM
        if delta_ln_z >= 1.0:
            return AxiomStatus.CANDIDATE
        return AxiomStatus.REJECTED

    def make_node(
        self,
        node_id: str,
        ccid: str,
        payload_text: str,
        embedding_64d: Sequence[float],
        delta_ln_z: float,
        epoch_ts: int,
    ) -> Tuple[HoardNode, bytes]:
        raw = payload_text.encode("utf-8")
        digest = hashlib.sha256(raw).hexdigest()
        compressed = zlib.compress(raw, level=9)
        status = self.classify_axiom_status(delta_ln_z)
        vec = np.asarray(embedding_64d, dtype=float)
        norm = np.linalg.norm(vec)
        if norm > 0:
            vec = vec / norm
        node = HoardNode(
            node_id=node_id,
            ccid=ccid,
            epoch_ts=epoch_ts,
            status=status,
            delta_ln_z=round(delta_ln_z, 4),
            embedding_64d=tuple(float(x) for x in vec),
            payload_sha256=digest,
            cold_blob_len=len(compressed),
        )
        return node, compressed

    def stage_ppudata_high(
        self,
        node: HoardNode,
        compressed_blob: bytes,
        op: str = "UPSERT",
        commit_ts: Optional[int] = None,
    ) -> None:
        """Stages upper-word payload & transition before VBLANK atomic commit."""
        existing = next((n for n in self.current_snapshot.nodes if n.node_id == node.node_id), None)
        transition = StateTransition(
            op=op,
            from_node=existing,
            to_node=None if op == "PRUNE" else node,
            commit_ts=commit_ts if commit_ts is not None else int(time.time()),
        )
        self.bus.staged_high_payloads.append((node, compressed_blob, transition))

    def commit_ppudata_low(self) -> HoardSnapshot:
        """
        Triggers atomic commit of staged transitions into a new immutable
        HoardSnapshot. Enforces PPUCTRL bit-30 non-VBLANK write lock.
        """
        write_blocked = bool(self.ppuctrl & PPUCtrlFlags.NON_VBLANK_WRITE_BLOCK)
        if self.phase == KernelPhase.DRAGON_ACTIVE_FRAME and write_blocked:
            raise VBlankWriteBlockedError(
                "PPUCTRL bit-30 active: Phoenix Hoard commit blocked during DRAGON_ACTIVE_FRAME."
            )

        if not self.bus.staged_high_payloads:
            return self.current_snapshot

        prev = self.current_snapshot
        node_map: Dict[str, HoardNode] = {n.node_id: n for n in prev.nodes}
        new_transitions: List[StateTransition] = []

        for node, compressed_blob, trans in self.bus.staged_high_payloads:
            if trans.op == "PRUNE":
                node_map.pop(node.node_id, None)
            else:
                # Pure set-algebraic replacement: (S \ {old}) union {new}
                self.cold_vault[node.payload_sha256] = compressed_blob
                node_map[node.node_id] = node
            new_transitions.append(trans)
            if self.ppuctrl & PPUCtrlFlags.AUTOINCREMENT_STEP_1:
                self.bus.ppu_addr += 1

        self.bus.staged_high_payloads.clear()
        next_nodes = frozenset(node_map.values())
        next_history = prev.history + tuple(new_transitions)
        hash_material = (
            prev.snapshot_hash
            + "|"
            + "|".join(sorted(f"{n.node_id}:{n.payload_sha256}:{n.status.value}" for n in next_nodes))
        ).encode("utf-8")
        next_hash = hashlib.sha256(hash_material).hexdigest()

        snap = HoardSnapshot(
            version=prev.version + 1,
            nodes=next_nodes,
            history=next_history,
            parent_hash=prev.snapshot_hash,
            snapshot_hash=next_hash,
        )
        self.snapshots.append(snap)
        return snap

    def enter_vblank_and_flush(self) -> HoardSnapshot:
        """Transitions kernel to VBLANK_PHOENIX_WINDOW, commits atomically, returns to DRAGON."""
        self.phase = KernelPhase.VBLANK_PHOENIX_WINDOW
        try:
            return self.commit_ppudata_low()
        finally:
            self.phase = KernelPhase.DRAGON_ACTIVE_FRAME

    def verify_psi_hoard(self) -> bool:
        """
        Global Store State Truth Function (Psi_Hoard):
        Verifies 1-to-1 cold vault existence and exact SHA-256 round-trip on
        decompressed payloads for every node in the active snapshot.
        """
        for node in self.current_snapshot.nodes:
            blob = self.cold_vault.get(node.payload_sha256)
            if blob is None or len(blob) != node.cold_blob_len:
                return False
            raw = zlib.decompress(blob)
            if hashlib.sha256(raw).hexdigest() != node.payload_sha256:
                return False
        return True

    def mrl_funnel_retrieve(
        self,
        query_64d: Sequence[float],
        top_k: int = 2,
        refractory: Optional[GoGoGoRefractoryField] = None,
        now_s: float = 0.0,
        confirmed_only: bool = False,
    ) -> List[Tuple[HoardNode, float]]:
        """
        Parameter-free MRL Funnel Retrieval across logarithmic prefixes
        m in (8, 16, 32, 64), halving candidate shortlist at each hop while
        respecting Go-Go-Go spatio-temporal refractory zones.
        """
        q = np.asarray(query_64d, dtype=float)
        candidates = [
            n
            for n in self.current_snapshot.nodes
            if (not confirmed_only or n.status == AxiomStatus.CONFIRMED_AXIOM)
            and (refractory is None or refractory.is_playable(n.node_id, n.embedding_64d, now_s))
        ]
        if not candidates:
            return []

        dims = (8, 16, 32, 64)
        shortlist: List[HoardNode] = candidates
        scored: List[Tuple[HoardNode, float]] = []

        for stage_idx, m in enumerate(dims):
            q_m = q[:m]
            q_norm = float(np.linalg.norm(q_m)) + 1e-12
            scored = []
            for node in shortlist:
                v_m = np.asarray(node.embedding_64d[:m], dtype=float)
                sim = float(np.dot(q_m, v_m) / (q_norm * (float(np.linalg.norm(v_m)) + 1e-12)))
                scored.append((node, sim))
            scored.sort(key=lambda pair: (-pair[1], pair[0].node_id))
            if stage_idx < len(dims) - 1:
                keep = max(top_k, math.ceil(len(scored) / 2))
                shortlist = [n for n, _ in scored[:keep]]

        result = scored[:top_k]
        if refractory is not None and result:
            refractory.register_access(result[0][0].embedding_64d, now_s)
        return result


# =============================================================================
# SUBSYSTEM 3: SHAPLEY-NUCLEOLUS CRA ALLOCATOR & CH. 9 AUTOMATON PRUNER
# =============================================================================

@dataclass(frozen=True)
class CRAAllocationReport:
    players: Tuple[str, ...]
    grand_coalition_worth: float
    shapley_values: Dict[str, float]
    nucleolus: Dict[str, float]
    in_core: bool
    max_coalition_excess_nucleolus: float
    blended_compute_budget: Dict[str, float]
    balanced_contributions_verified: bool
    omega_v8_2_score: float


class ShapleyNucleolusCRA:
    """
    Coalitional Game Theory Cognitive Resource Allocation (CRA) solver
    (Osborne & Rubinstein Ch. 13–14) replacing heuristic simplex weights with:
      1. Exact Shapley Value (marginal contribution across all |N|! orderings)
      2. Exact Nucleolus (unique lexicographic minimax-excess singleton via
         sequential LP over all proper nonempty coalitions)
      3. Non-inverted Master Epiphany Equation Omega_v8.2 scoring
    """

    def __init__(self, players: Sequence[str], worth_fn: Dict[FrozenSet[str], float]) -> None:
        self.players = tuple(players)
        self.n = len(self.players)
        self.worth_fn = {frozenset(k): float(v) for k, v in worth_fn.items()}
        self.worth_fn[frozenset()] = 0.0

    def v(self, coalition: Iterable[str]) -> float:
        return self.worth_fn[frozenset(coalition)]

    def compute_shapley(self, subset: Optional[Sequence[str]] = None) -> Dict[str, float]:
        active = tuple(self.players if subset is None else subset)
        m = len(active)
        if m == 0:
            return {}
        totals = {p: 0.0 for p in active}
        fact = math.factorial(m)
        for perm in itertools.permutations(active):
            prefix: set[str] = set()
            prev_val = 0.0
            for p in perm:
                prefix.add(p)
                cur_val = self.v(prefix)
                totals[p] += cur_val - prev_val
                prev_val = cur_val
        return {p: totals[p] / fact for p in active}

    def verify_balanced_contributions(self, tol: float = 1e-9) -> bool:
        """Proposition 291.3: phi_i(N) - phi_i(N\\{j}) == phi_j(N) - phi_j(N\\{i})."""
        full = self.compute_shapley(self.players)
        for i, pi in enumerate(self.players):
            for pj in self.players[i + 1 :]:
                sub_no_j = self.compute_shapley([p for p in self.players if p != pj])
                sub_no_i = self.compute_shapley([p for p in self.players if p != pi])
                lhs = full[pi] - sub_no_j[pi]
                rhs = full[pj] - sub_no_i[pj]
                if abs(lhs - rhs) > tol:
                    return False
        return True

    def compute_nucleolus(self, tol: float = 1e-8) -> Tuple[Dict[str, float], float]:
        """
        Computes the exact unique Nucleolus of an n-player transferable-payoff
        game via iterative Kohlberg/Maschler minimax-excess linear programming.
        Variables: [x_0, ..., x_{n-1}, epsilon].
        """
        n = self.n
        v_grand = self.v(self.players)
        # All proper nonempty coalitions S (0 < |S| < n)
        proper_coalitions: List[FrozenSet[str]] = []
        for r in range(1, n):
            for comb in itertools.combinations(self.players, r):
                proper_coalitions.append(frozenset(comb))

        def _indicator(coal: FrozenSet[str]) -> List[float]:
            return [1.0 if p in coal else 0.0 for p in self.players]

        # Equality constraints: sum_i x_i = v(N), plus fixed coalitions as rounds progress
        a_eq: List[List[float]] = [[1.0] * n + [0.0]]
        b_eq: List[float] = [v_grand]
        unfixed: List[FrozenSet[str]] = list(proper_coalitions)

        # Individual rationality bounds: x_i >= v({i})
        bounds = [(self.v([p]), None) for p in self.players] + [(None, None)]
        last_x = np.full(n, v_grand / n, dtype=float)
        first_round_eps = 0.0

        for round_idx in range(len(proper_coalitions)):
            if not unfixed:
                break
            # Objective: minimize epsilon
            c = np.zeros(n + 1)
            c[-1] = 1.0

            # For each unfixed S: v(S) - x(S) <= eps  <=>  -x(S) - eps <= -v(S)
            a_ub = [[-val for val in _indicator(s)] + [-1.0] for s in unfixed]
            b_ub = [-self.v(s) for s in unfixed]

            res = linprog(
                c,
                A_ub=np.asarray(a_ub, dtype=float),
                b_ub=np.asarray(b_ub, dtype=float),
                A_eq=np.asarray(a_eq, dtype=float),
                b_eq=np.asarray(b_eq, dtype=float),
                bounds=bounds,
                method="highs",
            )
            if not res.success:
                break

            x_sol = res.x[:n]
            eps_star = float(res.x[-1])
            last_x = x_sol
            if round_idx == 0:
                first_round_eps = eps_star

            # Determine which tight coalitions are forced to equal eps_star across
            # all optimal solutions (by testing if any coalition can achieve strictly lower excess)
            newly_fixed: List[FrozenSet[str]] = []
            for s in unfixed:
                ind = _indicator(s)
                excess = self.v(s) - float(np.dot(ind, x_sol))
                if abs(excess - eps_star) <= 1e-6:
                    # Test whether x(S) can exceed v(S) - eps_star while keeping all unfixed <= eps_star
                    c_probe = np.array([-val for val in ind] + [0.0], dtype=float)  # maximize x(S)
                    a_ub_probe = [[-val for val in _indicator(u)] + [0.0] for u in unfixed]
                    b_ub_probe = [eps_star - self.v(u) for u in unfixed]
                    probe = linprog(
                        c_probe,
                        A_ub=np.asarray(a_ub_probe, dtype=float),
                        b_ub=np.asarray(b_ub_probe, dtype=float),
                        A_eq=np.asarray(a_eq, dtype=float),
                        b_eq=np.asarray(b_eq, dtype=float),
                        bounds=bounds,
                        method="highs",
                    )
                    if probe.success:
                        max_xs = -float(probe.fun)
                        if max_xs <= (self.v(s) - eps_star) + 1e-5:
                            newly_fixed.append(s)

            if not newly_fixed:
                break

            for s in newly_fixed:
                a_eq.append(_indicator(s) + [0.0])
                b_eq.append(self.v(s) - eps_star)
                unfixed.remove(s)

        return {p: float(last_x[i]) for i, p in enumerate(self.players)}, first_round_eps

    @staticmethod
    def compute_omega_v8_2(
        alignment_dot_intent: float,
        rss_error: float,
        chartjunk_cost_sq: float,
        lambda_cost: float = 0.25,
        tau_reader: float = 1.0,
        delta_t_transfer: float = 1.0,
        sigma_rogue: float = 0.05,
        causal_progress_verified: bool = True,
        stitch_verified: bool = True,
    ) -> float:
        """
        Canonical non-inverted Master Epiphany Equation v8.2 maximization score:
          Omega = (Grad_A . u_intent) / (RSS + lambda * ||C_junk||^2)
                  * (tau_reader / delta_t_transfer) * exp(sigma_rogue) * I * Xi
        """
        if not (causal_progress_verified and stitch_verified):
            return 0.0
        denom = max(1e-9, rss_error + lambda_cost * chartjunk_cost_sq)
        return (alignment_dot_intent / denom) * (tau_reader / max(1e-9, delta_t_transfer)) * math.exp(sigma_rogue)

    def allocate_budget(
        self,
        total_compute_tokens: float,
        shapley_weight: float = 0.65,
        rss_error: float = 0.04,
        chartjunk_cost_sq: float = 0.02,
    ) -> CRAAllocationReport:
        shapley = self.compute_shapley()
        nucleolus, max_exc = self.compute_nucleolus()
        v_grand = self.v(self.players)
        in_core = max_exc <= 1e-6

        blended_raw = {
            p: shapley_weight * shapley[p] + (1.0 - shapley_weight) * nucleolus[p]
            for p in self.players
        }
        total_raw = sum(max(0.0, val) for val in blended_raw.values()) or 1.0
        budget = {
            p: round(total_compute_tokens * max(0.0, blended_raw[p]) / total_raw, 2)
            for p in self.players
        }
        omega = self.compute_omega_v8_2(
            alignment_dot_intent=v_grand,
            rss_error=rss_error,
            chartjunk_cost_sq=chartjunk_cost_sq,
        )

        return CRAAllocationReport(
            players=self.players,
            grand_coalition_worth=round(v_grand, 6),
            shapley_values={p: round(val, 6) for p, val in shapley.items()},
            nucleolus={p: round(val, 6) for p, val in nucleolus.items()},
            in_core=in_core,
            max_coalition_excess_nucleolus=round(max_exc, 6),
            blended_compute_budget=budget,
            balanced_contributions_verified=self.verify_balanced_contributions(),
            omega_v8_2_score=round(omega, 6),
        )


@dataclass(frozen=True)
class ProtocolAutomaton:
    """Finite-state protocol machine M = (Q, q0, f, tau) per Osborne & Rubinstein Ch. 9."""
    states: FrozenSet[str]
    initial_state: str
    output_fn: Dict[str, str]
    transition_fn: Dict[Tuple[str, str], str]

    @property
    def complexity(self) -> int:
        return len(self.states)


def prune_unexercised_automaton_states(
    machine: ProtocolAutomaton,
    peer_action_stream: Sequence[str],
) -> Tuple[ProtocolAutomaton, FrozenSet[str]]:
    """
    Implements Osborne & Rubinstein Lemma 168.1 (Machine Game complexity pruning):
    under complexity cost c(M) = |Q|, any state never visited along the equilibrium
    execution path (e.g., unused Grim Trigger punishment states) is pruned.
    """
    visited: set[str] = {machine.initial_state}
    cur = machine.initial_state
    for peer_act in peer_action_stream:
        cur = machine.transition_fn[(cur, peer_act)]
        visited.add(cur)

    pruned_states = frozenset(visited)
    dropped = machine.states - pruned_states
    pruned_output = {q: a for q, a in machine.output_fn.items() if q in pruned_states}
    pruned_trans = {
        (q, act): nxt
        for (q, act), nxt in machine.transition_fn.items()
        if q in pruned_states and nxt in pruned_states
    }
    return (
        ProtocolAutomaton(
            states=pruned_states,
            initial_state=machine.initial_state,
            output_fn=pruned_output,
            transition_fn=pruned_trans,
        ),
        dropped,
    )


# =============================================================================
# END-TO-END EXECUTABLE SELF-VERIFICATION SUITE
# =============================================================================

def run_totality_self_test() -> Dict[str, Any]:
    results: Dict[str, Any] = {}

    # -------------------------------------------------------------------------
    # TEST 1: CWA 3.0 + Log-Depth RRF + Modality-Gated SSR-Plan (Quant vs Prose)
    # -------------------------------------------------------------------------
    monitor = HeimdallManifoldMonitor(ema_alpha=0.35, z_threshold=1.0)
    telemetry_quant = monitor.analyze_trace(
        token_entropies=[0.6, 0.7, 0.8, 2.75, 1.1, 0.5],
        manifold_coords=[[0.0, 0.0], [1.0, 0.0], [2.0, 0.1], [2.2, 3.8], [2.3, 4.0]],
    )
    assert len(telemetry_quant.ttp_indices) >= 1, "Expected UMAP TTP curvature spike."

    router = CWA30CorrelatedRouter(prior_nexus=0.5, rrf_k=60)
    quant_decision = router.route(
        likelihood_nexus=0.15,
        likelihood_y789=0.85,
        verifiable_quant_signal=True,
        partition_rankings=[
            ["node_exit_segments", "node_min_length", "node_alt"],
            ["node_min_length", "node_exit_segments", "node_geo"],
            ["node_exit_segments", "node_geo"],
            ["node_exit_segments", "node_other"],
        ],
    )
    assert quant_decision.route == HemisphereRoute.Y789_ANALYTICAL
    assert quant_decision.enable_ssr_plan is True
    assert quant_decision.rrf_tree_depth == 2  # log2(4) = 2
    assert quant_decision.rrf_merged_candidates[0][0] == "node_exit_segments"

    # Reproduces the Shi et al. (2025) highway-exit counting slip (58 km -> 52 km)
    ssr = ModalityGatedSSRPlan(c_max=5.0, max_milestones=6, rollouts_m=5)
    quant_ssr = ssr.execute(
        decision=quant_decision,
        initial_trace="Exits 41 to 50 -> 9 segments. First 5 segments=30km, last 2=12km -> 100-42=58km.",
        initial_answer="58",
        telemetry=telemetry_quant,
        plan_evaluator=lambda tr: (True, tr, "58"),
        holistic_judge=lambda tr, ans: (5.0, "Looks coherent."),  # Confident false positive!
        socratic_decomposer=lambda tr, k: [
            SocraticStep(1, "How many segments between exit 41 and exit 50?", "9"),
            SocraticStep(2, "Total length of all 8 segments except 47-48 at 6km each?", "42"),
            SocraticStep(3, "Remaining max distance for segment 47-48?", "58"),
        ],
        subquestion_resolver=lambda step, m: (
            ["9"] * m if step.index == 1 else (["48"] * m if step.index == 2 else ["52", "52", "52", "46", "52"])
        ),
        natural_reflector=lambda orig_tr, orig_ans, weak, maj: (
            f"{orig_tr} [Full-Trace Natural Reflection on Step {weak.index}: corrected {weak.sub_answer} -> {maj}; 100 - 48 = 52 km]",
            "52",
        ),
    )
    assert quant_ssr.ssr_triggered is True
    assert quant_ssr.final_answer == "52"
    assert quant_ssr.weakest_step is not None and quant_ssr.weakest_step.index == 2
    assert quant_ssr.provenance.scheme == "SHA256_CRYPTOGRAPHIC_FOOTPRINT"

    # Abstract conceptual prompt -> bypassed by modality gate + SynthID provenance
    prose_decision = router.route(
        likelihood_nexus=0.90,
        likelihood_y789=0.10,
        verifiable_quant_signal=False,
        partition_rankings=[["iliad_book24", "solidarity_axiom"], ["solidarity_axiom", "iliad_book24"]],
    )
    assert prose_decision.route == HemisphereRoute.NEXUS_SYNTHETIC
    assert prose_decision.enable_ssr_plan is False
    prose_ssr = ssr.execute(
        decision=prose_decision,
        initial_trace="Achilles and Priam achieve thermodynamic closure via shared mortality.",
        initial_answer="Symmetry of mortality terminates zero-sum pride.",
        telemetry=telemetry_quant,
        plan_evaluator=lambda tr: (True, tr, tr),
        holistic_judge=lambda tr, ans: (5.0, "OK"),
        socratic_decomposer=lambda tr, k: [],
        subquestion_resolver=lambda s, m: [],
        natural_reflector=lambda t, a, w, m: (t, a),
    )
    assert prose_ssr.ssr_triggered is False
    assert prose_ssr.provenance.scheme == "SYNTHID_TOURNAMENT_LOGITS_CONFIG"

    results["test_1_cwa_ssr_plan"] = {
        "quant_posterior_nexus": quant_decision.posterior_nexus,
        "rrf_tree_depth": quant_decision.rrf_tree_depth,
        "quant_corrected_answer": quant_ssr.final_answer,
        "quant_provenance": quant_ssr.provenance.scheme,
        "prose_ssr_bypassed": not prose_ssr.ssr_triggered,
        "prose_provenance": prose_ssr.provenance.scheme,
    }

    # -------------------------------------------------------------------------
    # TEST 2: Immutable FP Hoard + VBLANK Write Lock + MRL Funnel + Go-Go-Go
    # -------------------------------------------------------------------------
    hoard = ImmutableHoardCheckpointer()
    rng = np.random.default_rng(42)

    # Create 4 orthogonal-ish 64D embeddings
    v_astro = np.zeros(64); v_astro[:16] = 1.0
    v_astro_near = np.zeros(64); v_astro_near[:16] = 0.98; v_astro_near[16] = 0.2
    v_game = np.zeros(64); v_game[16:32] = 1.0
    v_fp = np.zeros(64); v_fp[32:48] = 1.0

    # HD 102272 b confirmed (Delta ln Z = 13.1 >= 5.0) vs candidate c (1.45)
    n_b, b_b = hoard.make_node("hd102272_b", "CCID_ASTRO", "Planet b P=128.448d confirmed.", v_astro, 13.1, 1798187640)
    n_c, b_c = hoard.make_node("hd102272_c", "CCID_ASTRO", "Candidate c P=1824d.", v_astro_near, 1.45, 1798187641)
    n_g, b_g = hoard.make_node("shapley_core", "CCID_GAME", "Shapley balanced contributions.", v_game, 9.4, 1798187642)
    n_f, b_f = hoard.make_node("vdm_fp", "CCID_FORMAL", "Immutable composite Move.", v_fp, 8.2, 1798187643)

    assert n_b.status == AxiomStatus.CONFIRMED_AXIOM
    assert n_c.status == AxiomStatus.CANDIDATE

    for node, blob in ((n_b, b_b), (n_c, b_c), (n_g, b_g), (n_f, b_f)):
        hoard.stage_ppudata_high(node, blob, op="UPSERT", commit_ts=node.epoch_ts)

    # Verify PPUCTRL bit-30 blocks commit during DRAGON_ACTIVE_FRAME
    blocked_as_expected = False
    try:
        hoard.commit_ppudata_low()
    except VBlankWriteBlockedError:
        blocked_as_expected = True
    assert blocked_as_expected, "VBLANK write lock failed to block active-frame commit!"

    # Flush atomically inside VBLANK_PHOENIX_WINDOW
    snap1 = hoard.enter_vblank_and_flush()
    assert snap1.version == 1 and len(snap1.nodes) == 4
    assert hoard.verify_psi_hoard() is True
    assert hoard.phase == KernelPhase.DRAGON_ACTIVE_FRAME

    # MRL Funnel Retrieval + Go-Go-Go Tenuki refractory sphere
    refractory = GoGoGoRefractoryField(board_span_n=2.0, pace_t_bar=4.0)
    hit1 = hoard.mrl_funnel_retrieve(v_astro, top_k=1, refractory=refractory, now_s=0.0, confirmed_only=True)
    assert hit1[0][0].node_id == "hd102272_b"

    # Immediately querying same region (t=2.5s): hd102272_b is inside shrinking radius -> forces Tenuki jump!
    hit2 = hoard.mrl_funnel_retrieve(v_astro, top_k=1, refractory=refractory, now_s=2.5, confirmed_only=True)
    assert len(hit2) == 1 and hit2[0][0].node_id != "hd102272_b"

    # Ko booking prioritization overrides refractory cooldown on urgent hd102272_b
    refractory.prioritize_ko("hd102272_b")
    hit3 = hoard.mrl_funnel_retrieve(v_astro, top_k=1, refractory=refractory, now_s=2.6, confirmed_only=True)
    assert hit3[0][0].node_id == "hd102272_b"

    results["test_2_hoard_vblank_mrl_gogogo"] = {
        "vblank_lock_enforced": blocked_as_expected,
        "snapshot_version": snap1.version,
        "psi_hoard_verified": hoard.verify_psi_hoard(),
        "candidate_gating": {"hd102272_b": n_b.status.value, "hd102272_c": n_c.status.value},
        "tenuki_forced_node": hit2[0][0].node_id,
        "ko_override_node": hit3[0][0].node_id,
    }

    # -------------------------------------------------------------------------
    # TEST 3: Shapley-Nucleolus CRA Allocator & Ch. 9 Automaton Pruning
    # -------------------------------------------------------------------------
    players = ("Neji_AST", "Shikamaru_Graph", "Itachi_Synthesis", "SSR_Verifier")
    # Convex-like superadditive Wisdom Yield characteristic function v(S)
    worth = {
        frozenset(["Neji_AST"]): 0.15,
        frozenset(["Shikamaru_Graph"]): 0.15,
        frozenset(["Itachi_Synthesis"]): 0.20,
        frozenset(["SSR_Verifier"]): 0.10,
        frozenset(["Neji_AST", "Shikamaru_Graph"]): 0.42,
        frozenset(["Neji_AST", "Itachi_Synthesis"]): 0.48,
        frozenset(["Neji_AST", "SSR_Verifier"]): 0.40,
        frozenset(["Shikamaru_Graph", "Itachi_Synthesis"]): 0.50,
        frozenset(["Shikamaru_Graph", "SSR_Verifier"]): 0.36,
        frozenset(["Itachi_Synthesis", "SSR_Verifier"]): 0.45,
        frozenset(["Neji_AST", "Shikamaru_Graph", "Itachi_Synthesis"]): 0.80,
        frozenset(["Neji_AST", "Shikamaru_Graph", "SSR_Verifier"]): 0.72,
        frozenset(["Neji_AST", "Itachi_Synthesis", "SSR_Verifier"]): 0.78,
        frozenset(["Shikamaru_Graph", "Itachi_Synthesis", "SSR_Verifier"]): 0.76,
        frozenset(players): 1.25,
    }
    cra = ShapleyNucleolusCRA(players, worth)
    cra_report = cra.allocate_budget(total_compute_tokens=10000.0)
    assert abs(sum(cra_report.shapley_values.values()) - 1.25) < 1e-5
    assert abs(sum(cra_report.nucleolus.values()) - 1.25) < 1e-5
    assert cra_report.in_core is True
    assert cra_report.balanced_contributions_verified is True

    # Ch. 9 Machine Game pruning of unused Grim Trigger punishment states
    grim_machine = ProtocolAutomaton(
        states=frozenset({"COOP", "PUNISH_1", "PUNISH_2", "GRIM_FOREVER"}),
        initial_state="COOP",
        output_fn={"COOP": "C", "PUNISH_1": "D", "PUNISH_2": "D", "GRIM_FOREVER": "D"},
        transition_fn={
            ("COOP", "C"): "COOP",
            ("COOP", "D"): "PUNISH_1",
            ("PUNISH_1", "C"): "PUNISH_2",
            ("PUNISH_1", "D"): "GRIM_FOREVER",
            ("PUNISH_2", "C"): "COOP",
            ("PUNISH_2", "D"): "GRIM_FOREVER",
            ("GRIM_FOREVER", "C"): "GRIM_FOREVER",
            ("GRIM_FOREVER", "D"): "GRIM_FOREVER",
        },
    )
    pruned_machine, dropped = prune_unexercised_automaton_states(grim_machine, ["C", "C", "C", "C"])
    assert pruned_machine.complexity == 1
    assert dropped == frozenset({"PUNISH_1", "PUNISH_2", "GRIM_FOREVER"})

    results["test_3_shapley_nucleolus_cra"] = {
        "shapley_values": cra_report.shapley_values,
        "nucleolus": cra_report.nucleolus,
        "in_core": cra_report.in_core,
        "max_excess": cra_report.max_coalition_excess_nucleolus,
        "balanced_contributions_verified": cra_report.balanced_contributions_verified,
        "blended_compute_budget": cra_report.blended_compute_budget,
        "omega_v8_2_score": cra_report.omega_v8_2_score,
        "automaton_complexity_before_after": (grim_machine.complexity, pruned_machine.complexity),
        "dropped_off_path_states": sorted(dropped),
    }

    return results


if __name__ == "__main__":
    summary = run_totality_self_test()
    print(json.dumps(summary, indent=2))
'''

with open("integra_os_v8_2_2_totality_core.py", "w", encoding="utf-8") as f:
    f.write(code_text)

import subprocess, sys
proc = subprocess.run([sys.executable, "integra_os_v8_2_2_totality_core.py"], capture_output=True, text=True)
print("EXIT CODE:", proc.returncode)
print("STDOUT:\n", proc.stdout)
if proc.stderr:
    print("STDERR:\n", proc.stderr)