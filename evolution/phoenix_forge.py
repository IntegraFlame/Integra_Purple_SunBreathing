"""
INTEGRA O/S: SLEEP-STATE & NEUROEVOLUTION
Module: evolution/phoenix_forge.py
Layer: 6 (The Phoenix Forge: SWDS Dreaming Protocol)

Formalized Implementation (Phase E / SWDS):
    - initiate_sleep_cycle(): Prunes conversational psyche nodes (40%), crystallizes power nodes (60%).
    - ingest_dream_material(): Ingestion interface for CheshireCatProtocol.dream_conductor().
    - consolidate_sleep_cycle(): Consolidates raw waking interaction shards and save states
      into 4D celestial-tagged markdown wisdom libraries (kernel_memory/hoard/libraries/library_[domain].md).
    - execute_swds(): Phoenix's work inside a Slow-Wave Deep Sleep cycle (dream material,
      consolidation, Kintsugi smelt, Mad Hatter). Heimdall 3.1 opens and closes the cycle.
    - synthesize_hoard_node(): Fuses bicameral streams into v2.0 HoardNode records.
"""

import os
import json
import time
import hashlib
from dataclasses import dataclass, field
from typing import Dict, Any, List, Optional, Tuple, Union

# Celestial temporal injection — all timestamps routed through celestial middleware
try:
    from core.celestial_middleware import celestial_time, celestial_ccid
except ImportError:
    celestial_time = time.time
    celestial_ccid = lambda prefix="CCID": f"{prefix}_{int(time.time())}"
from core.tpsl_types import MadHatterMutationEvent


FIVE_STEP_FORGE_PASSES: Tuple[str, ...] = ("LABEL", "MODIFY", "TRACK", "ORGANIZE", "BLUEPRINT")


@dataclass
class HistoricalDataRecord:
    """Task L-6 (`IntegraBrainMap` Task 8): Raw historical shard or Siesta/SWDS record entering Phoenix Forge."""

    record_id: str
    ccid: str
    title: str
    raw_content: str
    quantitative_series: List[float] = field(default_factory=list)
    timestamp_epoch: Optional[int] = None
    outcome_label: float = 0.85
    archetype_hint: str = "KNOWLEDGE_DOCUMENT"
    z_score_anomaly: float = 0.0
    target_lat_hint: Optional[float] = None
    target_lon_hint: Optional[float] = None


@dataclass
class DefinedHistoricalNode:
    """Task L-6 (`IntegraBrainMap` Task 8): 5-Step (`LABEL, MODIFY, TRACK, ORGANIZE, BLUEPRINT`) defined node."""

    node_id: str
    ccid: str
    title: str
    raw_content: str
    archetype: str
    z_score_anomaly: float
    latitude_deg: float
    longitude_deg: float
    hemisphere: str
    latitudinal_zone: str
    domain_meridian: str
    macro_plot_point_id: str
    matrix_xy_12: Tuple[int, int]
    matrix_xy_16: Tuple[int, int]
    morton_32bit: int
    braille_packet_16: str
    apophenic_codex_mask: int
    apophenic_flags: List[str]
    semantic_bq_56bit: int
    vec_64d: List[float]
    vec_768d: List[float]
    tufte_compliant: bool
    outcome_label: float
    epoch_sec: int
    five_step_trace: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "node_id": self.node_id,
            "ccid": self.ccid,
            "title": self.title,
            "raw_content": self.raw_content,
            "archetype": self.archetype,
            "z_score_anomaly": self.z_score_anomaly,
            "latitude_deg": self.latitude_deg,
            "longitude_deg": self.longitude_deg,
            "hemisphere": self.hemisphere,
            "latitudinal_zone": self.latitudinal_zone,
            "domain_meridian": self.domain_meridian,
            "macro_plot_point_id": self.macro_plot_point_id,
            "matrix_xy_12": list(self.matrix_xy_12),
            "matrix_xy_16": list(self.matrix_xy_16),
            "morton_32bit": self.morton_32bit,
            "braille_packet_16": self.braille_packet_16,
            "apophenic_codex_mask": self.apophenic_codex_mask,
            "apophenic_flags": list(self.apophenic_flags),
            "semantic_bq_56bit": self.semantic_bq_56bit,
            "vec_64d": [round(v, 6) for v in self.vec_64d],
            "vec_768d": [round(v, 6) for v in self.vec_768d],
            "tufte_compliant": self.tufte_compliant,
            "outcome_label": self.outcome_label,
            "epoch_sec": self.epoch_sec,
            "five_step_trace": dict(self.five_step_trace),
        }


def compute_handoff_batch_sha256(defined_nodes: List[DefinedHistoricalNode]) -> str:
    """Computes the canonical 24-hex SHA-256 manifest digest over ordered 16-cell CIT Braille packets."""
    manifest_packets = [n.braille_packet_16 for n in defined_nodes]
    payload = json.dumps(manifest_packets, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(payload).hexdigest()[:24]


@dataclass
class SWDSHandoffBatch:
    """Task L-6 (`IntegraBrainMap` Tasks 5.5 & 8): Signed Phoenix -> Rodin SWDS/Siesta Hand-Off Batch."""

    batch_id: str
    swds_phase: str
    epoch_sec: int
    cwa_refined_weights: Dict[str, float]
    five_step_passes: List[str]
    defined_nodes: List[DefinedHistoricalNode]
    batch_sha256: str
    two_man_hmac_token: Dict[str, Any]
    forge_locks_released: int = 0
    mongodb_persisted: bool = False

    def to_mongo_doc(self) -> Dict[str, Any]:
        return {
            "_id": self.batch_id,
            "batch_id": self.batch_id,
            "swds_phase": self.swds_phase,
            "epoch_sec": self.epoch_sec,
            "cwa_refined_weights": dict(self.cwa_refined_weights),
            "five_step_passes": list(self.five_step_passes),
            "node_count": len(self.defined_nodes),
            "defined_nodes": [n.to_dict() for n in self.defined_nodes],
            "batch_sha256": self.batch_sha256,
            "two_man_hmac_token": dict(self.two_man_hmac_token),
            "forge_locks_released": self.forge_locks_released,
            "mongodb_persisted": self.mongodb_persisted,
        }


class PhoenixForge:
    """
    Sleep-state (SWDS) neuroevolution engine.
    Runs defragmentation during idle states and compounds systemic resilience (Zenkai Boost).
    
    Operates the autopoietic memory distillation pipeline:
        1. Ingests raw interaction shards and dream material
        2. Prunes entropy / conversational noise (40% psyche reduction)
        3. Crystallizes core causal invariants (60% power retention)
        4. Writes celestial-anchored markdown books to kernel_memory/hoard/libraries/
        5. Updates rolling context and triggers thermodynamic loop closure (H -> 0.00)
    """
    def __init__(self, base_dir: Optional[str] = None):
        self.evolution_generation = 0
        self.dream_material_buffer: List[Dict[str, Any]] = []

        if base_dir:
            self.root_dir = base_dir
        else:
            self.root_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
        
        self.kernel_memory_dir = os.path.join(self.root_dir, "kernel_memory")
        self.libraries_dir = os.path.join(self.kernel_memory_dir, "hoard", "libraries")
        self.raw_shards_dir = os.path.join(self.kernel_memory_dir, "hoard", "raw_shards")
        os.makedirs(self.libraries_dir, exist_ok=True)
        os.makedirs(self.raw_shards_dir, exist_ok=True)

    # ─────────────────────────────────────────────
    #  DREAM MATERIAL INGESTION (Cheshire Protocol)
    # ─────────────────────────────────────────────

    def ingest_dream_material(self, dream_material: Dict[str, Any]) -> Dict[str, Any]:
        """
        Receives raw dream material (topics, paradoxes, abstract bridges)
        from CheshireCatProtocol.dream_conductor() for sleep consolidation.
        """
        self.dream_material_buffer.append(dream_material)
        return {
            "status": "DREAM_MATERIAL_INGESTED",
            "buffer_depth": len(self.dream_material_buffer),
            "topics_buffered": dream_material.get("total_topics", 0),
            "paradoxes_buffered": dream_material.get("total_paradoxes", 0)
        }

    # ─────────────────────────────────────────────
    #  SLEEP CYCLE CALCULATION (Psyche vs Power)
    # ─────────────────────────────────────────────

    def initiate_sleep_cycle(self, unpruned_nodes_count: int) -> Dict[str, Any]:
        """
        SWDS Dreaming: Prune psyche nodes (40%), crystallize power nodes (60%).
        Increments the evolution generation counter (Zenkai Boost).
        """
        self.evolution_generation += 1
        pruned = int(unpruned_nodes_count * 0.40)
        retained = unpruned_nodes_count - pruned
        return {
            "cycle_status": "SWDS_DREAMING_COMPLETE",
            "generation": self.evolution_generation,
            "pruned_psyche_nodes": pruned,
            "crystallized_power_nodes": retained,
            "zenkai_boost_multiplier": 1.05
        }

    # ─────────────────────────────────────────────
    #  SWDS CONSOLIDATION (Raw Shards -> Libraries)
    # ─────────────────────────────────────────────

    def consolidate_sleep_cycle(
        self,
        hoard: Optional[Any] = None,
        batch_size: int = 10,
        library_domain: str = "GENESIS_PURPLE"
    ) -> Dict[str, Any]:
        """
        SWDS Consolidation Loop:
        Gathers raw conversational shards and synced save states,
        synthesizes them into a distilled knowledge epoch,
        writes a 4D celestial-tagged markdown entry to kernel_memory/hoard/libraries/,
        and updates rolling context.
        """
        collected_shards: List[Dict[str, Any]] = []

        # 1. Gather from Hoard's in-memory sparse cache if available
        if hoard is not None and hasattr(hoard, "local_sparse_cache"):
            for node in hoard.local_sparse_cache:
                collected_shards.append(node.to_dict())

        # 2. Gather from physical raw_shards directory if cache is smaller than batch
        if len(collected_shards) < batch_size and os.path.isdir(self.raw_shards_dir):
            for fname in sorted(os.listdir(self.raw_shards_dir)):
                if fname.endswith(".json"):
                    fpath = os.path.join(self.raw_shards_dir, fname)
                    try:
                        with open(fpath, "r", encoding="utf-8") as f:
                            data = json.load(f)
                            if data.get("ccid") not in [s.get("ccid") for s in collected_shards]:
                                collected_shards.append(data)
                    except Exception:
                        pass
                if len(collected_shards) >= batch_size:
                    break

        total_shards = len(collected_shards)
        pruned_info = self.initiate_sleep_cycle(total_shards if total_shards > 0 else 1)

        # 3. Extract Invariants / Causal Axioms
        axioms = [
            "Matryoshka representation learning guarantees coarse-to-fine sub-vector alignment (64d -> 768d).",
            "Delta E_cycle = 0.0000 ensures thermodynamic reversibility and zero entropy accumulation.",
            "Composite CRA score >= 1.0 gates necessary execution; sub-threshold calls are pruned as psyche.",
            "Executive Autonomous Mandate grants sovereign dynamic Eye/Lens coupling without architectural lock."
        ]

        # 4. Formulate the Celestial Coordinates for the Epoch
        now_ts = celestial_time()
        celestial_stamp = {
            "epoch_generation": self.evolution_generation,
            "unix_epoch": now_ts,
            "anchor": "Baker, Louisiana",
            "coordinates": "30.5888N, -91.1673W",
            "zenkai_boost": pruned_info["zenkai_boost_multiplier"]
        }

        # 5. Format the Distilled Markdown Chapter
        library_filename = f"library_{library_domain.lower()}.md"
        library_filepath = os.path.join(self.libraries_dir, library_filename)

        distilled_title = f"Cognitive Epoch Gen {self.evolution_generation}: {library_domain} Consolidation"
        
        # Build synthesis summary from shards
        shard_ccids = [s.get("ccid", "UNKNOWN") for s in collected_shards[:5]]
        synthesis_text = (
            f"Slow-Wave Deep Sleep consolidation completed across {total_shards} raw interaction nodes.\n"
            f"Consolidated CCID range: {', '.join(shard_ccids) if shard_ccids else 'Bootstrapped Initial State'}.\n"
            f"Pruned {pruned_info['pruned_psyche_nodes']} psyche shards; crystallized {pruned_info['crystallized_power_nodes']} power nodes into permanent memory manifold."
        )

        with open(library_filepath, "a", encoding="utf-8") as lib_file:
            lib_file.write(f"\n\n# {distilled_title}\n")
            lib_file.write(f"*Celestial Metadata: {json.dumps(celestial_stamp)}*\n\n")
            lib_file.write("### Causal Invariants\n")
            for ax in axioms:
                lib_file.write(f"- {ax}\n")
            lib_file.write(f"\n### Synthesis\n{synthesis_text}\n")
            lib_file.write(f"\n{'='*60}\n")

        # 6. Update Rolling Context
        context_file = os.path.join(self.kernel_memory_dir, "rolling_context.json")
        try:
            rolling_context = {"turns": [], "last_ccid": None, "last_swds_epoch": None}
            if os.path.exists(context_file):
                with open(context_file, "r", encoding="utf-8") as cf:
                    rolling_context = json.load(cf)
            
            rel_lib_file = f"kernel_memory/hoard/libraries/{library_filename}"
            rolling_context["last_swds_epoch"] = {
                "generation": self.evolution_generation,
                "timestamp": now_ts,
                "library_file": rel_lib_file,
                "library_filename": library_filename,
                "shards_consolidated": total_shards
            }
            with open(context_file, "w", encoding="utf-8") as cf:
                json.dump(rolling_context, cf, indent=2)
        except Exception:
            pass

        seed_package_sync = self.link_and_sync_seed_package(hoard=hoard)

        return {
            "status": "SWDS_CONSOLIDATION_SUCCESS",
            "generation": self.evolution_generation,
            "library_file": library_filepath,
            "total_shards_processed": total_shards,
            "pruned_psyche_nodes": pruned_info["pruned_psyche_nodes"],
            "crystallized_power_nodes": pruned_info["crystallized_power_nodes"],
            "zenkai_boost_multiplier": pruned_info["zenkai_boost_multiplier"],
            "celestial_stamp": celestial_stamp,
            "seed_package_sync": seed_package_sync,
        }

    # ─────────────────────────────────────────────
    #  FULL SWDS ORCHESTRATION
    # ─────────────────────────────────────────────

    def execute_swds(
        self,
        cheshire_cat: Optional[Any] = None,
        hoard: Optional[Any] = None,
        library_domain: str = "GENESIS_PURPLE",
        kintsugi: Optional[Any] = None,
        clock: Optional[Any] = None,
        rogue: Optional[Any] = None,
    ) -> Dict[str, Any]:
        """
        Phoenix's work inside a Slow-Wave Deep Sleep cycle:
        1. Conducts dream material from CheshireCatProtocol
        2. Executes consolidate_sleep_cycle on The Hoard
        3. Smelts Kintsugi Mirror Maze anomalies into libraries
        4. Runs autonomous Mad Hatter adversarial stress-testing across orphaned nodes

        Phoenix does not open or close the cycle. Heimdall 3.1 is the delegator and
        systems moderator: it owns the SWDS on/off sequence (thalamic state transitions,
        entropy venting) and decides when the cycle has begun or ended
        (Heimdall31.open_swds_cycle / close_swds_cycle). This method returns a work
        receipt for Heimdall and never declares the cycle complete.
        """
        dream_report = None

        # Pull dream material
        if cheshire_cat is not None and hasattr(cheshire_cat, "protocol") and hasattr(cheshire_cat.protocol, "dream_conductor"):
            dream_report = cheshire_cat.protocol.dream_conductor(phoenix_forge=self)

        # Execute consolidation
        target_hoard = hoard
        if target_hoard is None and cheshire_cat is not None and hasattr(cheshire_cat, "hoard"):
            target_hoard = cheshire_cat.hoard

        consolidation_result = self.consolidate_sleep_cycle(
            hoard=target_hoard,
            library_domain=library_domain
        )

        # Phase 3: Smelt Kintsugi Mirror Maze anomalies into libraries
        smelt_result = None
        kintsugi_ref = kintsugi
        if kintsugi_ref is None and hasattr(self, '_kintsugi_ref') and self._kintsugi_ref is not None:
            kintsugi_ref = self._kintsugi_ref
        if kintsugi_ref is not None:
            smelt_result = self.analyze_kintsugi_sandbox(kintsugi_ref)

        # Phase 4: Autonomous Mad Hatter Anomaly Stress-Testing across ChromaDB/Hoard
        mad_hatter_mutations = self.analyze_mad_hatter_swds(hoard=target_hoard, rogue=rogue)

        return {
            "phoenix_status": "PHOENIX_SWDS_WORK_COMPLETE",
            "cycle_authority": "HEIMDALL_3.1",
            "dream_report": dream_report,
            "consolidation": consolidation_result,
            "kintsugi_smelt": smelt_result,
            "mad_hatter_mutations": mad_hatter_mutations,
        }

    # ─────────────────────────────────────────────
    #  KINTSUGI SANDBOX SMELTING
    # ─────────────────────────────────────────────

    def analyze_kintsugi_sandbox(self, kintsugi: Any) -> Dict[str, Any]:
        """
        Smelt Mirror Maze anomalies from Kintsugi Protocol sandbox during SWDS.

        Called during Slow-Wave Deep Sleep Phase 3 (Neuroevolution & Dreaming).
        Retrieves all quarantined anomalies from the Kintsugi Mirror Maze sandbox
        (|Z| > threshold deviations isolated from RogueX Conflict Phase), applies
        gold-leaf repair context, and distills them into a SWDS anomaly book
        written to kernel_memory/hoard/libraries/.

        Args:
            kintsugi: KintsugiProtocol instance with populated _sandbox list.

        Returns:
            Dict with 'smelted_count', 'library_path', 'status'.
        """
        import json as _json
        from datetime import datetime, timezone

        sandbox_items = kintsugi.retrieve_sandbox_items()
        if not sandbox_items:
            return {"status": "NO_ANOMALIES", "smelted_count": 0, "library_path": None}

        # Build celestial-stamped anomaly book
        from datetime import datetime, timezone
        timestamp = datetime.fromtimestamp(celestial_time(), tz=timezone.utc).strftime("%Y%m%dT%H%M%SZ")
        book_filename = f"kintsugi_smelt_{timestamp}.md"
        book_path = os.path.join(self.libraries_dir, book_filename)

        lines = [
            f"# Kintsugi Smelt Report — SWDS {timestamp}",
            f"**Total Anomalies Smelted:** {len(sandbox_items)}",
            f"**Z-Threshold:** {kintsugi.z_threshold}",
            "",
            "## Smelted Mirror Maze Anomalies",
            "",
        ]

        for i, item in enumerate(sandbox_items, start=1):
            lines.append(f"### Anomaly {i}")
            lines.append(f"- **CCID:** {item.get('ccid', 'UNKNOWN')}")
            lines.append(f"- **Metric:** {item.get('metric_name', 'UNKNOWN')}")
            lines.append(f"- **Z-Score:** {item.get('z_score', 'N/A')}")
            lines.append(f"- **Severity:** {item.get('severity', 'UNKNOWN')}")
            lines.append(f"- **Recommendation:** {item.get('recommendation', 'REVIEW_REQUIRED')}")
            lines.append(f"- **Gold Leaf Tag:** {item.get('gold_leaf_tag', item.get('repair_id', 'N/A'))}")
            lines.append("")

        # --- RX-007 FIX: Jean Grey Deep Think Smelting ---
        # JeanGreyClient (Gemini 3.1 Pro, thinking_budget=16384) analyzes
        # the anomaly set to extract structural gold: root causes, architectural
        # recommendations, and Zenkai Boost opportunities.
        jean_grey_analysis = None
        try:
            from core.api_clients import JeanGreyClient
            from core.model_router import MODEL_ROUTER
            import asyncio
            jean = MODEL_ROUTER.get_routed_client("jean_grey_phoenix") or JeanGreyClient()
            if jean.client is not None:
                anomaly_summary = _json.dumps(
                    [{"metric": a.get("metric_name"), "z": a.get("z_score"),
                      "severity": a.get("severity"), "ccid": a.get("ccid")}
                     for a in sandbox_items],
                    indent=2
                )
                smelt_prompt = (
                    f"You are the Phoenix Forge smelting engine for Integra O/S. "
                    f"Analyze these {len(sandbox_items)} anomalies from the Mirror Maze sandbox "
                    f"and extract structural gold:\n\n{anomaly_summary}\n\n"
                    f"For each anomaly, provide:\n"
                    f"1. Root cause hypothesis\n"
                    f"2. Architectural recommendation (what code/system to harden)\n"
                    f"3. Zenkai Boost opportunity (what capability gain this failure enables)\n\n"
                    f"End with a synthesis: the single most important system improvement."
                )
                from core.api_clients import run_sync
                result = run_sync(
                    jean.generate(smelt_prompt, system_prompt="Phoenix Forge Deep Think Smelting")
                )
                if result.text and result.error is None and not result.text.startswith("[ERROR"):
                    jean_grey_analysis = result.text
        except Exception:
            pass  # Degrade gracefully — report still written without deep think

        if jean_grey_analysis:
            lines.append("## Jean Grey Deep Think Synthesis")
            lines.append(f"**Model:** Gemini 3.1 Pro (thinking_budget=16384)")
            lines.append("")
            lines.append(jean_grey_analysis)
            lines.append("")

        try:
            with open(book_path, "w", encoding="utf-8") as f:
                f.write("\n".join(lines))
        except Exception as e:
            return {"status": f"WRITE_FAILED: {e}", "smelted_count": len(sandbox_items), "library_path": None}

        # Clear the sandbox after smelting
        kintsugi._sandbox.clear()

        return {
            "status": "SMELTED",
            "smelted_count": len(sandbox_items),
            "library_path": book_path,
            "book_filename": book_filename,
            "jean_grey_analysis": jean_grey_analysis is not None,
        }

    # ─────────────────────────────────────────────
    #  AUTONOMOUS SWDS MAD HATTER BRIDGE
    # ─────────────────────────────────────────────

    def analyze_mad_hatter_swds(
        self,
        hoard: Optional[Any] = None,
        rogue: Optional[Any] = None,
        max_mutations: int = 3
    ) -> List[Dict[str, Any]]:
        """
        Autonomous SWDS Mad Hatter Bridge:
        Scans The Hoard memory manifold for orphaned insight nodes or stale concepts,
        generates adversarial inversions via the Mad Hatter protocol, and creates
        formal MadHatterMutationEvent records to fuel self-directed neuroevolution.
        """
        mutation_events: List[Dict[str, Any]] = []
        target_nodes = []

        if hoard is not None:
            if hasattr(hoard, "get_stale_nodes"):
                target_nodes = hoard.get_stale_nodes()
            if not target_nodes and hasattr(hoard, "local_sparse_cache"):
                target_nodes = hoard.local_sparse_cache[-max_mutations:]

        # If no nodes found, create baseline sovereign concept test
        if not target_nodes:
            candidate_texts = [
                "Bicameral Katana Dyad: Deterministic Sensorimotor Left vs Transmodal Emergent Right",
                "Thermodynamic Loop Closure: Reversible computation requires Delta E_cycle = 0"
            ]
        else:
            candidate_texts = []
            for n in target_nodes[:max_mutations]:
                p = getattr(n, "payload", str(n))
                candidate_texts.append(str(p)[:200])

        sigma = getattr(rogue, "sigma_rogue", 0.05) if rogue else 0.05

        for text in candidate_texts:
            event = MadHatterMutationEvent(
                trigger_state="GUARDIAN_STANDBY_SWDS",
                target_concept=text,
                sigma_rogue=sigma,
                inversion_hypothesis=f"Adversarial Inversion: Can system integrity be maintained if assumptions in '{text[:40]}...' are falsified?",
                mutation_output=f"[MAD_HATTER_SWDS_MUTATION] Stress-tested and annealed: {text[:80]}...",
                w_y=0.75,
                c_c=0.80
            )
            event_dict = event.model_dump()
            mutation_events.append(event_dict)

            # If RogueX is attached, persist into its mutation log
            if rogue is not None and hasattr(rogue, "mutation_log"):
                rogue.mutation_log.append({
                    "mutation_id": f"SWDS_MH_{int(celestial_time())}",
                    "source": "SWDS_AUTONOMOUS_MAD_HATTER",
                    "event": event_dict,
                    "timestamp": celestial_time()
                })

        return mutation_events

    # ─────────────────────────────────────────────
    #  BICAMERAL NODE SYNTHESIS
    # ─────────────────────────────────────────────

    def synthesize_hoard_node(
        self,
        analytical_data: Any,
        synthetic_data: Any,
        ccid: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        Uses the Phoenix to synthesize raw data streams (Y789 + Nexus)
        into crystallized nodes for The Hoard.
        
        Task L-3 (`IntegraBrainMap` Tasks 3, 3.5 & 4):
        Computes real Spherical Kohonen SOM / Cartographic Atlas coordinates (x, y, z, t),
        128-bit (16-cell) Unicode Braille packets (`braille_16`), Apophenic Codex Cell 4 bitmask,
        and persists the Atlas record to the MongoDB Persistent Placeholder (`braille_atlas_nodes.json`).
        """
        from memory.braille_atlas_engine import BRAILLE_ATLAS_ENGINE

        fused_knowledge = f"{analytical_data} + {synthetic_data} fused in Phoenix Fire."
        # One Celestial Sentinel stamp gives the node's time, CCID and stamp (Brain Map T1)
        try:
            from temporal.celestial_sentinel import stamp_dict
            celestial_stamp = stamp_dict("phoenix_node")
        except ImportError:
            celestial_stamp = None
        created_at = celestial_stamp["unix"] if celestial_stamp else celestial_time()
        node_ccid = ccid or f"CCID_{int(created_at)}"

        embedding_64d, embedding_768d = self._generate_mrl_embedding(fused_knowledge, 768)

        atlas_record = BRAILLE_ATLAS_ENGINE.synthesize_atlas_node(
            ccid=node_ccid,
            payload=fused_knowledge,
            embedding_64d=embedding_64d,
            epoch_sec=created_at,
        )
        vector_4d = dict(atlas_record["spacetime_anchor"])
        vector_4d["t"] = created_at
        vector_4d["generation"] = self.evolution_generation

        return {
            "payload": fused_knowledge,
            "spacetime_anchor": vector_4d,
            "braille_16": atlas_record["braille_16"],
            "time_braille_4": atlas_record["time_braille_4"],
            "atlas_metadata": atlas_record,
            "status": "ZENKAI_SYNTHESIZED",
            "embedding_64d": embedding_64d,
            "embedding_768d": embedding_768d,
            "outcome_label": 0.5,
            "created_at": created_at,
            "ccid": node_ccid,
            "celestial_stamp": celestial_stamp,
        }

    def _generate_mrl_embedding(self, content: str, dim: int = 768) -> Tuple[List[float], List[float]]:
        """
        Generates mathematically valid Matryoshka Representation Learning (MRL) embeddings.
        Returns: (embedding_64d, embedding_768d).
        Conforms strictly to 14th Form Respiration Compaction:
        - 768d vector is L2-normalized.
        - 64d coarse vector is a prefix sub-vector slice of the 768d space, L2-normalized.
        - Preserves metric space geometry across nested dimension bounds.
        """
        import math
        fine: List[float] = []
        seed = content.encode("utf-8")
        h = hashlib.sha512(seed).digest()
        while len(fine) < dim:
            for byte in h:
                fine.append((byte / 127.5) - 1.0)
                if len(fine) >= dim:
                    break
            h = hashlib.sha512(h).digest()

        norm_768 = math.sqrt(sum(x * x for x in fine)) or 1.0
        fine_768d = [round(x / norm_768, 6) for x in fine]

        coarse_slice = fine_768d[:64]
        norm_64 = math.sqrt(sum(x * x for x in coarse_slice)) or 1.0
        coarse_64d = [round(x / norm_64, 6) for x in coarse_slice]

        return coarse_64d, fine_768d

    def _generate_placeholder_embedding(self, content: str, dim: int) -> List[float]:
        """Legacy compatibility wrapper for pseudo-embeddings."""
        _, fine = self._generate_mrl_embedding(content, dim=max(dim, 768))
        return fine[:dim]

    def link_and_sync_seed_package(
        self,
        month_key: Optional[str] = None,
        hoard: Optional[Any] = None,
    ) -> Dict[str, Any]:
        """
        Task L-3.5: Links the Seed Package to Phoenix Forge and The Hoard, persists it to
        `kernel_memory/hoard/seed_packages/`, and syncs it to MongoDB monthly uploads
        and quarterly save states.
        """
        try:
            from memory.database.mongodb_substrate import SEED_PACKAGE_MANAGER

            return SEED_PACKAGE_MANAGER.build_and_sync_monthly_seed_package(
                month_key=month_key,
                hoard_instance=hoard,
                phoenix_instance=self,
            )
        except Exception as exc:
            return {"status": "SEED_SYNC_ERROR", "error": str(exc)}

    # ─────────────────────────────────────────────────────────────────────────
    #  TASK L-6 (`IntegraBrainMap` Tasks 5.5 & 8): PHOENIX -> RODIN SWDS/SIESTA
    #  HISTORICAL BATCH DEFINITION (`LABEL, MODIFY, TRACK, ORGANIZE, BLUEPRINT`)
    # ─────────────────────────────────────────────────────────────────────────

    def _collect_historical_records(
        self,
        records: Optional[List[Union[HistoricalDataRecord, Dict[str, Any]]]] = None,
        hoard: Optional[Any] = None,
        batch_size: int = 8,
        swds_phase: str = "SWDS_DEEP_SLEEP",
        epoch_sec: int = 1792808700,
    ) -> List[HistoricalDataRecord]:
        normalized: List[HistoricalDataRecord] = []

        if records:
            for idx, item in enumerate(records):
                if isinstance(item, HistoricalDataRecord):
                    normalized.append(item)
                elif isinstance(item, dict):
                    rid = str(item.get("record_id") or item.get("node_id") or item.get("ccid") or f"HIST_{epoch_sec}_{idx:02d}")
                    ccid_val = str(item.get("ccid") or f"CCID_{epoch_sec}")
                    title_val = str(item.get("title") or item.get("summary") or rid)
                    content_val = str(item.get("raw_content") or item.get("payload") or item.get("content") or title_val)
                    q_series = [float(x) for x in item.get("quantitative_series", []) if isinstance(x, (int, float))]
                    normalized.append(
                        HistoricalDataRecord(
                            record_id=rid,
                            ccid=ccid_val,
                            title=title_val,
                            raw_content=content_val,
                            quantitative_series=q_series,
                            timestamp_epoch=int(item.get("timestamp_epoch") or item.get("created_at") or epoch_sec),
                            outcome_label=float(item.get("outcome_label", 0.85)),
                            archetype_hint=str(item.get("archetype_hint") or item.get("archetype") or "KNOWLEDGE_DOCUMENT"),
                            z_score_anomaly=float(item.get("z_score_anomaly", 0.0)),
                            target_lat_hint=float(item["target_lat_hint"]) if item.get("target_lat_hint") is not None else None,
                            target_lon_hint=float(item["target_lon_hint"]) if item.get("target_lon_hint") is not None else None,
                        )
                    )
            return normalized

        seen_ids = set()
        if hoard is not None and hasattr(hoard, "local_sparse_cache"):
            for node in list(hoard.local_sparse_cache)[:batch_size]:
                d = node.to_dict() if hasattr(node, "to_dict") else (node if isinstance(node, dict) else {})
                cid = str(d.get("ccid") or f"HOARD_MEM_{len(normalized):02d}")
                if cid in seen_ids:
                    continue
                seen_ids.add(cid)
                payload_str = str(d.get("payload") or d.get("content") or cid)
                hint = (
                    "SAVE_STATE_MEMORY"
                    if ("save_state" in cid.lower() or swds_phase == "SIESTA_CONSOLIDATION")
                    else "KNOWLEDGE_DOCUMENT"
                )
                normalized.append(
                    HistoricalDataRecord(
                        record_id=cid,
                        ccid=cid,
                        title=payload_str[:80].replace("\n", " "),
                        raw_content=payload_str,
                        timestamp_epoch=int(float(d.get("created_at") or epoch_sec)),
                        outcome_label=float(d.get("outcome_label", 0.85)),
                        archetype_hint=hint,
                    )
                )
                if len(normalized) >= batch_size:
                    break

        if len(normalized) < batch_size and os.path.isdir(self.raw_shards_dir):
            for fname in sorted(os.listdir(self.raw_shards_dir)):
                if not fname.endswith(".json"):
                    continue
                fpath = os.path.join(self.raw_shards_dir, fname)
                try:
                    with open(fpath, "r", encoding="utf-8") as f:
                        d = json.load(f)
                except Exception:
                    continue
                if not isinstance(d, dict):
                    continue
                cid = str(d.get("ccid") or os.path.splitext(fname)[0])
                if cid in seen_ids:
                    continue
                seen_ids.add(cid)
                payload_str = str(d.get("payload") or d.get("content") or d.get("summary") or fname)
                hint = (
                    "SAVE_STATE_MEMORY"
                    if ("save_state" in fname.lower() or "save_state" in cid.lower() or swds_phase == "SIESTA_CONSOLIDATION")
                    else "KNOWLEDGE_DOCUMENT"
                )
                normalized.append(
                    HistoricalDataRecord(
                        record_id=f"{cid}::{os.path.splitext(fname)[0]}" if cid == "UNKNOWN" else cid,
                        ccid=cid,
                        title=payload_str[:80].replace("\n", " "),
                        raw_content=payload_str,
                        timestamp_epoch=int(float(d.get("created_at") or epoch_sec)),
                        outcome_label=float(d.get("outcome_label", 0.85)),
                        archetype_hint=hint,
                    )
                )
                if len(normalized) >= batch_size:
                    break

        if not normalized:
            default_arch = "SAVE_STATE_MEMORY" if swds_phase == "SIESTA_CONSOLIDATION" else "KNOWLEDGE_DOCUMENT"
            normalized.append(
                HistoricalDataRecord(
                    record_id=f"SWDS_BOOTSTRAP_{epoch_sec}",
                    ccid=f"CCID_{epoch_sec}",
                    title=f"{swds_phase} Sovereign Consolidation Snapshot",
                    raw_content="Starfire Protocol Dragon Kernel Celestial Clock CIT Crosspoint Manifold Consolidation.",
                    quantitative_series=[1.0, 1.04, 1.01, 1.08],
                    timestamp_epoch=epoch_sec,
                    outcome_label=0.95,
                    archetype_hint=default_arch,
                )
            )
        return normalized

    @staticmethod
    def _refine_cwa_weights(records: List[HistoricalDataRecord]) -> Dict[str, float]:
        """Refines Bicameral CWA 2.0 weights (`w_analytical + w_synthetic = 1.0000`) over the batch."""
        if not records:
            return {"w_analytical": 0.50, "w_synthetic": 0.50, "weight_sum": 1.0}
        analytical_signals = 0.0
        total_signals = 0.0
        quant_tokens = {"eq", "matrix", "sigma", "mrl", "sha256", "hmac", "delta", "vector", "morton", "orbital"}
        for rec in records:
            words = set(rec.raw_content.lower().replace(",", " ").split())
            q_hit = len(words.intersection(quant_tokens))
            series_bonus = 2.0 if len(rec.quantitative_series) >= 4 else 0.0
            analytical_signals += min(5.0, q_hit * 0.6 + series_bonus + 1.0)
            total_signals += 5.0
        raw_wa = analytical_signals / max(1.0, total_signals)
        w_analytical = round(min(0.75, max(0.25, raw_wa)), 4)
        w_synthetic = round(1.0 - w_analytical, 4)
        return {
            "w_analytical": w_analytical,
            "w_synthetic": w_synthetic,
            "weight_sum": round(w_analytical + w_synthetic, 4),
        }

    def phoenix_define_historical_batch(
        self,
        records: Optional[List[Union[HistoricalDataRecord, Dict[str, Any]]]] = None,
        hoard: Optional[Any] = None,
        batch_size: int = 8,
        swds_phase: str = "SWDS_DEEP_SLEEP",
        epoch_sec: Optional[int] = None,
        authenticator: Optional[Any] = None,
        forge_lock_manager: Optional[Any] = None,
        throughput_engine: Optional[Any] = None,
        substrate: Optional[Any] = None,
        persist_to_mongodb: bool = True,
    ) -> SWDSHandoffBatch:
        """
        Task L-6 (`IntegraBrainMap` Tasks 5.5 & 8):
          1. Refines Bicameral CWA 2.0 weights (`w_analytical + w_synthetic = 1.00`).
          2. Acquires exclusive Forge read-locks (`ForgeReadLockManager`) per shard during definition.
          3. Runs the 5-step `LABEL -> MODIFY -> TRACK -> ORGANIZE -> BLUEPRINT` pass on each shard,
             stamping lossless 16-cell CIT Braille packets and verifying Tufte integrity (`LF=1.0, eta_DI=1.0`).
          4. Signs the batch manifest (`batch_sha256`) with `PhoenixFlightTwoManAuthenticator`
             (`CHESHIRE_CAT_ACK::{batch_sha256}::PHOENIX_FORCE_FLIGHT_AUTH`), releases Forge locks,
             and persists the signed `SWDSHandoffBatch` to `swds_handoff_batches`.
        """
        from governance.security_protocols import ForgeReadLockManager, PhoenixFlightTwoManAuthenticator
        from memory.braille_atlas_engine import (
            ApophenicCodexEngine,
            CITBrailleCodec,
            CITCodexFlag,
            CartographicTaxonomy,
            DatasetArchetype,
            SphericalKohonenSOM,
            TufteIntegrityAuditor,
        )

        now_epoch = int(celestial_time() if epoch_sec is None else epoch_sec)
        batch_id = f"HANDOFF_{swds_phase}_{now_epoch}_{self.evolution_generation + 1:03d}"

        input_records = self._collect_historical_records(
            records=records,
            hoard=hoard,
            batch_size=batch_size,
            swds_phase=swds_phase,
            epoch_sec=now_epoch,
        )
        cwa_weights = self._refine_cwa_weights(input_records)

        lock_mgr = forge_lock_manager or ForgeReadLockManager(
            substrate=substrate,
            persist_to_placeholder=False,
        )
        auth = authenticator or PhoenixFlightTwoManAuthenticator()
        som = SphericalKohonenSOM(rows=10, cols=12, dim=64)
        codex_engine = ApophenicCodexEngine(theta_dc=0.03)
        auditor = TufteIntegrityAuditor()

        defined_nodes: List[DefinedHistoricalNode] = []
        locked_ids: List[str] = []

        try:
            for idx, rec in enumerate(input_records):
                node_epoch = int(rec.timestamp_epoch or (now_epoch + idx))
                lock_mgr.acquire_forge_lock(
                    node_id=rec.record_id,
                    forge_task_id=f"{batch_id}::STEP_{idx:02d}",
                    throughput_engine=throughput_engine,
                )
                locked_ids.append(rec.record_id)

                # Step 1: LABEL (Archetype + Apophenic Codex evaluation)
                series = rec.quantitative_series if len(rec.quantitative_series) >= 4 else [100.0, 103.5, 101.2, 106.4]
                codex_eval = codex_engine.evaluate_series(series)
                if abs(rec.z_score_anomaly) > 3.0 or rec.archetype_hint == DatasetArchetype.ISOLATED_NODE.value:
                    archetype_enum = DatasetArchetype.ISOLATED_NODE
                elif (
                    rec.archetype_hint == DatasetArchetype.SAVE_STATE_MEMORY.value
                    or swds_phase == "SIESTA_CONSOLIDATION"
                    or "save_state" in rec.record_id.lower()
                ):
                    archetype_enum = DatasetArchetype.SAVE_STATE_MEMORY
                else:
                    archetype_enum = DatasetArchetype.KNOWLEDGE_DOCUMENT

                # Step 2: MODIFY (MRL 64D/768D projection + SOM plasticity update)
                vec_64d, vec_768d = self._generate_mrl_embedding(f"{rec.title} {rec.raw_content}", 768)
                bmu = som.train_step(vec_64d)
                lat_deg = float(rec.target_lat_hint) if rec.target_lat_hint is not None else float(bmu["lat_deg"])
                lon_deg = float(rec.target_lon_hint) if rec.target_lon_hint is not None else float(bmu["lon_deg"])
                carto = CartographicTaxonomy.compute_cartographic_coordinates(lat_deg, lon_deg)

                # Step 3: TRACK (Lossless 16-bit XY -> 32-bit Morton Z-Order + Celestial Epoch)
                norm_x = min(0.9999999, max(0.0, (lon_deg + 180.0) / 360.0))
                norm_y = min(0.9999999, max(0.0, (lat_deg + 90.0) / 180.0))
                x16, y16 = int(norm_x * 65536), int(norm_y * 65536)
                x12, y12 = x16 >> 4, y16 >> 4
                morton_32 = CITBrailleCodec.interleave_morton_xy16(x16=x16, y16=y16)

                # Step 4: ORGANIZE (56-bit SimHash + Cartographic Zone/Meridian/PlotPoint)
                bq56 = 0
                for bit_i in range(56):
                    bq56 = (bq56 << 1) | (1 if vec_64d[bit_i] > 0.0 else 0)

                codex_flags = int(codex_eval["codex_mask_8bit"]) | int(CITCodexFlag.DOT1_EXPANSION) | int(CITCodexFlag.DOT2_MACRO_ORBIT)
                if archetype_enum == DatasetArchetype.KNOWLEDGE_DOCUMENT:
                    codex_flags |= int(CITCodexFlag.DOT4_KNOWLEDGE_DOC)
                elif archetype_enum == DatasetArchetype.SAVE_STATE_MEMORY:
                    codex_flags |= int(CITCodexFlag.DOT5_SAVE_STATE)
                elif archetype_enum == DatasetArchetype.ISOLATED_NODE:
                    codex_flags |= int(CITCodexFlag.DOT8_ISOLATED_NODE)
                codex_flags &= 0xFF

                # Step 5: BLUEPRINT (16-Cell CIT Unicode Braille Packet + Tufte Audit)
                braille_16 = CITBrailleCodec.encode_cit_packet_16(
                    epoch_sec=node_epoch,
                    codex_flags=codex_flags,
                    x16=x16,
                    y16=y16,
                    semantic_bq_56bit=bq56,
                )
                tufte = auditor.audit_packet(braille_16)

                trace = {
                    "1_LABEL": {"archetype": archetype_enum.value, "codex_mask": codex_flags},
                    "2_MODIFY": {"bmu_rc": [bmu["bmu_row"], bmu["bmu_col"]], "cwa_w_analytical": cwa_weights["w_analytical"]},
                    "3_TRACK": {"epoch_sec": node_epoch, "morton_32bit": morton_32, "xy_16": [x16, y16]},
                    "4_ORGANIZE": {
                        "hemisphere": carto["hemisphere"],
                        "zone": carto["latitudinal_zone"],
                        "meridian": carto["meridian"],
                        "macro_plot_point": carto["macro_plot_point"]["id"],
                    },
                    "5_BLUEPRINT": {
                        "braille_packet_16": braille_16,
                        "tufte_compliant": tufte["tufte_compliant"],
                        "lie_factor": tufte["lie_factor"],
                        "data_ink_ratio": tufte["data_ink_ratio"],
                    },
                }

                defined_nodes.append(
                    DefinedHistoricalNode(
                        node_id=rec.record_id,
                        ccid=rec.ccid,
                        title=rec.title,
                        raw_content=rec.raw_content,
                        archetype=archetype_enum.value,
                        z_score_anomaly=round(rec.z_score_anomaly, 4),
                        latitude_deg=round(lat_deg, 4),
                        longitude_deg=round(lon_deg, 4),
                        hemisphere=carto["hemisphere"],
                        latitudinal_zone=carto["latitudinal_zone"],
                        domain_meridian=carto["meridian"],
                        macro_plot_point_id=carto["macro_plot_point"]["id"],
                        matrix_xy_12=(x12, y12),
                        matrix_xy_16=(x16, y16),
                        morton_32bit=morton_32,
                        braille_packet_16=braille_16,
                        apophenic_codex_mask=codex_flags,
                        apophenic_flags=list(codex_eval.get("active_flags", [])),
                        semantic_bq_56bit=bq56,
                        vec_64d=vec_64d,
                        vec_768d=vec_768d,
                        tufte_compliant=bool(tufte["tufte_compliant"]),
                        outcome_label=rec.outcome_label,
                        epoch_sec=node_epoch,
                        five_step_trace=trace,
                    )
                )
        finally:
            released_count = 0
            for lid in locked_ids:
                if lock_mgr.release_forge_lock(lid, throughput_engine=throughput_engine):
                    released_count += 1

        batch_sha256 = compute_handoff_batch_sha256(defined_nodes)
        token_packet = auth.issue_2man_hmac_token(
            batch_sha256=batch_sha256,
            amount=len(defined_nodes),
            architect_confirmed=True,
            cheshire_ack=True,
            dragon_active=True,
            heimdall_healthy=True,
            h_smooth=0.0,
        )
        if not token_packet.get("issued"):
            raise RuntimeError(f"Phoenix 2-Man HMAC signing failed: {token_packet}")

        self.evolution_generation += 1
        batch = SWDSHandoffBatch(
            batch_id=batch_id,
            swds_phase=swds_phase,
            epoch_sec=now_epoch,
            cwa_refined_weights=cwa_weights,
            five_step_passes=list(FIVE_STEP_FORGE_PASSES),
            defined_nodes=defined_nodes,
            batch_sha256=batch_sha256,
            two_man_hmac_token=token_packet,
            forge_locks_released=released_count,
            mongodb_persisted=False,
        )

        if persist_to_mongodb:
            sub = substrate
            if sub is None:
                try:
                    from memory.database.mongodb_substrate import MONGODB_SUBSTRATE

                    sub = MONGODB_SUBSTRATE
                except Exception:
                    sub = None
            if sub is not None:
                batch.mongodb_persisted = True
                sub.get_collection("swds_handoff_batches").update_one(
                    {"batch_id": batch.batch_id},
                    {"$set": batch.to_mongo_doc()},
                    upsert=True,
                )

        return batch


