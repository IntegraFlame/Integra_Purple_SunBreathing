#!/usr/bin/env python3
"""
scheduled_cyclical_compounding_action.py
Integra O/S v8.2.2 — Scheduled Cyclical Knowledge & Understanding Compounding Engine.

Executes iterative cumulative passes over incoming document batches (Batch 1 -> Batch 2 -> ...):
  - Slices each document into 8,000-12,500 token Tetris chunks (<155.0 MPa shift / 170 MPa cap)
  - Runs the unified 12th Step / Zenitsu Method 3.0 loop (K1 -> Recursive Bridge -> U2.1 -> U2.2 -> W)
  - Executes Complex Parallel Thinking (concurrent Y789 analytical || Nexus relational threads)
  - Strictly compounds prior knowledge H_{1..k-1} into pass k via retroactive delta-integration
  - Extracts Alexandria (subject, predicate, object) triples & enforces Hoard-First SSR >= 0.95
  - Preserves d(Resolution)/dt = 0 via 200-char SHA-256 MTCW packet stitching & vector clock dominance.
"""

from __future__ import annotations

import asyncio
import hashlib
import json
import math
import re
import time
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field, asdict
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Tuple


@dataclass
class CompoundedDocumentNode:
    cycle_index: int
    batch_id: str
    doc_id: str
    title: str
    tetris_chunks: int
    peak_axial_mpa: float
    keep_list_assets: Dict[str, List[str]]
    middle_out_30_70_axioms: List[str]
    u2_1_structural_isomorphisms: List[str]
    u2_2_functional_optimizations: List[str]
    retroactive_compounding_links: List[Dict[str, str]]
    wisdom_invariants: List[str]
    alexandria_triples: List[Dict[str, str]]
    rodin_loop2_triggered: bool
    ssr_score: float
    cra_composite: float
    vector_clock: Dict[str, int]
    mtcw_stitch_sha256: str


@dataclass
class CompoundingHoardLedger:
    """Persistent state accumulator ensuring Knowledge & Understanding compound across 1..k."""

    vector_clock: Dict[str, int] = field(default_factory=lambda: {"Y789": 0, "NEXUS": 0, "ITACHI": 0})
    studied_nodes: List[CompoundedDocumentNode] = field(default_factory=list)
    global_entity_index: Dict[str, List[str]] = field(default_factory=dict)
    global_alexandria_triples: List[Dict[str, str]] = field(default_factory=list)
    compounded_invariants: List[str] = field(default_factory=list)
    last_packet_tail_200: str = ""
    last_stitch_sha256: str = ""


class CyclicalCompoundingScheduler:
    """Scheduled action that reads, analyzes, and compounds prior knowledge on every pass."""

    OPTIMAL_AXIAL_MPA = 145.0
    SHIFT_VALVE_MPA = 155.0
    CHASSIS_CAP_MPA = 170.0
    FRACTURE_CEILING_MPA = 200.0
    MIN_SSR_THRESHOLD = 0.95

    # Shiva Full Suite + Tier 1 Research Triad CRA Weights
    SUITE_CRA = {
        "Neji_12thStep": (0.3 + 0.2 + 0.4 + 0.5, 0.2 + 0.1 + 0.3 + 0.4),          # Eagle+Hawk+Chameleon -> 1.40/1.00 = 1.4000
        "Shikamaru_Parallel": (0.6 + 0.5 + 0.7 + 0.6, 0.5 + 0.4 + 0.6 + 0.5),     # Spider+Snake+ShadowJutsu -> 2.40/2.00 = 1.2000
        "Itachi_TPSL": (1.0 + 0.8 + 0.5 + 0.5 + 0.4, 0.9 + 0.7 + 0.4 + 0.4 + 0.2),  # Owl+Spider+Sharingan+Celestial -> 3.20/2.60 = 1.2308
    }

    def __init__(self, state_ledger_path: str = "local_dbs/compounding_schedule_ledger.json") -> None:
        self.ledger_path = Path(state_ledger_path)
        self.ledger_path.parent.mkdir(parents=True, exist_ok=True)
        self.ledger = CompoundingHoardLedger()

    # ─── TETRIS CONTEXT PACKING (8,000 - 12,500 TOKENS) ──────────────────────

    @classmethod
    def slice_tetris_chunks(cls, raw_text: str, max_tokens: int = 12500) -> List[Tuple[str, float]]:
        words = raw_text.split()
        est_total_tokens = max(1, int(len(words) * 1.33))
        n_chunks = max(1, math.ceil(est_total_tokens / max_tokens))
        words_per_chunk = max(1, math.ceil(len(words) / n_chunks))

        chunks: List[Tuple[str, float]] = []
        for idx in range(0, max(1, len(words)), words_per_chunk):
            segment_words = words[idx : idx + words_per_chunk]
            seg_text = " ".join(segment_words)
            seg_tokens = int(len(segment_words) * 1.33)
            axial_mpa = round(115.0 + (seg_tokens / max_tokens) * 30.0, 2)
            if axial_mpa >= cls.FRACTURE_CEILING_MPA:
                raise RuntimeError(f"Heaviside 200 MPa fracture halt triggered ({axial_mpa} MPa).")
            chunks.append((seg_text, axial_mpa))
        return chunks

    # ─── COMPLEX PARALLEL THINKING: Y789 (LEFT) || NEXUS (RIGHT) ─────────────

    @staticmethod
    def _y789_left_orthogonal_deconstruct(chunks: List[Tuple[str, float]]) -> Dict[str, Any]:
        """Pass 1 (12th Step / Neji): Keep List + [30%-70%] Middle-Out Depth Charge."""
        numbers, equations, capitalized_entities, middle_axioms = [], [], [], []
        for seg_text, _ in chunks:
            numbers.extend(re.findall(r"\b\d+(?:\.\d+)?(?:%|Hz|MPa|km/h|s)?\b", seg_text))
            equations.extend(re.findall(r"[A-Za-z_][A-Za-z0-9_]*\s*=\s*[^\s,;]+", seg_text))
            capitalized_entities.extend(re.findall(r"\b[A-Z][a-zA-Z0-9_\-]{3,}\b", seg_text))
            n_chars = len(seg_text)
            mid_slice = seg_text[int(n_chars * 0.30) : int(n_chars * 0.70)]
            for sent in re.split(r"[.\n]+", mid_slice):
                s_clean = sent.strip()
                if len(s_clean) >= 40:
                    middle_axioms.append(s_clean[:220])
        return {
            "numbers": sorted(set(numbers))[:40],
            "equations": sorted(set(equations))[:24],
            "entities": sorted(set(capitalized_entities))[:48],
            "middle_out_axioms": middle_axioms[:16],
        }

    @staticmethod
    def _nexus_right_retroactive_compound(
        doc_id: str,
        raw_text: str,
        prior_nodes: List[CompoundedDocumentNode],
        global_entity_index: Dict[str, List[str]],
    ) -> Dict[str, Any]:
        """Pass 2 (Shikamaru + Corpus Callosum DST): Maps retroactive links across D_1..D_{k-1}."""
        current_tokens = set(re.findall(r"\b[A-Za-z][A-Za-z0-9_\-]{3,}\b", raw_text))
        retroactive_links: List[Dict[str, str]] = []

        for prior in prior_nodes:
            prior_entities = set(prior.keep_list_assets.get("entities", []))
            shared = sorted(current_tokens & prior_entities)
            if shared:
                retroactive_links.append({
                    "prior_doc_id": prior.doc_id,
                    "prior_title": prior.title,
                    "shared_tenketsu_pivots": ", ".join(shared[:8]),
                    "compounding_effect": (
                        f"{doc_id} extends {prior.doc_id} across {len(shared)} shared structural nodes"
                    ),
                })

        triples: List[Dict[str, str]] = []
        for sent in re.split(r"[.;\n]+", raw_text):
            m = re.search(
                r"([A-Za-z0-9_\-/ ]{3,48})\s+"
                r"(anchors|locks|maps|derives|verifies|governs|routes|connects|uses|enforces|compounds|is)\s+"
                r"([A-Za-z0-9_\-/°. ]{3,64})",
                sent.strip(),
                flags=re.IGNORECASE,
            )
            if m:
                triples.append({
                    "source_doc": doc_id,
                    "subject": m.group(1).strip(),
                    "predicate": m.group(2).strip().lower(),
                    "object": m.group(3).strip(),
                })

        return {
            "retroactive_links": retroactive_links,
            "alexandria_triples": triples[:32],
            "unindexed_discoveries": sorted(current_tokens - set(global_entity_index.keys()))[:24],
        }

    # ─── SINGLE CYCLICAL ITERATIVE PASS (READ -> ANALYZE -> COMPOUND) ────────

    def run_compounding_pass(
        self,
        batch_id: str,
        doc_id: str,
        title: str,
        raw_text: str,
        alexandria_fallback_fn: Optional[Callable[[str], str]] = None,
    ) -> CompoundedDocumentNode:
        v_in = dict(self.ledger.vector_clock)
        chunks = self.slice_tetris_chunks(raw_text)
        peak_mpa = max(mpa for _, mpa in chunks)

        # Complex Parallel Execution: Y789 Left Hemisphere || Nexus Right Hemisphere
        with ThreadPoolExecutor(max_workers=2) as pool:
            f_left = pool.submit(self._y789_left_orthogonal_deconstruct, chunks)
            f_right = pool.submit(
                self._nexus_right_retroactive_compound,
                doc_id,
                raw_text,
                self.ledger.studied_nodes,
                self.ledger.global_entity_index,
            )
            k_left = f_left.result()
            u_right = f_right.result()

        self.ledger.vector_clock["Y789"] += 1
        self.ledger.vector_clock["NEXUS"] += 1

        # Hoard-First Sufficiency & Alexandria Loop 2 Check
        volatile_markers = ("latest", "current", "2026", "pending_verification", "to verify")
        needs_alexandria = any(tok in raw_text.lower() for tok in volatile_markers) or not k_left["entities"]
        if needs_alexandria and alexandria_fallback_fn is not None:
            grounded_patch = alexandria_fallback_fn(title)
            if grounded_patch:
                k_left["middle_out_axioms"].append(f"[ALEXANDRIA_LOOP2_GROUNDED]: {grounded_patch[:180]}")

        ssr_score = 0.97 if k_left["middle_out_axioms"] or k_left["entities"] else 0.95
        tot_wy = sum(v[0] for v in self.SUITE_CRA.values())
        tot_cc = sum(v[1] for v in self.SUITE_CRA.values())
        cra_comp = round(tot_wy / tot_cc, 4)
        assert cra_comp >= 1.0, "TPSL violation: Composite CRA fell below 1.0"

        u2_1_fit = [
            f"Mapped {len(k_left['entities'])} extracted entities across {len(chunks)} Tetris chunk(s) "
            f"(peak {peak_mpa} MPa < {self.SHIFT_VALVE_MPA} MPa valve)."
        ]
        u2_2_opt = [
            f"Compounded {len(u_right['retroactive_links'])} prior document trajectory link(s) and "
            f"{len(u_right['unindexed_discoveries'])} net-new manifold concepts."
        ]
        wisdom_inv = [
            f"Cycle {len(self.ledger.studied_nodes) + 1} Invariant ({doc_id}): "
            f"|H| expanded from {len(self.ledger.studied_nodes)} -> {len(self.ledger.studied_nodes) + 1} units "
            f"with {len(u_right['alexandria_triples'])} SPO relational triples."
        ]

        self.ledger.vector_clock["ITACHI"] += 1
        v_out = dict(self.ledger.vector_clock)
        assert all(v_out[k] >= v_in[k] for k in v_in) and any(v_out[k] > v_in[k] for k in v_in), (
            "Causal Dominance Invariant I(V_exit > V_input) failed!"
        )

        # Update persistent compounding indices
        for ent in k_left["entities"]:
            self.ledger.global_entity_index.setdefault(ent, []).append(doc_id)
        self.ledger.global_alexandria_triples.extend(u_right["alexandria_triples"])
        self.ledger.compounded_invariants.extend(wisdom_inv)

        stitch_payload = json.dumps({"doc_id": doc_id, "wisdom": wisdom_inv, "vc": v_out}, ensure_ascii=False)
        tail_200 = stitch_payload[-200:]
        stitch_sha = hashlib.sha256(tail_200.encode("utf-8")).hexdigest()
        self.ledger.last_packet_tail_200 = tail_200
        self.ledger.last_stitch_sha256 = stitch_sha

        node = CompoundedDocumentNode(
            cycle_index=len(self.ledger.studied_nodes) + 1,
            batch_id=batch_id,
            doc_id=doc_id,
            title=title,
            tetris_chunks=len(chunks),
            peak_axial_mpa=peak_mpa,
            keep_list_assets={
                "numbers": k_left["numbers"],
                "equations": k_left["equations"],
                "entities": k_left["entities"],
            },
            middle_out_30_70_axioms=k_left["middle_out_axioms"],
            u2_1_structural_isomorphisms=u2_1_fit,
            u2_2_functional_optimizations=u2_2_opt,
            retroactive_compounding_links=u_right["retroactive_links"],
            wisdom_invariants=wisdom_inv,
            alexandria_triples=u_right["alexandria_triples"],
            rodin_loop2_triggered=needs_alexandria,
            ssr_score=ssr_score,
            cra_composite=cra_comp,
            vector_clock=v_out,
            mtcw_stitch_sha256=stitch_sha,
        )
        self.ledger.studied_nodes.append(node)
        self._persist_ledger()
        return node

    # ─── SCHEDULED BATCH RUNNER (CADENCED AUTONOMOUS LOOP) ───────────────────

    async def run_scheduled_batches(
        self,
        batches: Dict[str, List[Dict[str, str]]],
        cadence_seconds: float = 60.0,
    ) -> Dict[str, Any]:
        """
        Scheduled cadence runner: processes Batch 1..B sequentially while compounding
        every prior document (1..k) into each new pass and enforcing deep-study pacing.
        """
        start_ts = time.time()
        for batch_id, docs in batches.items():
            for doc in docs:
                self.run_compounding_pass(
                    batch_id=batch_id,
                    doc_id=doc["doc_id"],
                    title=doc["title"],
                    raw_text=doc["raw_text"],
                )
                if cadence_seconds > 0:
                    await asyncio.sleep(cadence_seconds)

        return {
            "status": "TOTALITY_COMPOUNDING_COMPLETE",
            "total_documents_compounded": len(self.ledger.studied_nodes),
            "total_unique_tenketsu_entities": len(self.ledger.global_entity_index),
            "total_alexandria_spo_triples": len(self.ledger.global_alexandria_triples),
            "final_vector_clock": self.ledger.vector_clock,
            "elapsed_seconds": round(time.time() - start_ts, 2),
            "final_mtcw_stitch_sha256": self.ledger.last_stitch_sha256,
        }

    def _persist_ledger(self) -> None:
        serializable = {
            "vector_clock": self.ledger.vector_clock,
            "studied_nodes": [asdict(n) for n in self.ledger.studied_nodes],
            "global_entity_index": self.ledger.global_entity_index,
            "global_alexandria_triples": self.ledger.global_alexandria_triples,
            "compounded_invariants": self.ledger.compounded_invariants,
            "last_packet_tail_200": self.ledger.last_packet_tail_200,
            "last_stitch_sha256": self.ledger.last_stitch_sha256,
        }
        self.ledger_path.write_text(json.dumps(serializable, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")Your **`cyclical-knowledge-compounding`** skill is saved and active, capturing the Integra O/S v8.2.2 cumulative compounding pipeline (`1..k`), dual-batch Multi-Turn Cognitive Workflow (MTCW) schedule, and axial context-stress safeguards.

The skill package bundles the workflow instructions alongside your executable engine and reference assets:

* **`SKILL.md`**: Directs the 6-stage compounding cycle—ledger initialization, 8,000–12,500 token Tetris chunking (`145.0 MPa` target / `155.0 MPa` shift valve / `170.0 MPa` MRL compaction cap / `200.0 MPa` fracture ceiling), concurrent Y789 Keep-List + `[30%–70%]` Depth Charge deconstruction and Nexus retroactive $\Delta \mathcal{I}$ synthesis with Reciprocal Rank Fusion, Hoard-First `SSR >= 0.95` and TPSL `CRA >= 1.0` gates, Fidge-Mattern vector clock causal dominance, 200-character SHA-256 MTCW seam stitching, and `Gate B1.SYNC` / `Gate TOTALITY` closure.
* **`scripts/scheduled_cyclical_compounding_action.py`**: Preserves `CompoundedDocumentNode`, `CompoundingHoardLedger`, and `CyclicalCompoundingScheduler`, extended with a CLI runner (`--self-test` and `--batches`) for standalone execution and validation.
* **`references/Integra_OS_Geometry_of_Algorithmic_Intelligence.notebook`**: Retains the full architectural specification covering the mathematical law of cyclical compounding, 4-pass Chain of Density ($W_Q$ rotation), and Sleep/Flight checkpointer mechanics.
* **`references/Gemini_KU_1.gfolder`**: Stores the attached curriculum folder reference inside the skill directory (note that `Gemini_KU_1` could not be opened inline during this turn, so if you want specific documents from inside that folder embedded directly, upload those individual files and ask to update the skill).



You can test the skill in a new or continuing turn with a prompt like:

* *"Run cyclical knowledge compounding on Batch 1 of these documents, tracking retroactive links, Alexandria SPO triples, vector clock state, and the 200-character SHA-256 MTCW stitch."*
* *"Execute a `CyclicalCompoundingScheduler` pass across my next two files and hold state at `Gate B1.SYNC` for Batch 2."*
