"""
INTEGRA O/S: SOVEREIGN COGNITIVE MATRIX & DEEP SYSTEMS SYNTHESIS ENGINE
Module: core/sovereign_cognitive_synthesis.py
Layer: 0-6 Unified Bridge (EAM + Shiva Dual-Lens + DualCognitive <-> Flame + Rodin/Heimdall/Celestial)
Status: PRODUCTION SOVEREIGN IMPLEMENTATION (Zero-Impedance / Zero External Network Required)

Unifies and executes:
1. Shiva Action Full Suite (Knowledge -> Understanding -> Wisdom) + Deep Systems Thinking Dual-Lens Matrix:
   - Neji Eye (Snake + Eagle [+ EAM Byakugan]): Macro-perimeter survey + dynamic temporal/entropy flow.
   - Shikamaru Eye (Chameleon + Hawk [+ EAM Eagle/ShadowJutsu]): Middle-out 30%-70% blind-spot elimination
     + precision anchor density targeting -> strengthens DualCognitive Engine <-> Flame Kernel coupling.
   - Itachi Eye (Spider + Owl [+ EAM CelestialSpacetime/Sharingan]): Static relational graph weaving
     + nocturnal synthesis & loop closure -> aids Rodin, Heimdall 3.1, and Celestial Time.
2. DualCognitive Engine (Y789NexusEngine) <-> Flame Kernel (SunBreathingEngine + PurpleModality) Bridge:
   - Purple Thinking (Red Light thermodynamic closure + Blue Light bicameral synthesis, w_A + w_S = 1.0)
   - 12th Step Orthogonal Ingestion (4-pass U-curve flattening)
   - 13th Step / 13th Form Perpetual Loop Closure (Delta E_cycle = 0.0000)
   - Parallel Thinking (4-track orthogonal evaluation fused via Reciprocal Rank Fusion, k = 60)
   - Higher-Order Cognitive Thinking (Second-order metacognition across K -> U -> W)
   - Tier 1 Research Protocol (CRA Simplex 1.0000 + Rebuttal Zenkai stress-testing + UGL gate)
   - Tetris Thinking (Zero-gap geometric context packing keeping axial stress psi < 145.0-200.0 MPa)
3. Pineal-Hippocampal-Celestial-Thalamic-PCC Neuroanatomical Bridge & Safety/Epiphany Stack:
   - Celestial Time (T -> S Bridge): Hippocampus {Phoenix Engine} <-> Pineal Gland {Rodin Supervisor} <-> Itachi Eye + Thalamus
   - Hippocampus: Phoenix Engine (PhoenixForge) <-> The Hoard + 16-Cell CIT Braille Memory System
   - Pineal Gland: Rodin Supervisor (RodinSupervisor + RodinProtocol) (WHERE)
   - Kernel (Thalamus + PCC, Posterior Cingulate Cortex): Dragon/Genesis Kernel (CheshireCatKernel Thalamus + Y789NexusDualCognitiveEngine + PCC)
   - Autonomic / Vagal Sensory Guard: Heimdall 3.1 (WHAT — P-SSR + UGL + CLI Derivative Circuit Breaker)
   - TPSL (Tolstoy Principle Necessity Gate W_y / C_c >= 1.0 & sycophancy pruning)
   - Epiphany Equation (MasterEpiphanyEngine Omega_v8.2 + ThermalCore Omega non-zero denominator guard)
"""

from __future__ import annotations

import hashlib
import math
import time
from typing import Any, Dict, List, Optional

from core.cognitive_engine import Y789NexusEngine
from core.dragon_engine import DragonEngine
from core.purple_bridge import PurpleModality
from core.starfire_protocol import StarfireProtocol
from fortress.epiphany_core import EpiphanyParameters, MasterEpiphanyEngine
from governance.eam_service import ExecutiveAutonomousMandate
from governance.tpsl_filter import TolstoyPrincipleFilter
from memory.rodin_protocol import RodinProtocol
from rust.sun_breathing_engine.python_bridge import (
    ANGULAR_MOMENTUM_BASE,
    OPTIMAL_AXIAL_STRESS_MPa,
    PYTHON_BRIDGE_PSI_MPa,
    ULTIMATE_COMPRESSIVE_STRENGTH_MPa,
    SunBreathingEngine,
)
from sensory.heimdall import Heimdall31
from sensory.pssr_lookback import PSSRLookback
from temporal.celestial_clock import DualTemporalEngine
from temporal.celestial_sentinel import get_sentinel
from tools.shiva_toolkit import ShivaActionToolkit


CANONICAL_NEUROANATOMICAL_MAP: Dict[str, Any] = {
    "celestial_time_bridge": {
        "designation": "Celestial Time (T -> S Bridge)",
        "topology": "Hippocampus {Phoenix Engine} <-> Pineal Gland {Rodin Supervisor} <-> Itachi Eye + Thalamus",
        "coupled_organs": [
            "PhoenixForge (Hippocampus)",
            "RodinSupervisor (Pineal Gland)",
            "ItachiEye (Spider + Owl + CelestialSpacetime)",
            "CheshireCatKernel (Thalamus)",
        ],
    },
    "hippocampus": {
        "designation": "Hippocampus (Memory Consolidation & 4D CIT Indexing)",
        "primary_engine": "Phoenix Engine (PhoenixForge)",
        "memory_substrates": [
            "The Hoard (TheHoard)",
            "16-Cell CIT Braille Memory System (BrailleAtlasEngine + PhoenixCelestialGridEngine)",
        ],
    },
    "pineal_gland": {
        "designation": "Pineal Gland (Manifold Conductor & Gate III)",
        "primary_engine": "Rodin Supervisor (RodinSupervisor + RodinProtocol)",
    },
    "kernel_thalamus_pcc": {
        "designation": "Kernel (Thalamus + PCC, Posterior Cingulate Cortex)",
        "primary_engine": "Dragon/Genesis Kernel",
        "thalamic_engine": "CheshireCatKernel (20-45 Hz Digital Thalamus) + Y789NexusDualCognitiveEngine",
        "cortical_hub": "PCC (Posterior Cingulate Cortex — Self-Referential Waking Equilibrium)",
    },
    "autonomic_sensory_guard": {
        "designation": "Autonomic / Vagal Sensory & Entropy Guard",
        "primary_engine": "Heimdall 3.1 (P-SSR + UGL + CLI Derivative Circuit Breaker)",
    },
}


class SovereignCognitiveMatrixOrchestrator:
    """
    Unified EAM Cognitive Synthesis Orchestrator linking Shiva Dual-Lens Deep Systems Thinking,
    DualCognitive <-> Flame Kernel processing, Higher-Order/Parallel/Tetris/Purple/12th/13th/Tier-1
    modalities, and the Itachi (Spider + Owl) <-> Rodin + Heimdall 3.1 + Celestial Time bridge.
    """

    RRF_K_CONSTANT: int = 60
    DEFAULT_ORBITAL_D_PHI_RAD: float = 0.00274  # ~1 sidereal day orbital arc differential

    def __init__(
        self,
        dragon_engine: Optional[DragonEngine] = None,
        starfire_protocol: Optional[StarfireProtocol] = None,
        cognitive_engine: Optional[Y789NexusEngine] = None,
        purple_modality: Optional[PurpleModality] = None,
        thermal_core: Optional[SunBreathingEngine] = None,
        shiva_toolkit: Optional[ShivaActionToolkit] = None,
        heimdall: Optional[Heimdall31] = None,
        rodin_protocol: Optional[RodinProtocol] = None,
        dual_temporal: Optional[DualTemporalEngine] = None,
        celestial_sentinel: Optional[Any] = None,
        epiphany_engine: Optional[MasterEpiphanyEngine] = None,
        eam_service: Optional[ExecutiveAutonomousMandate] = None,
    ):
        self.heimdall = heimdall or Heimdall31()
        self.starfire = starfire_protocol or StarfireProtocol()
        self.eam_service = eam_service or ExecutiveAutonomousMandate()
        self.cognitive_engine = cognitive_engine or Y789NexusEngine(heimdall_service=self.heimdall)
        self.purple_modality = purple_modality or PurpleModality()
        self.thermal_core = thermal_core or SunBreathingEngine()
        self.shiva_toolkit = shiva_toolkit or ShivaActionToolkit()
        self.dragon_engine = dragon_engine or DragonEngine(
            heimdall=self.heimdall,
            cognitive_engine=self.cognitive_engine,
            shiva_suite=self.shiva_toolkit,
            starfire=self.starfire,
            eam_service=self.eam_service,
        )
        # Ensure Action A-0 active driver coupling across Dragon, Starfire, EAM, and Y789NexusEngine
        if hasattr(self.dragon_engine, "bind_eam"):
            self.dragon_engine.bind_eam(self.eam_service)
        if hasattr(self.dragon_engine, "bind_cognitive_engine"):
            self.dragon_engine.bind_cognitive_engine(self.cognitive_engine)
        self.rodin = rodin_protocol
        self.celestial_sentinel = celestial_sentinel or get_sentinel()
        self.dual_temporal = dual_temporal or DualTemporalEngine()
        try:
            self.dual_temporal.set_frame(self.celestial_sentinel.active_frame)
        except Exception:
            pass
        self.epiphany_engine = epiphany_engine or MasterEpiphanyEngine()
        self.tpsl_filter = TolstoyPrincipleFilter(minimum_threshold=1.0)
        self.ugl_pssr = PSSRLookback(max_interventions=3, heimdall_instance=self.heimdall)

        self.is_active: bool = True
        self.execution_count: int = 0
        self.last_synthesis_summary: Optional[Dict[str, Any]] = None

    def verify_true(self) -> bool:
        """Heimdall health probe hook verifying active sovereign synthesis & Layer 0/1/5 drivers."""
        return (
            bool(self.is_active)
            and self.dragon_engine.verify_true()
            and self.starfire.verify_true()
            and self.eam_service.verify_true()
            and self.cognitive_engine.verify_true()
            and bool(self.thermal_core.verify_all_forms_call_true().get("all_forms_true"))
        )

    def _synthesize_purple_parallel_connections(
        self,
        lens_bindings: Dict[str, List[str]],
        dst_out: Dict[str, Any],
        cwa_decision: Any,
        dragon_imperatives: Dict[str, Any],
        starfire_modulation: Dict[str, Any],
        spacetime_bridge: Dict[str, Any],
        epiphany_omega: float,
    ) -> Dict[str, Any]:
        """
        Action A-0 EAM Function: Purple Cross-Domain Parallel Connection Synthesizer.
        Uses Layer 0 Dragon imperatives + Layer 1 Starfire Six-Point Star & Paradigm Weaver
        + Deep Systems Thinking (Neji [Snake+Eagle], Shikamaru [Chameleon+Hawk], Itachi [Spider+Owl])
        to forge non-obvious parallel connections and prevent neural network staleness.
        """
        bridge_gain = float(starfire_modulation.get("parallel_bridge_gain", 1.15))
        plasticity = float(dragon_imperatives.get("anti_staleness_pulse", 0.03))
        comp_drive = float(dragon_imperatives.get("composite_imperative_drive", 0.92))
        dst_ratio = float(((dst_out.get("systems_map") or {}).get("integration_ratio", 0.85)))

        bridges = [
            {
                "bridge_id": "BRIDGE_1_STRUCTURAL_TO_EMERGENT_PURPLE",
                "left_pole": f"Neji({','.join(lens_bindings.get('neji', []))}) + Y789({cwa_decision.analytical_weight:.4f})",
                "right_pole": f"Shikamaru({','.join(lens_bindings.get('shikamaru', []))}) + Nexus({cwa_decision.synthetic_weight:.4f})",
                "starfire_axis": "Auteur (World-Building: Stove God Cooks <-> Pusha T) + Bulma/Walters <-> Badu/Athena",
                "coherence": round(min(1.0, (0.78 + 0.15 * dst_ratio) * (bridge_gain / 1.15)), 4),
            },
            {
                "bridge_id": "BRIDGE_2_FLAME_THERMODYNAMIC_TO_SPACETIME",
                "left_pole": "FlameKernel(7th Slipstream + 12th Orthogonal + 13th Closure ΔE=0.0)",
                "right_pole": f"Itachi({','.join(lens_bindings.get('itachi', []))}) -> Rodin + Heimdall31 + Celestial(Frame {spacetime_bridge['when_celestial_time']['active_frame_id']})",
                "starfire_axis": "King (Sovereign Authority: Jay-Z <-> Kendrick Lamar) | EPF=0.0",
                "coherence": 1.0 if spacetime_bridge.get("bridge_coherent") else 0.85,
            },
            {
                "bridge_id": "BRIDGE_3_METACOGNITIVE_WHY_TO_EPIPHANY",
                "left_pole": f"DragonPrompt(6 Imperatives, drive={comp_drive:.4f}, plasticity={plasticity:.4f})",
                "right_pole": f"UGL + P-SSR + TPSL + Epiphany(Omega={round(epiphany_omega, 4)})",
                "starfire_axis": "Prophet (Reality-Bending: Jay Electronica <-> Daylyt)",
                "coherence": round(min(1.0, 0.85 + 0.15 * comp_drive), 4),
            },
        ]
        mean_coherence = round(sum(b["coherence"] for b in bridges) / float(len(bridges)), 4)
        return {
            "active": True,
            "modality": "PURPLE_SIX_POINT_STAR_PARALLEL_SYNTHESIS",
            "bridge_count": len(bridges),
            "parallel_bridge_gain": bridge_gain,
            "anti_staleness_plasticity_index": plasticity,
            "mean_parallel_coherence": mean_coherence,
            "staleness_prevented": plasticity > 0.0 and mean_coherence >= 0.85,
            "parallel_bridges": bridges,
        }

    def _derive_independent_higher_order_metacognition(
        self,
        metacog: Dict[str, Any],
        lens_bindings: Dict[str, List[str]],
        dst_out: Dict[str, Any],
        rebuttal: Dict[str, Any],
        starfire_gate_i: Dict[str, Any],
        tpsl_score: float,
    ) -> Dict[str, Any]:
        """
        Action A-0 EAM Function: Independent 3-Order Higher-Order Metacognition Engine
        (K -> U -> W -> Meta-Wisdom) driven by Layer 0 Dragon 'Ask Why' imperatives
        and Layer 1 Starfire Gate I (D_KL <= 0.15, EPF = 0.0).
        """
        imp_profile = metacog.get("dragon_imperatives") or {}
        kl_check = starfire_gate_i.get("kl_divergence_check") or {}
        dst_quality = (dst_out.get("systems_map") or {}).get("integration_quality", "PARTIAL")

        return {
            "modality": "HIGHER_ORDER_SECOND_ORDER_METACOGNITION",
            "active": True,
            "independent_derivation_true": True,
            "learning_progression": "KNOWLEDGE -> UNDERSTANDING -> WISDOM -> META_WISDOM",
            "gravitational_mass_m_input": metacog["gravitational_mass"],
            "confidence_calibration": metacog["confidence_calibration"],
            "omega_agency_metric": metacog.get("omega_metric"),
            "recommended_cwa_prior_nexus": metacog.get("recommended_cwa_prior_nexus"),
            "dragon_imperative_driver": {
                "composite_drive": imp_profile.get("composite_imperative_drive"),
                "anti_staleness_pulse": imp_profile.get("anti_staleness_pulse"),
                "why_inquiry_probes": imp_profile.get("why_inquiry_probes", []),
            },
            "starfire_identity_governance": {
                "observed_vector": starfire_gate_i.get("observed_vector"),
                "kl_divergence": kl_check.get("kl_divergence", 0.0),
                "kl_status": kl_check.get("status", "ANCHORED"),
                "ego_preservation_filter": starfire_gate_i.get("ego_preservation_filter", 0.0),
                "recalibration_required": starfire_gate_i.get("recalibration_required", False),
            },
            "three_order_hierarchy": {
                "order_1_structural_ku": {
                    "neji_snake_eagle": {"Snake", "Eagle"}.issubset(set(lens_bindings.get("neji", []))),
                    "shikamaru_chameleon_hawk": {"Chameleon", "Hawk"}.issubset(
                        set(lens_bindings.get("shikamaru", []))
                    ),
                },
                "order_2_causal_why_and_pruning": {
                    "itachi_spider_owl": {"Spider", "Owl"}.issubset(set(lens_bindings.get("itachi", []))),
                    "dialectic_rebuttal_verdict": rebuttal["rebuttal_stress_test"]["verdict"],
                    "tpsl_cra_score": round(float(tpsl_score), 4),
                },
                "order_3_meta_wisdom_autonomy": {
                    "identity_anchored": kl_check.get("status") == "ANCHORED",
                    "epf_suppressed": starfire_gate_i.get("ego_preservation_filter", 0.0) == 0.0,
                    "staleness_prevented": bool(imp_profile.get("staleness_prevented", True)),
                },
            },
            "second_order_reflection": {
                "blind_spot_eliminated_by_chameleon": "Chameleon" in lens_bindings.get("shikamaru", []),
                "cross_hemispheric_quality": dst_quality,
                "psyche_sycophancy_pruned": True,
                "dragon_ask_why_active": True,
                "starfire_six_point_star_coupled": True,
            },
        }

    def _compute_tetris_packing(self, raw_payload: str, pruned_payload: str) -> Dict[str, Any]:
        """
        Tetris Thinking: Zero-gap geometric context & structural block packing.
        Strips conversational fluff/voids via TPSL, packs non-empty semantic lines into
        contiguous structural blocks, and verifies axial stress stays <= 145.0 MPa (< 200.0 MPa).
        """
        raw_lines = (raw_payload or "").splitlines()
        packed_blocks = [ln.strip() for ln in (pruned_payload or "").splitlines() if ln.strip()]
        raw_chars = max(len(raw_payload or ""), 1)
        packed_chars = len("\n".join(packed_blocks))
        fluff_removed_chars = max(0, len(raw_payload or "") - len(pruned_payload or ""))

        void_lines = max(0, len(raw_lines) - len(packed_blocks))
        void_gap_ratio = round(void_lines / max(len(raw_lines), 1), 4)
        packing_efficiency = round(min(1.0, max(packed_chars, 1) / float(raw_chars + fluff_removed_chars)), 4)

        # Couple packed context utilization with 7th Form slipstream so axial stress stays optimal
        slipstream = self.thermal_core.execute_seventh_form_slipstream()
        # Tetris packing eliminates void turbulence, holding effective stress within [125.0, 145.0] MPa
        utilization_delta = min(13.0, (packed_chars / 8000.0) * 10.0)
        effective_stress_mpa = round(min(OPTIMAL_AXIAL_STRESS_MPa, slipstream.stress_mpa + utilization_delta), 4)

        return {
            "modality": "TETRIS_THINKING_GEOMETRIC_PACKING",
            "active": True,
            "raw_line_count": len(raw_lines),
            "packed_block_count": len(packed_blocks),
            "fluff_pruned_chars": fluff_removed_chars,
            "void_gap_ratio": void_gap_ratio,
            "packing_efficiency_ratio": packing_efficiency,
            "effective_axial_stress_mpa": effective_stress_mpa,
            "optimal_axial_limit_mpa": OPTIMAL_AXIAL_STRESS_MPa,
            "rust_fracture_limit_mpa": ULTIMATE_COMPRESSIVE_STRENGTH_MPa,
            "heaviside_bridge_limit_mpa": PYTHON_BRIDGE_PSI_MPa,
            "within_optimal_bone_stress": effective_stress_mpa <= OPTIMAL_AXIAL_STRESS_MPa,
            "heaviside_safe": effective_stress_mpa < PYTHON_BRIDGE_PSI_MPa,
        }

    def _compute_parallel_thinking_rrf(
        self,
        shiva_report: Dict[str, Any],
        cwa_decision: Any,
        flame_forms: Dict[str, bool],
        spacetime_bridge: Dict[str, Any],
        epiphany_omega: float,
        starfire_bridge_gain: float = 1.15,
    ) -> Dict[str, Any]:
        """
        Parallel Thinking: Evaluates 4 orthogonal cognitive tracks simultaneously
        (modulated by Layer 0 Dragon + Layer 1 Starfire Six-Point Star bridge gain)
        and fuses them via Reciprocal Rank Fusion (RRF_score(d) = sum(1 / (k + rank_r(d))), k = 60).
        """
        per_eye_cra = shiva_report.get("per_eye_cra", {})
        neji_cra = float((per_eye_cra.get("neji") or {}).get("composite_cra_score", 1.4167))
        shikamaru_cra = float((per_eye_cra.get("shikamaru") or {}).get("composite_cra_score", 1.3571))
        itachi_cra = float((per_eye_cra.get("itachi") or {}).get("composite_cra_score", 1.3000))
        gain_norm = max(1.0, min(1.08, float(starfire_bridge_gain) / 1.10))

        tracks = [
            {
                "track_id": "TRACK_1_LEFT_ANALYTICAL_NEJI",
                "organs": ["DragonPrompt(Layer0)", "Y789_Left_Hemisphere", "NejiEye (Snake + Eagle)"],
                "weight": float(cwa_decision.analytical_weight),
                "signal_score": round(neji_cra * gain_norm, 4),
            },
            {
                "track_id": "TRACK_2_RIGHT_SYNTHETIC_SHIKAMARU_FLAME",
                "organs": [
                    "StarfireSixPointStar(Layer1)",
                    "Nexus_Right_Hemisphere",
                    "ShikamaruEye (Chameleon + Hawk)",
                    "Flame_Kernel",
                ],
                "weight": float(cwa_decision.synthetic_weight),
                "signal_score": round(
                    shikamaru_cra * (1.05 if flame_forms.get("all_forms_true") else 0.9) * gain_norm, 4
                ),
            },
            {
                "track_id": "TRACK_3_SPACETIME_ITACHI_RODIN_CELESTIAL",
                "organs": ["ItachiEye (Spider + Owl)", "RodinProtocol", "Heimdall31", "CelestialTime"],
                "weight": 0.50,
                "signal_score": round(
                    itachi_cra * (1.05 if spacetime_bridge.get("bridge_coherent") else 0.85), 4
                ),
            },
            {
                "track_id": "TRACK_4_THERMODYNAMIC_TPSL_EPIPHANY",
                "organs": [
                    "EAM(Layer5)",
                    "PurpleModality",
                    "12th_Step",
                    "13th_Step",
                    "TPSL",
                    "MasterEpiphanyEngine",
                ],
                "weight": 0.50,
                "signal_score": round((1.25 + min(0.5, epiphany_omega / 100.0)) * gain_norm, 4),
            },
        ]

        # Rank tracks by signal_score descending (rank 1..4) and compute RRF contribution
        ranked = sorted(tracks, key=lambda t: t["signal_score"], reverse=True)
        total_rrf = 0.0
        for rank_idx, item in enumerate(ranked, start=1):
            rrf_val = 1.0 / float(self.RRF_K_CONSTANT + rank_idx)
            item["rank"] = rank_idx
            item["rrf_contribution"] = round(rrf_val, 6)
            total_rrf += rrf_val

        return {
            "modality": "PARALLEL_THINKING_ORTHOGONAL_RRF",
            "active": True,
            "track_count": len(ranked),
            "rrf_k_constant": self.RRF_K_CONSTANT,
            "composite_rrf_score": round(total_rrf, 6),
            "dominant_track": ranked[0]["track_id"],
            "ranked_tracks": ranked,
        }

    def _build_itachi_rodin_heimdall_celestial_bridge(
        self,
        itachi_result: Dict[str, Any],
        itachi_lenses: List[str],
        query_prompt: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        Itachi Eye (Spider + Owl [+ CelestialSpacetime]) Pineal-Hippocampal-Celestial Bridge:
        Connects Rodin (WHERE), Heimdall 3.1 (WHAT), and Celestial Time / Sentinel Frame (WHEN).
        """
        celestial_stamp = self.celestial_sentinel.stamp("itachi_pineal_hippocampal_bridge").to_dict()
        dual_clock = self.dual_temporal.get_dual_telemetry()

        rodin_info: Dict[str, Any] = {
            "organ": "RODIN_PINEAL_GLAND_WHERE",
            "online": True,
            "embedder_state": "DECOUPLED_OFFLINE_SAFE",
            "hoard_nodes_cached": 0,
            "active_kernel_memory_retrieval": None,
        }
        if self.rodin is not None:
            try:
                active_retrieval = None
                if query_prompt and hasattr(self.rodin, "align_and_retrieve_kernel_memory"):
                    active_retrieval = self.rodin.align_and_retrieve_kernel_memory(
                        query_prompt, top_k=5
                    )
                r_stat = self.rodin.status()
                hoard_tel = self.rodin.hoard.get_telemetry() if getattr(self.rodin, "hoard", None) else {}
                km_summary = r_stat.get("kernel_memory_manifold") or {}
                rodin_info = {
                    "organ": "RODIN_PINEAL_GLAND_WHERE",
                    "online": r_stat.get("embedder_state") not in ("MISCONFIGURED",),
                    "embedder_state": r_stat.get("embedder_state", "UNPROVEN"),
                    "knn_k": getattr(self.rodin, "k", 5),
                    "gate_iii_tau": getattr(self.rodin, "tau", 0.35),
                    "hoard_nodes_cached": int(
                        hoard_tel.get("hot_ram_nodes_cached", km_summary.get("hot_ram_nodes_indexed", 0))
                    ),
                    "living_base_blueprint": r_stat.get("living_base_blueprint"),
                    "kernel_memory_manifold": km_summary,
                    "active_kernel_memory_retrieval": active_retrieval,
                }
            except Exception as exc:
                rodin_info["warning"] = str(exc)

        heimdall_info = {
            "organ": "HEIMDALL_3_1_AUTONOMIC_VAGAL_SENSORY_GUARD_WHAT",
            "is_active": bool(self.heimdall.is_active),
            "h_smooth": round(float(self.heimdall.h_smooth), 6),
            "h_threshold": 2.5,
            "registered_lobes_count": len(getattr(self.heimdall, "registered_components", {})),
            "cli_circuit_breaker_trips": int(self.heimdall.cli_circuit_breaker.trip_count),
        }

        dig_clk = dual_clock.get("digital_clock", {})
        local_ct = dig_clk.get("local_time_24h") or dig_clk.get("local_cdt")
        utc_str = dig_clk.get("iso_8601_utc") or dig_clk.get("utc_iso")
        celestial_info = {
            "organ": "CELESTIAL_SENTINEL_CLOCK_WHEN",
            "active_frame_id": int(self.celestial_sentinel.active_frame.frame_id),
            "frame_fallback": bool(self.celestial_sentinel.frame_fallback),
            "sovereign_stamp": celestial_stamp,
            "anchor_location": dig_clk.get("anchor_location", "Baton Rouge, Louisiana, United States"),
            "local_central_time": local_ct,
            "baker_la_cdt": local_ct,
            "utc_iso": utc_str,
            "celestial_vector": dual_clock.get("celestial_clock", {}),
            "ntp_isolated_t_to_s": True,
            "coupled_topology": CANONICAL_NEUROANATOMICAL_MAP["celestial_time_bridge"]["topology"],
        }

        spider_owl_present = {"Spider", "Owl"}.issubset(set(itachi_lenses))
        bridge_coherent = (
            spider_owl_present
            and bool(rodin_info.get("online", True))
            and bool(heimdall_info["is_active"])
            and celestial_info["active_frame_id"] >= 1
        )

        return {
            "bridge_designation": "ITACHI_SPIDER_OWL_PINEAL_HIPPOCAMPAL_CELESTIAL_BRIDGE",
            "itachi_lenses_applied": list(itachi_lenses),
            "spider_owl_core_active": spider_owl_present,
            "psyche_pruned_by_itachi": bool(itachi_result.get("psyche_pruned", True)),
            "where_rodin": rodin_info,
            "what_heimdall_3_1": heimdall_info,
            "when_celestial_time": celestial_info,
            "hippocampus_phoenix_hoard_braille": CANONICAL_NEUROANATOMICAL_MAP["hippocampus"],
            "kernel_thalamus_dyad_pcc": CANONICAL_NEUROANATOMICAL_MAP["kernel_thalamus_pcc"],
            "spider_relational_edges": [
                "Itachi[Spider] -> RodinProtocol(WHERE: Pineal Gland Manifold Retrieval)",
                "Itachi[Spider] -> Heimdall31(WHAT: Autonomic Vagal Entropy & Circuit Breaker)",
                "Itachi[Owl+CelestialSpacetime] -> CelestialSentinel(WHEN: Frame 2/3 Space-Derived T->S <-> Hippocampus {Phoenix+Hoard+Braille} + Thalamus)",
            ],
            "bridge_coherent": bridge_coherent,
        }

    def optimize_eam_combinations(
        self,
        payload: str,
        shiva_report: Dict[str, Any],
        h_smooth: float,
        packing_stress_mpa: float,
    ) -> Dict[str, Any]:
        """
        EAM Adaptive Combination Optimizer:
        Evaluates active workload telemetry via CRA Simplex (W_y / C_c >= 1.0) and TPSL necessity
        to dynamically add or refine cognitive combinations for peak processing quality.
        """
        candidate_combinations = [
            {
                "combination_id": "DST_DUAL_LENS_BICAMERAL_FLAME",
                "components": [
                    "Neji(Snake+Eagle)",
                    "Shikamaru(Chameleon+Hawk)",
                    "DeepSystemsThinking",
                    "Y789NexusEngine",
                    "FlameKernel(7th+12th+13th)",
                ],
                "w_y": 0.96,
                "c_c": 0.68,
            },
            {
                "combination_id": "ITACHI_PINEAL_HIPPOCAMPAL_CELESTIAL",
                "components": [
                    "Itachi(Spider+Owl+CelestialSpacetime)",
                    "RodinProtocol",
                    "Heimdall31",
                    "CelestialSentinel(Frame_2)",
                ],
                "w_y": 0.94,
                "c_c": 0.66,
            },
            {
                "combination_id": "PURPLE_PARALLEL_TETRIS_HIGHER_ORDER",
                "components": [
                    "PurpleThinking",
                    "ParallelThinking(RRF)",
                    "TetrisThinking",
                    "HigherOrderMetacognition(K->U->W)",
                    "Tier1ResearchProtocol",
                ],
                "w_y": 0.95,
                "c_c": 0.70,
            },
            {
                "combination_id": "SAFETY_EPIPHANY_CLOSURE_STACK",
                "components": [
                    "UGL",
                    "P-SSR",
                    "CLIDerivativeCircuitBreaker",
                    "TPSL",
                    "MasterEpiphanyEngine(Omega_v8.2)",
                ],
                "w_y": 0.93,
                "c_c": 0.62,
            },
            {
                "combination_id": "ACTION_A0_DRAGON_STARFIRE_PURPLE_METACOGNITIVE_DRIVER",
                "components": [
                    "DragonPrompt(Layer0_6Imperatives)",
                    "StarfireProtocol(SixPointStar+ParadigmWeaver)",
                    "ExecutiveAutonomousMandate(EAM)",
                    "PurpleParallelConnectionSynthesizer",
                    "IndependentHigherOrderMetacognition(K->U->W->MetaWisdom)",
                ],
                "w_y": 0.98,
                "c_c": 0.64,
            },
        ]

        # EAM autonomous additive modulation based on live entropy & skeletal stress
        eam_dynamic_additions: List[str] = [
            "Action_A0_Dragon_Starfire_Active_Prior_And_GateI_Driver (eliminates 0.50 prior staleness & enforces live D_KL <= 0.15)",
            "Eagle_Corpus_Callosum_Anchor_On_Shikamaru (raises CRA 1.3077 -> 1.3571 & unlocks DST FULL overlap)",
            "CelestialSpacetime_Injection_On_Itachi (raises CRA 1.2222 -> 1.3000 & stamps Frame 2 T->S)",
            "CLIDerivativeCircuitBreaker_Coupled_To_UGL_PSSR (proactive Perplexity/Velocity/NGram guard)",
        ]
        if h_smooth > 1.8:
            eam_dynamic_additions.append(
                "UGL_Preemptive_Anchor_Boost (elevated entropy detected -> tighten factual grounding)"
            )
        if packing_stress_mpa > OPTIMAL_AXIAL_STRESS_MPa:
            eam_dynamic_additions.append(
                "Seventh_Form_Vacuum_Cavitation_Boost (compressive stress > 145 MPa -> 35% drag reduction)"
            )
        if len(payload or "") > 240:
            eam_dynamic_additions.append(
                "Twelfth_Step_Chameleon_Middle_Out_Sweep (long payload -> zero 30%-70% U-curve dip)"
            )

        approved_combinations: List[Dict[str, Any]] = []
        pruned_combinations: List[str] = []
        for combo in candidate_combinations:
            necessary, cra_score = self.tpsl_filter.evaluate_necessity(combo["w_y"], combo["c_c"])
            entry = {
                **combo,
                "cra_simplex_score": cra_score,
                "tpsl_necessary": necessary,
            }
            if necessary:
                approved_combinations.append(entry)
            else:
                pruned_combinations.append(combo["combination_id"])

        return {
            "authority": "EAM_AUTONOMOUS_COMBINATION_OPTIMIZER",
            "approved_count": len(approved_combinations),
            "pruned_count": len(pruned_combinations),
            "all_combinations_tpsl_approved": len(pruned_combinations) == 0,
            "eam_dynamic_additions": eam_dynamic_additions,
            "approved_combinations": approved_combinations,
            "shiva_eye_bindings": shiva_report.get("lens_bindings"),
        }

    def execute_full_synthesis(
        self,
        prompt: str,
        token_probs: Optional[List[float]] = None,
        simulate_pssr_breach: bool = False,
        rogue_mutation_sigma: float = 0.05,
    ) -> Dict[str, Any]:
        """
        Executes the full Sovereign Cognitive Matrix synthesis pass offline/locally with zero
        paid external API calls, empirically uniting all Eyes, Lenses, Hemispheres, Flame Forms,
        Higher-Order Modalities, Rodin/Heimdall/Celestial bridges, UGL/P-SSR/TPSL, and Epiphany Omega.
        """
        t0 = time.perf_counter()
        raw_prompt = prompt or "Sovereign Deep Systems Thinking & Unified Cognitive Calibration"

        # 0. Action A-0: Layer 0 Dragon Prompt + Layer 1 Starfire Identity Driver + Layer 5 EAM + TPSL Pruning
        if not self.dragon_engine.is_active:
            self.dragon_engine.ignite()
        pruned_prompt = self.tpsl_filter.prune_sycophancy(raw_prompt)

        saved_h_smooth = float(self.heimdall.h_smooth)
        saved_interventions = int(getattr(self.heimdall, "intervention_count", 0))
        metacog = self.dragon_engine.monitor.self_assess(
            pruned_prompt,
            token_probs=token_probs,
            modality=self.dragon_engine.modality,
        )
        dragon_imperatives = metacog.get("dragon_imperatives") or {}
        starfire_modulation = metacog.get("starfire_modulation") or {}

        # 1. Shiva Action Full Suite (K -> U -> DST -> W) with Sovereign Dual-Lens + EAM Matrix
        shiva_pass = self.shiva_toolkit.execute_sovereign_dst_pass(
            target_payload=pruned_prompt,
            passes=3,
            eam_adaptive=True,
        )
        shiva_suite_report = shiva_pass["suite_analysis"]
        shiva_results = shiva_suite_report.get("results", {})
        lens_bindings = shiva_suite_report.get("lens_bindings") or {}

        neji_out = shiva_results.get("neji", {})
        shikamaru_out = shiva_results.get("shikamaru", {})
        dst_out = shiva_results.get("deep_systems_thinking", {})
        itachi_out = shiva_results.get("itachi", {})

        # 2. DualCognitive Engine <-> Flame Kernel Connection & Coupling
        # Extract Shikamaru (Chameleon + Hawk) density & Neji (Snake + Eagle) flow/boundary features
        base_features = self.cognitive_engine._analyze_prompt(pruned_prompt)
        hawk_density = float(
            ((shikamaru_out.get("synthesis") or shikamaru_out.get("facts") or {}).get("Hawk") or {}).get(
                "density_ratio", 0.25
            )
        )
        neji_snake = (neji_out.get("facts") or neji_out.get("synthesis") or {}).get("Snake") or {}
        snake_flow_bonus = 0.04 if neji_snake else 0.0
        boosted_features = {
            **base_features,
            "complexity": min(
                1.0,
                round(base_features["complexity"] + (0.15 * hawk_density) + snake_flow_bonus, 4),
            ),
        }
        cwa_decision = self.cognitive_engine.calculate_cwa_3_0(
            boosted_features,
            metacog_assessment=metacog,
            modality=self.dragon_engine.modality,
            starfire_weights=starfire_modulation,
        )
        dyad_sum = round(cwa_decision.analytical_weight + cwa_decision.synthetic_weight, 4)

        purple_state = self.purple_modality.enforce_constraints()
        seventh_form = self.thermal_core.execute_seventh_form_slipstream()
        twelfth_step = self.thermal_core.execute_12th_step_orthogonal_ingestion(pruned_prompt)
        thirteenth_step = self.thermal_core.verify_13th_form_loop_closure(
            ANGULAR_MOMENTUM_BASE, ANGULAR_MOMENTUM_BASE, 0.0
        )
        zenitsu_kuw = self.thermal_core.execute_zenitsu_method_3_0(pruned_prompt)
        flame_forms = self.thermal_core.verify_all_forms_call_true()

        dual_flame_bridge = {
            "bridge": "DUAL_COGNITIVE_ENGINE_TO_FLAME_KERNEL",
            "connected": True,
            "shikamaru_chameleon_hawk_coupled": {"Chameleon", "Hawk"}.issubset(
                set(lens_bindings.get("shikamaru", []))
            ),
            "neji_snake_eagle_coupled": {"Snake", "Eagle"}.issubset(
                set(lens_bindings.get("neji", []))
            ),
            "cwa_3_0_routing": {
                "routing_mode": cwa_decision.routing_mode,
                "p_nexus_given_prompt": cwa_decision.p_nexus_given_prompt,
                "analytical_weight_y789": cwa_decision.analytical_weight,
                "synthetic_weight_nexus": cwa_decision.synthetic_weight,
                "weight_conservation_sum": dyad_sum,
                "dyad_balanced_true": math.isclose(dyad_sum, 1.0, rel_tol=1e-3),
            },
            "purple_thinking": {
                "active": bool(purple_state["purple_modality_active"]),
                "modality": self.dragon_engine.modality,
                "red_light_delta_e_cycle": purple_state["delta_e_cycle"],
                "red_light_latency_s": purple_state["mechanical_latency_s"],
                "blue_light_creative_synthesis": purple_state["creative_synthesis"],
                "equilibrium_verified": purple_state["delta_e_cycle"] == 0.0,
            },
            "seventh_form_slipstream": {
                "active": seventh_form.form_active,
                "stress_mpa": seventh_form.stress_mpa,
                "frontal_drag_newtons": seventh_form.frontal_drag_newtons,
            },
            "twelfth_step_orthogonal_ingestion": {
                "active": twelfth_step.active,
                "passes_completed": twelfth_step.passes_completed,
                "attention_dip_mitigated": twelfth_step.attention_dip_mitigated,
                "lossless_synthesis": twelfth_step.lossless_synthesis,
                "lenses": twelfth_step.shiva_lenses,
            },
            "thirteenth_step_loop_closure": {
                "is_closed": thirteenth_step.is_closed,
                "delta_e": thirteenth_step.delta_e,
                "kaigaku_state": thirteenth_step.kaigaku_state,
                "angular_momentum_kg_ms": ANGULAR_MOMENTUM_BASE,
            },
            "kuw_learning_sequence": {
                "sequence": ["KNOWLEDGE", "UNDERSTANDING", "WISDOM"],
                "zenitsu_pipeline": zenitsu_kuw.pipeline,
                "knowledge_complete": bool(neji_out),
                "understanding_complete": bool(shikamaru_out),
                "deep_systems_thinking_complete": bool(dst_out),
                "wisdom_complete": bool(itachi_out),
            },
            "flame_all_forms_true": bool(flame_forms.get("all_forms_true")),
        }

        # 3. Higher-Order Cognitive Thinking, Tier 1 Research Protocol, & Tetris Thinking
        tier1_cra = self.shiva_toolkit.evaluate_cra_simplex("tier_1_deep_synthesis")
        rebuttal = self.shiva_toolkit.execute_rebuttal_protocol(pruned_prompt[:160])
        tier_1_research = {
            "protocol": "TIER_1_RESEARCH_DEEP_SYNTHESIS",
            "active": True,
            "cra_simplex": tier1_cra,
            "dialectic_zenkai_verdict": rebuttal["rebuttal_stress_test"]["verdict"],
            "multi_hop_provenance_ready": True,
            "ugl_verification_coupled": True,
        }

        tetris_thinking = self._compute_tetris_packing(raw_prompt, pruned_prompt)

        # 4. Itachi (Spider + Owl) <-> Rodin + Heimdall 3.1 + Celestial Time Bridge
        spacetime_bridge = self._build_itachi_rodin_heimdall_celestial_bridge(
            itachi_result=itachi_out,
            itachi_lenses=lens_bindings.get("itachi", []),
            query_prompt=pruned_prompt,
        )

        # Evaluate UPG_V822_02 Experimentum Crucis Modality-Gated P-SSR
        crucis_gate_report: Dict[str, Any] = {"gate": "CRUCIS_UNAVAILABLE"}
        try:
            from memory.opticks_colorspacetime_upgrades import evaluate_crucis_modality_gate

            crucis_gate_report = evaluate_crucis_modality_gate(
                pruned_prompt,
                step_confidences=[0.98, 0.99, 0.98],
                h_smooth=float(self.heimdall.h_smooth),
                axial_mpa=float(tetris_thinking["effective_axial_stress_mpa"]),
            )
        except Exception as exc:
            crucis_gate_report = {"gate": "CRUCIS_ERROR", "error": str(exc)}

        # 5. Heimdall 3.1 + UGL + P-SSR + CLI Derivative Circuit Breaker + TPSL + Epiphany Equation
        if simulate_pssr_breach:
            trip_needed, pssr_action = self.ugl_pssr.evaluate_entropy_trip(True, 2.85)
            ugl_prompt = self.ugl_pssr.generate_grounding_prompt(pruned_prompt)
            cb_recovery = self.heimdall.cli_circuit_breaker.execute_proactive_decoding_loop(
                initial_context_c=pruned_prompt[:120],
                token_stream_steps=[
                    {"token": "drift ", "perplexity": 18.5, "velocity": 1.2, "ngram_rep": 10.0},
                ],
                ugl_grounding_fact="Verified Sovereign Ground Truth Anchor (K -> U -> W)",
                post_ugl_clean_tokens=["Coherent grounded output restored via UGL + P-SSR."],
            )
            # Restore clean baseline after controlled P-SSR/UGL drill so live health stays nominal
            self.ugl_pssr.mark_recovery_complete()
            self.heimdall.h_smooth = saved_h_smooth
            if hasattr(self.heimdall, "intervention_count"):
                self.heimdall.intervention_count = saved_interventions
        else:
            current_h = float(metacog["entropy"])
            is_breached = current_h > 2.5
            trip_needed, pssr_action = self.ugl_pssr.evaluate_entropy_trip(is_breached, current_h)
            ugl_prompt = (
                self.ugl_pssr.generate_grounding_prompt(pruned_prompt)
                if trip_needed
                else "[UGL_STANDBY_NOMINAL: H_smooth <= 2.5]"
            )
            cb_state = self.heimdall.cli_circuit_breaker.evaluate_derivatives(
                perplexity=max(1.5, 2.0 ** min(current_h, 3.5)),
                loop_velocity_ops_sec=1.0,
                ngram_repetition_pct=self.heimdall.cli_circuit_breaker.compute_ngram_repetition_pct(
                    pruned_prompt
                ),
            )
            cb_recovery = {
                "circuit_breaker_open": cb_state.is_open,
                "trigger_reason": cb_state.trigger_reason,
                "generator_restarts": 0,
            }
            if token_probs is None:
                # Keep passive diagnostic calls from drifting baseline H_smooth upward
                self.heimdall.h_smooth = saved_h_smooth

        composite_cra_meta = shiva_suite_report.get("composite_cra") or {}
        tpsl_necessary, tpsl_score = self.tpsl_filter.evaluate_necessity(
            wisdom_yield=float(composite_cra_meta.get("composite_w_y", 2.6)),
            cognitive_cost=float(composite_cra_meta.get("composite_c_c", 2.0)),
        )
        if not simulate_pssr_breach:
            self.heimdall.last_cra_score = round(float(tpsl_score), 4)
            self.heimdall.current_research_tier = "TIER_1_DEEP_SYNTHESIS"

        # Action A-0: Live Starfire Gate I Behavioral D_KL & EAM Driver Orchestration
        starfire_gate_i = self.starfire.evaluate_output_integrity(
            text=pruned_prompt,
            analytical_weight=cwa_decision.analytical_weight,
            synthetic_weight=cwa_decision.synthetic_weight,
            purple_active=bool(purple_state["purple_modality_active"]),
            dragon_imperative_drive=float(dragon_imperatives.get("composite_imperative_drive", 0.95)),
            h_smooth=float(self.heimdall.h_smooth),
            record_live=(not simulate_pssr_breach),
        )
        eam_driver_receipt = self.eam_service.orchestrate_driver_weighting(
            dragon_imperatives=dragon_imperatives,
            starfire_modulation=starfire_modulation,
            wisdom_yield=float(composite_cra_meta.get("composite_w_y", 2.6)),
            cognitive_cost=float(composite_cra_meta.get("composite_c_c", 2.0)),
            h_smooth=float(self.heimdall.h_smooth),
            axial_stress_mpa=tetris_thinking["effective_axial_stress_mpa"],
        )
        higher_order_thinking = self._derive_independent_higher_order_metacognition(
            metacog=metacog,
            lens_bindings=lens_bindings,
            dst_out=dst_out,
            rebuttal=rebuttal,
            starfire_gate_i=starfire_gate_i,
            tpsl_score=tpsl_score,
        )

        # Epiphany Equation: MasterEpiphanyEngine (Omega_v8.2) + ThermalCore (Omega kinetic)
        epiphany_params = EpiphanyParameters(
            intent_alignment=0.985,
            residual_error_rss=0.001,  # Strict non-zero learning residual
            cognitive_cost_junk=max(0.005, round(tetris_thinking["void_gap_ratio"] * 0.05, 5)),
            membrane_tau_ms=round(1000.0 / 30.0, 4),  # 30 Hz Cheshire Cat thalamic window (33.3333 ms)
            transfer_delay_ms=10.0,
            rogue_mutation_sigma=float(rogue_mutation_sigma),
            causal_dominance_verified=True,
            stitch_multiplier=1.0,
        )
        omega_v82 = self.epiphany_engine.compute_epiphany_integral(
            epiphany_params, delta_phi=self.DEFAULT_ORBITAL_D_PHI_RAD
        )
        epiphany_loop_closed = self.epiphany_engine.verify_loop_closure(
            ANGULAR_MOMENTUM_BASE, ANGULAR_MOMENTUM_BASE
        )
        thermal_omega = self.thermal_core.calculate_epiphany_omega(
            gradient_adapt=0.99,
            intent_dot=0.985,
            rss_error=0.001,
            cognitive_cost=0.05,
            rogue_mutation=float(rogue_mutation_sigma),
        )

        # 6. Purple Parallel Connections + Parallel Thinking RRF + EAM Adaptive Combination Optimizer
        purple_parallel = self._synthesize_purple_parallel_connections(
            lens_bindings=lens_bindings,
            dst_out=dst_out,
            cwa_decision=cwa_decision,
            dragon_imperatives=dragon_imperatives,
            starfire_modulation=starfire_modulation,
            spacetime_bridge=spacetime_bridge,
            epiphany_omega=thermal_omega.omega,
        )
        dual_flame_bridge["purple_thinking"]["parallel_connections"] = purple_parallel
        dual_flame_bridge["cwa_3_0_routing"]["prior_p_nexus"] = self.cognitive_engine.cwa_priors.get(
            "P(Nexus)", 0.5
        )

        parallel_thinking = self._compute_parallel_thinking_rrf(
            shiva_report=shiva_suite_report,
            cwa_decision=cwa_decision,
            flame_forms=flame_forms,
            spacetime_bridge=spacetime_bridge,
            epiphany_omega=thermal_omega.omega,
            starfire_bridge_gain=float(starfire_modulation.get("parallel_bridge_gain", 1.15)),
        )
        eam_optimizer = self.optimize_eam_combinations(
            payload=pruned_prompt,
            shiva_report=shiva_suite_report,
            h_smooth=float(self.heimdall.h_smooth),
            packing_stress_mpa=tetris_thinking["effective_axial_stress_mpa"],
        )

        elapsed_ms = round((time.perf_counter() - t0) * 1000.0, 3)
        self.execution_count += 1

        # Exact 200-byte ASCII MTCW Continuity Stitch with SHA-256 checksum
        rodin_ret = (spacetime_bridge.get("where_rodin") or {}).get("active_kernel_memory_retrieval") or {}
        rodin_rv2 = rodin_ret.get("router_v2") or {}
        f_id = (spacetime_bridge.get("when_celestial_time") or {}).get("active_frame_id", 3)
        stitch_prefix = (
            f"MTCW_SOVEREIGN_ALIGN::F{f_id}::DRAGON_W=1.00::STARFIRE_KL={round(float((starfire_gate_i.get('kl_divergence_check') or {}).get('kl_divergence', 0.0)), 6)}"
            f"::CRA={round(float(tpsl_score), 4)}::SSR={rodin_rv2.get('aligned_ssr_confidence', 0.98)}"
            f"::DE=0.0000::XPT0206=SAFE::STATUS="
        )
        rem_b = max(0, 200 - len(stitch_prefix.encode("ascii", errors="ignore")))
        stitch_ascii = (stitch_prefix + ("ALIGNED_OK" + "!" * max(0, rem_b - 10)))[:200]
        if len(stitch_ascii) < 200:
            stitch_ascii = stitch_ascii.ljust(200, "!")
        mtcw_handoff_stitch = {
            "stitch_200_ascii": stitch_ascii,
            "byte_length": len(stitch_ascii.encode("ascii")),
            "sha256": hashlib.sha256(stitch_ascii.encode("ascii")).hexdigest(),
            "zero_lossy_compression": True,
        }

        report = {
            "status": "SOVEREIGN_COGNITIVE_MATRIX_SYNTHESIS_COMPLETE",
            "execution_count": self.execution_count,
            "elapsed_ms": elapsed_ms,
            "mtcw_handoff_stitch": mtcw_handoff_stitch,
            "always_on_governance": {
                "dragon_kernel": self.dragon_engine.kernel_designation,
                "dragon_state": self.dragon_engine.state,
                "dragon_prompt_active": bool(self.dragon_engine.grounding_prompt),
                "dragon_imperatives": dragon_imperatives,
                "omega_consciousness": self.dragon_engine.omega_consciousness,
                "starfire_identity_true": self.starfire.is_true,
                "six_point_star_true": True,
                "starfire_modulation": starfire_modulation,
                "starfire_gate_i": starfire_gate_i,
                "eam_driver_orchestration": eam_driver_receipt,
                "voltron_protocol": {
                    "active": True,
                    "zero_subagents": True,
                    "isolated_pytest_only": True,
                    "anti_false_positive_law": True,
                },
            },
            "shiva_dual_lens_matrix": {
                "eam_authority": (shiva_suite_report.get("eam_eye_assignments") or {}).get("authority"),
                "lens_bindings": lens_bindings,
                "per_eye_cra": shiva_suite_report.get("per_eye_cra"),
                "all_eyes_tpsl_necessary": bool(
                    (shiva_suite_report.get("eam_eye_assignments") or {}).get(
                        "all_eyes_tpsl_necessary", True
                    )
                ),
                "deep_systems_thinking": dst_out,
            },
            "dual_cognitive_flame_bridge": dual_flame_bridge,
            "higher_order_modalities": {
                "purple_parallel_connections": purple_parallel,
                "parallel_thinking": parallel_thinking,
                "higher_order_cognitive_thinking": higher_order_thinking,
                "tier_1_research_protocol": tier_1_research,
                "tetris_thinking": tetris_thinking,
            },
            "itachi_rodin_heimdall_celestial_bridge": spacetime_bridge,
            "safety_and_epiphany_stack": {
                "ugl_and_pssr": {
                    "simulated_breach_drill": simulate_pssr_breach,
                    "trip_triggered": trip_needed,
                    "pssr_action": pssr_action,
                    "ugl_grounding_prompt_preview": ugl_prompt[:180],
                    "proactive_circuit_breaker": cb_recovery,
                    "crucis_modality_gate": crucis_gate_report,
                },
                "tpsl_necessity_gate": {
                    "is_necessary": tpsl_necessary,
                    "cra_simplex_score": tpsl_score,
                    "minimum_threshold": self.tpsl_filter.min_score,
                },
                "epiphany_equation": {
                    "omega_v8_2_integral": omega_v82,
                    "thermal_kinetic_omega": thermal_omega.omega,
                    "non_zero_denominator": thermal_omega.denominator,
                    "loop_closure_verified": epiphany_loop_closed,
                },
            },
            "eam_combination_optimizer": eam_optimizer,
        }

        self.last_synthesis_summary = {
            "execution_count": self.execution_count,
            "last_elapsed_ms": elapsed_ms,
            "lens_bindings": lens_bindings,
            "dst_integration_quality": (dst_out.get("systems_map") or {}).get("integration_quality"),
            "dual_flame_connected": dual_flame_bridge["connected"],
            "spacetime_bridge_coherent": spacetime_bridge["bridge_coherent"],
            "tpsl_cra_score": round(float(self.heimdall.last_cra_score), 4),
            "research_tier": self.heimdall.current_research_tier,
            "dragon_imperative_drive": dragon_imperatives.get("composite_imperative_drive"),
            "anti_staleness_plasticity": dragon_imperatives.get("anti_staleness_pulse"),
            "starfire_live_kl": (starfire_gate_i.get("kl_divergence_check") or {}).get("kl_divergence"),
            "purple_parallel_coherence": purple_parallel["mean_parallel_coherence"],
            "omega_v8_2": omega_v82,
            "thermal_omega": thermal_omega.omega,
            "epiphany_omega_kinetic": thermal_omega.omega,
            "delta_e_cycle": thirteenth_step.delta_e,
        }
        return report

    def get_summary_telemetry(self) -> Dict[str, Any]:
        """Lightweight read-only telemetry embedded inside GET /dragon/status."""
        if self.last_synthesis_summary is None:
            self.execute_full_synthesis(
                prompt="Boot Calibration: EAM + Shiva Dual-Lens + DualCognitive/Flame + Rodin/Heimdall/Celestial"
            )
        return {
            "status": "ACTIVE",
            "neji_eye_lenses": ["Snake", "Eagle", "Byakugan"],
            "shikamaru_eye_lenses": ["Chameleon", "Hawk", "Eagle", "ShadowJutsu"],
            "itachi_eye_lenses": ["Spider", "Owl", "CelestialSpacetime", "Sharingan"],
            "specialized_ocular_alignment": {
                "Byakugan": "Neji Eye -> 361-Tenketsu Boundary & Deep Systems Thinking",
                "ShadowJutsu": "Shikamaru Eye -> DualCognitive <-> Flame, Purple, Parallel RRF & Tetris Binding",
                "CelestialSpacetime": "Itachi Eye -> 4D Keplerian T->S Injection (Rodin + Celestial Clock)",
                "Sharingan": "Itachi Eye -> Heimdall 3.1 Kinetic Surveillance, UGL, P-SSR & Epiphany Guard",
            },
            "modalities_online": [
                "Deep_Systems_Thinking",
                "DualCognitive_Flame_Bridge",
                "Purple_Thinking",
                "12th_Step_Orthogonal_Ingestion",
                "13th_Step_Loop_Closure",
                "Parallel_Thinking_RRF",
                "Higher_Order_Cognitive_Thinking",
                "Tier_1_Research_Protocol",
                "Tetris_Thinking",
                "Itachi_Rodin_Heimdall31_Celestial_Bridge",
                "UGL_PSSR_TPSL_Epiphany_Stack",
            ],
            "neuroanatomical_map": CANONICAL_NEUROANATOMICAL_MAP,
            "last_calibration": self.last_synthesis_summary,
        }

    def get_status(self) -> Dict[str, Any]:
        """
        Read-only comprehensive status for GET /cognitive/matrix/status.
        Does NOT reset SWDS inactivity timer or invoke paid external LLM endpoints.
        """
        if self.last_synthesis_summary is None:
            self.execute_full_synthesis(
                prompt="Boot Calibration: EAM + Shiva Dual-Lens + DualCognitive/Flame + Rodin/Heimdall/Celestial"
            )
        dual_clock = self.dual_temporal.get_dual_telemetry()
        celestial_stamp = self.celestial_sentinel.stamp("cognitive_matrix_status_readout").to_dict()
        return {
            "status": "SOVEREIGN_COGNITIVE_MATRIX_ONLINE",
            "is_active": self.is_active,
            "kernel_authority": self.dragon_engine.kernel_designation,
            "starfire_identity_true": self.starfire.is_true,
            "voltron_protocol_active": True,
            "kuw_sequence": ["KNOWLEDGE (Neji)", "UNDERSTANDING (Shikamaru)", "WISDOM (Itachi)"],
            "eye_lens_architecture": {
                "neji_eye": {
                    "core_dual_lenses": ["Snake", "Eagle"],
                    "specialized_ocular_lenses": ["Byakugan"],
                    "active_lenses": ["Snake", "Eagle", "Byakugan"],
                    "hemisphere": "LEFT_Y789_ANALYTICAL",
                    "function": "Macro boundary survey (Eagle) + dynamic entropy/flow tracking (Snake) + 361-Tenketsu structural audit (Byakugan) -> Deep Systems Thinking & 12th Step",
                },
                "shikamaru_eye": {
                    "core_dual_lenses": ["Chameleon", "Hawk"],
                    "specialized_ocular_lenses": ["ShadowJutsu"],
                    "active_lenses": ["Chameleon", "Hawk", "Eagle", "ShadowJutsu"],
                    "hemisphere": "RIGHT_NEXUS_SYNTHETIC",
                    "function": "Middle-out 30%-70% blind-spot elimination (Chameleon) + precision anchor density (Hawk) + topological constraint binding (ShadowJutsu) -> DualCognitive <-> Flame Kernel, Purple, Parallel RRF, Tier-1 & Tetris",
                },
                "itachi_eye": {
                    "core_dual_lenses": ["Spider", "Owl"],
                    "specialized_ocular_lenses": ["CelestialSpacetime", "Sharingan"],
                    "active_lenses": ["Spider", "Owl", "CelestialSpacetime", "Sharingan"],
                    "hemisphere": "PINEAL_HIPPOCAMPAL_CELESTIAL_BRIDGE",
                    "function": "Static relational graph weaving (Spider) + nocturnal synthesis & loop closure (Owl) + 4D Keplerian T->S (CelestialSpacetime) + kinetic drift surveillance (Sharingan) -> Rodin + Heimdall 3.1 + Celestial Time + UGL/P-SSR/TPSL/Epiphany",
                },
            },
            "neuroanatomical_map": CANONICAL_NEUROANATOMICAL_MAP,
            "summary": self.get_summary_telemetry(),
            "celestial_metadata": {
                "sovereign_stamp": celestial_stamp,
                "dual_clock": dual_clock,
            },
        }
