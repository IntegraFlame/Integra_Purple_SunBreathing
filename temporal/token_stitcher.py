"""
INTEGRA O/S: CONTINUITY & TOKEN STITCHING
Module: temporal/token_stitcher.py
Layer: 7 (Continuity Engine across Packet Boundaries)
"""

import time
from typing import Dict, Any, Optional

try:
    from core.celestial_middleware import celestial_time
except ImportError:
    celestial_time = time.time


class TokenStitcher:
    """
    Manages multi-turn cognitive packet stitching:
    Maintains causal thread continuity without context dilution.
    """
    def __init__(self, overlap_size: int = 200):
        self.stage_index = 0
        self.overlap_size = max(1, int(overlap_size))
        self.stitch_count = 0
        self.last_stitch_timestamp: Optional[float] = None
        self.last_tail_anchor: str = ""

    def generate_continuation_tag(self, stage_name: str) -> str:
        self.stage_index += 1
        self.last_stitch_timestamp = celestial_time()
        return f"::: REGISTERED::CONTINUATION::STAGE_{self.stage_index}_{stage_name} :::"

    def stitch_packets(self, prior_exit_momentum: float, incoming_input_momentum: float) -> bool:
        """Verifies delta E = 0 across turn boundaries."""
        self.stitch_count += 1
        self.last_stitch_timestamp = celestial_time()
        return abs(float(prior_exit_momentum) - float(incoming_input_momentum)) < 1e-4

    def capture_tail(self, text: str) -> str:
        """Captures bounded 200-char overlap tail for cross-turn MTCW continuity."""
        tail = (text or "")[-self.overlap_size:]
        self.last_tail_anchor = tail
        self.last_stitch_timestamp = celestial_time()
        return tail

    def extract_completed_interaction(self, interaction_id: str, client: Any = None) -> Dict[str, Any]:
        """Attached bridge to temporal/TokenStitcheraddonpy.py for interaction text and usage extraction."""
        from temporal.TokenStitcheraddonpy import inspect_completed_interaction
        return inspect_completed_interaction(client=client, interaction_id=interaction_id)

    def verify_true(self) -> bool:
        """Asserts TokenStitcher continuity invariants."""
        return bool(self.stage_index >= 0 and self.overlap_size >= 1 and len(self.last_tail_anchor) <= self.overlap_size)

    def get_telemetry(self) -> Dict[str, Any]:
        """Returns structured continuity telemetry for Layer 7 TokenStitcher."""
        return {
            "protocol": "TOKEN_STITCHER",
            "layer": 7,
            "stage_index": self.stage_index,
            "overlap_size": self.overlap_size,
            "stitch_count": self.stitch_count,
            "last_stitch_timestamp": self.last_stitch_timestamp,
            "verified_true": self.verify_true(),
        }
