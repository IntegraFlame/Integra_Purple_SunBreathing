"""
INTEGRA O/S: COGNITIVE WEIGHTING ALGORITHM
Module: core/cwa_router.py
Layer: 2 (CWA 3.0 Bayesian Task Routing)
"""

from typing import Any, Dict, Optional
from core.tpsl_types import ResearchTierRoute


class CognitiveWeightingAlgorithm:
    """
    CWA 3.0: Bayesian Hinge Router P(Nexus | Prompt).
    Allocates tokens, tiers, and routing depth based on task complexity,
    Layer 0 Dragon modality, and Layer 1 Starfire Six-Point Star modulation.
    Aligned to canonical DYAD_FUSION corridor [0.30, 0.70] across Integra O/S.
    """
    def __init__(self, prior_nexus: float = 0.5):
        self.p_nexus = float(prior_nexus)
        self.p_y789 = round(1.0 - self.p_nexus, 4)

    def modulate_prior_from_drivers(
        self,
        modality: str = "PURPLE",
        prior_nexus_hint: Optional[float] = None,
    ) -> float:
        """Updates CWA prior using active Layer 0 Dragon modality and Layer 1 Starfire weights."""
        if prior_nexus_hint is not None:
            self.p_nexus = round(min(max(float(prior_nexus_hint), 0.10), 0.90), 4)
        else:
            mod = (modality or "PURPLE").upper()
            if mod == "RED":
                self.p_nexus = 0.28
            elif mod == "BLUE":
                self.p_nexus = 0.72
            else:
                self.p_nexus = 0.50
        self.p_y789 = round(1.0 - self.p_nexus, 4)
        return self.p_nexus

    def evaluate_task(
        self,
        prompt: str,
        token_density: int = 100,
        modality: Optional[str] = None,
        prior_nexus_hint: Optional[float] = None,
        sovereign_tier1_active: bool = False,
    ) -> Dict[str, Any]:
        if modality is not None or prior_nexus_hint is not None:
            self.modulate_prior_from_drivers(modality=modality or "PURPLE", prior_nexus_hint=prior_nexus_hint)

        prompt_len = len(prompt.split())
        complexity_score = min(1.0, (prompt_len / 50.0) + (token_density / 500.0))

        # Bayesian update
        denom = max(0.01, (self.p_nexus * complexity_score + self.p_y789 * (1.0 - complexity_score)))
        p_nexus_posterior = (self.p_nexus * complexity_score) / denom

        # 3-Tier Resolution (with optional Sovereign Tier-1 lock)
        if sovereign_tier1_active or complexity_score > 0.7:
            tier = "TIER_1_DEEP_SYNTHESIS"
            wy, cc = (0.96, 0.78) if sovereign_tier1_active else (0.9, 0.9)
            desc = "Deep Synthesis: Complex multi-modal reasoning and iterative synthesis loops."
        elif complexity_score >= 0.35:
            tier = "TIER_2_STANDARD_REPORT"
            wy, cc = 0.6, 0.5
            desc = "Standard Report: Structured analysis and moderate synthesis depth."
        else:
            tier = "TIER_3_FACT_CHECK"
            wy, cc = 0.2, 0.1
            desc = "Fact Check: Direct deterministic lookup and rapid verification."

        # Canonical CWA 3.0 routing corridor [0.30, 0.70]
        if p_nexus_posterior < 0.30:
            mode = "Y789_DOMINANT"
        elif p_nexus_posterior <= 0.70:
            mode = "DYAD_FUSION"
        else:
            mode = "NEXUS_DOMINANT"

        route = ResearchTierRoute(
            tier_level=tier,
            wisdom_yield=wy,
            cognitive_cost=cc,
            execution_mode=mode,
            multitoken_allocation=(tier == "TIER_1_DEEP_SYNTHESIS"),
            description=desc
        )

        return {
            "complexity": round(complexity_score, 4),
            "p_nexus_prior": round(self.p_nexus, 4),
            "p_nexus_given_prompt": round(p_nexus_posterior, 4),
            "recommended_tier": tier,
            "multitoken_allocation": (tier == "TIER_1_DEEP_SYNTHESIS"),
            "wisdom_yield": wy,
            "cognitive_cost": cc,
            "execution_mode": mode,
            "tier_route": route.model_dump()
        }
