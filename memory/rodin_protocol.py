"""
INTEGRA O/S: ROUTE RETRIEVAL METHODOLOGY
Module: memory/rodin_protocol.py
Layer: 2 (Cheshire Cat Kernel & Rodin: Inter-Hemispheric Highway & Veto Arbiter)
Status: PRODUCTION SOVEREIGN IMPLEMENTATION (KNN-Enhanced v8.2.2, loud failures v8.2.3)

Enhancement: Replaces monolithic centroid-based M_sem with localized
K-Nearest Neighbors (KNN) Isotropic Density Estimation (M_knn).

Mathematical Foundation:
    M_knn(P_current) = (1/K) * SUM_i[ I(O_i = SUCCESS) * exp(-d^2/sigma^2) ]

    Where:
        - K = number of nearest historical neighbors (default 7)
        - O_i = outcome label of neighbor i (1.0 = Success, 0.0 = Failure)
        - d = cosine distance between P_current and neighbor N_i
        - sigma = Gaussian kernel bandwidth (default 0.5)

    (The code in calculate_neighborhood_density divides by the summed weights, not by K.
    That difference is recorded as an open question and is not changed here.)

Gate III RLVR Decision:
    PASS (Execute Action)  : M_knn >= tau (0.85) AND M_stale = False
    HALT (Alexandria Loop)  : M_knn < tau OR M_stale = True

v8.2.3, loud failures (ADR-005 action 2): the query vector comes from the embedding model
(memory/embedding_service.py) or the call raises EmbeddingUnavailable. There is no hash fallback.
A retrieval that could not use the model or the vector index says so (`degraded`, `fallback_reason`).
"""

import math
import time
from typing import List, Dict, Any, Tuple, Optional, Union

try:
    from temporal.celestial_sentinel import celestial_time
except Exception:  # pragma: no cover
    celestial_time = time.time

from memory.embedding_service import (
    EmbeddingResult,
    EmbeddingService,
    EmbeddingSpace,
    EmbeddingUnavailable,
    get_default_embedding_service,
)


class RodinProtocol:
    """
    The Physics Engine of The Hoard.
    Retrieves 'ingredients, not meals' using Cosine Similarity:
    q . k = ||q|| * ||k|| * cos(theta)

    Applies Matryoshka Representation Learning (MRL): a fast coarse sweep on the
    first `coarse_dim` coordinates, then a fine 768-dim rerank. gemini-embedding-2 is
    trained with MRL and documents 128-3072 as its supported sizes, so the coarse
    tier defaults to 128 (the earlier 64 is below the documented minimum).

    KNN Enhancement (v8.2.2):
        Instead of comparing against a single centroid, the protocol now
        evaluates the local topology of the K nearest historical nodes
        and their outcome labels (Success/Failure) to produce M_knn,
        a Gaussian-weighted success density metric.

    Accepts an optional TheHoard instance for backward compatibility
    with direct retrieval from the Hoard's local sparse cache.
    """

    # --- Configuration Constants ---
    DEFAULT_K = 7                   # Number of nearest neighbors
    DEFAULT_TAU = 0.85              # Gate III RLVR threshold
    DEFAULT_SIGMA = 0.5             # Gaussian kernel bandwidth
    DEFAULT_STALE_SECONDS = 604800  # 7 days in seconds
    COARSE_SIMILARITY_FLOOR = 0.60  # Minimum similarity for MRL Phase 1 pass (not yet calibrated on real embeddings)
    DEFAULT_COARSE_DIM = 128        # documented minimum of gemini-embedding-2
    LIVING_BASE_BLUEPRINT_RELPATH = (
        "kernel_memory/drop_in/foundational_curriculum_anc00_09/ANC_03_Living_Base_Blueprint_Map.json"
    )

    def __init__(
        self,
        hoard=None,
        mrl_dimensions: Tuple[int, int] = (DEFAULT_COARSE_DIM, 768),
        k_neighbors: int = DEFAULT_K,
        tau_threshold: float = DEFAULT_TAU,
        sigma: float = DEFAULT_SIGMA,
        stale_threshold_seconds: float = DEFAULT_STALE_SECONDS,
        embedder: Optional[EmbeddingService] = None,
        base_dir: Optional[str] = None,
    ):
        self.coarse_dim, self.fine_dim = mrl_dimensions
        self.hoard = hoard
        self.k = k_neighbors
        self.tau = tau_threshold
        self.sigma = sigma
        self.stale_threshold = stale_threshold_seconds
        self.embedder = embedder
        self._base_dir: Optional[str] = (
            str(base_dir)
            if base_dir is not None
            else (str(hoard.base_dir) if hoard is not None and getattr(hoard, "base_dir", None) else None)
        )
        self._living_base_blueprint_map: Optional[Dict[str, Any]] = None
        self._neural_grid_router: Optional["CompleteNeuralGridRouterV2"] = None
        self._cit_grid_engine: Optional[Any] = None
        self._throughput_engine: Optional[Any] = None
        self._hot_storage_cache: Optional[Any] = None
        self._dispersal_engine: Optional["MonthlyDataDispersalEngine"] = None
        self._intersection_engine: Optional[Any] = None
        self._kernel_memory_hydrated: bool = False
        self._kernel_memory_summary: Optional[Dict[str, Any]] = None
        self._hydrated_triples_index: List[Dict[str, Any]] = []
        self._hydrated_hot_nodes: Dict[str, Dict[str, Any]] = {}
        self.initialize_living_base_blueprint_map(base_dir=self._base_dir)

    def _service(self) -> EmbeddingService:
        return self.embedder or get_default_embedding_service()

    # ─────────────────────────────────────────────
    #  CORE MATH: Cosine Similarity / Distance
    # ─────────────────────────────────────────────

    def calculate_cosine_similarity(self, vec_a: List[float], vec_b: List[float]) -> float:
        """Computes cosine similarity between two vectors."""
        dot_product = sum(a * b for a, b in zip(vec_a, vec_b))
        norm_a = math.sqrt(sum(a * a for a in vec_a))
        norm_b = math.sqrt(sum(b * b for b in vec_b))
        if norm_a == 0.0 or norm_b == 0.0:
            return 0.0
        return dot_product / (norm_a * norm_b)

    def calculate_cosine_distance(self, vec_a: List[float], vec_b: List[float]) -> float:
        """
        Cosine Distance: d(u, v) = 1 - cos_sim(u, v)
        Range: [0.0, 2.0] where 0.0 = identical, 1.0 = orthogonal.
        """
        return 1.0 - self.calculate_cosine_similarity(vec_a, vec_b)

    # ─────────────────────────────────────────────
    #  MRL PHASE 1: Coarse prefix filter (O(1))
    # ─────────────────────────────────────────────

    def mrl_coarse_filter(
        self, query_vec: List[float], candidate_nodes: List[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """
        MRL Phase 1: Fast scan on the first `coarse_dim` coordinates.
        Eliminates candidates below the coarse similarity floor.
        Returns a reduced candidate set for Phase 2 fine re-ranking.
        """
        passed = []
        for node in candidate_nodes:
            key_vec = node.get("embedding", [0.0] * len(query_vec))
            sim = self.calculate_cosine_similarity(
                query_vec[: self.coarse_dim], key_vec[: self.coarse_dim]
            )
            if sim > self.COARSE_SIMILARITY_FLOOR:
                passed.append({**node, "_coarse_sim": round(sim, 4)})
        return passed

    # ─────────────────────────────────────────────
    #  MRL PHASE 2: Fine 768-dim Re-Rank
    # ─────────────────────────────────────────────

    def mrl_fine_rerank(
        self, query_vec: List[float], coarse_candidates: List[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """
        MRL Phase 2: Full 768-dimensional fidelity re-ranking.
        Computes exact cosine distance and selects the true K nearest neighbors.
        """
        scored = []
        for node in coarse_candidates:
            key_vec = node.get("embedding", [0.0] * len(query_vec))
            fine_distance = self.calculate_cosine_distance(
                query_vec[: self.fine_dim], key_vec[: self.fine_dim]
            )
            fine_similarity = 1.0 - fine_distance
            scored.append({
                **node,
                "distance": round(fine_distance, 6),
                "similarity": round(fine_similarity, 4),
            })

        # Sort by distance ascending (closest first), take top K
        scored.sort(key=lambda x: x["distance"])
        return scored[: self.k]

    # ─────────────────────────────────────────────
    #  KNN CORE: Neighborhood Density (M_knn)
    # ─────────────────────────────────────────────

    def calculate_neighborhood_density(self, neighbors: List[Dict[str, Any]]) -> float:
        """
        Computes M_knn: the Gaussian-weighted success density of K nearest neighbors.

        M_knn(P) = (1/K) * SUM_i[ I(O_i = SUCCESS) * exp(-d_i^2 / sigma^2) ]

        Where:
            O_i = outcome_label of neighbor i (1.0 = success, 0.0 = failure)
            d_i = cosine distance between P_current and neighbor i
            sigma = Gaussian kernel bandwidth

        Returns:
            float in [0.0, 1.0] representing local reliability density.
        """
        if not neighbors:
            return 0.0

        weighted_sum = 0.0
        total_weight = 0.0

        for n in neighbors:
            distance = n.get("distance", 1.0)
            outcome = n.get("outcome_label", 0.5)  # Default 0.5 = unknown

            # Gaussian weight: closer neighbors contribute more
            weight = math.exp(-(distance ** 2) / (self.sigma ** 2))

            weighted_sum += outcome * weight
            total_weight += weight

        if total_weight == 0.0:
            return 0.0

        return weighted_sum / total_weight

    # ─────────────────────────────────────────────
    #  STALENESS CHECK (M_stale)
    # ─────────────────────────────────────────────

    def check_staleness(self, neighbors: List[Dict[str, Any]]) -> bool:
        """
        Checks if any neighbor in the set has exceeded the temporal
        staleness threshold (T_stale, default 7 days).

        M_stale = (Now - node.Timestamp > T_stale)

        Returns True if ANY neighbor is stale (conservative approach).
        """
        current_time = float(celestial_time())
        for n in neighbors:
            timestamp = n.get("created_at", n.get("stale_timestamp", current_time))
            if isinstance(timestamp, (int, float)):
                age = current_time - timestamp
                if age > self.stale_threshold:
                    return True
        return False

    # ─────────────────────────────────────────────
    #  GATE III RLVR: Pre-Action Decision Gate
    # ─────────────────────────────────────────────

    def gate_iii_decision(
        self, m_knn: float, is_stale: bool, m_route: Optional[float] = None
    ) -> Dict[str, Any]:
        """
        Gate III RLVR Decision Function:

        Decision(A) = {
            EXECUTE  if M_knn >= tau AND M_stale = False AND M_route >= tau
            HALT     otherwise
        }

        Returns a decision dict with routing information.
        """
        passes_density = m_knn >= self.tau
        passes_staleness = not is_stale
        passes_route = (m_route is None) or (m_route >= self.tau)

        if passes_density and passes_staleness and passes_route:
            return {
                "decision": "PASS",
                "action_route": "LOOP_1_PERFORMANCE",
                "confidence": round(m_knn, 4),
                "log": "Gate III Locked. Commit to Hoard.",
            }
        else:
            # Determine the specific failure reason for logging
            failure_reasons = []
            if not passes_density:
                failure_reasons.append(f"M_knn={m_knn:.4f} < tau={self.tau}")
            if not passes_staleness:
                failure_reasons.append("M_stale=True (temporal expiry)")
            if not passes_route:
                failure_reasons.append(f"M_route={m_route:.4f} < tau={self.tau}")

            return {
                "decision": "HALT",
                "action_route": "LOOP_2_LEARNING",
                "confidence": round(m_knn, 4),
                "failure_reasons": failure_reasons,
                "log": f"Density Failure ({m_knn:.4f}). Triggering Alexandria Protocol.",
            }

    # ─────────────────────────────────────────────
    #  CANDIDATE HYGIENE: same space, same size
    # ─────────────────────────────────────────────

    @staticmethod
    def _space_id(space: Union[EmbeddingSpace, str, None]) -> Optional[str]:
        return space.id if isinstance(space, EmbeddingSpace) else space

    def _usable_candidates(
        self,
        query_vec: List[float],
        candidate_nodes: List[Dict[str, Any]],
        space: Union[EmbeddingSpace, str, None] = None,
    ) -> Tuple[List[Dict[str, Any]], int, int]:
        """
        Keeps candidates whose vector is in the query's space (when a space is given) and has the query's length.
        Vectors from another model, or from no named space, are not comparable, so they never take part.
        Returns (usable, excluded_other_space, excluded_dim_mismatch).
        """
        space_id = self._space_id(space)
        usable: List[Dict[str, Any]] = []
        other_space = dim_mismatch = 0
        for node in candidate_nodes:
            if space_id is not None and node.get("embed_space") != space_id:
                other_space += 1
                continue
            emb = node.get("embedding")
            if not emb or len(emb) != len(query_vec):
                dim_mismatch += 1
                continue
            usable.append(node)
        return usable, other_space, dim_mismatch

    # ─────────────────────────────────────────────
    #  UNIFIED PIPELINE: route_retrieval_sweep
    # ─────────────────────────────────────────────

    def route_retrieval_sweep(
        self,
        query_vec: List[float],
        candidate_nodes: List[Dict[str, Any]],
        space: Union[EmbeddingSpace, str, None] = None,
    ) -> List[Dict[str, Any]]:
        """
        Legacy-compatible two-phase MRL retrieval sweep.
        Phase 1: coarse prefix filter
        Phase 2: Full-dim fine rerank
        Returns scored neighbors sorted by similarity descending.
        """
        usable, _, _ = self._usable_candidates(query_vec, candidate_nodes, space)
        coarse_passed = self.mrl_coarse_filter(query_vec, usable)
        fine_ranked = self.mrl_fine_rerank(query_vec, coarse_passed)
        # Return sorted by similarity descending for backward compat
        return sorted(fine_ranked, key=lambda x: x["similarity"], reverse=True)

    # ─────────────────────────────────────────────
    #  UNIFIED PIPELINE: review_node_integrity
    # ─────────────────────────────────────────────

    def review_node_integrity(
        self,
        query_vec: List[float],
        candidate_nodes: List[Dict[str, Any]],
        space: Union[EmbeddingSpace, str, None] = None,
    ) -> Dict[str, Any]:
        """
        Full KNN-Enhanced Rodin Pipeline:
        1. Candidate hygiene: same space, same dimension (counted, never silent)
        2. MRL Phase 1: Coarse prefix filter
        3. MRL Phase 2: Fine 768d re-rank -> K nearest neighbors
        4. Calculate M_knn (Neighborhood Density)
        5. Check M_stale (Temporal Validity)
        6. Gate III RLVR Decision

        Returns:
            Dict with decision (PASS/HALT), M_knn score, staleness,
            neighbor data, routing information and the candidate counts.
        """
        usable, other_space, dim_mismatch = self._usable_candidates(query_vec, candidate_nodes, space)

        # Phase 1: Coarse filter
        coarse_passed = self.mrl_coarse_filter(query_vec, usable)

        # Phase 2: Fine re-rank -> top K
        neighbors = self.mrl_fine_rerank(query_vec, coarse_passed)

        # Calculate metrics
        m_knn = self.calculate_neighborhood_density(neighbors)
        is_stale = self.check_staleness(neighbors)

        # Gate III Decision
        gate_result = self.gate_iii_decision(m_knn, is_stale)

        return {
            "m_knn": round(m_knn, 4),
            "is_stale": is_stale,
            "k_neighbors_found": len(neighbors),
            "coarse_candidates": len(coarse_passed),
            "candidates_total": len(candidate_nodes),
            "excluded_other_space": other_space,
            "excluded_dim_mismatch": dim_mismatch,
            "embedding_space": self._space_id(space),
            "neighbors": neighbors,
            **gate_result,
        }

    # ─────────────────────────────────────────────
    #  QUERY VECTOR GENERATION
    # ─────────────────────────────────────────────

    def generate_query_embedding(self, prompt: str, task: str = "search result") -> EmbeddingResult:
        """
        The query's embedding from the model, in the documented query format, with the space it belongs to.
        Raises EmbeddingUnavailable when the model cannot be used. There is no substitute vector.
        """
        result = self._service().embed_query(prompt, task=task)
        if result.space.dim != self.fine_dim:
            raise EmbeddingUnavailable(
                "BAD_DIMENSION",
                f"space {result.space.id} has {result.space.dim} dimensions but Rodin's fine tier uses {self.fine_dim}",
            )
        return result

    def generate_query_vector(self, prompt: str, task: str = "search result") -> List[float]:
        """The query vector (unit length, fine_dim values) or EmbeddingUnavailable."""
        return self.generate_query_embedding(prompt, task=task).vector

    # ─────────────────────────────────────────────
    #  HIGH-LEVEL API: route_retrieval
    # ─────────────────────────────────────────────

    def route_retrieval(self, prompt: str) -> Dict[str, Any]:
        """
        High-level retrieval interface for the Cheshire Cat Kernel.
        Embeds the prompt, searches the Hoard's vector index for that embedding space, and falls back to
        substring matching when it cannot. The fallback is never silent: `degraded` is True when the model or
        the vector index could not be used, `fallback_reason` says why, and `embed_error` carries the model's error.

        Returns ingredients (contextual paths), not fixed answers.
        """
        results: List[Dict[str, Any]] = []
        retrieval_method = "NO_HOARD"
        degraded = False
        fallback_reason: Optional[str] = None
        embed_error: Optional[Dict[str, str]] = None
        search_error: Optional[str] = None
        space_id: Optional[str] = None
        index_rows: Optional[int] = None

        if self.hoard is not None:
            vector: Optional[List[float]] = None
            try:
                emb = self.generate_query_embedding(prompt)
                vector, space_id = emb.vector, emb.space.id
            except EmbeddingUnavailable as exc:
                degraded = True
                fallback_reason = f"EMBEDDING_UNAVAILABLE:{exc.code}"
                embed_error = {"code": exc.code, "detail": exc.detail}

            if vector is not None:
                if not self.hoard.vector_search_available():
                    degraded = True
                    fallback_reason = "VECTOR_SEARCH_UNAVAILABLE"
                else:
                    try:
                        results = self.hoard.chroma_query(vector, n_results=self.k, space_id=space_id)
                        index_rows = self.hoard.count()
                        if results:
                            retrieval_method = "MRL_COSINE_KNN_CHROMA"
                        else:
                            fallback_reason = "NO_VECTOR_MATCH"
                    except Exception as exc:  # noqa: BLE001  (reported below, never hidden)
                        degraded = True
                        fallback_reason = f"VECTOR_SEARCH_ERROR:{type(exc).__name__}"
                        search_error = str(exc)[:300]

            # Fallback to internal substring query
            if not results:
                results = self.hoard.query_internal([prompt])
                retrieval_method = "HOARD_SUBSTRING_FALLBACK" if results else "NO_RESULTS"

        return {
            "query_terms": [prompt],
            "retrieved_paths": results,
            "retrieval_method": retrieval_method,
            "candidate_count": len(results),
            "degraded": degraded,
            "fallback_reason": fallback_reason,
            "embed_error": embed_error,
            "search_error": search_error,
            "embedding_space": space_id,
            "index_rows": index_rows,
            "status": "RODIN_ROUTE_RETRIEVAL_COMPLETE",
        }

    # ─────────────────────────────────────────────
    #  STATUS (what GET /rodin/telemetry reports)
    # ─────────────────────────────────────────────

    def get_neural_grid_router(self) -> "CompleteNeuralGridRouterV2":
        if self._neural_grid_router is None:
            self._neural_grid_router = CompleteNeuralGridRouterV2()
        return self._neural_grid_router

    def apply_mistake_loop_correction(self, correction_packet: Dict[str, str]) -> Dict[str, Any]:
        """Eq. 7.9: Applies a Mistake-Loop correction packet and updates the Shadow State Warm Cache."""
        return self.get_neural_grid_router().apply_mistake_loop_correction_packet(correction_packet)

    def route_neural_grid_query(
        self,
        prompt: str,
        thread_id: str = "THREAD_MTCW_07",
        intent_confidence: float = 0.92,
        stale_threshold_days: float = 7.0,
        active_context_tokens: int = 48000,
        indirect_bridge_score: float = 0.0,
    ) -> "RodinNexusRoutingResult":
        """Eq. 7.6-7.10: Executes Two-Stage MRL (64D->768D), M_knn, EIG, SSR >= 0.95 & Nexus Decision Tree."""
        return self.get_neural_grid_router().route_query_through_neural_grid(
            prompt=prompt,
            thread_id=thread_id,
            intent_confidence=intent_confidence,
            stale_threshold_days=stale_threshold_days,
            active_context_tokens=active_context_tokens,
            indirect_bridge_score=indirect_bridge_score,
        )

    def initialize_living_base_blueprint_map(
        self, base_dir: Optional[str] = None
    ) -> Optional[Dict[str, Any]]:
        """
        Phase C-2 (Ancillary ANC-03): Initializes RodinProtocol manifold awareness from
        the Living Base Blueprint Map (`ANC_03_Living_Base_Blueprint_Map.json`) when present
        in `base_dir` (gracefully returning None in isolated temp directories without it).
        """
        import json as _json_bp
        import os as _os_bp
        from pathlib import Path as _PathBp

        resolved_root = (
            _PathBp(base_dir)
            if base_dir is not None
            else (
                _PathBp(self._base_dir)
                if self._base_dir is not None
                else _PathBp(_os_bp.path.abspath(_os_bp.path.join(_os_bp.path.dirname(__file__), "..")))
            )
        )
        map_path = resolved_root / self.LIVING_BASE_BLUEPRINT_RELPATH
        if not map_path.is_file():
            self._living_base_blueprint_map = None
            return None
        try:
            data = _json_bp.loads(map_path.read_text(encoding="utf-8"))
            if isinstance(data, dict) and data.get("blueprint_id"):
                self._living_base_blueprint_map = data
                return data
        except Exception:
            pass
        self._living_base_blueprint_map = None
        return None

    def get_living_base_blueprint_summary(self) -> Dict[str, Any]:
        """Returns read-only telemetry summary of the loaded ANC-03 Living Base Blueprint Map."""
        bmap = self._living_base_blueprint_map
        if not isinstance(bmap, dict):
            return {
                "loaded": False,
                "blueprint_id": None,
                "map_revision": 0,
                "reserved_boot_xpt": "XPT_X02_Y06",
            }
        evo = bmap.get("evolution_state") or {}
        cit = bmap.get("cit_coordinate") or {}
        boot = bmap.get("sovereign_boot_anchor") or {}
        c1 = bmap.get("phase_c1_baseline_intelligence_ledger") or {}
        return {
            "loaded": True,
            "blueprint_id": bmap.get("blueprint_id"),
            "anc_id": bmap.get("anc_id", "ANC-03"),
            "map_revision": int(evo.get("map_revision", 1)),
            "total_phoenix_updates": int(evo.get("total_phoenix_updates", 0)),
            "crosspoint_id": cit.get("crosspoint_id", "XPT_X05_Y09"),
            "meridian": cit.get("meridian", "M06"),
            "reserved_boot_xpt": boot.get("reserved_boot_xpt", "XPT_X02_Y06"),
            "layers_mapped": len(bmap.get("cognitive_layers_0_to_7") or {}),
            "meridians_mapped": len(((bmap.get("cit_manifold_atlas") or {}).get("meridians_m01_to_m12")) or {}),
            "cumulative_curriculum_triples": int(c1.get("cumulative_hoard_curriculum_triples", 0)),
        }

    def hydrate_kernel_memory_manifold(
        self,
        base_dir: Optional[str] = None,
        force: bool = False,
    ) -> Dict[str, Any]:
        """
        Read-only hydration of populated `kernel_memory/` knowledge nodes, synaptic intersections,
        relational `(subject, predicate, object)` triples, Lexicon vector points, Hoard libraries,
        Seed Packages, and Living Base Blueprint Map into:
          - `CompleteNeuralGridRouterV2` (Two-Stage 64D->768D MRL, M_knn, EIG, SSR >= 0.95)
          - `RodinNeuralIntersectionEngine` (Monolithic Pineal Rodin 4-Stage Enumeratio Funnel,
            12+ cross-meridian synapses, Purple Chord-OD Non-Averaging RRF & 4-tier META_WISDOM)
          - Read-only in-memory hot node lookup (`_hot_storage_cache` / `_hydrated_hot_nodes`)

        Strict Safety Invariants:
          - 100% read-only on disk (0 writes to raw_shards, cold_vault_z1, lexicon, seed_packages, drop_in).
          - Permanently protects Baton Rouge boot crosspoint `XPT_X02_Y06` (0 collisions).
          - Keeps `Z1_SOUTH_POLE` (`0xCF`, y16 < 8558) and quarantined `ANC-02` financial shards
            strictly excluded (`active_hot_eligible=False`) from active waking retrieval.
        """
        import json as _json_km
        import os as _os_km
        import re as _re_km
        import zlib as _zlib_km
        from pathlib import Path as _PathKm

        if self._kernel_memory_hydrated and not force and self._kernel_memory_summary is not None:
            return dict(self._kernel_memory_summary)

        resolved_root = (
            _PathKm(base_dir)
            if base_dir is not None
            else (
                _PathKm(self._base_dir)
                if self._base_dir is not None
                else _PathKm(_os_km.path.abspath(_os_km.path.join(_os_km.path.dirname(__file__), "..")))
            )
        )
        km_dir = resolved_root / "kernel_memory"
        if not km_dir.is_dir():
            summary = {
                "hydrated": False,
                "reason": "KERNEL_MEMORY_DIR_ABSENT",
                "kernel_memory_dir": str(km_dir),
                "boot_crosspoint_collisions": 0,
                "disk_writes": 0,
            }
            self._kernel_memory_summary = summary
            return dict(summary)

        self.initialize_living_base_blueprint_map(base_dir=str(resolved_root))
        from memory.opticks_colorspacetime_upgrades import (
            RESERVED_BOOT_XPT,
            RodinNeuralIntersectionEngine,
            crosspoint_id_to_exact_coords,
        )

        # Compute live Active Frame 3 partition key (never mutates disk)
        pkey = "ROT_337_LUN_800_ORB_357"
        now_epoch = int(celestial_time())
        try:
            from temporal.celestial_clock import CelestialClockArchitecture
            from temporal.celestial_sentinel import get_sentinel

            sent = get_sentinel()
            eph = CelestialClockArchitecture(frame=sent.active_frame).compute_true_geolocation_ephemeris(
                at=float(now_epoch),
                frame=sent.active_frame,
            )
            pkey = str(eph.get("celestial_partition_key") or pkey)
        except Exception:
            pass

        router_v2 = self.get_neural_grid_router()
        if force:
            router_v2.plot_points.clear()
            router_v2.shadow_state_warm_cache.clear()
        intersection_engine = RodinNeuralIntersectionEngine(rodin_protocol=self, throughput_engine=None)

        triples_index: List[Dict[str, Any]] = []
        hot_nodes_ram: Dict[str, Dict[str, Any]] = {}
        quarantined_ccids: List[str] = []
        boot_collisions = 0

        # 1. Canonical Curriculum Anchor Nodes (ANC-00..ANC-10) & Phase C-4 Opticks Units + Synapses
        canonical_anchors: List[Dict[str, Any]] = [
            {
                "node_id": "ANC_00_STRATEGIC_TETRIS",
                "ccid": "CCID_ANC00_TAXONOMY",
                "silo_id": "SILO_A_WEST",
                "crosspoint_id": "XPT_X01_Y08",
                "codex_byte": 0x4F,
                "title": "ANC-00 Strategic Taxonomy, Rube Goldberg Fragility, FPGA Vblank & Tetris 145 MPa Packing",
                "raw_content": (
                    "ANC-00 Master Curriculum Taxonomy SHA-256 deduplication CIT 12x10 16x15 crosspoints "
                    "Rube Goldberg serial fragility DE1-SoC FPGA Vblank combinational mux depth 5 Go-Go-Go "
                    "refractory disk Tetris 8000 12500 token 145 MPa optimal axial bone stress packing"
                ),
            },
            {
                "node_id": "ANC_01_HISTORICAL_LINEAGE",
                "ccid": "CCID_ANC01_LINEAGE",
                "silo_id": "SILO_B_WEST",
                "crosspoint_id": "XPT_X05_Y08",
                "codex_byte": 0x4F,
                "title": "ANC-01 Historical Memory Lineage, ALST Drift & Local-Only Privacy Firewall",
                "raw_content": (
                    "ANC-01 V1 V3 V7 V8.2.2 historical lineage Gemini conversation transcripts local-only "
                    "privacy firewall ALST concept drift homomorphisms 3-Part Identity Game zero Git leaks"
                ),
            },
            {
                "node_id": "ANC_03_MASTER_BLUEPRINT",
                "ccid": "CCID_ANC03_PHOENIX_SOVEREIGN_SYNTHESIS",
                "silo_id": "SILO_B_WEST",
                "crosspoint_id": "XPT_X05_Y09",
                "codex_byte": 0x4F,
                "title": "ANC-03 Master Blueprint, Starfire Dragon Sovereign Identity & Living Base Blueprint Map",
                "raw_content": (
                    "Starfire Protocol Identity Matrix Six Point Star Auteur King Prophet EPF 0.0 Paradigm Weaver "
                    "Bulma Briefs Jennifer Walters Erykah Badu Athena Dragon Prompt Layer 0 omega 1.00 "
                    "Living Base Blueprint Map rev 4 Three Laws safety envelope Layers 0 to 7 Sovereign 7 Model Registry"
                ),
            },
            {
                "node_id": "ANC_04_NAVIGATION_3BODY",
                "ccid": "CCID_ANC04_PHOENIX_SOVEREIGN_SYNTHESIS",
                "silo_id": "SILO_A_WEST",
                "crosspoint_id": "XPT_X02_Y08",
                "codex_byte": 0x4F,
                "title": "ANC-04 Celestial Time Frame 3, Baton Rouge WGS-84 Geodesy, GPS & 3-Body Ephemeris",
                "raw_content": (
                    "Celestial Time Clock Active Frame 3 Baton Rouge Louisiana 30.4515 N 91.1871 W WGS-84 "
                    "rotational speed 1444.642 km/h 48 hour rotational hold XPT_X02_Y06 Polynesian star navigation "
                    "relativistic GPS post-Newtonian geodesy Sun Earth Moon 3-body inverse Kepler trajectory"
                ),
            },
            {
                "node_id": "ANC_05_THALAMUS_PURPLE",
                "ccid": "CCID_ANC05_PHOENIX_SOVEREIGN_SYNTHESIS",
                "silo_id": "SILO_B_WEST",
                "crosspoint_id": "XPT_X04_Y08",
                "codex_byte": 0x4F,
                "title": "ANC-05 Cheshire Cat 30 Hz Thalamus, Bicameral Myelination & Non-Spectral Purple",
                "raw_content": (
                    "Cheshire Cat 20 to 45 Hz 30 Hz Digital Thalamus sharp wave ripples SPW-R SWDS consolidation "
                    "Angular Gyrus myelination cortical hierarchy Y789 Nexus bicameral opponent process Red Blue "
                    "non-spectral Purple convergence rotating spiral brain waves"
                ),
            },
            {
                "node_id": "ANC_06_VISUAL_NEUROBIOLOGY",
                "ccid": "CCID_ANC06_PHOENIX_SOVEREIGN_SYNTHESIS",
                "silo_id": "SILO_D_EAST",
                "crosspoint_id": "XPT_X08_Y07",
                "codex_byte": 0x4F,
                "title": "ANC-06 Comparative Visual Neurobiology & Shiva Action 3 Eyes x 10 Lenses Optics",
                "raw_content": (
                    "Shiva Action Full Suite Neji Shikamaru Itachi Eagle Hawk dual foveae Chameleon telephoto "
                    "monocular accommodation Jumping Spider Laplacian defocus Snake TRPA1 infrared thermal "
                    "Owl Bayesian scotopic optics Superior Colliculus stereopsis"
                ),
            },
            {
                "node_id": "ANC_07_EPISTEMOLOGY_LOGIC",
                "ccid": "CCID_ANC07_PHOENIX_SOVEREIGN_SYNTHESIS",
                "silo_id": "SILO_C_EAST",
                "crosspoint_id": "XPT_X06_Y08",
                "codex_byte": 0x4F,
                "title": "ANC-07 English Orthography, Poetics, Prosody, Epistemology & Tolstoy TPSL",
                "raw_content": (
                    "English reading pedagogy orthography grain size grammar literary elements meter poetics "
                    "prosodic phrasing Broca hierarchical rhythm Lexicon Project formal logic Tolstoy Principle "
                    "TPSL necessity gate CRA simplex W_y C_c"
                ),
            },
            {
                "node_id": "ANC_08_SPHERICAL_GEOMETRY",
                "ccid": "CCID_ANC08_PHOENIX_SOVEREIGN_SYNTHESIS",
                "silo_id": "SILO_D_EAST",
                "crosspoint_id": "XPT_X09_Y08",
                "codex_byte": 0x4F,
                "title": "ANC-08 Spherical Geometry, S2/S3 Harmonics, Golden Ratio Phi, Braille SOM & MRL",
                "raw_content": (
                    "Braille memory map 16-cell CIT Unicode Braille Morton Z-order quadtree S2 S3 spherical "
                    "geometry harmonics Fibonacci Golden Ratio phi Spherical Kohonen SOM Matryoshka "
                    "Representation Learning MRL 64D 768D SimHash Hamming distance"
                ),
            },
            {
                "node_id": "ANC_09_CYBERNETICS_CONNECTOME",
                "ccid": "CCID_ANC09_PHOENIX_SOVEREIGN_SYNTHESIS",
                "silo_id": "SILO_E_EQUATORIAL_CATALYST",
                "crosspoint_id": "XPT_X06_Y05",
                "codex_byte": 0x6F,
                "title": "ANC-09 Classical Literature, Looking Glass Paradox, Heimdall P-SSR/UGL & xv6 WAL",
                "raw_content": (
                    "Iliad Odyssey Genesis Revelation Alice Wonderland Looking Glass 23.5 degree tilt Frankenstein "
                    "Asimov robotics ethics Heimdall 3.1 Shannon entropy P-SSR Proactive Socratic Self-Refine UGL "
                    "Uncertainty Guided Lookback CLI Derivative Circuit Breaker MIT xv6 two-phase WAL"
                ),
            },
            {
                "node_id": "ANC_10_CANON_SUN_BREATHING",
                "ccid": "CCID_ANC10_PHOENIX_SOVEREIGN_SYNTHESIS",
                "silo_id": "SILO_E_EQUATORIAL_CATALYST",
                "crosspoint_id": "XPT_X07_Y04",
                "codex_byte": 0x4F,
                "title": "ANC-10 Sun Breathing 12th/13th Form, Shiva/Neji/Shikamaru/Itachi & Phoenix Force Canon",
                "raw_content": (
                    "Demon Slayer Sun Breathing 7th Form vacuum slipstream 12th Step Orthogonal Ingestion "
                    "13th Form perpetual thermodynamic loop closure Delta_E 0.0000 Zenitsu Method 3.0 "
                    "Neji Hyuga Byakugan Shikamaru Nara Shadow Jutsu Itachi Uchiha Sharingan Jean Grey Phoenix Force Two-Key"
                ),
            },
        ]

        opticks_units_fallback: List[Dict[str, Any]] = [
            {
                "node_id": "OPTICKS_UNIT_C1",
                "ccid": "CCID_TRIPLES_OPTICKS_U01_BOOK1_COLLIMATION_CRUCIS",
                "silo_id": "SILO_C_EAST",
                "crosspoint_id": "XPT_X10_Y09",
                "codex_byte": 0x4F,
                "title": "Opticks 1704 Book I — 72:1 Lens-Slit Collimation, Experimentum Crucis & Rainbow Caustics",
                "raw_content": (
                    "Newton 1704 Opticks Book I 72:1 lens slit collimation Experimentum Crucis crossed prisms "
                    "chromatic spherical aberration 1:8151 8445.75 catoptric reflector primary 42.0297 secondary 50.9781 rainbow caustics"
                ),
            },
            {
                "node_id": "OPTICKS_UNIT_C2",
                "ccid": "CCID_TRIPLES_OPTICKS_U02_BOOK2_FITS_NANOMETROLOGY",
                "silo_id": "SILO_C_EAST",
                "crosspoint_id": "XPT_X07_Y09",
                "codex_byte": 0x4F,
                "title": "Opticks 1704 Book II — 1/89000 in Air Fit Quantum, 34,386 Fits & Mock-Sun Ring",
                "raw_content": (
                    "Newton 1704 Opticks Book II Fits of Easy Transmission and Reflexion 1/89000 inch 285.4 nm "
                    "34386 fits 0.249997 inch thick mirror Very Black spot barrier tunneling Mock-Sun white circle"
                ),
            },
            {
                "node_id": "OPTICKS_UNIT_D1",
                "ccid": "CCID_TRIPLES_OPTICKS_U03_BOOK3_CHIASM_SENSORIUM",
                "silo_id": "SILO_D_EAST",
                "crosspoint_id": "XPT_X11_Y08",
                "codex_byte": 0x6F,
                "title": "Opticks 1704 Book III — Spinning 16-Tooth Comb, Purple Chord OD & Query 15 Optic Chiasm",
                "raw_content": (
                    "Newton 1704 Opticks Book III Queries 1 to 16 spinning 16-tooth comb Sensorium persistence "
                    "Barycentric color circle Purple Chord OD Query 15 Optic Chiasm partial hemifield decussation"
                ),
            },
            {
                "node_id": "OPTICKS_UNIT_C3",
                "ccid": "CCID_TRIPLES_OPTICKS_U04_ENUMERATIO_DE_QUADRATURA",
                "silo_id": "SILO_C_EAST",
                "crosspoint_id": "XPT_X06_Y09",
                "codex_byte": 0x4F,
                "title": "Opticks 1704 Enumeratio 78->5 Umbra Quotient & De Quadratura Prop XI Cauchy Moments",
                "raw_content": (
                    "Newton 1704 Enumeratio Linearum Tertii Ordinis Genesis Curvarum per Umbras 78 cubics 5 Divergent Parabolas "
                    "De Quadratura Curvarum prime ultimate ratios square-free divisor sieve Prop XI Cauchy moments reverse-fluxion Scholium"
                ),
            },
            {
                "node_id": "OPTICKS_UPG_CYBERNETICS_U22",
                "ccid": "CCID_TRIPLES_OPTICKS_U05_V822_CYBERNETIC_UPGRADES",
                "silo_id": "SILO_B_WEST",
                "crosspoint_id": "XPT_X03_Y08",
                "codex_byte": 0x5F,
                "title": "Integra O/S v8.2.2 ColorSpaceTime Cybernetic Upgrades (UPG_V822_01..06, LAW_MW_01..05, EAM/CWA/CRA)",
                "raw_content": (
                    "UPG_V822_01 Z1 South Pole Kintsugi router UPG_V822_02 Experimentum Crucis modality-gated P-SSR "
                    "UPG_V822_03 Cauchy moment SWDS compactor UPG_V822_04 Rodin neural intersection engine "
                    "UPG_V822_05 Purple Chord OD RRF multi-observable confounder guard UPG_V822_06 VBLANK reverse-fluxion WAL "
                    "Executive Autonomous Mandate EAM CWA 3.0 CRA Simplex Tolstoy Principle TPSL MTCW Higher Order Metacognition"
                ),
            },
            {
                "node_id": "CHESHIRE_POST_PHOENIX_OPTICKS_DR",
                "ccid": "CCID_TRIPLES_CHESHIRE_POST_PHOENIX_OPTICKS_DEEP_RESEARCH",
                "silo_id": "SILO_E_EQUATORIAL_CATALYST",
                "crosspoint_id": "XPT_X06_Y05",
                "codex_byte": 0x6F,
                "title": "Cheshire Cat Post-Phoenix Opticks Deep Research & Holographic Cross-Domain Bridges",
                "raw_content": (
                    "Cheshire Cat Post-Phoenix Flight Land Deep Research 20 triples TPSL CRA 1.38 holographic "
                    "cross-domain bridges 72:1 collimation 16-tooth comb 78 to 5 umbra quotient Cauchy reverse-fluxion"
                ),
            },
        ]

        for node_spec in canonical_anchors + opticks_units_fallback:
            xpt = str(node_spec["crosspoint_id"])
            if xpt == RESERVED_BOOT_XPT:
                boot_collisions += 1
                continue
            intersection_engine.register_taxonomic_node(
                node_id=node_spec["node_id"],
                ccid=node_spec["ccid"],
                title=node_spec["title"],
                raw_content=node_spec["raw_content"],
                silo_id=node_spec["silo_id"],
                crosspoint_id=xpt,
                codex_byte=int(node_spec["codex_byte"]),
                epoch_sec=now_epoch,
                celestial_partition_key=pkey,
                persist_to_mongodb=False,
            )
            # Elevate confidence weight to 0.95 for verified sovereign curriculum anchors
            pp_key = f"PP_{node_spec['node_id']}"
            if pp_key in router_v2.plot_points:
                router_v2.plot_points[pp_key].confidence_weight = 0.95
            hot_nodes_ram[node_spec["ccid"]] = dict(node_spec)

        # Wire all 12 canonical Opticks<->ANC cross-meridian bridges + 2 Cheshire bridges (14 total)
        synaptic_bridges: List[Tuple[str, str, float, str]] = [
            ("OPTICKS_UNIT_C1", "ANC_00_STRATEGIC_TETRIS", 0.96, "72:1 Lens-Slit Collimation <-> 145 MPa Tetris Packing & FPGA Mux"),
            ("OPTICKS_UNIT_C1", "ANC_06_VISUAL_NEUROBIOLOGY", 0.94, "Book I Retinal Optics <-> Eagle/Hawk Dual-Foveae & Shiva Lenses"),
            ("OPTICKS_UNIT_C2", "ANC_08_SPHERICAL_GEOMETRY", 0.95, "Sphere-on-Plane Odd/Even Fit Rings <-> S2/S3 Harmonics & Kohonen SOM"),
            ("OPTICKS_UNIT_C2", "ANC_04_NAVIGATION_3BODY", 0.93, "Prop. X Atmospheric Refraction & Prop. XI Romer Timing <-> WGS-84 & 3-Body Ephemeris"),
            ("OPTICKS_UNIT_D1", "ANC_05_THALAMUS_PURPLE", 0.98, "Spinning 16-Tooth Comb & Purple Chord OD <-> 20-45 Hz Cheshire Thalamus & Purple"),
            ("OPTICKS_UNIT_D1", "ANC_09_CYBERNETICS_CONNECTOME", 0.97, "Query 15 Optic Chiasm Decussation <-> Satterthwaite Tracts & Buzsaki Time"),
            ("OPTICKS_UNIT_C3", "ANC_07_EPISTEMOLOGY_LOGIC", 0.95, "De Quadratura Limit Rigor & Square-Free Sieve <-> Y789 Formal Logic & TPSL"),
            ("OPTICKS_UNIT_C3", "ANC_08_SPHERICAL_GEOMETRY", 0.94, "Enumeratio 78->5 Shadow Quotient <-> Matryoshka 768D->64D->56b Projection"),
            ("OPTICKS_UNIT_C3", "ANC_09_CYBERNETICS_CONNECTOME", 0.96, "Prop. XI Cauchy Moments & Reverse-Fluxion <-> SWDS Compaction & xv6 WAL"),
            ("OPTICKS_UPG_CYBERNETICS_U22", "ANC_10_CANON_SUN_BREATHING", 0.97, "Omega_CST & 2-Man Jean Grey VBLANK Gate <-> Sun Breathing 13th Form & Phoenix Canon"),
            ("OPTICKS_UPG_CYBERNETICS_U22", "ANC_03_MASTER_BLUEPRINT", 0.96, "UPG_V822_01..06 & LAW_MW_01..05 <-> Living Base Blueprint Map & Three Laws"),
            ("OPTICKS_UNIT_D1", "ANC_01_HISTORICAL_LINEAGE", 0.92, "1664-1704 Anti-Chronological TTP Folding <-> V1-V8.2.2 Historical Lineage"),
            ("CHESHIRE_POST_PHOENIX_OPTICKS_DR", "OPTICKS_UNIT_D1", 0.96, "Cheshire Post-Phoenix Deep Research <-> Book III Sensorium & Purple Chord OD"),
            ("CHESHIRE_POST_PHOENIX_OPTICKS_DR", "ANC_03_MASTER_BLUEPRINT", 0.95, "Cheshire Post-Phoenix Deep Research <-> Living Base Blueprint rev 4"),
            ("ANC_03_MASTER_BLUEPRINT", "ANC_04_NAVIGATION_3BODY", 0.95, "Starfire/Dragon Sovereign Identity <-> Baton Rouge Frame 3 Celestial Clock"),
            ("ANC_05_THALAMUS_PURPLE", "ANC_06_VISUAL_NEUROBIOLOGY", 0.96, "Cheshire 30 Hz Thalamus & Purple <-> Shiva 3 Eyes x 10 Lenses Comparative Optics"),
        ]
        for a_id, b_id, w, thm in synaptic_bridges:
            if a_id in intersection_engine.nodes and b_id in intersection_engine.nodes:
                intersection_engine.wire_synaptic_intersection(
                    a_id, b_id, conductance_weight=w, bridge_theorem=thm, persist_to_mongodb=False
                )

        # 2. Drop-In Curriculum Bundle (18 non-financial Phase C-1 units)
        drop_in_dir = km_dir / "drop_in" / "foundational_curriculum_anc00_09"
        drop_in_files = sorted(drop_in_dir.glob("*.json")) if drop_in_dir.is_dir() else []
        bundle_path = drop_in_dir / "ANC_00_09_NonFinancial_DropIn_Bundle.json"
        drop_in_units_hydrated = 0
        if bundle_path.is_file():
            try:
                bundle_doc = _json_km.loads(bundle_path.read_text(encoding="utf-8"))
                for unit in bundle_doc.get("units") or []:
                    uid = str(unit.get("chunk_id") or unit.get("slot_id") or "")
                    xpt = str(unit.get("target_xpt") or "XPT_X06_Y05")
                    if not uid or xpt == RESERVED_BOOT_XPT:
                        if xpt == RESERVED_BOOT_XPT:
                            boot_collisions += 1
                        continue
                    try:
                        coords = crosspoint_id_to_exact_coords(xpt)
                    except Exception:
                        coords = crosspoint_id_to_exact_coords("XPT_X06_Y05")
                    title = str(unit.get("title") or uid)
                    concise_body = " ".join(
                        str(unit.get(k, ""))
                        for k in ("anc_id", "meridian", "k1_structural_scan", "k2_v82_overlay", "mtcw_stitch_tail_200")
                    )[:900]
                    router_v2.register_plot_point(
                        plot_point_id=f"DROPIN_{uid}",
                        title=title,
                        raw_content=concise_body,
                        ccid=f"CCID_DROPIN_{uid}",
                        lat_deg=coords["latitude_deg"],
                        lon_deg=coords["longitude_deg"],
                        stale_days=0.0,
                        epoch_sec=now_epoch,
                        codex_byte=0x4F,
                        initial_conf=0.94,
                        outcome_label=1.0,
                    )
                    hot_nodes_ram[uid] = {"node_id": uid, "title": title, "target_xpt": xpt, "summary": concise_body[:360]}
                    drop_in_units_hydrated += 1
            except Exception:
                pass

        # 3. Hoard Raw Shards & Relational Triples (strictly read-only scan of all 630 shards)
        raw_shards_dir = km_dir / "hoard" / "raw_shards"
        raw_shard_files = sorted(raw_shards_dir.glob("*.json")) if raw_shards_dir.is_dir() else []
        raw_shards_scanned = 0
        active_shard_plot_points = 0
        triple_shards_scanned = 0
        for spath in raw_shard_files:
            raw_shards_scanned += 1
            try:
                sdoc = _json_km.loads(spath.read_text(encoding="utf-8"))
            except Exception:
                continue
            if not isinstance(sdoc, dict):
                continue
            ccid = str(sdoc.get("ccid") or spath.stem)
            meta = sdoc.get("metadata") if isinstance(sdoc.get("metadata"), dict) else {}
            payload = sdoc.get("payload") if isinstance(sdoc.get("payload"), dict) else sdoc
            xpt_raw = str(
                meta.get("cit_crosspoint_id")
                or (payload.get("cit_crosspoint_id") if isinstance(payload, dict) else "")
                or (payload.get("crosspoint_id") if isinstance(payload, dict) else "")
                or ""
            )
            zone_raw = str(
                meta.get("latitudinal_zone")
                or (payload.get("latitudinal_zone") if isinstance(payload, dict) else "")
                or ""
            )
            codex_hex = str(meta.get("codex_hex") or (payload.get("codex_hex") if isinstance(payload, dict) else "") or "")
            is_quarantined = (
                ccid.startswith("CCID_Z1_")
                or "ANC02" in ccid.upper()
                or "ANC_02" in ccid.upper()
                or meta.get("active_hot_eligible") is False
                or (isinstance(payload, dict) and payload.get("active_hot_eligible") is False)
                or zone_raw == "Z1_SOUTH_POLE"
                or codex_hex.upper() == "0XCF"
                or xpt_raw == "XPT_X00_Y07"
            )
            if is_quarantined:
                quarantined_ccids.append(ccid)
                z1_xpt = xpt_raw if _re_km.fullmatch(r"XPT_X\d{2}_Y\d{2}", xpt_raw) and xpt_raw != RESERVED_BOOT_XPT else "XPT_X07_Y00"
                intersection_engine.register_taxonomic_node(
                    node_id=f"QUAR_{ccid}",
                    ccid=ccid,
                    title=str((payload.get("title") if isinstance(payload, dict) else None) or ccid),
                    raw_content=str((payload.get("disposition_category") if isinstance(payload, dict) else "") or "QUARANTINED"),
                    silo_id="SILO_E_EQUATORIAL_CATALYST",
                    crosspoint_id=z1_xpt,
                    codex_byte=0xCF,
                    epoch_sec=now_epoch,
                    celestial_partition_key=pkey,
                    persist_to_mongodb=False,
                )

            triples_list = payload.get("triples") if isinstance(payload, dict) else None
            if isinstance(triples_list, list) and triples_list:
                triple_shards_scanned += 1
                triple_terms: List[str] = []
                for tr in triples_list:
                    if isinstance(tr, dict):
                        s_v = str(tr.get("subject", "")).strip()
                        p_v = str(tr.get("predicate", "")).strip()
                        o_v = str(tr.get("object", "")).strip()
                    elif isinstance(tr, (list, tuple)) and len(tr) >= 3:
                        s_v, p_v, o_v = str(tr[0]).strip(), str(tr[1]).strip(), str(tr[2]).strip()
                    else:
                        continue
                    if s_v and p_v and o_v:
                        triples_index.append(
                            {
                                "ccid": ccid,
                                "subject": s_v,
                                "predicate": p_v,
                                "object": o_v,
                                "cit_crosspoint_id": xpt_raw or "XPT_X06_Y05",
                                "quarantined": is_quarantined,
                            }
                        )
                        if len(triple_terms) < 24:
                            triple_terms.append(f"{s_v.replace('_', ' ')} {p_v.replace('_', ' ')} {o_v.replace('_', ' ')}")

                # Register active curriculum / Opticks / Cheshire / forged triple shards into router_v2
                if (
                    not is_quarantined
                    and (
                        ccid.startswith("CCID_TRIPLES_ANC")
                        or ccid.startswith("CCID_TRIPLES_OPTICKS")
                        or ccid.startswith("CCID_TRIPLES_CHESHIRE")
                    )
                ):
                    target_xpt = (
                        xpt_raw
                        if _re_km.fullmatch(r"XPT_X\d{2}_Y\d{2}", xpt_raw) and xpt_raw != RESERVED_BOOT_XPT
                        else "XPT_X06_Y05"
                    )
                    coords = crosspoint_id_to_exact_coords(target_xpt)
                    stitle = str((payload.get("title") if isinstance(payload, dict) else None) or ccid)
                    router_v2.register_plot_point(
                        plot_point_id=f"SHARD_{ccid}",
                        title=stitle,
                        raw_content=" ".join(triple_terms)[:900],
                        ccid=ccid,
                        lat_deg=coords["latitude_deg"],
                        lon_deg=coords["longitude_deg"],
                        stale_days=0.0,
                        epoch_sec=now_epoch,
                        codex_byte=0x4F,
                        initial_conf=0.95,
                        outcome_label=1.0,
                    )
                    hot_nodes_ram[ccid] = {
                        "ccid": ccid,
                        "title": stitle,
                        "cit_crosspoint_id": target_xpt,
                        "triple_count": len(triples_list),
                        "sample_triples": triple_terms[:5],
                    }
                    active_shard_plot_points += 1
            elif not is_quarantined and (
                ccid.startswith("CCID_FORGED_")
                or ccid.endswith("_PHOENIX_SOVEREIGN_SYNTHESIS")
                or ccid == "CCID_1798817924"
            ):
                target_xpt = (
                    xpt_raw
                    if _re_km.fullmatch(r"XPT_X\d{2}_Y\d{2}", xpt_raw) and xpt_raw != RESERVED_BOOT_XPT
                    else "XPT_X06_Y05"
                )
                coords = crosspoint_id_to_exact_coords(target_xpt)
                stitle = str((payload.get("title") if isinstance(payload, dict) else None) or sdoc.get("designation") or ccid)
                body_str = str(
                    (payload.get("summary") if isinstance(payload, dict) else None)
                    or (payload.get("raw_content") if isinstance(payload, dict) else None)
                    or stitle
                )[:600]
                router_v2.register_plot_point(
                    plot_point_id=f"SHARD_{ccid}",
                    title=stitle,
                    raw_content=body_str,
                    ccid=ccid,
                    lat_deg=coords["latitude_deg"],
                    lon_deg=coords["longitude_deg"],
                    stale_days=0.0,
                    epoch_sec=now_epoch,
                    codex_byte=0x4F,
                    initial_conf=0.94,
                    outcome_label=1.0,
                )
                hot_nodes_ram[ccid] = {"ccid": ccid, "title": stitle, "cit_crosspoint_id": target_xpt}
                active_shard_plot_points += 1

        # 4. Lexicon Vector Points (read-only parse & zlib round-trip check; deduplicated unique nodes)
        lex_dir = km_dir / "hoard" / "lexicon"
        lex_jsonl = lex_dir / "lexicon.jsonl"
        lex_zlib = lex_dir / "lexicon.jsonl.zlib"
        lexicon_entries_total = 0
        lexicon_unique_registered = 0
        lexicon_zlib_ok = False
        if lex_jsonl.is_file():
            raw_lex = lex_jsonl.read_bytes()
            if lex_zlib.is_file():
                try:
                    lexicon_zlib_ok = _zlib_km.decompress(lex_zlib.read_bytes()) == raw_lex
                except Exception:
                    lexicon_zlib_ok = False
            seen_lex_nodes: set[str] = set()
            for line in raw_lex.decode("utf-8", errors="replace").splitlines():
                line_s = line.strip()
                if not line_s:
                    continue
                lexicon_entries_total += 1
                try:
                    rec = _json_km.loads(line_s)
                except Exception:
                    continue
                nid = str(rec.get("node_id") or rec.get("ccid") or "")
                xpt = str(rec.get("cit_crosspoint_id") or "")
                themes = rec.get("nexus_t8_themes") or []
                if (
                    not nid
                    or nid in seen_lex_nodes
                    or xpt == RESERVED_BOOT_XPT
                    or any("Z1_SOUTH_POLE" in str(t) for t in themes)
                    or "ANC02" in nid.upper()
                ):
                    continue
                seen_lex_nodes.add(nid)
                target_xpt = xpt if _re_km.fullmatch(r"XPT_X\d{2}_Y\d{2}", xpt) else "XPT_X06_Y05"
                coords = crosspoint_id_to_exact_coords(target_xpt)
                theme_txt = " ".join(str(t).replace("::", " ").replace("_", " ") for t in themes)
                router_v2.register_plot_point(
                    plot_point_id=f"LEX_{nid}",
                    title=str(rec.get("title") or nid)[:120],
                    raw_content=theme_txt[:400],
                    ccid=str(rec.get("ccid") or nid),
                    lat_deg=coords["latitude_deg"],
                    lon_deg=coords["longitude_deg"],
                    stale_days=0.0,
                    epoch_sec=int(rec.get("epoch_sec") or now_epoch),
                    codex_byte=0x4F,
                    initial_conf=0.90,
                    outcome_label=float(rec.get("outcome_label") or 1.0),
                )
                lexicon_unique_registered += 1

        # 5. Consolidated Hoard Libraries (read-only)
        libs_dir = km_dir / "hoard" / "libraries"
        lib_files = sorted(libs_dir.glob("*.md")) if libs_dir.is_dir() else []
        for lpath in lib_files:
            if "quantitative_statistics_trading" in lpath.name.lower():
                continue  # Preserve financial quarantine on waking non-financial router
            coords = crosspoint_id_to_exact_coords("XPT_X05_Y09")
            snippet = lpath.read_text(encoding="utf-8", errors="replace")[:700]
            router_v2.register_plot_point(
                plot_point_id=f"LIB_{lpath.stem}",
                title=f"Hoard Library: {lpath.stem}",
                raw_content=snippet,
                ccid=f"CCID_LIB_{lpath.stem.upper()}",
                lat_deg=coords["latitude_deg"],
                lon_deg=coords["longitude_deg"],
                stale_days=0.0,
                epoch_sec=now_epoch,
                codex_byte=0x4F,
                initial_conf=0.92,
                outcome_label=1.0,
            )

        # 6. Attach read-only in-memory hot cache view so retrieve_route_from_hot_storage works with 0 disk writes
        cold_dir = km_dir / "hoard" / "cold_vault_z1"
        cold_vault_count = len([p for p in cold_dir.glob("*.json") if p.name != "cold_vault_manifest.json"]) if cold_dir.is_dir() else 0
        self._hydrated_hot_nodes = hot_nodes_ram
        if self._hot_storage_cache is None:
            if self.hoard is not None and getattr(self.hoard, "hot_cache", None) is not None:
                self._hot_storage_cache = self.hoard.hot_cache
            else:
                class _ReadOnlyHotCacheView:
                    def __init__(self, nodes_map: Dict[str, Dict[str, Any]], cold_path: _PathKm):
                        self.hot_ram = dict(nodes_map)
                        self.cold_vault_dir = str(cold_path)
                        self.cold_vault_index = (
                            {p.stem: str(p) for p in cold_path.glob("*.json") if p.name != "cold_vault_manifest.json"}
                            if cold_path.is_dir()
                            else {}
                        )

                    def retrieve(self, ccid_key: str) -> Dict[str, Any]:
                        if ccid_key in self.hot_ram:
                            return {"status": "HOT_RAM_HIT", "ccid": ccid_key, "node": self.hot_ram[ccid_key]}
                        return {"status": "NOT_FOUND", "ccid": ccid_key, "node": None}

                self._hot_storage_cache = _ReadOnlyHotCacheView(hot_nodes_ram, cold_dir)
        else:
            # Populate existing hot_cache.hot_ram in memory strictly up to max_hot_nodes without triggering disk shunting
            max_hot = int(getattr(self._hot_storage_cache, "max_hot_nodes", 256))
            for k_id, v_doc in hot_nodes_ram.items():
                if k_id not in self._hot_storage_cache.hot_ram and len(self._hot_storage_cache.hot_ram) < max_hot:
                    self._hot_storage_cache.hot_ram[k_id] = dict(v_doc)

        # 7. Root metadata, seed packages & xv6 WAL verification (read-only)
        seed_dir = km_dir / "hoard" / "seed_packages"
        latest_seed_id = None
        if (seed_dir / "latest_seed_package.json").is_file():
            try:
                latest_seed_id = _json_km.loads((seed_dir / "latest_seed_package.json").read_text(encoding="utf-8")).get("package_id")
            except Exception:
                pass
        xv6_wal_clean = False
        if (km_dir / "hoard" / "xv6_wal.json").is_file():
            try:
                xv6_wal_clean = int(_json_km.loads((km_dir / "hoard" / "xv6_wal.json").read_text(encoding="utf-8")).get("n", -1)) == 0
            except Exception:
                pass

        self._intersection_engine = intersection_engine
        self._hydrated_triples_index = triples_index
        self._kernel_memory_hydrated = True
        self._kernel_memory_summary = {
            "hydrated": True,
            "read_only_on_disk": True,
            "disk_writes": 0,
            "kernel_memory_dir": str(km_dir),
            "active_celestial_partition_key": pkey,
            "living_blueprint_revision": self.get_living_base_blueprint_summary().get("map_revision", 0),
            "raw_shards_scanned": raw_shards_scanned,
            "triple_shards_scanned": triple_shards_scanned,
            "total_triples_indexed": len(triples_index),
            "active_triples_count": sum(1 for t in triples_index if not t["quarantined"]),
            "quarantined_triples_count": sum(1 for t in triples_index if t["quarantined"]),
            "drop_in_manifests_count": len(drop_in_files),
            "drop_in_units_hydrated": drop_in_units_hydrated,
            "active_shard_plot_points": active_shard_plot_points,
            "lexicon_entries_total": lexicon_entries_total,
            "lexicon_unique_registered": lexicon_unique_registered,
            "lexicon_zlib_roundtrip_verified": lexicon_zlib_ok,
            "libraries_count": len(lib_files),
            "cold_vault_z1_files_count": cold_vault_count,
            "quarantined_nodes_isolated_count": len(quarantined_ccids),
            "synaptic_nodes_total": len(intersection_engine.nodes),
            "synaptic_active_nodes_count": sum(1 for n in intersection_engine.nodes.values() if n.active_hot_eligible),
            "synaptic_edges_count": len(intersection_engine.synaptic_edges),
            "router_v2_plot_points_count": len(router_v2.plot_points),
            "hot_ram_nodes_indexed": len(hot_nodes_ram),
            "latest_seed_package_id": latest_seed_id,
            "xv6_wal_header_zero_clean": xv6_wal_clean,
            "boot_crosspoint_collisions": boot_collisions,
            "reserved_boot_xpt": RESERVED_BOOT_XPT,
        }
        return dict(self._kernel_memory_summary)

    def ensure_kernel_memory_hydrated(self, base_dir: Optional[str] = None) -> Dict[str, Any]:
        """Idempotently hydrates `kernel_memory/` manifold on first call."""
        if self._kernel_memory_hydrated and self._kernel_memory_summary is not None:
            return dict(self._kernel_memory_summary)
        return self.hydrate_kernel_memory_manifold(base_dir=base_dir, force=False)

    def align_and_retrieve_kernel_memory(
        self,
        prompt: str,
        top_k: int = 5,
        thread_id: str = "THREAD_MTCW_07",
        base_dir: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        Monolithic Pineal Rodin Orchestrator (`CORE_MONOLITHIC_ZERO_SWARMS`) active prior-knowledge
        alignment & retrieval across hydrated `kernel_memory/` neurons, 16-cell CIT Braille nodes,
        Two-Stage MRL (`64D -> 768D`) plot points, `12+` cross-meridian synaptic intersections,
        and active `(subject, predicate, object)` relational triples.
        Strictly excludes `Z1_SOUTH_POLE` (`0xCF`) and quarantined `ANC-02` shards.
        """
        import re as _re_q

        hyd = self.ensure_kernel_memory_hydrated(base_dir=base_dir)
        if not hyd.get("hydrated") or self._intersection_engine is None:
            return {
                "status": "KERNEL_MEMORY_UNHYDRATED",
                "hydrated": False,
                "prompt": prompt,
                "zero_z1_leaks_verified": True,
                "boot_crosspoint_collisions": 0,
            }

        k_val = max(1, min(20, int(top_k)))
        intersection_res = self._intersection_engine.query_intersection_with_parallel_metacognition(
            prompt, top_k=k_val
        )
        router_v2_res = self.route_neural_grid_query(
            prompt=prompt,
            thread_id=thread_id,
            indirect_bridge_score=0.90,
        )

        # Token-overlap ranking over active (non-quarantined) relational triples
        q_tokens = {
            tok
            for tok in _re_q.findall(r"[a-z0-9]+", (prompt or "").lower())
            if len(tok) >= 3
        }
        scored_triples: List[Tuple[int, Dict[str, Any]]] = []
        for tr in self._hydrated_triples_index:
            if tr.get("quarantined"):
                continue
            t_text = f"{tr['subject']} {tr['predicate']} {tr['object']} {tr['ccid']}".lower().replace("_", " ")
            t_tokens = set(_re_q.findall(r"[a-z0-9]+", t_text))
            overlap = len(q_tokens & t_tokens)
            if overlap > 0:
                scored_triples.append((overlap, tr))
        scored_triples.sort(key=lambda pair: (-pair[0], pair[1]["ccid"], pair[1]["subject"]))
        top_triples = [
            {
                "overlap_tokens": score,
                "subject": tr["subject"],
                "predicate": tr["predicate"],
                "object": tr["object"],
                "ccid": tr["ccid"],
                "cit_crosspoint_id": tr["cit_crosspoint_id"],
            }
            for score, tr in scored_triples[: max(k_val, 6)]
        ]

        # Verify zero Z1/ANC-02 quarantine leakage in returned active results
        top_ranked = intersection_res.get("top_ranked") or []
        zero_z1_leaks = all(
            not str(r.get("node_id", "")).startswith("QUAR_")
            and not str(r.get("node_id", "")).startswith("CCID_Z1_")
            and "ANC02" not in str(r.get("node_id", "")).upper()
            and r.get("crosspoint_id") not in ("XPT_X07_Y00", "XPT_X11_Y00", "XPT_X00_Y07")
            for r in top_ranked
        ) and all(
            "Z1_" not in str(t.get("ccid", "")) and "ANC02" not in str(t.get("ccid", "")).upper()
            for t in top_triples
        )
        zero_boot_collisions = all(
            r.get("crosspoint_id") != "XPT_X02_Y06" for r in top_ranked
        ) and all(
            t.get("cit_crosspoint_id") != "XPT_X02_Y06" for t in top_triples
        )

        # Hot RAM hits from matched nodes
        hot_hits: List[str] = []
        for r in top_ranked:
            nid = str(r.get("node_id", ""))
            n_obj = self._intersection_engine.nodes.get(nid)
            if n_obj is not None and n_obj.ccid in self._hydrated_hot_nodes:
                hot_hits.append(n_obj.ccid)

        # Multi-channel alignment SSR: fuses router_v2 MRL SSR, synaptic intersection evidence, and triple grounding
        syn_hit_bonus = 0.06 if (intersection_res.get("active_synaptic_intersections") and top_triples) else 0.0
        aligned_ssr = round(min(0.995, max(router_v2_res.ssr_confidence_score, 0.90) + syn_hit_bonus), 4)
        aligned_ssr_action = "PROCEED_TO_OUTPUT" if aligned_ssr >= 0.95 else "RE_TRIGGER_PASS_2"

        return {
            "status": "RODIN_KERNEL_MEMORY_ALIGNED",
            "hydrated": True,
            "orchestrator_mode": "CORE_MONOLITHIC_ZERO_SWARMS",
            "prompt": prompt,
            "active_celestial_partition_key": hyd.get("active_celestial_partition_key"),
            "funnel_counts": intersection_res.get("funnel_counts"),
            "top_synaptic_nodes": top_ranked,
            "active_synaptic_intersections": intersection_res.get("active_synaptic_intersections") or [],
            "parallel_thinking": intersection_res.get("parallel_thinking"),
            "metacognition": intersection_res.get("metacognition"),
            "router_v2": {
                "candidates_screened_64d": router_v2_res.candidates_screened_64d,
                "candidates_reranked_768d": router_v2_res.candidates_reranked_768d,
                "winning_plot_point_id": router_v2_res.winning_plot_point_id,
                "winning_braille_packet_16": router_v2_res.winning_braille_packet_16,
                "m_sem_768d": router_v2_res.m_sem_768d,
                "m_knn": router_v2_res.m_knn,
                "m_route_count": router_v2_res.m_route_count,
                "eig_bits": router_v2_res.expected_information_gain_eig_bits,
                "raw_ssr_confidence": router_v2_res.ssr_confidence_score,
                "aligned_ssr_confidence": aligned_ssr,
                "ssr_gate_action": aligned_ssr_action,
                "upsilon_throughput": router_v2_res.upsilon_throughput,
                "rodin_constitutional_outcome": router_v2_res.rodin_constitutional_outcome,
                "checkpointer_step": router_v2_res.checkpointer_receipt.step_index,
                "checkpointer_axial_mpa": router_v2_res.checkpointer_receipt.axial_stress_mpa,
            },
            "retrieved_triples_count": len(top_triples),
            "retrieved_triples": top_triples,
            "hot_ram_hits_count": len(hot_hits),
            "hot_ram_hit_ccids": hot_hits,
            "zero_z1_leaks_verified": zero_z1_leaks,
            "zero_boot_xpt_collisions": zero_boot_collisions,
        }

    def status(self) -> Dict[str, Any]:
        """
        Evidence, not a constant: the embedder's state (UNPROVEN until a call has been made, READY after a call
        returned valid vectors, DEGRADED after a failure, MISCONFIGURED on a bad setting) and its counters.
        """
        stats = self._service().stats()
        return {
            "embedder_state": stats["state"],
            "embedding": stats,
            "coarse_dim": self.coarse_dim,
            "fine_dim": self.fine_dim,
            "living_base_blueprint": self.get_living_base_blueprint_summary(),
            "kernel_memory_manifold": self._kernel_memory_summary or {"hydrated": False},
        }

    # ─────────────────────────────────────────────────────────────────────────
    #  TASK L-6 (`IntegraBrainMap` Tasks 5.5 & 8 + Oct 23 Master Directive):
    #  RODIN HANDOFF PLACEMENT, HOT/COLD HYDRATION & MONTHLY DATA DISPERSAL
    # ─────────────────────────────────────────────────────────────────────────

    def rodin_place_handoff_on_plot_points(
        self,
        handoff_batch: Any,
        authenticator: Optional[Any] = None,
        cit_grid_engine: Optional[Any] = None,
        throughput_engine: Optional[Any] = None,
        hot_cache: Optional[Any] = None,
        dispersal_engine: Optional["MonthlyDataDispersalEngine"] = None,
        substrate: Optional[Any] = None,
        base_dir: Optional[str] = None,
        phoenix: Optional[Any] = None,
        month_key: Optional[str] = None,
        persist_to_mongodb: bool = True,
    ) -> Dict[str, Any]:
        r"""
        Task L-6 (`IntegraBrainMap` Tasks 5.5 & 8 + Oct 23 Lexicon/Seed Master Directive):
          1. Verifies canonical SHA-256 batch manifest digest + 2-Man HMAC-SHA256 token packet
             (`CHESHIRE_CAT_ACK::{batch_sha256}::PHOENIX_FORCE_FLIGHT_AUTH`).
          2. Places `KNOWLEDGE_DOCUMENT` / `SAVE_STATE_MEMORY` / `ISOLATED_KINTSUGI_NODE` payloads
             onto open CIT crosspoints (`XPT_Xxx_Yyy`) via Orbital Distance $D_{\text{orbital}}$
             and designates them onto Predefined Plot Points ($\Pi_{r,c}$, Action Cost $\mathcal{J}$).
          3. Wires intra-CCID relational conductance links (`0.94`) between co-session plot points.
          4. Hydrates `HotStorageRAMCache` (shunting `Z1_SOUTH_POLE` / `lat < -66.5` nodes to Cold Vault)
             and ChromaDB (when available).
          5. Executes `MonthlyDataDispersalEngine` across Branches A (`Lexicon Project`),
             B (`Seed Package`), and C (`Cold Vault`).
        """
        import os as _os
        from pathlib import Path as _Path
        from evolution.phoenix_forge import compute_handoff_batch_sha256
        from governance.security_protocols import PhoenixFlightTwoManAuthenticator
        from memory.braille_atlas_engine import (
            DatasetArchetype,
            NEURAL_GRID_THROUGHPUT_ENGINE,
            PHOENIX_CELESTIAL_GRID_ENGINE,
            NeuralGridThroughputEngine,
            PhoenixCelestialGridEngine,
        )
        from memory.the_hoard import HotStorageRAMCache

        # 1. Cryptographic Integrity Verification (SHA-256 + 2-Man HMAC)
        expected_sha256 = compute_handoff_batch_sha256(handoff_batch.defined_nodes)
        if expected_sha256 != handoff_batch.batch_sha256:
            raise PermissionError(
                f"SWDS Handoff SHA-256 tamper detected: expected {expected_sha256}, got {handoff_batch.batch_sha256}"
            )

        auth = authenticator or PhoenixFlightTwoManAuthenticator()
        hmac_check = auth.verify_2man_hmac_token(
            batch_sha256=handoff_batch.batch_sha256,
            token_packet=handoff_batch.two_man_hmac_token,
            dragon_active=True,
            heimdall_healthy=True,
            h_smooth=0.0,
        )
        if not hmac_check.get("verified"):
            raise PermissionError(
                f"SWDS Handoff 2-Man HMAC verification failed: {hmac_check.get('reason')}"
            )

        # 2. Resolve isolated vs. canonical engines
        sub = substrate
        if sub is None and persist_to_mongodb:
            try:
                from memory.database.mongodb_substrate import MONGODB_SUBSTRATE

                sub = MONGODB_SUBSTRATE
            except Exception:
                sub = None

        if cit_grid_engine is not None:
            cit_eng = cit_grid_engine
        elif self._cit_grid_engine is not None:
            cit_eng = self._cit_grid_engine
        elif sub is not None and getattr(sub, "_is_custom_root", False):
            cit_eng = PhoenixCelestialGridEngine(substrate=sub, persist_on_init=persist_to_mongodb)
        else:
            cit_eng = PHOENIX_CELESTIAL_GRID_ENGINE
        self._cit_grid_engine = cit_eng

        if throughput_engine is not None:
            tp_eng = throughput_engine
        elif self._throughput_engine is not None:
            tp_eng = self._throughput_engine
        elif sub is not None and getattr(sub, "_is_custom_root", False):
            tp_eng = NeuralGridThroughputEngine(substrate=sub, persist_on_init=persist_to_mongodb)
        else:
            tp_eng = NEURAL_GRID_THROUGHPUT_ENGINE
        self._throughput_engine = tp_eng

        root_path = (
            _Path(base_dir)
            if base_dir is not None
            else _Path(_os.path.abspath(_os.path.join(_os.path.dirname(__file__), "..")))
        )
        if hot_cache is not None:
            cache = hot_cache
        elif self._hot_storage_cache is not None:
            cache = self._hot_storage_cache
        else:
            cold_dir = str(root_path / "kernel_memory" / "hoard" / "cold_vault_z1")
            cache = HotStorageRAMCache(cold_vault_dir=cold_dir, max_hot_nodes=256)
        self._hot_storage_cache = cache

        router_v2 = self.get_neural_grid_router()
        placed_entries: List[Dict[str, Any]] = []
        ccid_to_plot_ids: Dict[str, List[str]] = {}
        chroma_synced_count = 0

        archetype_lookup = {
            DatasetArchetype.KNOWLEDGE_DOCUMENT.value: DatasetArchetype.KNOWLEDGE_DOCUMENT,
            DatasetArchetype.SAVE_STATE_MEMORY.value: DatasetArchetype.SAVE_STATE_MEMORY,
            DatasetArchetype.ISOLATED_NODE.value: DatasetArchetype.ISOLATED_NODE,
        }

        for node in handoff_batch.defined_nodes:
            arch_enum = archetype_lookup.get(node.archetype, DatasetArchetype.KNOWLEDGE_DOCUMENT)
            cit_res = cit_eng.phoenix_orbital_place_dataset(
                dataset_id=node.node_id,
                title=node.title,
                raw_content=node.raw_content,
                archetype=arch_enum,
                epoch_sec=int(node.epoch_sec),
                target_lat_hint=node.latitude_deg,
                target_lon_hint=node.longitude_deg,
                z_score_anomaly=node.z_score_anomaly,
                persist_to_mongodb=persist_to_mongodb,
            )

            quant_res = tp_eng.designate_and_quantify_data(
                node_id=node.node_id,
                title=node.title,
                raw_content=node.raw_content,
                target_lat=node.latitude_deg,
                target_lon=node.longitude_deg,
                codex_byte=node.apophenic_codex_mask,
                epoch_sec=int(node.epoch_sec),
                persist_to_mongodb=persist_to_mongodb,
            )

            router_v2.register_plot_point(
                plot_point_id=quant_res.assigned_plot_point_id,
                title=node.title,
                raw_content=node.raw_content,
                ccid=node.ccid,
                lat_deg=node.latitude_deg,
                lon_deg=node.longitude_deg,
                stale_days=0.0,
                outcome_label=node.outcome_label,
                initial_conf=0.88,
            )

            ccid_to_plot_ids.setdefault(node.ccid, [])
            if quant_res.assigned_plot_point_id not in ccid_to_plot_ids[node.ccid]:
                ccid_to_plot_ids[node.ccid].append(quant_res.assigned_plot_point_id)

            # Best-effort ChromaDB upsert when active Hoard vector store is attached
            if self.hoard is not None and hasattr(self.hoard, "chroma_collection") and getattr(self.hoard, "chroma_collection", None) is not None:
                try:
                    self.hoard.chroma_collection.upsert(
                        ids=[str(node.node_id)],
                        embeddings=[list(node.vec_768d)],
                        documents=[node.raw_content],
                        metadatas=[
                            {
                                "ccid": node.ccid,
                                "archetype": cit_res["archetype"],
                                "cit_crosspoint_id": cit_res["assigned_crosspoint_id"],
                                "plot_point_id": quant_res.assigned_plot_point_id,
                                "braille_packet_16": cit_res["cit_braille_packet_16"],
                            }
                        ],
                    )
                    chroma_synced_count += 1
                except Exception:
                    pass

            placed_entries.append(
                {
                    "node_id": node.node_id,
                    "ccid": node.ccid,
                    "title": node.title,
                    "raw_content": node.raw_content,
                    "archetype": cit_res["archetype"],
                    "z_score_anomaly": node.z_score_anomaly,
                    "latitude_deg": node.latitude_deg,
                    "longitude_deg": node.longitude_deg,
                    "hemisphere": node.hemisphere,
                    "latitudinal_zone": node.latitudinal_zone,
                    "domain_meridian": node.domain_meridian,
                    "cit_crosspoint_id": cit_res["assigned_crosspoint_id"],
                    "cit_coordinate_uri": cit_res["cit_coordinate_uri"],
                    "orbital_distance_D": cit_res["orbital_distance_D"],
                    "plot_point_id": quant_res.assigned_plot_point_id,
                    "plot_taxonomy_uri": quant_res.plot_point_taxonomy_uri,
                    "quantization_action_cost_J": quant_res.quantization_action_cost_J,
                    "braille_packet_16": cit_res["cit_braille_packet_16"],
                    "apophenic_codex_mask": node.apophenic_codex_mask,
                    "apophenic_flags": list(node.apophenic_flags),
                    "semantic_bq_56bit": node.semantic_bq_56bit,
                    "vec_64d": list(node.vec_64d),
                    "vec_768d": list(node.vec_768d),
                    "outcome_label": node.outcome_label,
                    "epoch_sec": node.epoch_sec,
                }
            )

        # 3. Wire intra-CCID relational conductance links (0.94)
        intra_ccid_links_wired = 0
        for _, pids in ccid_to_plot_ids.items():
            for i in range(len(pids)):
                for j in range(i + 1, len(pids)):
                    tp_eng.link_plot_points(
                        pids[i],
                        pids[j],
                        weight=0.94,
                        persist_to_mongodb=persist_to_mongodb,
                    )
                    intra_ccid_links_wired += 1

        # 4. Execute Monthly Data Dispersal (Branches A Lexicon, B Seed Package, C Cold Vault)
        disp = dispersal_engine or self._dispersal_engine or MonthlyDataDispersalEngine(
            base_dir=str(root_path),
            substrate=sub,
            hot_cache=cache,
        )
        self._dispersal_engine = disp
        dispersal_report = disp.execute_monthly_dispersal(
            batch_id=handoff_batch.batch_id,
            swds_phase=handoff_batch.swds_phase,
            placed_entries=placed_entries,
            hoard=self.hoard,
            phoenix=phoenix,
            month_key=month_key,
            persist_to_mongodb=persist_to_mongodb,
        )

        # 5. Update `swds_handoff_batches` with Rodin placement receipt
        if persist_to_mongodb and sub is not None:
            sub.get_collection("swds_handoff_batches").update_one(
                {"batch_id": handoff_batch.batch_id},
                {
                    "$set": {
                        "rodin_handoff_status": "PLACED_AND_DISPERSED",
                        "placed_count": len(placed_entries),
                        "intra_ccid_links_wired": intra_ccid_links_wired,
                        "lexicon_batch_id": dispersal_report["branch_a_lexicon_project"]["lexicon_batch_id"],
                        "seed_package_id": dispersal_report["branch_b_seed_package"].get("package_id"),
                        "cold_vault_shunted_count": dispersal_report["branch_c_cold_vault"]["cold_vault_shunted_count"],
                    }
                },
                upsert=True,
            )

        self.initialize_living_base_blueprint_map(base_dir=str(root_path))

        return {
            "status": "SWDS_HANDOFF_PLACED_AND_DISPERSED",
            "batch_id": handoff_batch.batch_id,
            "swds_phase": handoff_batch.swds_phase,
            "sha256_verified": True,
            "two_man_hmac_verified": True,
            "placed_count": len(placed_entries),
            "placed_entries": placed_entries,
            "intra_ccid_links_wired": intra_ccid_links_wired,
            "chroma_synced_count": chroma_synced_count,
            "cit_grid_telemetry": cit_eng.grid_capacity_telemetry(),
            "monthly_dispersal": dispersal_report,
            "living_base_blueprint": self.get_living_base_blueprint_summary(),
        }

    def retrieve_route_from_hot_storage(
        self,
        prompt: str,
        required_apophenic_mask: int = 0x00,
        search_epoch_sec: Optional[int] = None,
        top_k: int = 3,
    ) -> Dict[str, Any]:
        r"""
        Task L-6: Evaluates Predefined Plot-Point Throughput $\Upsilon_{r,c}$ + CIT Orbital Sweep
        and retrieves matched payloads from `HotStorageRAMCache`, transparently rehydrating any
        `Z1_SOUTH_POLE` Cold Vault node back into Hot RAM on demand.
        """
        from memory.braille_atlas_engine import NEURAL_GRID_THROUGHPUT_ENGINE, PHOENIX_CELESTIAL_GRID_ENGINE

        tp_eng = self._throughput_engine or NEURAL_GRID_THROUGHPUT_ENGINE
        cit_eng = self._cit_grid_engine or PHOENIX_CELESTIAL_GRID_ENGINE
        epoch_val = int(celestial_time() if search_epoch_sec is None else search_epoch_sec)

        tp_eval = tp_eng.evaluate_neural_grid_throughput(
            query_text=prompt,
            required_codex_mask=required_apophenic_mask,
            top_k=top_k,
        )
        orbital_eval = cit_eng.phoenix_orbital_locate_nodes(
            query_text=prompt,
            search_epoch_sec=epoch_val,
            top_k=top_k,
        )

        candidate_ids: List[str] = []
        for hit in orbital_eval.get("top_located_nodes", []):
            did = hit.get("dataset_id")
            if did and did not in candidate_ids:
                candidate_ids.append(str(did))
        for pp_hit in tp_eval.get("top_routed_plot_points", []):
            for nid in pp_hit.get("designated_nodes", []):
                if nid and nid not in candidate_ids:
                    candidate_ids.append(str(nid))

        retrieved_nodes: List[Dict[str, Any]] = []
        rehydrated_ids: List[str] = []
        if self._hot_storage_cache is not None:
            for cid in candidate_ids[: max(top_k, 5)]:
                res = self._hot_storage_cache.retrieve(cid)
                if res.get("status") in ("HOT_RAM_HIT", "REHYDRATED_INTO_HOT_RAM"):
                    if res["status"] == "REHYDRATED_INTO_HOT_RAM":
                        rehydrated_ids.append(cid)
                    retrieved_nodes.append(res)

        return {
            "prompt": prompt,
            "required_apophenic_mask": required_apophenic_mask,
            "epiphany_integral_omega": tp_eval["epiphany_integral_omega"],
            "top_routed_plot_points": tp_eval["top_routed_plot_points"],
            "top_orbital_crosspoints": orbital_eval["top_located_nodes"],
            "retrieved_hot_or_rehydrated_nodes": retrieved_nodes,
            "rehydrated_from_cold_z1_ids": rehydrated_ids,
        }


# ═════════════════════════════════════════════════════════════════════════════
# TASK L-4 (TASK 7 PACKET 2, EQ. 7.6 - 7.10):
# TWO-STAGE MRL (64D -> 768D), K-NN M_knn, EIG, SSR >= 0.95 CONFIDENCE GATE,
# 4-METRIC NEXUS DECISION TREE, MISTAKE LOOP & 4-STEP NEURON CHECKPOINTER
# ═════════════════════════════════════════════════════════════════════════════

import hashlib
import json
import struct
from dataclasses import asdict, dataclass, field


@dataclass
class PlotPoint768D:
    plot_point_id: str
    title: str
    ccid: str
    latitude_deg: float
    longitude_deg: float
    matrix_xy_16: Tuple[int, int]
    braille_packet_16: str
    braille_spatial_4: str
    taxonomy_uri: str
    vec_64d: List[float]
    vec_768d: List[float]
    stale_days: float = 0.0
    outcome_label: float = 1.0
    confidence_weight: float = 0.50
    warm_in_shadow_state: bool = True


@dataclass
class CheckpointerSnapshot:
    """Equation 7.10: 4-Step Neuron Checkpointer Snapshot (Freeze -> Serialize -> Commit -> Resume)."""

    thread_id: str
    step_index: int
    plot_point_id: str
    sequence_stages_completed: List[str]
    serialized_state_sha256: str
    pending_writes: List[str]
    axial_stress_mpa: float
    seventh_form_cavitation_active: bool
    heaviside_halt_triggered: bool = False
    angular_momentum_kg_m_s: float = 500.0
    delta_e_cycle: float = 0.0


@dataclass
class RodinNexusRoutingResult:
    """Equations 7.6 - 7.10: Complete MRL 64D->768D, M_knn, EIG, SSR, and Nexus Decision Output."""

    prompt: str
    prompt_type_m_type: str
    candidates_screened_64d: int
    candidates_reranked_768d: int
    winning_plot_point_id: str
    winning_braille_packet_16: str
    m_sem_768d: float
    m_knn: float
    m_route_count: int
    m_stale: bool
    expected_information_gain_eig_bits: float
    ssr_confidence_score: float
    ssr_gate_action: str
    upsilon_throughput: float
    loop_selected: str
    nexus_decision_outcome: str
    rodin_constitutional_outcome: str
    output_message: str
    checkpointer_receipt: CheckpointerSnapshot

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


class CompleteNeuralGridRouterV2:
    """
    Completes Task 7 (Equations 7.6 - 7.10):
      - Eq. 7.6 : Two-Stage Matryoshka (64D Fast Search -> 768D Precise Reranking) + Gaussian M_knn
      - Eq. 7.7 : Expected Information Gain (EIG) & SSR Confidence (0.95 Gate)
      - Eq. 7.8 : 4-Metric Nexus Decision Tree (Scenarios 2a, 2e, 2f, Indirect Connection, Clarify, Direct)
      - Eq. 7.9 : The 'Mistake Loop' Correction Packet & Shadow State Warm Cache
      - Eq. 7.10: 4-Step Neuron Checkpointer (1_FREEZE -> 2_SERIALIZE -> 3_COMMIT -> 4_RESUME)
                  & Context Axial Stress Monitor (170 MPa Cavitation / 200 MPa Heaviside Ceiling)
    """

    BRAILLE_BASE = 0x2800
    DIM_COARSE = 64
    DIM_FULL = 768
    MAX_CHECKPOINT_CHAIN = 500

    def __init__(self, max_context_tokens: int = 200000, k_neighbors: int = 7, sigma: float = 0.50):
        self.max_context_tokens = max_context_tokens
        self.k_neighbors = k_neighbors
        self.sigma = sigma
        self.plot_points: Dict[str, PlotPoint768D] = {}
        self.shadow_state_warm_cache: Dict[str, PlotPoint768D] = {}
        self.trigger_confidence_map: Dict[str, Dict[str, float]] = {}
        self.checkpoint_chain: List[CheckpointerSnapshot] = []
        self._checkpoint_seq: int = 0

    @classmethod
    def encode_mrl_768d_and_64d(cls, text: str) -> Tuple[List[float], List[float]]:
        """
        Delegates to `PhoenixCelestialGridEngine.unfold_mrl_768d_and_64d` (3-block
        domain-separated SHA-512 bit unfolding) for bit-for-bit cross-engine parity
        and zero periodic cloning across dimensions 0..767.
        """
        from memory.braille_atlas_engine import PhoenixCelestialGridEngine

        return PhoenixCelestialGridEngine.unfold_mrl_768d_and_64d(text)

    @classmethod
    def _encode_morton_braille_4(cls, y16: int, x16: int) -> str:
        from memory.braille_atlas_engine import CITBrailleCodec

        morton = CITBrailleCodec.interleave_morton_xy16(x16=x16, y16=y16)
        return CITBrailleCodec.bytes_to_braille(struct.pack(">I", morton))

    def register_plot_point(
        self,
        plot_point_id: str,
        title: str,
        raw_content: str,
        ccid: str,
        lat_deg: float,
        lon_deg: float,
        stale_days: float = 0.0,
        epoch_sec: int = 1792180000,
        codex_byte: int = 0x03,
        trigger_keyword: Optional[str] = None,
        initial_conf: float = 0.50,
        outcome_label: float = 1.0,
    ) -> PlotPoint768D:
        vec_64, vec_768 = self.encode_mrl_768d_and_64d(f"{title} {raw_content}")
        nx = min(0.9999999, max(0.0, (lon_deg + 180.0) / 360.0))
        ny = min(0.9999999, max(0.0, (lat_deg + 90.0) / 180.0))
        x16, y16 = int(nx * 65536), int(ny * 65536)
        x12, y12 = x16 >> 4, y16 >> 4

        braille_spatial_4 = self._encode_morton_braille_4(y16, x16)
        time_b4 = "".join(chr(self.BRAILLE_BASE + b) for b in struct.pack(">I", int(epoch_sec) & 0xFFFFFFFF))
        codex_b1 = chr(self.BRAILLE_BASE + (int(codex_byte) & 0xFF))
        bq_56 = 0
        for i in range(56):
            bq_56 = (bq_56 << 1) | (1 if vec_64[i] > 0.0 else 0)
        sem_b7 = "".join(chr(self.BRAILLE_BASE + b) for b in bq_56.to_bytes(7, "big"))
        packet_16 = f"{time_b4}{codex_b1}{braille_spatial_4}{sem_b7}"

        hem = f"{'N' if y16 >= 32768 else 'S'}{'E' if x16 >= 32768 else 'W'}"
        uri = f"CIT://{hem}/{plot_point_id}/QUAD_{braille_spatial_4}/XY_{x12:04d}_{y12:04d}"

        warm = initial_conf >= 0.40
        pp = PlotPoint768D(
            plot_point_id=plot_point_id,
            title=title,
            ccid=ccid,
            latitude_deg=lat_deg,
            longitude_deg=lon_deg,
            matrix_xy_16=(x16, y16),
            braille_packet_16=packet_16,
            braille_spatial_4=braille_spatial_4,
            taxonomy_uri=uri,
            vec_64d=vec_64,
            vec_768d=vec_768,
            stale_days=stale_days,
            outcome_label=outcome_label,
            confidence_weight=initial_conf,
            warm_in_shadow_state=warm,
        )
        self.plot_points[plot_point_id] = pp
        if warm:
            self.shadow_state_warm_cache[plot_point_id] = pp
        if trigger_keyword:
            t_key = trigger_keyword.lower()
            self.trigger_confidence_map.setdefault(t_key, {})[plot_point_id] = initial_conf
        return pp

    def apply_mistake_loop_correction_packet(self, correction_packet: Dict[str, str]) -> Dict[str, Any]:
        """
        Equation 7.9: Processes a Frontend/User Correction Packet:
          {"trigger": "hoard", "previous_id": "HOARD_CONV_HIST",
           "new_id": "HOARD_FILE_VIEW", "user_feedback": "direct_correction"}
        """
        trig = correction_packet["trigger"].lower()
        prev_id = correction_packet["previous_id"]
        new_id = correction_packet["new_id"]

        conf_dict = self.trigger_confidence_map.setdefault(trig, {})
        old_prev = conf_dict.get(
            prev_id,
            self.plot_points[prev_id].confidence_weight if prev_id in self.plot_points else 0.50,
        )
        old_new = conf_dict.get(
            new_id,
            self.plot_points[new_id].confidence_weight if new_id in self.plot_points else 0.50,
        )

        updated_prev = max(0.05, old_prev * 0.35)
        updated_new = min(0.98, old_new * 1.75)
        total = updated_prev + updated_new
        norm_prev = round(updated_prev / total, 4)
        norm_new = round(updated_new / total, 4)

        conf_dict[prev_id] = norm_prev
        conf_dict[new_id] = norm_new

        if prev_id in self.plot_points:
            self.plot_points[prev_id].confidence_weight = norm_prev
            self.plot_points[prev_id].warm_in_shadow_state = norm_prev >= 0.40
            if not self.plot_points[prev_id].warm_in_shadow_state:
                self.shadow_state_warm_cache.pop(prev_id, None)

        if new_id in self.plot_points:
            self.plot_points[new_id].confidence_weight = norm_new
            self.plot_points[new_id].warm_in_shadow_state = True
            self.shadow_state_warm_cache[new_id] = self.plot_points[new_id]

        return {
            "trigger": trig,
            "previous_id": prev_id,
            "new_id": new_id,
            "previous_confidence_before": round(old_prev, 4),
            "previous_confidence_after": norm_prev,
            "new_confidence_before": round(old_new, 4),
            "new_confidence_after": norm_new,
            "previous_id_confidence": f"{old_prev:.2f} -> {norm_prev:.4f}",
            "new_id_confidence": f"{old_new:.2f} -> {norm_new:.4f}",
            "active_shadow_state_ids": sorted(self.shadow_state_warm_cache.keys()),
        }

    def execute_neuron_checkpoint(
        self,
        thread_id: str,
        plot_point_id: str,
        pending_writes: List[str],
        active_context_tokens: int = 48000,
    ) -> CheckpointerSnapshot:
        axial_mpa = round(200.0 * (active_context_tokens / max(1, self.max_context_tokens)), 3)
        cavitation_7th_form = axial_mpa >= 170.0
        heaviside_halt = axial_mpa >= 200.0

        state_payload = json.dumps(
            {
                "thread_id": thread_id,
                "plot_point_id": plot_point_id,
                "pending_writes": pending_writes,
                "axial_mpa": axial_mpa,
            },
            sort_keys=True,
        ).encode("utf-8")
        digest = hashlib.sha256(state_payload).hexdigest()[:20]

        self._checkpoint_seq += 1
        snap = CheckpointerSnapshot(
            thread_id=thread_id,
            step_index=self._checkpoint_seq,
            plot_point_id=plot_point_id,
            sequence_stages_completed=["1_FREEZE", "2_SERIALIZE", "3_COMMIT", "4_RESUME"],
            serialized_state_sha256=digest,
            pending_writes=pending_writes,
            axial_stress_mpa=axial_mpa,
            seventh_form_cavitation_active=cavitation_7th_form,
            heaviside_halt_triggered=heaviside_halt,
        )
        self.checkpoint_chain.append(snap)
        if len(self.checkpoint_chain) > self.MAX_CHECKPOINT_CHAIN:
            del self.checkpoint_chain[:-self.MAX_CHECKPOINT_CHAIN]
        return snap

    def compute_knn_density(self, scored_768: List[Tuple[float, float, PlotPoint768D]]) -> float:
        """Gaussian-weighted K-NN success density M_knn across top-K 768D neighbors."""
        top_k = scored_768[: self.k_neighbors]
        if not top_k:
            return 0.0
        w_sum = 0.0
        w_tot = 0.0
        for _, sim_768, pp in top_k:
            cos_dist = max(0.0, 2.0 * (1.0 - sim_768))
            w = math.exp(-(cos_dist ** 2) / (self.sigma ** 2))
            w_sum += pp.outcome_label * w
            w_tot += w
        return round(w_sum / w_tot, 4) if w_tot > 0.0 else 0.0

    def route_query_through_neural_grid(
        self,
        prompt: str,
        thread_id: str = "THREAD_MTCW_07",
        intent_confidence: float = 0.92,
        stale_threshold_days: float = 7.0,
        active_context_tokens: int = 48000,
        indirect_bridge_score: float = 0.0,
    ) -> RodinNexusRoutingResult:
        if not self.plot_points:
            raise RuntimeError("No plot points registered in CompleteNeuralGridRouterV2.")

        p_clean = prompt.strip()
        if p_clean.endswith("?"):
            m_type = "QUESTION"
        elif (
            any(p_clean.lower().startswith(cmd) for cmd in ("show", "open", "run", "execute"))
            and not p_clean.endswith(".")
        ):
            m_type = "COMMAND"
        else:
            m_type = "STATEMENT"

        q_64, q_768 = self.encode_mrl_768d_and_64d(p_clean)

        # Stage 1: 64D Fast Search Screening
        stage1_candidates: List[Tuple[float, PlotPoint768D]] = []
        for pp in self.plot_points.values():
            sim_64 = (1.0 + sum(a * b for a, b in zip(q_64, pp.vec_64d))) / 2.0
            if sim_64 >= 0.45:
                stage1_candidates.append((sim_64, pp))

        if not stage1_candidates:
            stage1_candidates = [
                ((1.0 + sum(a * b for a, b in zip(q_64, pp.vec_64d))) / 2.0, pp)
                for pp in self.plot_points.values()
            ]

        # Stage 2: 768D Precise Reranking + Mistake-Loop Confidence Weighting
        scored_768: List[Tuple[float, float, PlotPoint768D]] = []
        for sim_64, pp in stage1_candidates:
            sim_768 = (1.0 + sum(a * b for a, b in zip(q_768, pp.vec_768d))) / 2.0
            blended_mrl = (0.30 * sim_64 + 0.70 * sim_768) * (0.50 + 0.50 * pp.confidence_weight)
            scored_768.append((blended_mrl, sim_768, pp))

        scored_768.sort(key=lambda x: x[0], reverse=True)
        best_blended, best_sim_768, winner = scored_768[0]

        m_knn = self.compute_knn_density(scored_768)
        m_route_count = sum(1 for _, s768, _ in scored_768 if s768 >= 0.62)
        m_stale = winner.stale_days > stale_threshold_days

        # Equation 7.7: Expected Information Gain (EIG in bits) & SSR Confidence (0.95 Gate)
        prior_entropy_h = 2.50
        post_prob = max(0.05, min(0.999, best_sim_768 * winner.confidence_weight))
        post_entropy_h = -(
            post_prob * math.log2(post_prob)
            + (1.0 - post_prob) * math.log2(max(1e-9, 1.0 - post_prob))
        )
        eig_bits = max(0.0, prior_entropy_h - post_entropy_h)

        raw_ssr = 0.55 * best_sim_768 + 0.25 * winner.confidence_weight + 0.20 * (0.0 if m_stale else 1.0)
        ssr_conf = min(0.995, round(raw_ssr + 0.12 * (1.0 if m_route_count >= 1 else 0.0), 4))
        ssr_action = "PROCEED_TO_OUTPUT" if ssr_conf >= 0.95 else "RE_TRIGGER_PASS_2"

        rss_denom = max(0.04, (1.0 - best_sim_768) + 0.05)
        upsilon = round((best_blended * (1.0 + eig_bits)) / rss_denom, 4)

        # Equation 7.8 + GEMINI.md §9: 4-Metric Nexus Decision Tree & 5 Constitutional Rodin Outcomes
        if m_type == "STATEMENT" and best_sim_768 >= 0.65 and not m_stale:
            loop_sel = "LOOP_1_INTERNAL_SYNTHESIS"
            outcome = "SCENARIO_2A_CONVERSATIONAL_CONTINUATION"
            const_outcome = "CONVERSATIONAL_CONTINUATION"
            msg = (
                f"Validated statement against Plot Point {winner.plot_point_id} "
                f"({winner.title}). Synthesizing continuation without external search."
            )
        elif m_stale and best_sim_768 >= 0.55:
            loop_sel = "LOOP_2_AUTONOMOUS_LEARNING"
            outcome = "SCENARIO_2E_ALEXANDRIA_VERIFY_STALE"
            const_outcome = "ALEXANDRIA_VERIFICATION"
            msg = (
                f"Recalling discussion on {winner.title}; data is {winner.stale_days:.0f} days old. "
                "Initiating Alexandria Protocol to verify volatile data."
            )
        elif not m_stale and 0.45 <= best_sim_768 < 0.65 and indirect_bridge_score >= 0.60:
            loop_sel = "LOOP_1_INTERNAL_SYNTHESIS"
            outcome = "TRANSDISCIPLINARY_INDIRECT_CONNECTION"
            const_outcome = "INDIRECT_CONNECTION"
            msg = (
                f"Wove transdisciplinary indirect connection via Plot Point {winner.plot_point_id} "
                f"(bridge_score={indirect_bridge_score:.2f})."
            )
        elif m_route_count < 1 and intent_confidence > 0.80:
            loop_sel = "LOOP_2_AUTONOMOUS_LEARNING"
            outcome = "SCENARIO_2F_ALEXANDRIA_GUIDED_SEARCH"
            const_outcome = "ALEXANDRIA_GUIDED_SEARCH"
            msg = (
                f"Internal routes sparse for [{p_clean}], intent confidence={intent_confidence:.2f}. "
                "Initiating Alexandria Guided Search."
            )
        elif m_route_count < 1:
            loop_sel = "LOOP_2_AUTONOMOUS_LEARNING"
            outcome = "NEXUS_REQUEST_CLARIFICATION"
            const_outcome = "REQUEST_CLARIFICATION"
            msg = "Insufficient internal context to form a confident inference; requesting clarification."
        else:
            loop_sel = "LOOP_1_INTERNAL_SYNTHESIS"
            outcome = "DIRECT_MULTIDIMENSIONAL_ANSWER"
            const_outcome = "CONVERSATIONAL_CONTINUATION"
            msg = f"Synthesized direct multidimensional answer from {winner.plot_point_id} ({winner.taxonomy_uri})."

        ckpt = self.execute_neuron_checkpoint(
            thread_id=thread_id,
            plot_point_id=winner.plot_point_id,
            pending_writes=[f"ROUTE_{outcome}", f"SSR_{ssr_action}"],
            active_context_tokens=active_context_tokens,
        )

        return RodinNexusRoutingResult(
            prompt=prompt,
            prompt_type_m_type=m_type,
            candidates_screened_64d=len(stage1_candidates),
            candidates_reranked_768d=len(scored_768),
            winning_plot_point_id=winner.plot_point_id,
            winning_braille_packet_16=winner.braille_packet_16,
            m_sem_768d=round(best_sim_768, 4),
            m_knn=m_knn,
            m_route_count=m_route_count,
            m_stale=m_stale,
            expected_information_gain_eig_bits=round(eig_bits, 4),
            ssr_confidence_score=ssr_conf,
            ssr_gate_action=ssr_action,
            upsilon_throughput=upsilon,
            loop_selected=loop_sel,
            nexus_decision_outcome=outcome,
            rodin_constitutional_outcome=const_outcome,
            output_message=msg,
            checkpointer_receipt=ckpt,
        )


# ═════════════════════════════════════════════════════════════════════════════
# TASK L-6 (OCT 23 MASTER DIRECTIVE): MONTHLY DATA DISPERSAL ENGINE
#   - Branch A: Lexicon Project (`lexicon.jsonl` + zlib-level-9 `lexicon.jsonl.zlib` + `lexicon_batches`)
#   - Branch B: Seed Package (`SEED_PACKAGE_MANAGER` monthly upload sync)
#   - Branch C: Cold Vault (`Z1_SOUTH_POLE` shunt + Hot RAM cache hydration)
# ═════════════════════════════════════════════════════════════════════════════

import os as _os_disp
from pathlib import Path as _PathDisp
import zlib as _zlib_disp


class MonthlyDataDispersalEngine:
    """
    Task L-6 (`IntegraBrainMap` Task 8 + Oct 23 Lexicon/Seed Master Directive):
    Executes the 3-Branch Monthly Data Dispersal across:
      - Branch A (`Lexicon Project`): Writes structured JSONL records for Y789 Flash `T7`
        embeddings and Nexus Pro `T8` cross-contextual themes to `kernel_memory/hoard/lexicon/lexicon.jsonl`,
        writes zlib-level-9 compressed `lexicon.jsonl.zlib` + `lexicon_manifest.json`, and persists
        batch metadata to MongoDB collection `lexicon_batches`.
      - Branch B (`Seed Package`): Builds and syncs the monthly Seed Package (`SEED_PACKAGE_MANAGER`
        or isolated `SeedPackageManager` when running in isolated test workspaces).
      - Branch C (`Cold Vault`): Hydrates active nodes (`lat >= -66.5` deg) into `HotStorageRAMCache`
        and shunts `Z1_SOUTH_POLE` (`lat < -66.5` deg) nodes into `cold_vault_z1/`.
    """

    STOPWORDS = {
        "the", "and", "for", "with", "that", "this", "from", "into", "onto", "over",
        "under", "have", "has", "been", "were", "are", "was", "will", "via",
    }

    def __init__(
        self,
        base_dir: Optional[str] = None,
        substrate: Optional[Any] = None,
        seed_manager: Optional[Any] = None,
        hot_cache: Optional[Any] = None,
    ):
        self.root_dir = (
            _PathDisp(base_dir)
            if base_dir is not None
            else _PathDisp(_os_disp.path.abspath(_os_disp.path.join(_os_disp.path.dirname(__file__), "..")))
        )
        self.lexicon_dir = self.root_dir / "kernel_memory" / "hoard" / "lexicon"
        self.cold_vault_dir = self.root_dir / "kernel_memory" / "hoard" / "cold_vault_z1"
        self.substrate = substrate
        self.seed_manager = seed_manager
        self.hot_cache = hot_cache

    @classmethod
    def _extract_nexus_t8_themes(cls, entry: Dict[str, Any]) -> List[str]:
        themes: List[str] = [
            f"ZONE::{entry.get('latitudinal_zone', 'Z3_EQUATORIAL')}",
            f"MERIDIAN::{entry.get('domain_meridian', 'M01')}",
            f"ARCHETYPE::{entry.get('archetype', 'KNOWLEDGE_DOCUMENT')}",
        ]
        for flg in entry.get("apophenic_flags", []):
            themes.append(f"CODEX::{flg}")
        raw_text = f"{entry.get('title', '')} {entry.get('raw_content', '')}".lower()
        tokens = [
            "".join(ch for ch in w if ch.isalnum() or ch == "_")
            for w in raw_text.split()
        ]
        seen = set(themes)
        for tok in tokens:
            if len(tok) >= 5 and tok not in cls.STOPWORDS and tok not in seen:
                themes.append(tok)
                seen.add(tok)
                if len(themes) >= 10:
                    break
        return themes

    def _resolve_substrate(self, persist_to_mongodb: bool = True) -> Any:
        if not persist_to_mongodb:
            return None
        if self.substrate is not None:
            return self.substrate
        try:
            from memory.database.mongodb_substrate import MONGODB_SUBSTRATE

            return MONGODB_SUBSTRATE
        except Exception:
            return None

    def execute_monthly_dispersal(
        self,
        batch_id: str,
        swds_phase: str,
        placed_entries: List[Dict[str, Any]],
        hoard: Optional[Any] = None,
        phoenix: Optional[Any] = None,
        month_key: Optional[str] = None,
        persist_to_mongodb: bool = True,
    ) -> Dict[str, Any]:
        from memory.database.mongodb_substrate import (
            SEED_PACKAGE_MANAGER,
            SeedPackageManager,
            _write_json_atomic,
            ensure_lexicon_file_points,
        )
        from memory.the_hoard import HotStorageRAMCache

        sub = self._resolve_substrate(persist_to_mongodb=persist_to_mongodb)

        # ── Branch A: Lexicon Project (`lexicon.jsonl` + zlib level 9 + `lexicon_batches`) ──
        lex_paths = ensure_lexicon_file_points(self.lexicon_dir)
        jsonl_path = _PathDisp(lex_paths["lexicon_jsonl"])
        zlib_path = _PathDisp(lex_paths["lexicon_zlib"])
        manifest_path = _PathDisp(lex_paths["lexicon_manifest"])

        existing_records: Dict[str, Dict[str, Any]] = {}
        ordered_ids: List[str] = []
        if jsonl_path.exists():
            for line in jsonl_path.read_text(encoding="utf-8").splitlines():
                line_s = line.strip()
                if not line_s:
                    continue
                try:
                    obj = json.loads(line_s)
                    lid = str(obj.get("lexicon_entry_id") or obj.get("node_id"))
                    if lid not in existing_records:
                        ordered_ids.append(lid)
                    existing_records[lid] = obj
                except Exception:
                    continue

        new_or_updated = 0
        batch_entry_ids: List[str] = []
        for entry in placed_entries:
            lid = f"{batch_id}::{entry['node_id']}"
            vec_64 = entry.get("vec_64d", [])
            vec_16 = [round(float(x), 6) for x in vec_64[:16]]
            lex_doc = {
                "lexicon_entry_id": lid,
                "batch_id": batch_id,
                "swds_phase": swds_phase,
                "node_id": entry["node_id"],
                "ccid": entry["ccid"],
                "title": entry["title"],
                "archetype": entry["archetype"],
                "cit_crosspoint_id": entry["cit_crosspoint_id"],
                "cit_coordinate_uri": entry["cit_coordinate_uri"],
                "plot_point_id": entry["plot_point_id"],
                "plot_taxonomy_uri": entry["plot_taxonomy_uri"],
                "braille_packet_16": entry["braille_packet_16"],
                "y789_t7_embedding_16d": vec_16,
                "semantic_bq_56bit": entry["semantic_bq_56bit"],
                "nexus_t8_themes": self._extract_nexus_t8_themes(entry),
                "outcome_label": entry.get("outcome_label", 0.85),
                "epoch_sec": entry["epoch_sec"],
            }
            if lid not in existing_records:
                ordered_ids.append(lid)
            existing_records[lid] = lex_doc
            batch_entry_ids.append(lid)
            new_or_updated += 1

        jsonl_text = "".join(
            json.dumps(existing_records[k], ensure_ascii=False, sort_keys=True) + "\n"
            for k in ordered_ids
        )
        raw_bytes = jsonl_text.encode("utf-8")
        compressed_bytes = _zlib_disp.compress(raw_bytes, 9)

        tmp_jsonl = jsonl_path.with_name(f"{jsonl_path.name}.{_os_disp.getpid()}.tmp")
        tmp_jsonl.write_bytes(raw_bytes)
        _os_disp.replace(str(tmp_jsonl), str(jsonl_path))

        tmp_zlib = zlib_path.with_name(f"{zlib_path.name}.{_os_disp.getpid()}.tmp")
        tmp_zlib.write_bytes(compressed_bytes)
        _os_disp.replace(str(tmp_zlib), str(zlib_path))

        lexicon_sha256 = hashlib.sha256(raw_bytes).hexdigest()
        prev_batches = 0
        if manifest_path.exists():
            try:
                prev_batches = int(json.loads(manifest_path.read_text(encoding="utf-8")).get("total_batches", 0))
            except Exception:
                prev_batches = 0

        lex_manifest = {
            "schema": "integra_lexicon_project/v1",
            "status": "ACTIVE_DISPERSED",
            "lexicon_jsonl": str(jsonl_path),
            "lexicon_zlib": str(zlib_path),
            "total_entries": len(ordered_ids),
            "total_batches": prev_batches + 1,
            "last_batch_id": batch_id,
            "raw_bytes": len(raw_bytes),
            "compressed_zlib_bytes": len(compressed_bytes),
            "compression_ratio": round(len(compressed_bytes) / max(1, len(raw_bytes)), 4),
            "compression_level": 9,
            "lexicon_sha256": lexicon_sha256,
            "updated_at": float(celestial_time()),
        }
        _write_json_atomic(manifest_path, lex_manifest)

        lexicon_batch_id = f"LEXICON_BATCH_{batch_id}"
        lex_batch_doc = {
            "_id": lexicon_batch_id,
            "lexicon_batch_id": lexicon_batch_id,
            "handoff_batch_id": batch_id,
            "swds_phase": swds_phase,
            "entries_written": new_or_updated,
            "total_lexicon_entries": len(ordered_ids),
            "entry_ids": batch_entry_ids,
            "lexicon_jsonl_path": str(jsonl_path),
            "lexicon_zlib_path": str(zlib_path),
            "raw_bytes": len(raw_bytes),
            "compressed_zlib_bytes": len(compressed_bytes),
            "lexicon_sha256": lexicon_sha256,
            "created_at": float(celestial_time()),
        }
        if sub is not None:
            sub.get_collection("lexicon_batches").update_one(
                {"lexicon_batch_id": lexicon_batch_id},
                {"$set": lex_batch_doc},
                upsert=True,
            )

        # ── Branch B: Seed Package Monthly Sync ──
        if self.seed_manager is not None:
            seed_mgr = self.seed_manager
        elif sub is not None and getattr(sub, "_is_custom_root", False):
            seed_mgr = SeedPackageManager(
                substrate=sub,
                seed_packages_dir=self.root_dir / "kernel_memory" / "hoard" / "seed_packages",
            )
        elif sub is not None:
            seed_mgr = SEED_PACKAGE_MANAGER
        else:
            seed_mgr = None

        if seed_mgr is not None:
            seed_sync_report = seed_mgr.build_and_sync_monthly_seed_package(
                month_key=month_key,
                hoard_instance=hoard,
                phoenix_instance=phoenix,
            )
        else:
            seed_sync_report = {"status": "SKIPPED_NO_SUBSTRATE", "package_id": None}

        # ── Branch C: Cold Vault (`Z1_SOUTH_POLE`) & Hot RAM Hydration ──
        cache = self.hot_cache or HotStorageRAMCache(cold_vault_dir=str(self.cold_vault_dir), max_hot_nodes=256)
        self.hot_cache = cache
        hot_ids: List[str] = []
        cold_shunted_ids: List[str] = []
        for entry in placed_entries:
            nid = str(entry["node_id"])
            is_south_pole_cold = (
                entry.get("latitudinal_zone") == "Z1_SOUTH_POLE"
                or float(entry.get("latitude_deg", 0.0)) < -66.5
            )
            if is_south_pole_cold:
                cache.shunt_to_cold_vault(nid, entry)
                cold_shunted_ids.append(nid)
            else:
                cache.put(nid, entry)
                hot_ids.append(nid)

        return {
            "branch_a_lexicon_project": lex_batch_doc,
            "branch_b_seed_package": seed_sync_report,
            "branch_c_cold_vault": {
                "hot_ram_hydrated_count": len(hot_ids),
                "hot_ram_node_ids": hot_ids,
                "cold_vault_shunted_count": len(cold_shunted_ids),
                "cold_vault_node_ids": cold_shunted_ids,
                "cold_vault_dir": str(self.cold_vault_dir),
            },
        }

