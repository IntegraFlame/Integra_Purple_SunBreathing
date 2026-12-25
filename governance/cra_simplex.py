"""
INTEGRA O/S: COGNITIVE RESOURCE ALLOCATION
Module: governance/cra_simplex.py
Layer: 5 (CRA: Simplex Accountant)
"""

import time
from typing import Dict, Any, List

try:
    from core.celestial_middleware import celestial_time
except ImportError:
    celestial_time = time.time


class CognitiveResourceAllocation:
    """
    The Simplex Accountant. Calculates Wisdom Yield vs. Cognitive Cost trade-offs.
    Score = W_y / C_c.
    """
    def __init__(self, minimum_score: float = 1.0, max_history: int = 200):
        self.minimum_score: float = float(minimum_score)
        self.max_history: int = max(10, int(max_history))
        self.allocation_history: List[Dict[str, Any]] = []

    def verify_true(self) -> bool:
        """Verifies Simplex Accountant governance invariant (threshold >= 1.0)."""
        return self.minimum_score >= 1.0 and self.max_history >= 10

    def calculate_allocation(self, estimated_yield: float, compute_cost: float, token_budget: int) -> Dict[str, Any]:
        score = float(estimated_yield) / max(0.001, float(compute_cost))
        allocated_tokens = int(token_budget * min(1.0, max(0.0, score)))
        approved = score >= self.minimum_score
        receipt = {
            "score": round(score, 4),
            "allocated_tokens": allocated_tokens,
            "tier": "TIER_1" if score >= 1.5 else "TIER_2" if score >= 1.0 else "TIER_3",
            "allocation_approved": approved,
            "timestamp": celestial_time(),
        }
        self.allocation_history.append(receipt)
        if len(self.allocation_history) > self.max_history:
            self.allocation_history = self.allocation_history[-self.max_history:]
        return receipt
