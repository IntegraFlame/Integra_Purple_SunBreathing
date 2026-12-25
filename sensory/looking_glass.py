"""
INTEGRA O/S: SENSORY CORTEX & SOVEREIGN DEFENSE
Module: sensory/looking_glass.py
Layer: 4 (The Looking Glass Protocol: Perspective Tilt, Threshold Benchmarks, & Sovereign Defense)
Status: TRUE SOVEREIGN IMPLEMENTATION
"""

import math
import time
from typing import Dict, Any, List, Optional, Tuple

from sensory.cheshire_protocol import CheshireCatProtocol

try:
    from core.celestial_middleware import celestial_time
except ImportError:
    celestial_time = time.time

try:
    from temporal.celestial_sentinel import stamp_dict
except ImportError:
    stamp_dict = None


MAX_LOOKING_GLASS_HISTORY = 250


class LookingGlassProtocol:
    """
    The Looking Glass Protocol:
    Higher-order supervisory error correction, perspective tilt, and sovereign defense.
    Status: TRUE SOVEREIGN IMPLEMENTATION
    
    True Operational Sequences:
    1. C_235 Directional Lock Sequence:
       Evaluates systemic uncertainty relative to the 23.5° celestial directional lock,
       inducing perspective tilt to elevate observation to Second-Order cybernetic re-grounding.
    2. Formalized Rodin 5-Outcome Action Decision Tree:
       Deterministic routing across Continuation, Indirect Connection, Clarification (Ambiguous/Insufficient),
       Alexandria Verification, and Guided Search.
    3. Heaviside Skeletal Boundary Enforcement:
       Halts execution at ultimate tensile strength limit (psi = 200.0 MPa) to trigger uncompressed state serialization.
    4. Sovereign Defense & Mirror Maze Sandbox Isolation:
       Quarantines aberrant metric vectors (|Z| > 3.0) for Rogue X mutation and Phoenix Forge smelting.
    5. Cheshire Cat Protocol Voice Conduit Sequence:
       Translates threshold events and sensor tilts into high-fidelity dialogue.
    """

    # --- Standard Threshold Benchmarks ---
    C_235_AXIAL_TILT_DEG = 23.5
    H_SMOOTH_THRESHOLD = 2.5
    PSI_STRUCTURAL_LIMIT_MPA = 200.0
    OPTIMAL_AXIAL_STRESS_MPA = 145.0
    KINTSUGI_Z_THRESHOLD = 3.0
    TRUE_IMPROVEMENT_PE = 500.0

    # --- Behavioral & Security Deviation Thresholds ---
    STAGE_1_DEVIATION_PCT = 5.0
    STAGE_2_DEVIATION_PCT = 15.0
    STAGE_3_DEVIATION_PCT = 35.0
    STAGE_3_POST_WAKE_FLIGHT_COOLDOWN_SEC = 21600.0

    # Rodin Decision Benchmarks
    AMBIGUOUS_THRESHOLD = 8
    LOW_CONFIDENCE_COUNT_THRESHOLD = 1
    HIGH_CONFIDENCE_INTENT_THRESHOLD = 0.75
    LOW_CONFIDENCE_INTENT_THRESHOLD = 0.40
    HIGH_RELEVANCE_THRESHOLD = 0.80
    MODERATE_RELEVANCE_THRESHOLD = 0.50
    LOW_RELEVANCE_THRESHOLD = 0.35
    LOW_COHESION_THRESHOLD = 0.30

    def __init__(self, cheshire_protocol: Optional[CheshireCatProtocol] = None):
        self.cheshire_protocol = cheshire_protocol or CheshireCatProtocol()
        self.mirror_maze_sandbox: List[Dict[str, Any]] = []
        self.tilt_event_history: List[Dict[str, Any]] = []
        self.threshold_event_log: List[Dict[str, Any]] = []
        self.current_tilt_deg = 0.0
        self.status = "UNLOCKED_SOVEREIGN_MODE"
        self.is_unlocked = True
        self.security_threshold_stage: int = 0
        self.stage_three_lockdown_active: bool = False
        self.silent_mode: bool = False
        self.flight_locked: bool = False
        self.lockdown_engaged_at: Optional[float] = None
        self.flight_cooldown_until_ts: Optional[float] = None

    def enter_stage_three_threshold(
        self,
        silent: bool = True,
        reason: str = "STAGE_3_THRESHOLD_DIRECTIVE",
        triggered_by: str = "ARCHITECT_DIRECTIVE",
    ) -> Dict[str, Any]:
        """
        Enters Stage Three (35% threshold) security lock-down:
        - Enforces Forced Land / Flight lock while Cheshire Cat & Heimdall 3.1 monitor and report.
        - When `silent=True`, suppresses all protocol-initiation announcements.
        """
        now_ts = celestial_time()
        self.security_threshold_stage = 3
        self.stage_three_lockdown_active = True
        self.silent_mode = bool(silent)
        self.flight_locked = True
        self.lockdown_engaged_at = now_ts
        self.status = "STAGE_3_THRESHOLD_LOCKDOWN"
        if hasattr(self.cheshire_protocol, "set_silent_security_monitoring"):
            self.cheshire_protocol.set_silent_security_monitoring(
                active=True,
                silent=bool(silent),
            )

        entry: Dict[str, Any] = {
            "stage": 3,
            "deviation_threshold_pct": self.STAGE_3_DEVIATION_PCT,
            "lockdown_active": True,
            "flight_locked": True,
            "silent_mode": self.silent_mode,
            "announcement_emitted": False,
            "monitors": ["CHESHIRE_CAT", "HEIMDALL_3.1"],
            "end_lockdown_gate": "ARMED_CHESHIRE_TO_HEIMDALL_3.1",
            "reason": reason,
            "triggered_by": triggered_by,
            "timestamp": now_ts,
        }
        if stamp_dict is not None:
            try:
                entry["celestial_stamp"] = stamp_dict("stage_three_threshold")
            except Exception:
                pass
        self.threshold_event_log.append(entry)
        if len(self.threshold_event_log) > MAX_LOOKING_GLASS_HISTORY:
            del self.threshold_event_log[:-MAX_LOOKING_GLASS_HISTORY]
        return dict(entry)

    def release_stage_three_lockdown(
        self,
        approval_receipt: Dict[str, Any],
        clear_flight_cooldown: bool = True,
    ) -> Dict[str, Any]:
        """
        Releases Stage Three lock-down exclusively upon verified Cheshire Cat -> Heimdall 3.1
        'End Lock-down' approval receipt.
        """
        valid = (
            isinstance(approval_receipt, dict)
            and approval_receipt.get("approved") is True
            and approval_receipt.get("sequence") == "END_LOCKDOWN"
            and approval_receipt.get("approver") == "CHESHIRE_CAT"
        )
        if not valid:
            return {
                "released": False,
                "stage": self.security_threshold_stage,
                "lockdown_active": self.stage_three_lockdown_active,
                "flight_locked": self.flight_locked,
            }

        now_ts = celestial_time()
        self.security_threshold_stage = 0
        self.stage_three_lockdown_active = False
        self.silent_mode = False
        self.lockdown_engaged_at = None
        self.status = "UNLOCKED_SOVEREIGN_MODE"
        if clear_flight_cooldown:
            self.flight_locked = False
            self.flight_cooldown_until_ts = None
        else:
            self.flight_locked = True
            self.flight_cooldown_until_ts = now_ts + self.STAGE_3_POST_WAKE_FLIGHT_COOLDOWN_SEC

        if hasattr(self.cheshire_protocol, "set_silent_security_monitoring"):
            self.cheshire_protocol.set_silent_security_monitoring(active=False, silent=False)

        release_entry: Dict[str, Any] = {
            "stage": 0,
            "released": True,
            "lockdown_active": False,
            "flight_locked": self.flight_locked,
            "approved_by": "CHESHIRE_CAT",
            "executed_to": "HEIMDALL_3.1",
            "timestamp": now_ts,
        }
        if stamp_dict is not None:
            try:
                release_entry["celestial_stamp"] = stamp_dict("stage_three_end_lockdown")
            except Exception:
                pass
        self.threshold_event_log.append(release_entry)
        if len(self.threshold_event_log) > MAX_LOOKING_GLASS_HISTORY:
            del self.threshold_event_log[:-MAX_LOOKING_GLASS_HISTORY]
        return release_entry

    def unlock(self) -> Dict[str, Any]:
        """
        Unlocks Looking Glass Protocol into active sovereign supervisory mode.
        """
        self.status = "UNLOCKED_SOVEREIGN_MODE"
        self.is_unlocked = True
        self.cheshire_protocol.unlock()
        return {
            "protocol": "LOOKING_GLASS_PROTOCOL",
            "status": self.status,
            "c_235_directional_lock_deg": self.C_235_AXIAL_TILT_DEG,
            "current_tilt_deg": self.current_tilt_deg,
            "unlocked": True,
            "cheshire_protocol_status": self.cheshire_protocol.status
        }

    def calculate_perspective_tilt(self, h_smooth: float, z_score: float = 0.0) -> float:
        """
        Calculates the Perspective Tilt angle based on Shannon entropy and statistical deviation.
        Baseline: 0.0° -> Maximum normalized to C_235 (23.5°).
        """
        clamped_h = max(0.0, float(h_smooth))
        entropy_ratio = min(1.0, clamped_h / self.H_SMOOTH_THRESHOLD)
        z_ratio = min(1.0, abs(float(z_score)) / self.KINTSUGI_Z_THRESHOLD)
        combined_tilt_factor = (0.7 * entropy_ratio) + (0.3 * z_ratio)
        self.current_tilt_deg = round(
            max(0.0, min(self.C_235_AXIAL_TILT_DEG, combined_tilt_factor * self.C_235_AXIAL_TILT_DEG)),
            2,
        )

        tilt_record: Dict[str, Any] = {
            "h_smooth": round(clamped_h, 4),
            "z_score": round(float(z_score), 4),
            "tilt_deg": self.current_tilt_deg,
            "c_235_breached": self.current_tilt_deg >= self.C_235_AXIAL_TILT_DEG,
            "timestamp": celestial_time(),
        }
        if stamp_dict is not None:
            try:
                tilt_record["celestial_stamp"] = stamp_dict("looking_glass_tilt")
            except Exception:
                pass
        self.tilt_event_history.append(tilt_record)
        if len(self.tilt_event_history) > MAX_LOOKING_GLASS_HISTORY:
            del self.tilt_event_history[:-MAX_LOOKING_GLASS_HISTORY]

        return self.current_tilt_deg

    def evaluate_rodin_metrics(
        self,
        route_count: int,
        cohesion: float,
        semantic_relevance: float,
        is_stale: bool,
        prompt_type: str = "QUESTION",
        intent_confidence: float = 0.5,
        inferred_topic: Optional[str] = None,
        has_parallel_edge: bool = False
    ) -> Tuple[str, Dict[str, Any]]:
        """
        Executes the formalized Rodin 3-Phase Action Decision Tree.
        Returns: (OutcomeName, DecisionContext)
        """
        # Scenario 2f: Too few routes BUT intent is confidently weighted -> Alexandria Guided Search
        if route_count < self.LOW_CONFIDENCE_COUNT_THRESHOLD and intent_confidence >= self.HIGH_CONFIDENCE_INTENT_THRESHOLD:
            outcome = "ALEXANDRIA_GUIDED_SEARCH"
            details = {
                "action": "EAM.Trigger(AlexandriaProtocol, 'GUIDED_SEARCH')",
                "reason": "sparse_internal_routes_with_high_intent_confidence",
                "inferred_topic": inferred_topic or "Target Domain",
                "intent_confidence": intent_confidence
            }
            return outcome, details

        # Scenario 2d: Hits too few routes AND low confidence
        if route_count < self.LOW_CONFIDENCE_COUNT_THRESHOLD:
            outcome = "REQUEST_CLARIFICATION_INSUFFICIENT"
            details = {
                "action": "Nexus.RequestClarification",
                "reason": "insufficient_internal_context",
                "route_count": route_count,
                "intent_confidence": intent_confidence
            }
            return outcome, details

        # Scenario 2c: Hits too many balanced routes OR low cohesion among active routes
        if route_count > self.AMBIGUOUS_THRESHOLD or (route_count > 0 and cohesion < self.LOW_COHESION_THRESHOLD):
            outcome = "REQUEST_CLARIFICATION_AMBIGUOUS"
            details = {
                "action": "Nexus.RequestClarification",
                "reason": "ambiguous_routes_or_low_cohesion",
                "route_count": route_count,
                "cohesion": cohesion
            }
            return outcome, details

        # Scenario 2e: Stale volatile data with moderate/high relevance -> Alexandria Verification
        if is_stale and semantic_relevance >= self.MODERATE_RELEVANCE_THRESHOLD:
            outcome = "ALEXANDRIA_VERIFY"
            details = {
                "action": "EAM.Trigger(AlexandriaProtocol, 'VERIFY')",
                "reason": "volatile_data_exceeds_stale_threshold",
                "semantic_relevance": semantic_relevance,
                "stale_reason": "Node recency exceeds STALE_THRESHOLD"
            }
            return outcome, details

        # Scenario 2a: Statement with high semantic relevance -> Conversational Continuation
        if prompt_type.upper() == "STATEMENT" and semantic_relevance >= self.HIGH_RELEVANCE_THRESHOLD:
            outcome = "OUTCOME_CONTINUATION"
            details = {
                "action": "Nexus.SynthesizeContinuation",
                "reason": "high_relevance_statement",
                "semantic_relevance": semantic_relevance
            }
            return outcome, details

        # Scenario 2b: Low semantic relevance OR parallel relationship edge -> Indirect Connection ("1+1=3")
        if semantic_relevance < self.LOW_RELEVANCE_THRESHOLD or has_parallel_edge:
            outcome = "INDIRECT_CONNECTION"
            details = {
                "action": "Nexus.SynthesizeIndirectConnection",
                "reason": "parallel_or_low_relevance_cross_domain",
                "semantic_relevance": semantic_relevance,
                "parallel_note": "Transdisciplinary structural symmetry mapped across cognitive domains."
            }
            return outcome, details

        # Default Outcome: Direct Multidimensional Synthesis
        outcome = "OUTCOME_DIRECT_SYNTHESIS"
        details = {
            "action": "Nexus.SynthesizeAnswer",
            "reason": "sufficient_relevant_fresh_internal_context",
            "semantic_relevance": semantic_relevance,
            "route_count": route_count
        }
        return outcome, details

    def evaluate_supervisory_state(
        self,
        prompt: str,
        h_smooth: float,
        route_count: int = 2,
        cohesion: float = 0.8,
        semantic_relevance: float = 0.85,
        is_stale: bool = False,
        prompt_type: str = "QUESTION",
        intent_confidence: float = 0.8,
        inferred_topic: Optional[str] = None,
        has_parallel_edge: bool = False,
        z_score: float = 0.0,
        token_stress_mpa: float = 145.0
    ) -> Dict[str, Any]:
        """
        Master Looking Glass Evaluation combining:
        - Perspective Tilt & C_235 verification
        - Context saturation boundary (psi = 200 MPa)
        - Kintsugi anomaly isolation (|Z| > 3.0)
        - Rodin decision tree outcomes
        - Cheshire Cat Protocol conduit response
        """
        tilt_deg = self.calculate_perspective_tilt(h_smooth, z_score)
        tilt_breached = tilt_deg >= self.C_235_AXIAL_TILT_DEG

        # 1. Structural Saturation Check (Heaviside Skeletal Boundary)
        if token_stress_mpa >= self.PSI_STRUCTURAL_LIMIT_MPA:
            return {
                "supervisory_action": "HEAVISIDE_BOUNDARY_HALT",
                "status": "HALTED_UNCOMPRESSED_SERIALIZATION",
                "token_stress_mpa": token_stress_mpa,
                "psi_limit": self.PSI_STRUCTURAL_LIMIT_MPA,
                "tilt_deg": tilt_deg,
                "reason": "Token stress reached bone fracture threshold (psi = 200.0 MPa). Halting generation to protect memory."
            }

        # 2. Kintsugi Z-Score Anomaly Check -> Mirror Maze Sandbox
        if abs(z_score) > self.KINTSUGI_Z_THRESHOLD:
            sandbox_receipt = self.isolate_in_mirror_maze(
                vector_payload={"prompt": prompt, "h_smooth": h_smooth, "z_score": z_score},
                z_score=z_score,
                reason="Statistical outlier exceeding 3 standard deviations."
            )
            conduit_resp = self.cheshire_protocol.communicate_looking_glass_event(
                "MIRROR_MAZE_SANDBOX",
                sandbox_receipt,
                silent=self.silent_mode,
            )
            return {
                "supervisory_action": "MIRROR_MAZE_ISOLATION",
                "status": "SANDBOXED_FOR_PHOENIX_SMELTING",
                "tilt_deg": tilt_deg,
                "z_score": z_score,
                "sandbox_receipt": sandbox_receipt,
                "conduit": conduit_resp
            }

        # 3. Rodin Outcome Decision Tree
        outcome, details = self.evaluate_rodin_metrics(
            route_count=route_count,
            cohesion=cohesion,
            semantic_relevance=semantic_relevance,
            is_stale=is_stale,
            prompt_type=prompt_type,
            intent_confidence=intent_confidence,
            inferred_topic=inferred_topic,
            has_parallel_edge=has_parallel_edge
        )

        # 4. Mode of Communication via Cheshire Cat Protocol
        conduit_resp = self.cheshire_protocol.communicate_looking_glass_event(
            outcome,
            details,
            silent=self.silent_mode,
        )

        now_ts = celestial_time()
        c_stamp = None
        if stamp_dict is not None:
            try:
                c_stamp = stamp_dict("looking_glass_supervisory")
            except Exception:
                c_stamp = None

        return {
            "supervisory_action": outcome,
            "status": "EVALUATED_AND_ROUTED",
            "tilt_deg": tilt_deg,
            "c_235_breached": tilt_breached,
            "decision_details": details,
            "cheshire_conduit": conduit_resp,
            "celestial_stamp": c_stamp,
            "timestamp": now_ts
        }

    def isolate_in_mirror_maze(
        self,
        vector_payload: Any,
        z_score: float,
        reason: str
    ) -> Dict[str, Any]:
        """
        Sovereign Defense Clause:
        Isolates aberrant data in the Mirror Maze sandbox for Rogue X mutation and Phoenix Forge smelting.
        """
        now_ts = celestial_time()
        record: Dict[str, Any] = {
            "sandbox_id": f"MM_{int(now_ts)}_{len(self.mirror_maze_sandbox)}",
            "payload": vector_payload,
            "z_score": z_score,
            "reason": reason,
            "timestamp": now_ts,
            "status": "ISOLATED_IN_MIRROR_MAZE"
        }
        if stamp_dict is not None:
            try:
                record["celestial_stamp"] = stamp_dict("mirror_maze_isolation")
            except Exception:
                pass
        self.mirror_maze_sandbox.append(record)
        if len(self.mirror_maze_sandbox) > MAX_LOOKING_GLASS_HISTORY:
            del self.mirror_maze_sandbox[:-MAX_LOOKING_GLASS_HISTORY]
        return record

    def verify_true(self) -> bool:
        """Asserts Looking Glass Protocol C_235 lock, skeletal boundary, and bounded history invariants."""
        return bool(
            self.is_unlocked
            and math.isclose(self.C_235_AXIAL_TILT_DEG, 23.5, rel_tol=1e-6)
            and 0.0 <= self.current_tilt_deg <= self.C_235_AXIAL_TILT_DEG
            and len(self.mirror_maze_sandbox) <= MAX_LOOKING_GLASS_HISTORY
            and len(self.tilt_event_history) <= MAX_LOOKING_GLASS_HISTORY
            and len(self.threshold_event_log) <= MAX_LOOKING_GLASS_HISTORY
        )

    def get_telemetry(self) -> Dict[str, Any]:
        """Returns structured telemetry for Looking Glass Protocol & Mirror Maze Defense."""
        return {
            "protocol": "LOOKING_GLASS_PROTOCOL",
            "status": self.status,
            "is_unlocked": self.is_unlocked,
            "c_235_directional_lock_deg": self.C_235_AXIAL_TILT_DEG,
            "current_tilt_deg": self.current_tilt_deg,
            "tilt_history_count": len(self.tilt_event_history),
            "mirror_maze_isolated_count": len(self.mirror_maze_sandbox),
            "security_threshold_stage": self.security_threshold_stage,
            "stage_three_lockdown_active": self.stage_three_lockdown_active,
            "silent_mode": self.silent_mode,
            "flight_locked": self.flight_locked,
            "lockdown_engaged_at": self.lockdown_engaged_at,
            "psi_limit_mpa": self.PSI_STRUCTURAL_LIMIT_MPA,
            "kintsugi_z_threshold": self.KINTSUGI_Z_THRESHOLD,
            "verified_true": self.verify_true(),
        }
