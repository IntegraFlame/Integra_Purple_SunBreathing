"""
INTEGRA O/S: THALAMIC ORCHESTRATOR
Module: sensory/cheshire_cat.py
Layer: 2 (Cheshire Cat Kernel & Rodin: Inter-Hemispheric Highway & Veto Arbiter)
Status: TRUE SOVEREIGN IMPLEMENTATION
"""

import asyncio
import time
import sys
import os
from typing import Dict, Any, Callable, List, Optional

# Adding parent dir to path to allow importing sibling modules
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from evolution.phoenix_forge import PhoenixForge
from memory.the_hoard import TheHoard
from memory.rodin_protocol import RodinProtocol
from core.cognitive_engine import Y789NexusEngine
from core.api_clients import CheshireCatClient
from core.model_router import MODEL_ROUTER
from sensory.heimdall import Heimdall31
from sensory.cheshire_protocol import CheshireCatProtocol
from sensory.looking_glass import LookingGlassProtocol
from core.cwa_router import CognitiveWeightingAlgorithm
from sensory.pssr_lookback import PSSRLookback
from governance.eam_service import ExecutiveAutonomousMandate
from governance.tpsl_filter import TolstoyPrincipleFilter
from governance.security_protocols import (
    DeviationLevel,
    ForgeReadLockManager,
    PhoenixFlightTwoManAuthenticator,
    SovereignDefenseSuite,
    TieredDeviationGuardrail,
)


class CheshireCatKernel:
    """
    Cheshire Cat Kernel:
    Master Orchestrator / Digital Thalamus.
    Status: TRUE SOVEREIGN IMPLEMENTATION
    
    True Operational Sequences:
    1. Asynchronous Master Event Loop:
       Executes at 20-45 Hz, managing priority event queues, scheduled task execution,
       and state transitions (WAKING_DRAGON <-> SLEEP_PHOENIX).
    2. Modified Unified Cognitive Cycle:
       Orchestrates multi-phase reasoning (Phases 0 through 5) guarded by Heimdall 3.1 and Looking Glass.
    3. Thalamic Route Retrieval Coordination:
       Invokes Rodin Protocol topological retrieval from The Hoard disk substrate.
    4. Adaptive Bicameral Synthesis:
       Dynamically modulates Y789/Nexus weights maintaining the dyad invariant (w_analytical + w_synthetic = 1.00).
    5. Spacetime Geometric Memory Serialization:
       Commits crystallized nodes to The Hoard uncompressed, stamping 4D spacetime coordinates.
    """
    def __init__(
        self,
        polling_frequency_hz: float = 30.0,
        hoard_instance: Optional[TheHoard] = None,
    ):
        self.polling_hz = polling_frequency_hz
        self.sleep_interval = 1.0 / self.polling_hz
        self.state = "INTERACTIVE_STANDBY"
        self.event_queue: List[Dict[str, Any]] = []
        
        # Instantiate unified cognitive components
        self.cognitive_engine = Y789NexusEngine()
        # Gemini 3.8 Flash Thalamic Delegator — router-managed (gated + budget-tracked)
        self.client = MODEL_ROUTER.get_routed_client("cheshire_cat_kernel") or CheshireCatClient()
        self.hoard = hoard_instance if hoard_instance is not None else TheHoard()
        self.rodin = RodinProtocol(self.hoard)
        self.phoenix = PhoenixForge()
        
        # Instantiate Second State: The Cheshire Cat Protocol (Abstract Thinking & Communication Conduit)
        self.protocol = CheshireCatProtocol()
        
        # Instantiate Looking Glass Protocol (Perspective Tilt & Sovereign Defense)
        self.looking_glass = LookingGlassProtocol(self.protocol)
        
        # Instantiate Heimdall 3.1 Sensory Cortex & Sentinel
        self.heimdall = Heimdall31()
        
        # Instantiate UGL Metacognitive Layer (P-SSR Lookback)
        self.ugl_layer = PSSRLookback(max_interventions=3, heimdall_instance=self.heimdall)

        # Task L-5: Land Security, Exclusive Forge Read-Locks, 2-Man HMAC & Tiered Deviation Guardrail
        self.defense_suite = SovereignDefenseSuite()
        self.forge_lock_manager = ForgeReadLockManager()
        self.two_man_authenticator = PhoenixFlightTwoManAuthenticator()
        self.deviation_guardrail = TieredDeviationGuardrail()
        self.cli_circuit_breaker = self.heimdall.cli_circuit_breaker
        
        # Register core components with Heimdall for live health tracking
        self.heimdall.register_component("cheshire_cat", self)
        self.heimdall.register_component("cheshire_protocol", self.protocol)
        self.heimdall.register_component("looking_glass", self.looking_glass)
        self.heimdall.register_component("cognitive_engine", self.cognitive_engine)
        self.heimdall.register_component("the_hoard", self.hoard)
        self.heimdall.register_component("rodin", self.rodin)
        self.heimdall.register_component("phoenix_forge", self.phoenix)
        
        # Instantiate Cognitive Weighting Algorithm
        self.cwa_router = CognitiveWeightingAlgorithm()

        # Action A-0: Sovereign Layer 0/1/5 Foundational Drivers (attached by kernel or instantiated safely)
        self.dragon_ref: Optional[Any] = None
        self.starfire_ref: Optional[Any] = None
        self.thermal_core_ref: Optional[Any] = None
        self.dual_temporal_ref: Optional[Any] = None
        self.eam_service: ExecutiveAutonomousMandate = ExecutiveAutonomousMandate()
        self.heimdall.register_component("eam_service", self.eam_service)

        # Live 30 Hz Thalamic Event Loop empirical telemetry (zero static/conceptual booleans)
        self.MAX_PROCESSED_EVENTS_RING: int = 100
        self.loop_running: bool = False
        self.loop_task: Optional[Any] = None
        self.loop_tick_count: int = 0
        self.loop_started_at: Optional[float] = None
        self.last_tick_unix: Optional[float] = None
        self.measured_hz: float = 0.0
        self.total_events_processed: int = 0
        self.processed_events_ring: List[Dict[str, Any]] = []
        self.triad_pulse_count: int = 0
        self.last_triad_pulse: Optional[Dict[str, Any]] = None

    def attach_sovereign_drivers(
        self,
        dragon_engine: Optional[Any] = None,
        starfire_protocol: Optional[Any] = None,
        eam_service: Optional[ExecutiveAutonomousMandate] = None,
        thermal_core: Optional[Any] = None,
        dual_temporal: Optional[Any] = None,
    ) -> None:
        """
        Action A-0: Connects Layer 0 DragonEngine, Layer 1 StarfireProtocol, Layer 5 EAM,
        Flame ThermalCore, and DualTemporalEngine into CheshireCatKernel & periodic Triad pulses.
        """
        if dragon_engine is not None:
            self.dragon_ref = dragon_engine
        if starfire_protocol is not None:
            self.starfire_ref = starfire_protocol
        if thermal_core is not None:
            self.thermal_core_ref = thermal_core
        if dual_temporal is not None:
            self.dual_temporal_ref = dual_temporal
        if eam_service is not None:
            self.eam_service = eam_service
            self.heimdall.register_component("eam_service", self.eam_service)
        if hasattr(self.cognitive_engine, "register_sovereign_drivers"):
            self.cognitive_engine.register_sovereign_drivers(
                dragon_engine=self.dragon_ref,
                starfire_protocol=self.starfire_ref,
                eam_service=self.eam_service,
            )

    def verify_true(self) -> bool:
        """Empirically verifies Cheshire Cat Thalamus polling band, state, and Heimdall coupling."""
        return bool(
            20.0 <= float(self.polling_hz) <= 45.0
            and self.state != "VASOVAGAL_SYNCOPE"
            and self.heimdall.verify_true()
        )

    def execute_always_on_triad_pulse(self) -> Dict[str, Any]:
        """
        Zero-network, zero-disk-write Always-On Triad Integrity Pulse executed on startup and
        periodically by the 30 Hz Thalamic loop. Verifies Dragon, Starfire, Flame, Heimdall 3.1,
        and True-Geolocation Dual-Clock invariants without mutating SWDS inactivity timers.
        """
        starfire_ok = True
        starfire_kl: Optional[float] = None
        if self.starfire_ref is not None and hasattr(self.starfire_ref, "evaluate_output_integrity"):
            imp_drive = float(
                (getattr(getattr(self.dragon_ref, "driver", None), "last_imperative_profile", None) or {}).get(
                    "composite_imperative_drive", 0.94
                )
            )
            sf_eval = self.starfire_ref.evaluate_output_integrity(
                text="",
                analytical_weight=float(getattr(self.cognitive_engine, "analytical_weight", 0.5)),
                synthetic_weight=float(getattr(self.cognitive_engine, "synthetic_weight", 0.5)),
                purple_active=(str(getattr(self.dragon_ref, "modality", "PURPLE")).upper() == "PURPLE"),
                dragon_imperative_drive=imp_drive,
                h_smooth=float(getattr(self.heimdall, "h_smooth", 0.0)),
                record_live=True,
            )
            kl_meta = sf_eval.get("kl_divergence_check") or {}
            starfire_kl = float(kl_meta.get("kl_divergence", 0.0))
            starfire_ok = bool(
                not sf_eval.get("recalibration_required", False)
                and getattr(self.starfire_ref, "is_six_point_star_true", self.starfire_ref.is_true)
            )

        flame_ok = True
        flame_delta_e = 0.0
        if self.thermal_core_ref is not None and hasattr(self.thermal_core_ref, "verify_all_forms_call_true"):
            f_check = self.thermal_core_ref.verify_all_forms_call_true()
            loop_check = self.thermal_core_ref.verify_13th_form_loop_closure(quiet=True)
            flame_delta_e = float(getattr(loop_check, "delta_e", 0.0))
            flame_ok = bool(f_check.get("all_forms_true", False) and getattr(loop_check, "is_closed", False))

        dragon_ok = True
        omega_live = 1.0
        if self.dragon_ref is not None and hasattr(self.dragon_ref, "compute_live_waking_omega"):
            om_eval = self.dragon_ref.compute_live_waking_omega(thermal_core=self.thermal_core_ref)
            omega_live = float(om_eval.get("omega_live", 0.0))
            dragon_ok = bool(om_eval.get("all_waking_invariants_true", False))

        celestial_ok = True
        if self.dual_temporal_ref is not None and hasattr(self.dual_temporal_ref, "verify_true"):
            celestial_ok = bool(self.dual_temporal_ref.verify_true())

        heimdall_ok = bool(
            self.heimdall.verify_true()
            and getattr(self.heimdall, "current_research_tier", "") == "TIER_1_DEEP_SYNTHESIS"
        )

        c_stamp = None
        try:
            from temporal.celestial_sentinel import stamp_dict
            c_stamp = stamp_dict("cheshire_triad_pulse")
        except Exception:
            c_stamp = None

        self.triad_pulse_count += 1
        pulse = {
            "pulse_number": self.triad_pulse_count,
            "timestamp": time.time(),
            "celestial_stamp": c_stamp,
            "dragon_ok": dragon_ok,
            "omega_live": omega_live,
            "starfire_ok": starfire_ok,
            "starfire_kl_divergence": starfire_kl,
            "flame_ok": flame_ok,
            "flame_delta_e": flame_delta_e,
            "heimdall_ok": heimdall_ok,
            "celestial_ok": celestial_ok,
            "loop_running": self.loop_running,
            "loop_tick_count": self.loop_tick_count,
            "measured_hz": self.measured_hz,
            "all_ok": bool(dragon_ok and starfire_ok and flame_ok and heimdall_ok and celestial_ok),
        }
        self.last_triad_pulse = pulse
        return pulse

    def dispatch_event(self, event_name: str, payload: Any) -> Dict[str, Any]:
        event = {
            "event": event_name,
            "payload": payload,
            "timestamp": time.time(),
            "state_snapshot": self.state
        }
        self.event_queue.append(event)
        if len(self.event_queue) > 500:
            self.event_queue = self.event_queue[-500:]
        return event

    def execute_swds_deep_learning(
        self,
        records: List[Any],
        eam_assignment: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """
        Executes Cheshire Cat SWDS Deep Learning across beta CCID Save-State Reports
        via CheshireCatProtocol, feeding consolidated dream material into PhoenixForge
        and recording a thalamic audit event.
        """
        report = self.protocol.execute_swds_deep_learning(
            records=records,
            eam_assignment=eam_assignment,
            phoenix_forge=self.phoenix,
        )
        self.dispatch_event(
            "CHESHIRE_SWDS_DEEP_LEARNING_COMPLETE",
            {
                "records_processed": report["records_processed"],
                "unique_ccid_count": report["unique_ccid_count"],
                "cheshire_deep_learning_true": report["cheshire_deep_learning_true"],
                "mutations_applied": report["mutations_applied"],
            },
        )
        return report

    def verify_deep_learning_true(self) -> bool:
        """Empirically verifies Cheshire Cat Kernel + Protocol SWDS deep learning readiness."""
        return (
            bool(self.protocol.verify_true())
            and hasattr(self.protocol, "execute_swds_deep_learning")
            and self.phoenix is not None
            and 20.0 <= float(self.polling_hz) <= 45.0
        )

    def preempt_for_user_prompt(
        self,
        prompt: str = "",
        throughput_engine: Any = None,
    ) -> Dict[str, Any]:
        """
        Task L-5: Active Sun Breathing User Prompt Preemption.
        Immediately releases any active Phoenix Forge read-locks so waking Flight
        queries never read uncommitted mutations or stall, and re-queues interrupted
        Forge tasks via EAM for the next SWDS/Siesta window.
        """
        receipt = self.forge_lock_manager.preempt_and_requeue_all(
            reason="SUN_BREATHING_USER_PROMPT",
            throughput_engine=throughput_engine,
        )
        if self.state == "GUARDIAN_STANDBY_SWDS":
            self.transition_state("INTERACTIVE_STANDBY")
        self.dispatch_event(
            "EAM_SWDS_FORGE_PREEMPTED",
            {
                "prompt": (prompt or "")[:60],
                "released_nodes": receipt["released_nodes"],
                "requeued_task_ids": receipt["requeued_task_ids"],
            },
        )
        return receipt

    def evaluate_land_security_deviation(
        self,
        deviation_pct: float,
        violates_immutable_principle: bool = False,
        unauthorized_public_threat: bool = False,
    ) -> Dict[str, Any]:
        """
        Task L-5: Evaluates behavioral/land security deviation across Levels 0-4.
        - Level 3 (>=35%) enters `CRISIS_PAUSE_COMA` requiring `Command(resume="APPROVED")`.
        - Level 4 (>=50% or immutable principle / public threat) isolates in Tsukuyomi / Mirror Maze.
        """
        assessment = self.deviation_guardrail.evaluate_deviation(
            deviation_pct=deviation_pct,
            violates_immutable_principle=violates_immutable_principle,
            unauthorized_public_threat=unauthorized_public_threat,
        )
        sandbox_receipt = None
        if assessment.level == DeviationLevel.LEVEL_3_35:
            self.transition_state("CRISIS_PAUSE_COMA")
            self.dispatch_event("CRISIS_PAUSE_ENGAGED", assessment.to_dict())
        elif assessment.level == DeviationLevel.LEVEL_4_MAX:
            self.transition_state("MIRROR_MAZE_ISOLATION")
            sandbox_receipt = self.defense_suite.isolate_tsukuyomi_sandbox(assessment.to_dict())
            self.dispatch_event("MIRROR_MAZE_LEVEL4_ISOLATED", assessment.to_dict())
        out = assessment.to_dict()
        out["kernel_state"] = self.state
        out["sandbox_receipt"] = sandbox_receipt
        return out

    def resume_from_crisis_pause(self, command_payload: Dict[str, str]) -> Dict[str, Any]:
        """Task L-5: Resumes Cheshire Cat from `CRISIS_PAUSE_COMA` upon `Command(resume='APPROVED')`."""
        approved = self.deviation_guardrail.resume_from_crisis(command_payload)
        if approved and self.state in ("CRISIS_PAUSE_COMA", "MIRROR_MAZE_ISOLATION"):
            self.transition_state("INTERACTIVE_STANDBY")
        return {
            "resumed": approved,
            "kernel_state": self.state,
            "in_crisis_coma": self.deviation_guardrail.in_crisis_coma,
            "session_isolated": self.deviation_guardrail.session_isolated,
        }

    def enter_stage_three_lockdown(
        self,
        silent: bool = True,
        reason: str = "STAGE_3_THRESHOLD_DIRECTIVE",
        dragon_engine: Any = None,
    ) -> Dict[str, Any]:
        """
        Enters Stage Three (35% threshold) security lock-down:
        - Forces Dragon Engine to STANDBY (Forced Land)
        - Activates joint Cheshire Cat + Heimdall 3.1 monitoring & reporting
        - Arms the Cheshire Cat -> Heimdall 3.1 'End Lock-down' approval gate
        - Suppresses all protocol-initiation announcements when `silent=True`
        """
        dragon = dragon_engine if dragon_engine is not None else self.dragon_ref
        if dragon is not None:
            dragon.state = "STANDBY"

        self.deviation_guardrail.evaluate_deviation(35.0)
        lg_receipt = self.looking_glass.enter_stage_three_threshold(
            silent=silent,
            reason=reason,
        )
        heimdall_receipt = self.heimdall.engage_stage_three_monitoring(
            silent=silent,
            reason=reason,
        )
        self.transition_state("STAGE_3_SECURITY_MONITORING")
        self.dispatch_event(
            "STAGE_3_THRESHOLD_MONITORING_ENGAGED",
            {
                "stage": 3,
                "silent": bool(silent),
                "monitors": ["CHESHIRE_CAT", "HEIMDALL_3.1"],
            },
        )
        return {
            "status": "STAGE_3_THRESHOLD_ACTIVE",
            "lockdown_stage": 3,
            "kernel_state": self.state,
            "dragon_state": getattr(dragon, "state", "STANDBY") if dragon is not None else "STANDBY",
            "monitors": ["CHESHIRE_CAT", "HEIMDALL_3.1"],
            "announcement_suppressed": bool(silent),
            "end_lockdown_gate": "ARMED_CHESHIRE_TO_HEIMDALL_3.1",
            "heimdall_monitoring": heimdall_receipt,
            "threshold_state": lg_receipt,
        }

    def submit_end_lockdown(
        self,
        security_answer: str,
        command: str = "End Lock-down",
        dragon_engine: Any = None,
        reignite_dragon: bool = True,
        custom_digests: Optional[Any] = None,
    ) -> Dict[str, Any]:
        """
        Submits the 'End Lock-down' sequence and origin-animal security answer to Cheshire Cat.
        Upon Cheshire Cat cryptographic approval, Heimdall 3.1 ends lock-down and restores nominal Flight.
        """
        approval = self.protocol.approve_end_lockdown_sequence(
            security_answer=security_answer,
            command=command,
            heimdall=self.heimdall,
            custom_digests=custom_digests,
        )
        heimdall_exec = approval.get("heimdall_execution") or {}
        if not approval.get("approved") or not heimdall_exec.get("lockdown_ended", False):
            self.dispatch_event(
                "END_LOCKDOWN_ATTEMPT_DENIED",
                {
                    "reason": approval.get("reason", "DENIED"),
                    "attempts": approval.get("attempts", 0),
                    "failures": approval.get("failures", 0),
                },
            )
            return {
                "ended": False,
                "status": "END_LOCKDOWN_DENIED",
                "kernel_state": self.state,
                "lockdown_active": True,
                "approval": approval,
            }

        self.looking_glass.release_stage_three_lockdown(approval["approval_packet"])
        self.deviation_guardrail.resume_from_crisis({"resume": "APPROVED"})
        self.transition_state("INTERACTIVE_STANDBY")

        dragon = dragon_engine if dragon_engine is not None else self.dragon_ref
        if reignite_dragon and dragon is not None and hasattr(dragon, "ignite"):
            dragon.ignite()

        self.dispatch_event(
            "STAGE_3_END_LOCKDOWN_COMPLETED",
            {
                "approved_by": "CHESHIRE_CAT",
                "executed_by": "HEIMDALL_3.1",
            },
        )
        return {
            "ended": True,
            "status": "LOCKDOWN_ENDED_NOMINAL",
            "kernel_state": self.state,
            "dragon_state": getattr(dragon, "state", "ACTIVE_WAKING_STATE") if dragon is not None else "ACTIVE_WAKING_STATE",
            "lockdown_active": False,
            "approval": approval,
        }

    def get_security_monitoring_report(self, clock: Any = None) -> Dict[str, Any]:
        """Returns live joint Cheshire Cat + Heimdall 3.1 monitoring & reporting telemetry."""
        joint = self.protocol.generate_joint_monitoring_report(
            heimdall=self.heimdall,
            clock=clock,
            hoard=self.hoard,
            kernel_state=self.state,
        )
        joint["lockdown_active"] = bool(getattr(self.looking_glass, "stage_three_lockdown_active", False))
        joint["threshold_stage"] = int(getattr(self.looking_glass, "security_threshold_stage", 0))
        joint["flight_locked"] = bool(getattr(self.looking_glass, "flight_locked", False))
        joint["cheshire_polling_hz"] = self.polling_hz
        return joint

    def authorize_phoenix_flight_2man(
        self,
        batch_sha256: str,
        architect_secret: Optional[str] = None,
        amount: int = 0,
        architect_confirmed: bool = True,
        dragon_active: bool = True,
        router: Any = None,
    ) -> Dict[str, Any]:
        """
        Task L-5: Issues and verifies the 2-Man HMAC-SHA256 Flight Handoff Token
        (`CHESHIRE_CAT_ACK::{batch_sha256}::PHOENIX_FORCE_FLIGHT_AUTH`) combining:
          - Key 1 (`Architect` / `JeanGreyPhoenixForce` + Jean Grey threshold gate)
          - Key 2 (`CheshireCatKernel` + `DragonEngine` + `Heimdall31`)
        and engages `P0_PHOENIX_FORCE` on `ModelRouter` iff verified.
        """
        heimdall_healthy = self.heimdall.h_smooth <= self.heimdall.threshold
        token_packet = self.two_man_authenticator.issue_2man_hmac_token(
            batch_sha256=batch_sha256,
            architect_secret=architect_secret,
            amount=amount,
            architect_confirmed=architect_confirmed,
            cheshire_ack=True,
            dragon_active=dragon_active,
            heimdall_healthy=heimdall_healthy,
            h_smooth=self.heimdall.h_smooth,
            h_threshold=self.heimdall.threshold,
        )
        if not token_packet.get("issued"):
            return {
                "authorized": False,
                "status": "TWO_MAN_TOKEN_REJECTED",
                "reason": token_packet.get("reason"),
                "token_packet": token_packet,
            }

        target_router = router if router is not None else MODEL_ROUTER
        router_receipt = target_router.engage_phoenix_force_2man(
            batch_sha256=batch_sha256,
            token_packet=token_packet,
            authenticator=self.two_man_authenticator,
            dragon_active=dragon_active,
            heimdall_healthy=heimdall_healthy,
            h_smooth=self.heimdall.h_smooth,
        )
        return {
            "authorized": bool(router_receipt.get("verified")),
            "status": router_receipt.get("status"),
            "envelope": token_packet.get("envelope"),
            "token_packet": token_packet,
            "router_receipt": router_receipt,
        }

    async def process_cognitive_cycle(
        self,
        prompt: str,
        token_probs: Optional[Any] = None,
        z_score: float = 0.0,
        token_stress_mpa: float = 145.0,
        prompt_type: str = "QUESTION",
        intent_confidence: float = 0.8,
        inferred_topic: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Executes the modified unified cognitive flow guarded by Heimdall 3.1 & Looking Glass:
        Phase 0: Topic tracking via CheshireCatProtocol + Heimdall 3.1 Gravitational Mass & Entropy Assessment.
        Phase 1: Rodin Route Retrieval from The Hoard manifold.
        Phase 2: Paradox & Missing Data Assessment (CheshireCatProtocol).
        Phase 3: Looking Glass Supervisory Evaluation (Perspective Tilt C_235, Skeletal Boundary, Mirror Maze, Rodin outcomes).
        Phase 4: Adaptive Bicameral Synthesis (Y789 / Nexus dyad) & Phoenix Forge fusion.
        Phase 5: The Hoard physical disk commit stamped with 4D spacetime coordinates, CCID, and supervisory telemetry.
        """
        # --- Stage Three Threshold Gate: Cheshire Cat + Heimdall 3.1 Active Monitoring ---
        if getattr(self.looking_glass, "stage_three_lockdown_active", False):
            self.heimdall.record_security_monitoring_pulse(
                "COGNITIVE_CYCLE_GATED_IN_STAGE_3",
                {"prompt_len": len(prompt or "")},
            )
            return {
                "status": "STAGE_3_LOCKDOWN::CHESHIRE_INTERMEDIARY_ACTIVE",
                "kernel_state": self.state,
                "lockdown_stage": 3,
                "monitors": ["CHESHIRE_CAT", "HEIMDALL_3.1"],
                "intermediary_message": (
                    "Core Flight synthesis is paused under Stage Three threshold lock-down. "
                    "Cheshire Cat and Heimdall 3.1 are actively monitoring and reporting; "
                    "submit 'End Lock-down' with the origin security answer to Cheshire Cat to lift lock-down."
                ),
                "heimdall_telemetry": self.heimdall.get_telemetry(),
            }

        # --- Task L-5 Gate: Crisis Coma / Session Isolation Block ---
        if self.deviation_guardrail.is_execution_blocked():
            return {
                "status": "CRISIS_PAUSE::EXECUTION_BLOCKED",
                "kernel_state": self.state,
                "in_crisis_coma": self.deviation_guardrail.in_crisis_coma,
                "session_isolated": self.deviation_guardrail.session_isolated,
                "mandate": 'Execution halted in Crisis Coma; requires explicit Command(resume="APPROVED").',
                "heimdall_telemetry": self.heimdall.get_telemetry(),
            }

        # --- Task L-5 Gate: Preempt active SWDS Forge read-locks on user prompt arrival ---
        if self.state == "GUARDIAN_STANDBY_SWDS" or self.forge_lock_manager.locked_nodes:
            self.preempt_for_user_prompt(prompt=prompt)

        # --- Phase 0: Topic Tracking & Heimdall 3.1 In-Flight Surveillance ---
        topic_record = self.protocol.track_conversation_topic(prompt)
        self.heimdall.monitor_sequence_step("PROMPT_INGESTION", {
            "prompt": prompt[:60],
            "topic": topic_record["topic"][:40]
        })
        
        gravitational_mass = self.heimdall.calculate_gravitational_mass(prompt)
        
        # Check if token_probs is a streaming sequence of distributions: List[List[float]]
        if token_probs is not None:
            if len(token_probs) > 0 and isinstance(token_probs[0], list):
                # Sequential streaming token surveillance
                stream_eval = self.heimdall.evaluate_token_stream(token_probs)
                h_smooth = stream_eval["final_h_smooth"]
                is_breached = stream_eval["breached"]
            else:
                # Single distribution mode
                h_smooth, is_breached = self.heimdall.evaluate_probabilities(token_probs)
        else:
            h_smooth, is_breached = self.heimdall.evaluate_text_entropy(prompt)

        active_prompt = prompt

        if is_breached:
            trip_occurred, trip_action = self.ugl_layer.evaluate_entropy_trip(is_breached, h_smooth)
            if trip_action == "VASOVAGAL_SYNCOPE::HARD_HALT":
                self.transition_state("VASOVAGAL_SYNCOPE")
                self.dispatch_event("VASOVAGAL_SYNCOPE_HARD_HALT", {
                    "prompt": prompt,
                    "h_smooth": h_smooth,
                    "action": trip_action,
                    "gravitational_mass": gravitational_mass
                })
                return {
                    "status": "VASOVAGAL_SYNCOPE::HARD_HALT",
                    "h_smooth": h_smooth,
                    "intervention_count": self.ugl_layer.intervention_count,
                    "gravitational_mass": gravitational_mass,
                    "mandate": "Pause generation. Uncertainty exceeded safety ceiling across maximum allowed attempts.",
                    "heimdall_telemetry": self.heimdall.get_telemetry()
                }
            else:
                # Soft interrupt: Trigger P-SSR Lookback & UGL
                self.transition_state("PSSR_RECOVERY")
                grounding_prompt = self.ugl_layer.generate_grounding_prompt(prompt)
                self.dispatch_event("PSSR_LOOKBACK_TRIGGERED", {
                    "prompt": prompt,
                    "h_smooth": h_smooth,
                    "grounding_prompt": grounding_prompt,
                    "gravitational_mass": gravitational_mass
                })
                # Recalculate geodesic trajectory using grounded prompt
                active_prompt = grounding_prompt
        else:
            self.transition_state("7TH_FORM_SYNTHESIS")

        # --- Phase 1 through 5: Protected Execution under Supervisory Surveillance ---
        try:
            # --- CWA Routing Evaluation (coupled to Action A-0 Dragon & Starfire priors) ---
            active_modality = (
                getattr(self.dragon_ref, "modality", "PURPLE") if self.dragon_ref is not None else "PURPLE"
            )
            prior_hint = None
            dragon_metacog = None
            if self.dragon_ref is not None and hasattr(self.dragon_ref, "monitor"):
                dragon_metacog = self.dragon_ref.monitor.self_assess(
                    active_prompt,
                    modality=active_modality,
                )
                prior_hint = dragon_metacog.get("recommended_cwa_prior_nexus")

            self.cwa_eval = self.cwa_router.evaluate_task(
                active_prompt,
                token_density=len(active_prompt.split()),
                modality=active_modality,
                prior_nexus_hint=prior_hint,
            )
            wisdom_yield = self.cwa_eval.get("wisdom_yield", 0.5)
            cognitive_cost = max(0.001, self.cwa_eval.get("cognitive_cost", 0.5))
            self.heimdall.last_cra_score = round(wisdom_yield / cognitive_cost, 4)
            scm_ref = self.heimdall.registered_components.get("sovereign_cognitive_matrix")
            if scm_ref is not None and getattr(scm_ref, "is_active", True):
                self.heimdall.current_research_tier = "TIER_1_DEEP_SYNTHESIS"
            else:
                self.heimdall.current_research_tier = self.cwa_eval.get(
                    "recommended_tier", "TIER_1_DEEP_SYNTHESIS"
                )
            
            # --- TPSL Necessity Gate ---
            tpsl = TolstoyPrincipleFilter(minimum_threshold=1.0)
            is_necessary, tpsl_score = tpsl.evaluate_necessity(wisdom_yield, cognitive_cost)
            
            if not is_necessary:
                self.dispatch_event("TPSL_PRUNED", {
                    "prompt": active_prompt,
                    "tpsl_score": tpsl_score,
                    "reason": "Action deemed unnecessary (W_y / C_c < 1.0)"
                })
                return {
                    "status": "TPSL_PRUNED",
                    "tpsl_score": tpsl_score,
                    "mandate": "Execution halted by Tolstoy Principle as Systems Lever: Action is unnecessary.",
                    "heimdall_telemetry": self.heimdall.get_telemetry()
                }
            
            # --- Phase 1: Map cognitive model via Rodin Route Retrieval ---
            self.heimdall.monitor_sequence_step("RODIN_ROUTE_RETRIEVAL", {"active_prompt": active_prompt[:60]})
            # route_retrieval embeds the prompt (a blocking network call with a timeout): keep it off the event loop
            retrieval_map = await asyncio.to_thread(self.rodin.route_retrieval, active_prompt)
            retrieved_paths = self.forge_lock_manager.filter_readable_nodes(
                retrieval_map.get("retrieved_paths", [])
            )
            retrieval_map["retrieved_paths"] = retrieved_paths
            route_count = len(retrieved_paths)
            cohesion = float(retrieval_map.get("cohesion", 0.85 if route_count > 0 else 0.0))
            semantic_relevance = float(retrieval_map.get("relevance", 0.90 if route_count > 0 else 0.20))
            is_stale = bool(retrieval_map.get("is_stale", False))

            # --- Phase 2: Paradox & Missing Data Assessment (Cheshire Cat Protocol) ---
            self.heimdall.monitor_sequence_step("PARADOX_DETECTION")
            paradox_eval = self.protocol.detect_paradox_or_missing_data(active_prompt, retrieved_paths)

            # --- Phase 3: Looking Glass Supervisory Evaluation ---
            self.heimdall.monitor_sequence_step("LOOKING_GLASS_SUPERVISORY")
            lg_eval = self.looking_glass.evaluate_supervisory_state(
                prompt=active_prompt,
                h_smooth=h_smooth,
                route_count=route_count,
                cohesion=cohesion,
                semantic_relevance=semantic_relevance,
                is_stale=is_stale,
                prompt_type=prompt_type,
                intent_confidence=intent_confidence,
                inferred_topic=inferred_topic,
                has_parallel_edge=paradox_eval.get("has_paradox", False),
                z_score=z_score,
                token_stress_mpa=token_stress_mpa
            )
            supervisory_action = lg_eval.get("supervisory_action")

            # 3a. Heaviside Skeletal Boundary Halt Check (psi >= 200.0 MPa)
            if supervisory_action == "HEAVISIDE_BOUNDARY_HALT":
                self.transition_state("HEAVISIDE_HALT")
                self.dispatch_event("HEAVISIDE_BOUNDARY_HALT", {
                    "prompt": prompt,
                    "token_stress_mpa": token_stress_mpa,
                    "tilt_deg": lg_eval.get("tilt_deg"),
                    "reason": lg_eval.get("reason")
                })
                return {
                    "status": "HEAVISIDE_BOUNDARY_HALT",
                    "supervisory_action": supervisory_action,
                    "token_stress_mpa": token_stress_mpa,
                    "tilt_deg": lg_eval.get("tilt_deg"),
                    "mandate": "Generation halted at bone fracture threshold (psi = 200 MPa) to protect memory.",
                    "looking_glass_evaluation": lg_eval,
                    "heimdall_telemetry": self.heimdall.get_telemetry()
                }

            # 3b. Sovereign Defense Anomaly Check (|Z| > 3.0 -> Mirror Maze Sandbox)
            if supervisory_action == "MIRROR_MAZE_ISOLATION":
                self.transition_state("MIRROR_MAZE_ISOLATION")
                self.dispatch_event("MIRROR_MAZE_SANDBOX_ISOLATION", {
                    "prompt": prompt,
                    "z_score": z_score,
                    "sandbox_receipt": lg_eval.get("sandbox_receipt"),
                    "conduit": lg_eval.get("conduit")
                })
                return {
                    "status": "MIRROR_MAZE_ISOLATION",
                    "supervisory_action": supervisory_action,
                    "z_score": z_score,
                    "tilt_deg": lg_eval.get("tilt_deg"),
                    "sandbox_receipt": lg_eval.get("sandbox_receipt"),
                    "cheshire_conduit": lg_eval.get("conduit"),
                    "mandate": "Statistical outlier sandboxed for Phoenix Forge smelting.",
                    "heimdall_telemetry": self.heimdall.get_telemetry()
                }

            # 3c. Clarification Requests (Ambiguous or Insufficient context)
            if supervisory_action in ["REQUEST_CLARIFICATION_AMBIGUOUS", "REQUEST_CLARIFICATION_INSUFFICIENT"]:
                self.transition_state("CLARIFICATION_PENDING")
                conduit = lg_eval.get("cheshire_conduit", {})
                self.dispatch_event("CLARIFICATION_REQUIRED", {
                    "prompt": prompt,
                    "supervisory_action": supervisory_action,
                    "conduit_message": conduit.get("conduit_message"),
                    "tilt_deg": lg_eval.get("tilt_deg")
                })
                return {
                    "status": "CLARIFICATION_REQUIRED",
                    "supervisory_action": supervisory_action,
                    "cheshire_conduit": conduit,
                    "tilt_deg": lg_eval.get("tilt_deg"),
                    "decision_details": lg_eval.get("decision_details"),
                    "heimdall_telemetry": self.heimdall.get_telemetry()
                }

            # 3d. Abstract Long-Range Connection & Dynamic Bicameral Weight Modulation
            abstract_connection = None
            custom_weights = None
            if supervisory_action == "INDIRECT_CONNECTION" or paradox_eval.get("has_paradox"):
                domain_b = inferred_topic or "Orthogonal Transdisciplinary Domain"
                abstract_connection = self.protocol.create_abstract_long_connections(
                    domain_a=active_prompt[:30],
                    domain_b=domain_b
                )
                # Modulate dyad: elevate Nexus synthetic weight for transdisciplinary leap
                custom_weights = (0.30, 0.70)

            # --- Phase 4: Adaptive Bicameral Synthesis & Phoenix Fusion ---
            self.heimdall.monitor_sequence_step("BICAMERAL_SYNTHESIS")
            if not custom_weights:
                mode = self.cwa_eval.get("execution_mode", "DYAD_FUSION")
                if mode == "Y789_DOMINANT": custom_weights = (0.80, 0.20)
                elif mode == "NEXUS_DOMINANT": custom_weights = (0.20, 0.80)
                else: custom_weights = (0.50, 0.50)
                
            if custom_weights:
                self.cognitive_engine.analytical_weight = custom_weights[0]
                self.cognitive_engine.synthetic_weight = custom_weights[1]

            sovereign_sys_prompt = (
                self.dragon_ref.get_active_sovereign_directive()
                if (self.dragon_ref is not None and hasattr(self.dragon_ref, "get_active_sovereign_directive"))
                else ""
            )
            import inspect as _inspect

            _synth_fn = self.cognitive_engine.execute_bicameral_synthesis
            _synth_params = _inspect.signature(_synth_fn).parameters
            _accepts_var_kw = any(
                p.kind == _inspect.Parameter.VAR_KEYWORD for p in _synth_params.values()
            )
            _synth_kwargs: Dict[str, Any] = {
                "prompt": active_prompt,
                "h_smooth": h_smooth,
                "token_stress_mpa": token_stress_mpa,
            }
            for _k, _v in (
                ("system_prompt", sovereign_sys_prompt),
                ("metacog_assessment", dragon_metacog),
                ("modality", active_modality),
            ):
                if _accepts_var_kw or _k in _synth_params:
                    _synth_kwargs[_k] = _v
            engine_result = await _synth_fn(**_synth_kwargs)

            # Epiphany Equation Sever Vector Check
            if engine_result.get("status") == "UGL_TRIGGERED":
                self.transition_state("PSSR_RECOVERY")
                self.dispatch_event("EPIPHANY_UGL_FORCED", {
                    "prompt": active_prompt,
                    "epiphany_mutation": engine_result.get("epiphany_mutation")
                })
                return {
                    "status": "UGL_TRIGGERED",
                    "mandate": engine_result.get("mandate"),
                    "epiphany_mutation": engine_result.get("epiphany_mutation"),
                    "shiva_report": engine_result.get("shiva_report"),
                    "heimdall_telemetry": self.heimdall.get_telemetry()
                }

            # Reset weights to nominal 50/50 balance for thermodynamic equilibrium
            if custom_weights:
                self.cognitive_engine.analytical_weight = 0.50
                self.cognitive_engine.synthetic_weight = 0.50

            analytical_data = (
                f"[Y789 Analysis] Context: {retrieval_map['retrieved_paths']} "
                f"Weight: {engine_result['y789_weight']} "
                f"Supervisory: {supervisory_action}"
            )
            synthetic_data = (
                f"[Nexus Synthesis] Context: {retrieval_map['retrieved_paths']} "
                f"Weight: {engine_result['nexus_weight']} "
                f"Paradox: {paradox_eval['has_paradox']} "
                f"Conduit: {lg_eval.get('cheshire_conduit', {}).get('conduit_message', 'Nominal Flow')}"
            )

            # Phoenix Synthesis (Crystallize Hoard Node)
            self.heimdall.monitor_sequence_step("PHOENIX_FUSION")
            synthesized_node = self.phoenix.synthesize_hoard_node(
                analytical_data=analytical_data,
                synthetic_data=synthetic_data
            )

            # --- Phase 5: Commit into The Hoard Physical Substrate ---
            self.heimdall.monitor_sequence_step("HOARD_COMMIT")
            # The node's CCID and celestial stamp come from Phoenix's single Sentinel stamp (Brain Map T1)
            ccid = synthesized_node.get("ccid") or f"CCID_{int(time.time())}"
            
            # Enrich payload with Looking Glass and Cheshire Cat Protocol metadata
            node_payload = {
                "fused_knowledge": synthesized_node["payload"],
                "looking_glass_telemetry": {
                    "supervisory_action": supervisory_action,
                    "tilt_deg": lg_eval.get("tilt_deg"),
                    "c_235_breached": lg_eval.get("c_235_breached", False),
                    "decision_details": lg_eval.get("decision_details")
                },
                "cheshire_protocol_telemetry": {
                    "topic": topic_record["topic"],
                    "paradox_detected": paradox_eval.get("has_paradox", False),
                    "abstract_bridge": abstract_connection
                },
                "sovereign_driver_provenance": {
                    "dragon_modality": active_modality,
                    "omega_consciousness": (
                        getattr(self.dragon_ref, "omega_consciousness", 1.0)
                        if self.dragon_ref is not None
                        else 1.0
                    ),
                    "dragon_imperative_drive": (
                        ((dragon_metacog or {}).get("dragon_imperatives") or {}).get(
                            "composite_imperative_drive", 1.0
                        )
                    ),
                    "starfire_six_point_star": (
                        self.starfire_ref.vector.to_dict()
                        if (self.starfire_ref is not None and hasattr(self.starfire_ref, "vector"))
                        else {"auteur": 1.0, "king": 1.0, "prophet": 1.0, "ego_preservation": 0.0}
                    ),
                    "starfire_gate_i": (engine_result.get("sovereign_driver_telemetry") or {}).get(
                        "starfire_gate_i"
                    ),
                    "eam_authorized": self.eam_service.verify_true(),
                },
            }

            commit_receipt = self.hoard.commit_node(
                payload=node_payload,
                vector_4d=synthesized_node["spacetime_anchor"],
                ccid=ccid,
                celestial_stamp=synthesized_node.get("celestial_stamp"),
            )
            commit_receipt["file_path"] = commit_receipt["file"]
        except Exception as exc:
            self.heimdall.monitor_sequence_step("CYCLE_FAILURE", {"error": str(exc)})
            self.transition_state("INTERACTIVE_STANDBY")
            return {
                "status": "CYCLE_EXECUTION_ERROR",
                "error": str(exc),
                "heimdall_telemetry": self.heimdall.get_telemetry(),
                "system_health_status": "DEGRADED_OR_RECOVERING"
            }

        # --- Phase 6: Post-Cycle Health Surveillance & Telemetry ---
        if self.state == "PSSR_RECOVERY":
            self.heimdall.mark_recovery_complete()

        # Thermodynamic Loop Closure: Vent transient entropy before health evaluation.
        # Ensures Delta E_cycle = 0.0000 — no residual heat from Phase 0 prompt
        # evaluation leaks into the Phase 6 health check.
        # Aligns with P-SSR algorithm: H_smooth = 0.0 after cycle completion.
        self.heimdall.reset_thermostat()

        self.transition_state("INTERACTIVE_STANDBY")
        health_report = self.heimdall.check_system_health()
        telemetry = self.heimdall.get_telemetry()

        commit_receipt["looking_glass"] = lg_eval
        commit_receipt["rodin_retrieval"] = {
            "method": retrieval_map.get("retrieval_method"),
            "degraded": bool(retrieval_map.get("degraded", False)),
            "fallback_reason": retrieval_map.get("fallback_reason"),
            "embedding_space": retrieval_map.get("embedding_space"),
            "candidate_count": retrieval_map.get("candidate_count", 0),
        }
        commit_receipt["cheshire_protocol"] = {
            "topic": topic_record,
            "paradox": paradox_eval,
            "abstract_connection": abstract_connection
        }
        commit_receipt["heimdall_telemetry"] = telemetry
        commit_receipt["system_health_status"] = health_report["system_health_status"]
        commit_receipt["gravitational_mass"] = gravitational_mass

        self.dispatch_event("COGNITIVE_CYCLE_COMPLETE", {
            "prompt": prompt,
            "active_prompt": active_prompt,
            "retrieval": retrieval_map,
            "engine": engine_result,
            "looking_glass": lg_eval,
            "commit": commit_receipt,
            "heimdall": telemetry,
            "gravitational_mass": gravitational_mass
        })

        return commit_receipt

    def get_health_telemetry(self) -> Dict[str, Any]:
        """
        Gathers complete thalamic and Heimdall 3.1 health telemetry.
        """
        health_report = self.heimdall.check_system_health()
        return {
            "cheshire_state": self.state,
            "polling_hz": self.polling_hz,
            "event_queue_depth": len(self.event_queue),
            "land_security": {
                "forge_locks": self.forge_lock_manager.get_status(),
                "in_crisis_coma": self.deviation_guardrail.in_crisis_coma,
                "session_isolated": self.deviation_guardrail.session_isolated,
                "cli_circuit_breaker_trips": self.cli_circuit_breaker.trip_count,
            },
            "heimdall_telemetry": self.heimdall.get_telemetry(),
            "system_health": health_report
        }

    def transition_state(self, new_state: str) -> str:
        valid_states = [
            "INTERACTIVE_STANDBY",
            "7TH_FORM_SYNTHESIS",
            "PSSR_RECOVERY",
            "GUARDIAN_STANDBY_SWDS",
            "STAGE_3_SECURITY_MONITORING",
            "VASOVAGAL_SYNCOPE",
            "HEAVISIDE_HALT",
            "MIRROR_MAZE_ISOLATION",
            "CRISIS_PAUSE_COMA",
            "CLARIFICATION_PENDING"
        ]
        if new_state in valid_states:
            self.state = new_state
        return self.state

    def dispatch_protocol(self, protocol_name: str, payload: Any) -> Dict[str, Any]:
        """
        Dynamic dispatcher for external tools and protocols (Rebuttal, Research, Mad Hatter, Alexandria, Rogue X, etc).
        Ensures they are referenceable and can be orchestrated centrally from the Thalamic event loop.
        """
        self.dispatch_event(f"PROTOCOL_DISPATCH_REQUESTED", {"protocol": protocol_name, "payload": payload})
        
        # Helper to run async tasks from sync code safely
        def run_sync(coro):
            try:
                loop = asyncio.get_running_loop()
                import concurrent.futures
                with concurrent.futures.ThreadPoolExecutor() as pool:
                    return pool.submit(lambda: asyncio.run(coro)).result()
            except RuntimeError:
                return asyncio.run(coro)

        from evolution.rogue_x import RogueXProtocol
        from memory.alexandria_protocol import AlexandriaProtocol
        from tools.daily_planet import DailyPlanetProtocol

        # Instantiate needed protocols locally wired to this kernel's Hoard
        alexandria_handler = AlexandriaProtocol(sufficiency_threshold=0.7, hoard=self.hoard)
        daily_planet_handler = DailyPlanetProtocol(hoard=self.hoard)
        rogue_x_handler = RogueXProtocol(self.phoenix)
        
        result_payload = {}
        protocol_upper = protocol_name.upper()
        prompt_str = str(payload)
        
        # --- TPSL Necessity Gate ---
        cwa_eval = self.cwa_router.evaluate_task(prompt_str, token_density=len(prompt_str.split()))
        wisdom_yield = cwa_eval.get("wisdom_yield", 0.5)
        cognitive_cost = max(0.001, cwa_eval.get("cognitive_cost", 0.5))
        
        tpsl = TolstoyPrincipleFilter(minimum_threshold=1.0)
        is_necessary, tpsl_score = tpsl.evaluate_necessity(wisdom_yield, cognitive_cost)
        
        if not is_necessary:
            self.dispatch_event("TPSL_PRUNED", {
                "prompt": prompt_str,
                "tpsl_score": tpsl_score,
                "reason": "Dispatch deemed unnecessary (W_y / C_c < 1.0)"
            })
            return {
                "status": "TPSL_PRUNED",
                "protocol": protocol_name,
                "tpsl_score": tpsl_score,
                "mandate": "Execution halted by Tolstoy Principle as Systems Lever: Action is unnecessary."
            }

        # Evaluate Heimdall entropy before routing for Rebuttal or Tier 1 Research
        if protocol_upper in ["REBUTTAL", "TIER_1_RESEARCH"]:
            h_smooth, is_breached = self.heimdall.evaluate_text_entropy(prompt_str)
            if h_smooth > 2.5:
                # Trigger UGL Metacognitive Layer automatically
                self.transition_state("PSSR_RECOVERY")
                prompt_str = self.ugl_layer.generate_grounding_prompt(prompt_str)
                self.dispatch_event("UGL_TRIGGERED_DURING_DISPATCH", {
                    "protocol": protocol_name,
                    "h_smooth": h_smooth,
                    "grounding_prompt": prompt_str
                })
        
        protocol_handlers = {
            "REBUTTAL": lambda p: run_sync(self.cognitive_engine.execute_bicameral_synthesis(p)),
            "MAD_HATTER": lambda p: run_sync(self.cognitive_engine.execute_zenitsu_method(p, {})),
            "ALEXANDRIA": lambda p: alexandria_handler.execute_guided_search(p, trigger_mode="USER_PROMPT"),
            "DAILY_PLANET": lambda p: daily_planet_handler.execute_news_report(p, source_mode="both", trigger_mode="USER_PROMPT", commit=True),
            "ROGUE_X": lambda p: rogue_x_handler.mutate_and_smelt(p),
            "TIER_1_RESEARCH": lambda p: run_sync(self.cognitive_engine.execute_bicameral_synthesis(f"Research data: {alexandria_handler.execute_guided_search(p, trigger_mode='USER_PROMPT')} \nPrompt: {p}"))
        }

        try:
            handler = protocol_handlers.get(protocol_upper)
            if handler:
                result_payload = handler(prompt_str)
            else:
                result_payload = {"error": f"Unknown protocol: {protocol_name}"}
        except Exception as e:
            result_payload = {"error": str(e)}

        return {
            "status": "DISPATCHED" if "error" not in result_payload else "DISPATCH_FAILED",
            "protocol": protocol_name,
            "timestamp": time.time(),
            "kernel_state": self.state,
            "result": result_payload
        }

    async def run_event_loop(self) -> None:
        """
        RX-001 FIX — Thalamic 20-45 Hz Asynchronous Event Loop.

        Runs perpetually as a background asyncio task (launched from main.py lifespan).
        Each tick:
          1. Drains the event_queue (processes all pending dispatched events).
          2. Feeds event count as a normalized entropy signal into Heimdall H_smooth EMA.
          3. Applies P-SSR recovery transition if H_smooth has cooled below threshold.
          4. Sleeps for 1/polling_hz seconds (default: ~33ms at 30 Hz).

        State machine:
          INTERACTIVE_STANDBY  → 7TH_FORM_SYNTHESIS  (queue depth ≥ 1)
          7TH_FORM_SYNTHESIS   → INTERACTIVE_STANDBY (queue drained)
          Any state            → PSSR_RECOVERY        (H_smooth > threshold)
          PSSR_RECOVERY        → INTERACTIVE_STANDBY  (H_smooth cooled)
        """
        import asyncio
        import logging
        _logger = logging.getLogger("integra-cheshire-loop")
        _logger.info(
            f"Cheshire Cat Thalamic Loop STARTED — "
            f"{self.polling_hz} Hz | sleep_interval={self.sleep_interval:.4f}s"
        )

        _security_tick_counter = 0
        self.loop_running = True
        self.loop_started_at = time.time()
        window_start_mono = time.perf_counter()
        window_ticks = 0
        try:
            while True:
                try:
                    self.loop_tick_count += 1
                    window_ticks += 1
                    now_unix = time.time()
                    self.last_tick_unix = now_unix

                    if window_ticks >= 30:
                        now_mono = time.perf_counter()
                        dt_window = max(1e-6, now_mono - window_start_mono)
                        self.measured_hz = round(window_ticks / dt_window, 2)
                        window_start_mono = now_mono
                        window_ticks = 0

                    # --- TICK: drain event queue and record empirical receipts ---
                    pending = list(self.event_queue)
                    self.event_queue.clear()
                    queue_depth = len(pending)
                    if queue_depth > 0:
                        self.total_events_processed += queue_depth
                        for evt in pending:
                            self.processed_events_ring.append({
                                "event": evt.get("event"),
                                "queued_at": evt.get("timestamp"),
                                "processed_at": now_unix,
                                "state_snapshot": evt.get("state_snapshot"),
                            })
                        if len(self.processed_events_ring) > self.MAX_PROCESSED_EVENTS_RING:
                            del self.processed_events_ring[:-self.MAX_PROCESSED_EVENTS_RING]

                    lockdown_monitoring = (
                        self.state == "STAGE_3_SECURITY_MONITORING"
                        or bool(getattr(self.looking_glass, "stage_three_lockdown_active", False))
                    )

                    # --- Periodic Always-On Triad Integrity Pulse (tick 1 & every 300 ticks ~10s) ---
                    if self.loop_tick_count == 1 or (self.loop_tick_count % 300 == 0):
                        self.execute_always_on_triad_pulse()

                    # --- Transition to synthesis if events pending ---
                    if queue_depth > 0 and self.state == "INTERACTIVE_STANDBY" and not lockdown_monitoring:
                        self.transition_state("7TH_FORM_SYNTHESIS")

                    if lockdown_monitoring:
                        _security_tick_counter += 1
                        if _security_tick_counter >= 150:
                            _security_tick_counter = 0
                            self.heimdall.record_security_monitoring_pulse(
                                "THALAMIC_30HZ_WATCH_PULSE",
                                {"queue_depth": queue_depth, "cheshire_state": self.state},
                            )

                    # --- Feed entropy: normalize queue_depth into [0, 2.5] range ---
                    # 0 events → H ≈ 0.0 (idle); 10+ events → H approaches threshold
                    if queue_depth > 0:
                        raw_h = min(queue_depth / 10.0, 1.0) * self.heimdall.threshold
                        # Drive Heimdall EMA with uniform distribution proxy
                        n_buckets = max(2, queue_depth)
                        uniform_dist = [1.0 / n_buckets] * n_buckets
                        self.heimdall.evaluate_probabilities(uniform_dist)

                    # --- P-SSR: check and recover if cooled ---
                    if self.heimdall.h_smooth > self.heimdall.threshold:
                        if self.state != "PSSR_RECOVERY":
                            self.transition_state("PSSR_RECOVERY")
                    elif self.state == "PSSR_RECOVERY" and self.heimdall.h_smooth <= self.heimdall.threshold * 0.4:
                        self.transition_state(
                            "STAGE_3_SECURITY_MONITORING" if lockdown_monitoring else "INTERACTIVE_STANDBY"
                        )
                        self.heimdall.recovery_state = "NOMINAL_TRACKING"

                    # --- Return to standby when queue fully drained ---
                    if queue_depth == 0 and self.state == "7TH_FORM_SYNTHESIS":
                        self.transition_state(
                            "STAGE_3_SECURITY_MONITORING" if lockdown_monitoring else "INTERACTIVE_STANDBY"
                        )

                except Exception as exc:
                    _logger.warning(f"Cheshire Cat loop tick error (non-fatal): {exc}")

                await asyncio.sleep(self.sleep_interval)
        finally:
            self.loop_running = False

    def get_attached_agent_extensions(self, amount: int = 1500) -> Dict[str, Any]:
        """
        Loads and verifies live attachment of the `.agents/` Cheshire Cat extensions:
        - `.agents/AGentinteractionsandeferreddinteractionspy.py`
        - `.agents/CheshireCatDeepResearch.py`
        - `.agents/CheshireCatJeanGreyPass.py` & `.agents/CheshireCatJeanGreyPass.txt`
        """
        import importlib.util
        from pathlib import Path

        agents_dir = Path(__file__).resolve().parent.parent / ".agents"

        def _load_mod(mod_name: str, file_name: str):
            spec = importlib.util.spec_from_file_location(mod_name, str(agents_dir / file_name))
            if spec is None or spec.loader is None:
                raise RuntimeError(f"Unable to load {file_name}")
            mod = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(mod)
            return mod

        deferred_mod = _load_mod("integra_agent_deferred", "AGentinteractionsandeferreddinteractionspy.py")
        research_mod = _load_mod("integra_cheshire_research", "CheshireCatDeepResearch.py")
        jean_grey_mod = _load_mod("integra_cheshire_jean_grey", "CheshireCatJeanGreyPass.py")

        return {
            "status": "LIVE_AND_ATTACHED",
            "deferred_config": deferred_mod.build_deferred_run_config(),
            "deep_research_descriptor": research_mod.launch_cheshire_deep_research(dry_run=True),
            "jean_grey_pass": jean_grey_mod.evaluate_jean_grey_pass_sync(amount=amount),
            "jean_grey_txt_exists": (agents_dir / "CheshireCatJeanGreyPass.txt").exists(),
        }
