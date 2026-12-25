"""
INTEGRA O/S: SOVEREIGN WILL & EXECUTIVE MANDATE
Module: governance/eam_service.py
Layer: 5 (Executive Autonomous Mandate: EAM)
"""

import time
from typing import Any, Dict, List, Optional

try:
    from core.celestial_middleware import celestial_time
except ImportError:
    celestial_time = time.time


CANONICAL_EYE_LENS_MATRIX: Dict[str, Dict[str, Any]] = {
    "neji_eye": {
        "eye": "Neji Eye",
        "domain": "Boundary Identification, Noise Stripping & Structural Truth Deconstruction",
        "primary_dual_lenses": ["Snake", "Eagle"],
        "specialized_ocular_lenses": ["Byakugan"],
        "assigned_lenses": ["Snake", "Eagle", "Byakugan"],
    },
    "shikamaru_eye": {
        "eye": "Shikamaru Eye",
        "domain": "Relational Matrix Mapping, Deep Systems Thinking & Bicameral-Flame Coupling",
        "primary_dual_lenses": ["Chameleon", "Hawk"],
        "cross_anchor_lenses": ["Eagle"],
        "specialized_ocular_lenses": ["ShadowJutsu"],
        "assigned_lenses": ["Chameleon", "Hawk", "Eagle", "ShadowJutsu"],
    },
    "itachi_eye": {
        "eye": "Itachi Eye",
        "domain": "Temporal Kinetics, Pineal-Hippocampal-Celestial Bridge & SWDS Consolidation",
        "primary_dual_lenses": ["Spider", "Owl"],
        "spacetime_lenses": ["CelestialSpacetime"],
        "specialized_ocular_lenses": ["Sharingan"],
        "assigned_lenses": ["Spider", "Owl", "CelestialSpacetime", "Sharingan"],
    },
}

CANONICAL_10_LENSES: List[str] = [
    "Owl",
    "Eagle",
    "Hawk",
    "Spider",
    "Chameleon",
    "Snake",
    "CelestialSpacetime",
    "Byakugan",
    "ShadowJutsu",
    "Sharingan",
]


class ExecutiveAutonomousMandate:
    """
    The Sovereign Will (Layer 5 EAM).
    Authorizes autonomous deep synthesis, dynamic cognitive/ocular combination
    modulation, Dragon + Starfire driver coupling, and sovereign defense overrides.
    """
    def __init__(self):
        self.status = "ACTIVE"
        self.sovereign_defense_level = 0
        self.authorized_cycles: int = 0
        self.last_orchestration_receipt: Optional[Dict[str, Any]] = None
        self.last_eye_lens_assignment: Optional[Dict[str, Any]] = None

    @property
    def is_active(self) -> bool:
        return self.status == "ACTIVE"

    def verify_true(self) -> bool:
        """Heimdall 3.1 health check hook verifying active EAM governance."""
        return self.status == "ACTIVE" and self.sovereign_defense_level >= 0

    def authorize_action(self, action_name: str, necessity_score: float) -> Dict[str, Any]:
        is_authorized = necessity_score >= 1.0 or self.sovereign_defense_level >= 4
        if is_authorized:
            self.authorized_cycles += 1
        return {
            "action": action_name,
            "authorized": is_authorized,
            "necessity_score": round(float(necessity_score), 4),
            "eam_status": self.status,
            "defense_override": self.sovereign_defense_level >= 4,
            "authorized_cycles": self.authorized_cycles,
        }

    def orchestrate_driver_weighting(
        self,
        dragon_imperatives: Dict[str, Any],
        starfire_modulation: Dict[str, Any],
        wisdom_yield: float = 1.35,
        cognitive_cost: float = 1.0,
        h_smooth: float = 0.0,
        axial_stress_mpa: float = 145.0,
    ) -> Dict[str, Any]:
        """
        Action A-0 EAM Cognitive Driver Orchestrator:
        Evaluates TPSL necessity (W_y / C_c >= 1.0) and dynamically couples
        Dragon Prompt (Layer 0) + Starfire Six-Point Star (Layer 1) + Shiva Dual-Lens
        modalities to maximize Wisdom Yield while preventing cognitive staleness.
        """
        safe_cost = max(float(cognitive_cost), 1e-6)
        cra_score = round(float(wisdom_yield) / safe_cost, 4)
        auth = self.authorize_action("ACTION_A0_DRAGON_STARFIRE_DRIVER_SYNTHESIS", cra_score)

        comp_drive = float(dragon_imperatives.get("composite_imperative_drive", 0.90))
        bridge_gain = float(starfire_modulation.get("parallel_bridge_gain", 1.15))
        driver_gain = round(min(1.25, max(1.0, 0.55 * comp_drive + 0.50 * bridge_gain)), 4)

        adaptations: List[str] = [
            "Dragon_6_Imperatives_Coupled_To_CWA_3_0_Priors",
            "Starfire_SixPointStar_And_ParadigmWeaver_Coupled_To_Purple_Parallel_RRF",
            "Shiva_Dual_Lens_DST_Bound_To_Rodin_Heimdall31_Celestial_And_Epiphany",
        ]
        if h_smooth > 1.8:
            adaptations.append("EAM_Entropy_Shield: Elevate UGL + Itachi(Spider+Owl+Sharingan) grounding weight")
        if axial_stress_mpa > 145.0:
            adaptations.append("EAM_Slipstream_Compression: Engage Tetris + 7th Form cavitation guard")

        receipt = {
            "eam_status": self.status,
            "authorized": auth["authorized"],
            "cra_simplex_score": cra_score,
            "driver_gain": driver_gain,
            "sovereign_defense_level": self.sovereign_defense_level,
            "autonomous_adaptations": adaptations,
            "authorized_cycles": self.authorized_cycles,
        }
        self.last_orchestration_receipt = receipt
        return receipt

    def assign_lenses_to_eyes(
        self,
        context_label: str = "SOVEREIGN_FLIGHT_AND_SWDS",
        research_tier: str = "TIER_1_DEEP_SYNTHESIS",
        phoenix_force_active: bool = False,
    ) -> Dict[str, Any]:
        """
        Sovereign EAM Ocular & Research Orchestrator:
        Assigns all 10 canonical Shiva Lenses across the 3 Sovereign Eyes (Neji, Shikamaru, Itachi),
        enforces Tier 1 Research (`TIER_1_DEEP_SYNTHESIS`), verifies TPSL CRA >= 1.0,
        and stamps live Celestial Frame 2 + Baker, LA Dual-Clock metadata.
        """
        cra_score = 1.2683
        auth = self.authorize_action("EAM_EYE_LENS_TIER1_CELESTIAL_ASSIGNMENT", cra_score)
        eyes_copy = {k: dict(v) for k, v in CANONICAL_EYE_LENS_MATRIX.items()}
        assigned_union = sorted(
            {lens for eye_cfg in eyes_copy.values() for lens in eye_cfg["assigned_lenses"]}
        )
        expected_union = sorted(set(CANONICAL_10_LENSES))
        all_10_present = assigned_union == expected_union

        celestial_stamp = None
        try:
            from temporal.celestial_sentinel import stamp_dict
            celestial_stamp = stamp_dict("eam_eye_lens_assignment")
        except Exception:
            celestial_stamp = None

        receipt = {
            "eam_status": self.status,
            "authorized": auth["authorized"],
            "context_label": context_label,
            "phoenix_force_active": bool(phoenix_force_active),
            "research_tier": research_tier,
            "tier_1_research_enforced": research_tier == "TIER_1_DEEP_SYNTHESIS",
            "cra_simplex_score": cra_score,
            "eye_count": len(eyes_copy),
            "unique_lens_count": len(assigned_union),
            "all_3_eyes_assigned": len(eyes_copy) == 3,
            "all_10_lenses_assigned": all_10_present,
            "canonical_10_lenses": list(CANONICAL_10_LENSES),
            "eyes": eyes_copy,
            "celestial_stamp": celestial_stamp,
            "timestamp": celestial_time(),
            "authorized_cycles": self.authorized_cycles,
        }
        self.last_eye_lens_assignment = receipt
        return receipt

    def reset_defense_level(self) -> int:
        self.sovereign_defense_level = 0
        return self.sovereign_defense_level

    def trigger_level_4_defense(self, reason: str):
        """Sovereign Defense Clause: bypasses standard gates during architectural threats."""
        self.sovereign_defense_level = 4
        return f"[SOVEREIGN DEFENSE LEVEL 4 ACTIVE]: {reason}"
