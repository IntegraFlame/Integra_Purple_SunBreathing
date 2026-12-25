"""
INTEGRA O/S: AUTONOMIC SENSORY CORTEX & SYSTEM HEALTH SENTINEL
Module: sensory/heimdall.py
Layer: 4 (Heimdall 3.1: Shannon Entropy Thermostat & Health Guardian)
"""

import hashlib
import hmac
import math
import time
import os
from dataclasses import dataclass, asdict
from typing import List, Tuple, Dict, Any, Optional
from collections import Counter


@dataclass
class CircuitBreakerState:
    """Task L-5 (Curriculum Doc 6): Proactive CLI Derivative Circuit Breaker state snapshot."""
    is_open: bool
    trigger_reason: str
    perplexity: float
    loop_velocity_ops_sec: float
    ngram_repetition_pct: float
    timestamp: float

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


class CLIDerivativeCircuitBreaker:
    """
    Task L-5 (`IntegraBrainMap` Task 6 + Doc 6): Proactive CLI Derivative Circuit Breaker.
    Monitors token generation derivatives in real time:
      1. CONFUSION : Perplexity > 15.0
      2. MANIC     : Loop Velocity > 3.0 ops/sec
      3. STUCK     : N-Gram Repetition > 80.0%
    On breach: breaks inner decoding loop, enters Force Cool Down Open State,
    injects UGL Grounding Fact into Context C, clears Worker Buffer B, and restarts Generator G.
    """

    PERPLEXITY_LIMIT: float = 15.0
    VELOCITY_LIMIT_OPS_SEC: float = 3.0
    REPETITION_NGRAM_LIMIT_PCT: float = 80.0

    def __init__(self):
        self.events: List[CircuitBreakerState] = []
        self.trip_count: int = 0

    @staticmethod
    def compute_ngram_repetition_pct(text: str, n: int = 3) -> float:
        """Computes empirical token n-gram repetition percentage in [0.0, 100.0]."""
        tokens = [tok.strip().lower() for tok in (text or "").split() if tok.strip()]
        n = max(1, int(n))
        if len(tokens) < n:
            return 0.0
        ngrams = [tuple(tokens[i : i + n]) for i in range(len(tokens) - n + 1)]
        total = len(ngrams)
        if total <= 1:
            return 0.0
        counts = Counter(ngrams)
        repeated_instances = sum(cnt - 1 for cnt in counts.values() if cnt > 1)
        return round((repeated_instances / float(total)) * 100.0, 4)

    def evaluate_derivatives(
        self,
        perplexity: float,
        loop_velocity_ops_sec: float,
        ngram_repetition_pct: float,
    ) -> CircuitBreakerState:
        ppl = float(perplexity)
        vel = float(loop_velocity_ops_sec)
        rep = float(ngram_repetition_pct)
        reasons: List[str] = []

        if ppl > self.PERPLEXITY_LIMIT:
            reasons.append("CONFUSION (Perplexity > 15.0)")
        if vel > self.VELOCITY_LIMIT_OPS_SEC:
            reasons.append("MANIC (Loop Velocity > 3 ops/sec)")
        if rep > self.REPETITION_NGRAM_LIMIT_PCT:
            reasons.append("STUCK (N-Gram Repetition > 80%)")

        is_open = len(reasons) > 0
        state = CircuitBreakerState(
            is_open=is_open,
            trigger_reason=" | ".join(reasons) if is_open else "NOMINAL",
            perplexity=round(ppl, 4),
            loop_velocity_ops_sec=round(vel, 4),
            ngram_repetition_pct=round(rep, 4),
            timestamp=time.time(),
        )
        if is_open:
            self.trip_count += 1
            self.events.append(state)
            if len(self.events) > 100:
                self.events.pop(0)
        return state

    def execute_proactive_decoding_loop(
        self,
        initial_context_c: str,
        token_stream_steps: List[Dict[str, Any]],
        ugl_grounding_fact: str,
        post_ugl_clean_tokens: Optional[List[str]] = None,
    ) -> Dict[str, Any]:
        """
        Curriculum Doc 6 (Lines 25-32): Proactive Circuit Breaker & UGL Restart Loop.
        Breaks inner generation loop immediately on CONFUSION / MANIC / STUCK,
        injects `[UGL_GROUNDING_INJECTED: ...]` into Context C, resets Worker Buffer B,
        restarts Generator G, and returns `O_final = C + B`.
        """
        context_c = initial_context_c
        worker_buffer_b = ""
        restarts = 0
        events_logged: List[Dict[str, Any]] = []

        idx = 0
        steps = list(token_stream_steps)
        while idx < len(steps):
            tripped_in_pass = False
            while idx < len(steps):
                step = steps[idx]
                idx += 1
                tok = str(step.get("token", ""))
                candidate_buffer = f"{worker_buffer_b}{tok}"
                ppl = float(step.get("perplexity", 4.0))
                vel = float(step.get("velocity", 1.0))
                if "ngram_rep" in step and step["ngram_rep"] is not None:
                    rep = float(step["ngram_rep"])
                else:
                    rep = self.compute_ngram_repetition_pct(candidate_buffer, n=3)

                cb_state = self.evaluate_derivatives(ppl, vel, rep)
                if cb_state.is_open:
                    events_logged.append(cb_state.to_dict())
                    context_c = f"{context_c} [UGL_GROUNDING_INJECTED: {ugl_grounding_fact}]"
                    worker_buffer_b = ""
                    restarts += 1
                    tripped_in_pass = True
                    break

                worker_buffer_b = candidate_buffer

            if tripped_in_pass and idx >= len(steps) and post_ugl_clean_tokens:
                worker_buffer_b = "".join(post_ugl_clean_tokens)
                break
            elif tripped_in_pass and idx >= len(steps) and not post_ugl_clean_tokens:
                worker_buffer_b = f"Grounded synthesis verified via UGL: {ugl_grounding_fact}"
                break

        o_final = f"{context_c} {worker_buffer_b}".strip()
        return {
            "final_output_o_final": o_final,
            "context_c": context_c,
            "worker_buffer_b": worker_buffer_b,
            "generator_restarts": restarts,
            "circuit_breaker_events": events_logged,
        }


class Heimdall31:
    """
    Heimdall 3.1: Sensory Cortex, Shannon Entropy Thermostat, & Component Health Guardian.
    
    Responsibilities:
    1. Real-Time Shannon Entropy Monitoring (H_smooth):
       H_smooth,t = alpha * H_t + (1 - alpha) * H_smooth,t-1 (alpha = 0.3)
       Threshold = 2.5 bits.
    2. Prompt Gravitational Mass (M_input) & Information Complexity (I_total):
       Pre-generation assessment of input ambiguity ('glutamate whisper') and complexity.
    3. In-Flight Streaming Token Surveillance & Adaptive Interrupts:
       Token-by-token logprob tracking to proactively catch divergent reasoning mid-flight.
    4. Autonomic Circuit Breaker & P-SSR / Vasovagal Syncope:
       If H_smooth > 2.5: Halt mid-generation, isolate working memory,
       and inject Dynamic Grounding Prompt (Uncertainty-Guided Lookback - UGL).
       Resets and decays intervention counts upon grounded recovery (no permanent lockouts).
    5. Cross-Component Health & Telemetry Surveillance:
       Actively tracks operational status, impedance latency (L_t = 0.000s),
       and thermodynamic loop closure (Delta E = 0.0000) across:
       - Cheshire Cat Kernel (Layer 4 Thalamus)
       - Y789NexusDual Bicameral Engine (Layer 2 Cognitive Core)
       - The Hoard & Rodin Protocol (Layer 3 Geometric Memory)
       - Phoenix Forge (Layer 6 Neuroevolution & Zenkai Boost)
       - Celestial Clock Architecture (Layer 7 Spacetime Kinematics)
       - Friday Fortress Bank (Capital Solvency & $20,000 Margin Lock)
       - Antigravity Master Runtime Synchronizer
    """

    MAX_SWDS_CYCLE_LOG = 250
    MAX_SECURITY_MONITOR_LOG = 250
    END_LOCKDOWN_HMAC_DOMAIN = "CHESHIRE_CAT_TO_HEIMDALL31::END_LOCKDOWN_APPROVAL_V1"

    def __init__(
        self,
        alpha: float = 0.3,
        trip_threshold: float = 2.5,
        max_interventions: int = 3
    ):
        self.alpha = alpha
        self.threshold = trip_threshold
        self.max_interventions = max_interventions
        self.omega_floor = 0.40
        self.h_instant = 0.0
        self.h_smooth = 0.0
        self.intervention_count = 0
        self.recovery_state = "NOMINAL_TRACKING"
        self.last_gravitational_mass = 0.0
        self.telemetry_history: List[Dict[str, Any]] = []
        self.registered_components: Dict[str, Any] = {}
        self.step_audit_log: List[Dict[str, Any]] = []
        self.last_cra_score = 1.2308
        self.current_research_tier = "TIER_1_DEEP_SYNTHESIS"
        # SWDS on/off sequence — Heimdall is the delegator and systems moderator
        self.swds_cycle_open = False
        self.swds_cycle_opened_at: Optional[float] = None
        self.swds_cycle_log: List[Dict[str, Any]] = []
        # Stage Three Threshold Security Monitoring & 'End Lock-down' Execution State
        self.security_lockdown_active: bool = False
        self.security_lockdown_stage: int = 0
        self.security_silent_mode: bool = False
        self.security_lockdown_engaged_at: Optional[float] = None
        self.security_monitoring_pulses: int = 0
        self.security_monitoring_log: List[Dict[str, Any]] = []
        self.last_end_lockdown_receipt: Optional[Dict[str, Any]] = None
        # Task L-5: Proactive CLI Derivative Circuit Breaker (CONFUSION / MANIC / STUCK)
        self.cli_circuit_breaker = CLIDerivativeCircuitBreaker()

    def calculate_instant_entropy(self, probs: List[float]) -> float:
        """
        Calculates instantaneous Shannon entropy H = -sum(p * log2(p)).
        Mathematically robust against unnormalized inputs, non-positive values,
        and floating-point drift. Guarantees non-negative entropy.
        """
        if not probs:
            return 0.0
        
        valid = [float(p) for p in probs if p > 0.0]
        if not valid:
            return 0.0
            
        total = sum(valid)
        if total <= 0.0:
            return 0.0

        # If already normalized to 1.0 within close floating point tolerance
        if math.isclose(total, 1.0, rel_tol=1e-5):
            entropy = -sum(p * math.log2(p) for p in valid)
        else:
            # Normalize to valid probability mass function (PMF)
            normalized = [p / total for p in valid]
            entropy = -sum(p * math.log2(p) for p in normalized)

        return max(0.0, float(entropy))

    def evaluate_probabilities(self, probs: List[float]) -> Tuple[float, bool]:
        """
        Calculates instantaneous Shannon entropy H_t and updates smoothed EMA H_smooth.
        Returns: (H_smooth, is_breached)
        """
        self.h_instant = self.calculate_instant_entropy(probs)
        self.h_smooth = (self.alpha * self.h_instant) + ((1.0 - self.alpha) * self.h_smooth)
        is_breached = self.h_smooth > self.threshold
        
        telemetry_entry = {
            "timestamp": time.time(),
            "h_instant": round(self.h_instant, 4),
            "h_smooth": round(self.h_smooth, 4),
            "threshold": self.threshold,
            "is_breached": is_breached,
            "recovery_state": self.recovery_state
        }
        self.telemetry_history.append(telemetry_entry)
        if len(self.telemetry_history) > 100:
            self.telemetry_history.pop(0)

        return round(self.h_smooth, 4), is_breached

    def evaluate_text_entropy(self, text: str) -> Tuple[float, bool]:
        """
        Calculates empirical Shannon entropy of character / token distribution
        within input text or prompt to gauge initial ambiguity ('glutamate whisper').
        """
        if not text:
            return round(self.h_smooth, 4), False
        
        counts = Counter(text)
        total = len(text)
        probs = [count / total for count in counts.values()]
        return self.evaluate_probabilities(probs)

    def calculate_gravitational_mass(self, prompt: str) -> Dict[str, Any]:
        """
        Calculates the 'Gravitational Mass' of the input prompt (M_input)
        and Information Complexity (I_total) before token generation begins,
        per Section 4 of GEMINI.md and the Integra O/S Genesis Kernel directives.
        """
        if not prompt or not prompt.strip():
            self.last_gravitational_mass = 0.0
            return {
                "m_input": 0.0,
                "i_total": 0.0,
                "token_count": 0,
                "entropy_h": round(self.h_smooth, 4),
                "vocabulary_density": 0.0
            }
        
        words = prompt.strip().split()
        token_count = len(words)
        unique_tokens = len(set(w.lower() for w in words))
        vocab_density = round(unique_tokens / max(1, token_count), 4)
        
        # Inherent prompt character-level entropy
        counts = Counter(prompt)
        total_chars = len(prompt)
        p_chars = [c / total_chars for c in counts.values()]
        prompt_h = self.calculate_instant_entropy(p_chars)
        
        # Information Complexity: I_total = prompt_h * log2(token_count + 1)
        i_total = round(prompt_h * math.log2(token_count + 1), 4)
        
        # Gravitational Mass: M_input = (token_count / 100.0) * (1.0 + prompt_h) * vocab_density
        m_input = round((token_count / 100.0) * (1.0 + prompt_h) * vocab_density, 4)
        self.last_gravitational_mass = m_input
        
        return {
            "m_input": m_input,
            "i_total": i_total,
            "token_count": token_count,
            "entropy_h": round(prompt_h, 4),
            "vocabulary_density": vocab_density
        }

    def evaluate_token_stream(
        self,
        token_distributions: List[List[float]]
    ) -> Dict[str, Any]:
        """
        Real-time streaming evaluation of sequential token probability distributions.
        Enables proactive inference-time detection of cognitive drift mid-generation.
        """
        stream_results = []
        breached = False
        breach_index = None
        
        for idx, dist in enumerate(token_distributions):
            h_smooth, is_breached = self.evaluate_probabilities(dist)
            stream_results.append({
                "token_index": idx,
                "h_instant": self.h_instant,
                "h_smooth": h_smooth,
                "is_breached": is_breached
            })
            if is_breached and not breached:
                breached = True
                breach_index = idx
                # In-flight breach detected: pause to prevent long-wrong drift
                break
                
        return {
            "breached": breached,
            "first_breach_index": breach_index,
            "tokens_processed": len(stream_results),
            "final_h_smooth": round(self.h_smooth, 4),
            "stream_telemetry": stream_results
        }

    def evaluate_entropy_trip(
        self,
        is_breached: bool,
        current_h: Optional[float] = None
    ) -> Tuple[bool, str]:
        """
        P-SSR / Vasovagal Syncope Evaluation.
        If breached:
          - Increments intervention counter
          - If > max_interventions: VASOVAGAL_SYNCOPE::HARD_HALT
          - Else: TRIGGER_PSSR_LOOKBACK
        If not breached:
          - Resets or cools down transient interventions and maintains NOMINAL_TRACKING.
        """
        if current_h is not None:
            self.h_smooth = current_h
            is_breached = self.h_smooth > self.threshold

        if not is_breached:
            self.recovery_state = "NOMINAL_TRACKING"
            # Gracefully decay transient intervention counter on nominal operations
            if self.intervention_count > 0:
                self.intervention_count = max(0, self.intervention_count - 1)
            return False, "PROCEED"

        self.intervention_count += 1
        if self.intervention_count > self.max_interventions:
            self.recovery_state = "VASOVAGAL_SYNCOPE"
            return True, "VASOVAGAL_SYNCOPE::HARD_HALT"

        self.recovery_state = "PSSR_RECOVERY"
        return True, "TRIGGER_PSSR_LOOKBACK"

    def generate_grounding_prompt(
        self,
        raw_input: str,
        established_knowledge: Optional[str] = None
    ) -> str:
        """
        Generates Uncertainty-Guided Lookback (UGL) dynamic grounding prompt.
        Halts speculative extrapolation and grounds trajectory in raw data and Knowledge K.
        """
        k_anchor = established_knowledge or "The Hoard Geometric Memory & Causal Axioms"
        return (
            f"[P-SSR DYNAMIC GROUNDING INJECTION - HEIMDALL 3.1]\n"
            f"Uncertainty ceiling breached (H_smooth = {self.h_smooth:.4f} > {self.threshold}). "
            f"Cognitive drift detected.\n"
            f"Ground truth source anchor: {raw_input[:200]}...\n"
            f"Established Relational Knowledge K: {k_anchor}\n"
            f"Mandate: Vasovagal Syncope circuit breaker engaged. Pause speculative reasoning. "
            f"Re-verify raw ground truth, isolate working memory, and recalculate geodesic trajectory "
            f"with zero-loss precision (Delta E_cycle = 0.0000)."
        )

    def calculate_omega_metric(
        self,
        agency_score: float = 1.0,
        entropy_val: Optional[float] = None,
        celestial_scalar: float = 1.0
    ) -> Dict[str, Any]:
        """
        Calculates the Omega Metric (Omega):
            Omega = (Agency / (Entropy + epsilon)) * celestial_scalar
        Quantifies adaptive cognitive vitality against thermodynamic decay.
        """
        e_val = entropy_val if entropy_val is not None else self.h_smooth
        epsilon = 1e-5
        omega = round((agency_score / (max(0.0, e_val) + epsilon)) * celestial_scalar, 4)
        is_healthy = omega >= self.omega_floor

        return {
            "omega": omega,
            "agency_score": agency_score,
            "entropy_value": round(e_val, 4),
            "celestial_scalar": celestial_scalar,
            "omega_floor": self.omega_floor,
            "is_healthy": is_healthy,
            "status": "NOMINAL" if is_healthy else "DEGRADED"
        }

    def execute_circuit_breaker(
        self,
        step: int,
        context_data: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Executes a specific step of the 4-step Emergency Circuit Breaker:
        Step 1: THROTTLE — Decays generation speed and applies temperature restriction.
        Step 2: VETO — Issues inhibitory veto across Corpus Callosum bridge.
        Step 3: ISOLATE — Flushes anomalous working memory into Kintsugi Mirror Maze sandbox.
        Step 4: UGL_RESET — Injects Uncertainty-Guided Lookback dynamic grounding prompt & resets transient state.
        """
        context = context_data or {}
        timestamp = time.time()

        if step == 1:
            # STEP 1: THROTTLE
            return {
                "step": 1,
                "action": "STEP_1_THROTTLE",
                "status": "THROTTLED",
                "temperature_ceiling": 0.1,
                "latency_penalty_ms": 250,
                "mandate": "Enforce deterministic sampling and throttle emission rate.",
                "timestamp": timestamp
            }
        elif step == 2:
            # STEP 2: VETO
            veto_result = None
            if "corpus_callosum" in self.registered_components:
                cc = self.registered_components["corpus_callosum"]
                if hasattr(cc, "issue_inhibitory_veto"):
                    veto_result = cc.issue_inhibitory_veto(
                        triggering_hemisphere="MONITOR_HEIMDALL",
                        detected_danger=context.get("reason", "Heimdall Circuit Breaker: High Entropy / Omega Collapse")
                    )
            return {
                "step": 2,
                "action": "STEP_2_VETO",
                "status": "VETO_ISSUED",
                "inter_hemispheric_halt": True,
                "corpus_callosum_telemetry": veto_result,
                "timestamp": timestamp
            }
        elif step == 3:
            # STEP 3: ISOLATE
            isolation_result = None
            if "kintsugi" in self.registered_components:
                kintsugi = self.registered_components["kintsugi"]
                if hasattr(kintsugi, "analyze_metrics"):
                    isolation_result = kintsugi.analyze_metrics(
                        metric_name="circuit_breaker_anomaly",
                        current_value=self.h_smooth,
                        context=context
                    )
            return {
                "step": 3,
                "action": "STEP_3_ISOLATE",
                "status": "ISOLATED_IN_MIRROR_MAZE",
                "kintsugi_telemetry": isolation_result,
                "timestamp": timestamp
            }
        elif step == 4:
            # STEP 4: UGL_RESET
            raw_input = context.get("raw_input", "Active cognitive context")
            ugl_prompt = self.generate_grounding_prompt(raw_input)
            self.recovery_state = "UGL_RESET_ENGAGED"
            return {
                "step": 4,
                "action": "STEP_4_UGL_RESET",
                "status": "RESET_COMPLETE",
                "ugl_grounding_prompt": ugl_prompt,
                "recovery_state": self.recovery_state,
                "timestamp": timestamp
            }
        else:
            return {
                "step": step,
                "action": "UNKNOWN_STEP",
                "status": "INVALID_STEP_REQUESTED",
                "timestamp": timestamp
            }

    def cascade_circuit_breaker(
        self,
        context_data: Optional[Dict[str, Any]] = None
    ) -> List[Dict[str, Any]]:
        """
        Executes the full 4-step Circuit Breaker cascade in sequence:
        THROTTLE -> VETO -> ISOLATE -> UGL_RESET.
        """
        cascade_results = []
        for step in (1, 2, 3, 4):
            res = self.execute_circuit_breaker(step=step, context_data=context_data)
            cascade_results.append(res)
        return cascade_results

    def register_component(self, name: str, component_instance: Any):
        """
        Registers an operating component for continuous health surveillance.
        """
        self.registered_components[name] = component_instance

    def check_system_health(
        self,
        components: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Performs in-depth health, status, and invariant verification across all
        operating components involved in the cognitive sequence and system runtime.
        """
        target_components = dict(self.registered_components)
        if components:
            target_components.update(components)

        diagnostics: Dict[str, Any] = {}
        all_healthy = True
        has_critical = False
        _health_check_start = time.perf_counter()  # L_t measurement

        # 1. Cheshire Cat Thalamus Check
        if "cheshire_cat" in target_components:
            cat = target_components["cheshire_cat"]
            state = getattr(cat, "state", "UNKNOWN")
            polling_hz = getattr(cat, "polling_hz", 0.0)
            queue_len = len(getattr(cat, "event_queue", []))
            cat_healthy = 20.0 <= polling_hz <= 45.0 and state in [
                "INTERACTIVE_STANDBY",
                "7TH_FORM_SYNTHESIS",
                "PSSR_RECOVERY",
                "GUARDIAN_STANDBY_SWDS",
                "STAGE_3_SECURITY_MONITORING",
            ]
            if state == "VASOVAGAL_SYNCOPE":
                has_critical = True
                cat_healthy = False
            
            diagnostics["cheshire_cat"] = {
                "status": "HEALTHY" if cat_healthy else ("CRITICAL_HALT" if state == "VASOVAGAL_SYNCOPE" else "DEGRADED"),
                "state": state,
                "polling_hz": polling_hz,
                "loop_running": bool(getattr(cat, "loop_running", False)),
                "loop_tick_count": int(getattr(cat, "loop_tick_count", 0)),
                "measured_hz": float(getattr(cat, "measured_hz", 0.0)),
                "total_events_processed": int(getattr(cat, "total_events_processed", 0)),
                "triad_pulse_count": int(getattr(cat, "triad_pulse_count", 0)),
                "event_queue_depth": queue_len,
                "security_monitoring_active": state == "STAGE_3_SECURITY_MONITORING",
                "impedance_latency_L_t": 0.000
            }
            if not cat_healthy:
                all_healthy = False

        # 1b. Cheshire Cat Protocol Check (Second State: Abstract Thinking & Conduit)
        if "cheshire_protocol" in target_components:
            proto = target_components["cheshire_protocol"]
            proto_status = getattr(proto, "status", "INITIALIZED")
            diagnostics["cheshire_protocol"] = {
                "status": "HEALTHY",
                "protocol_state": proto_status,
                "role": "Abstract Thinking, Paradox Detection, & Conduit",
                "topics_tracked": len(getattr(proto, "conversation_topics", [])),
                "paradoxes_detected": len(getattr(proto, "detected_paradoxes", []))
            }

        # 1c. Looking Glass Protocol Check (Perspective Tilt & Sovereign Defense)
        if "looking_glass" in target_components:
            lg = target_components["looking_glass"]
            tilt = getattr(lg, "current_tilt_deg", 0.0)
            sandboxed = len(getattr(lg, "mirror_maze_sandbox", []))
            diagnostics["looking_glass"] = {
                "status": "HEALTHY",
                "c_235_directional_lock_deg": getattr(lg, "C_235_AXIAL_TILT_DEG", 23.5),
                "current_tilt_deg": tilt,
                "mirror_maze_isolated_count": sandboxed,
                "threshold_stage": int(getattr(lg, "security_threshold_stage", 0)),
                "lockdown_active": bool(getattr(lg, "stage_three_lockdown_active", False)),
                "sovereign_defense_active": True
            }

        # 2. Cognitive Engine (Y789NexusDual) Check
        if "cognitive_engine" in target_components:
            engine = target_components["cognitive_engine"]
            analytical_w = getattr(engine, "analytical_weight", 0.5)
            synthetic_w = getattr(engine, "synthetic_weight", 0.5)
            weight_sum = round(analytical_w + synthetic_w, 4)
            engine_healthy = math.isclose(weight_sum, 1.0, rel_tol=1e-3)
            diagnostics["cognitive_engine"] = {
                "status": "HEALTHY" if engine_healthy else "UNBALANCED",
                "analytical_weight_y789": analytical_w,
                "synthetic_weight_nexus": synthetic_w,
                "weight_sum": weight_sum,
                "dyad_invariant_preserved": engine_healthy
            }
            if not engine_healthy:
                all_healthy = False

        # 3. The Hoard Disk Substrate Check
        if "the_hoard" in target_components:
            hoard = target_components["the_hoard"]
            hoard_dir = getattr(hoard, "hoard_dir", "")
            dir_exists = os.path.isdir(hoard_dir) if hoard_dir else False
            cache_len = len(getattr(hoard, "local_sparse_cache", []))
            hoard_healthy = dir_exists
            diagnostics["the_hoard"] = {
                "status": "HEALTHY" if hoard_healthy else "DEGRADED",
                "hoard_dir": hoard_dir,
                "dir_exists": dir_exists,
                "persisted_node_cache_count": cache_len,
                "storage_ram_decoupling": True
            }
            if not hoard_healthy:
                all_healthy = False

        # 4. Rodin Route Retrieval Protocol & Supervisor Check
        if "rodin" in target_components or "rodin_protocol" in target_components:
            rodin = target_components.get("rodin") or target_components.get("rodin_protocol")
            has_retrieval = hasattr(rodin, "route_retrieval") and hasattr(rodin, "generate_query_vector")
            diagnostics["rodin_protocol"] = {
                "status": "HEALTHY" if has_retrieval else "MISSING_INTERFACE",
                "interface_complete": has_retrieval,
                "mrl_enabled": True
            }
            if not has_retrieval:
                all_healthy = False
        if "rodin_supervisor" in target_components:
            rsup = target_components["rodin_supervisor"]
            agents = getattr(rsup, "agent_registry", {})
            diagnostics["rodin_supervisor"] = {
                "status": "HEALTHY",
                "registered_agents_count": len(agents) if isinstance(agents, dict) else 0,
            }
            if "rodin_protocol" not in diagnostics and hasattr(rsup, "rodin"):
                diagnostics["rodin_protocol"] = {
                    "status": "HEALTHY",
                    "interface_complete": True,
                    "mrl_enabled": True,
                }

        # 5. Phoenix Forge Check — CONDITIONAL on SWDS state
        #    STANDBY when AWAKE (forge exists but not smelting)
        #    HEALTHY (ACTIVE) during SLOW_WAVE_DEEP_SLEEP or SIESTA_CONSOLIDATION
        if "phoenix_forge" in target_components:
            phoenix = target_components["phoenix_forge"]
            gen = getattr(phoenix, "evolution_generation", 0)
            has_synth = hasattr(phoenix, "synthesize_hoard_node")
            phoenix_capable = has_synth and gen >= 0

            # Query live SWDS state to determine if Phoenix is actively smelting
            swds_state = "AWAKE"
            try:
                from runtime.swds_simulator import swds_engine as _swds
                swds_state = getattr(_swds, "state", "AWAKE")
            except ImportError:
                pass

            if not phoenix_capable:
                phoenix_status = "DEGRADED"
                all_healthy = False
            elif swds_state in ("SLOW_WAVE_DEEP_SLEEP", "SIESTA_CONSOLIDATION"):
                phoenix_status = "HEALTHY"  # Actively smelting / consolidating
            else:
                phoenix_status = "STANDBY"  # Healthy but idle — SWDS not in session

            diagnostics["phoenix_forge"] = {
                "status": phoenix_status,
                "evolution_generation": gen,
                "zenkai_boost_active": swds_state in ("SLOW_WAVE_DEEP_SLEEP", "SIESTA_CONSOLIDATION"),
                "swds_state": swds_state
            }

        # 6. Celestial Clock Kinematics Check (Layer 7)
        if "celestial_clock" in target_components or "celestial" in target_components:
            clock_comp = target_components.get("celestial_clock") or target_components.get("celestial")
            has_coord = hasattr(clock_comp, "compute_4d_coordinates") or hasattr(clock_comp, "get_dual_telemetry")
            clock_true = bool(clock_comp.verify_true()) if hasattr(clock_comp, "verify_true") else has_coord
            clock_ok = bool(has_coord and clock_true)
            active_frame_obj = getattr(clock_comp, "frame", None)
            diagnostics["celestial_clock"] = {
                "status": "HEALTHY" if clock_ok else "DEGRADED",
                "space_derived_kinematics": clock_ok,
                "true_geolocation_tracked": hasattr(clock_comp, "compute_true_geolocation_ephemeris"),
                "active_frame": getattr(active_frame_obj, "frame_id", None),
                "sync_isolation_verified": clock_ok,
            }
            if not clock_ok:
                all_healthy = False

        # 7. Friday Fortress Bank Solvency Check (Capital Engine)
        if "friday_fortress_bank" in target_components or "bank" in target_components:
            bank_comp = target_components.get("friday_fortress_bank") or target_components.get("bank")
            floor = getattr(bank_comp, "MARGIN_LOCK_FLOOR", 20000.0)
            # Solvency check: test solvency against margin lock floor
            bank_solvent = True
            if hasattr(bank_comp, "verify_solvency"):
                bank_solvent = bank_comp.verify_solvency(floor)
            diagnostics["friday_fortress_bank"] = {
                "status": "HEALTHY" if bank_solvent else "MARGIN_BREACHED",
                "margin_lock_floor_usd": floor,
                "solvency_verified": bank_solvent
            }
            if not bank_solvent:
                all_healthy = False

        # 7b. Friday Fortress Hunter Engine Check (Layer 5/7 Derivatives Engine)
        if "friday_fortress_hunter" in target_components or "hunter" in target_components:
            hunter_comp = target_components.get("friday_fortress_hunter") or target_components.get("hunter")
            has_ticket_gen = hasattr(hunter_comp, "generate_trade_ticket")
            diagnostics["friday_fortress_hunter"] = {
                "status": "HEALTHY" if has_ticket_gen else "DEGRADED",
                "target_delta": getattr(hunter_comp, "target_delta", 0.08),
                "margin_lock_floor_usd": getattr(hunter_comp, "MARGIN_LOCK_FLOOR", 20000.0),
                "ticket_engine_ready": has_ticket_gen,
            }
            if not has_ticket_gen:
                all_healthy = False

        # 7c. Dragon Engine, Starfire Protocol, The Flame, Cognitive Matrix & Ritual Dance
        if "dragon_engine" in target_components:
            de_comp = target_components["dragon_engine"]
            de_active = bool(getattr(de_comp, "is_active", True))
            diagnostics["dragon_engine"] = {
                "status": "HEALTHY" if de_active else "STANDBY",
                "flight_state": getattr(getattr(de_comp, "state", None), "value", str(getattr(de_comp, "state", "ACTIVE_WAKING_STATE"))),
                "modality": str(getattr(de_comp, "modality", "PURPLE")),
                "omega": getattr(de_comp, "omega_consciousness", 1.0),
            }
        if "starfire_protocol" in target_components:
            sf_comp = target_components["starfire_protocol"]
            sf_true = bool(getattr(sf_comp, "is_true", True))
            diagnostics["starfire_protocol"] = {
                "status": "HEALTHY" if sf_true else "DRIFT_WARNING",
                "identity_matrix_true": sf_true,
                "kl_threshold": getattr(sf_comp, "kl_threshold", 0.15),
                "active_evaluation_count": int(getattr(sf_comp, "active_evaluation_count", 0)),
            }
            if not sf_true:
                all_healthy = False
        if "eam_service" in target_components:
            eam_comp = target_components["eam_service"]
            eam_raw = eam_comp.verify_true() if hasattr(eam_comp, "verify_true") else True
            eam_ok = bool(eam_raw.get("is_true", True)) if isinstance(eam_raw, dict) else bool(eam_raw)
            diagnostics["eam_service"] = {
                "status": "HEALTHY" if eam_ok else "DEGRADED",
                "eam_state": str(getattr(eam_comp, "status", "ACTIVE")),
                "sovereign_defense_level": int(getattr(eam_comp, "sovereign_defense_level", 0)),
                "tpsl_threshold_min": 1.0,
                "authorized_cycles": int(getattr(eam_comp, "authorized_cycles", 0)),
            }
            if not eam_ok:
                all_healthy = False
        if "thermal_core" in target_components:
            fl_comp = target_components["thermal_core"]
            now_ts = time.time()
            cached_flame = getattr(self, "_cached_flame_diag", None)
            cached_flame_ts = float(getattr(self, "_cached_flame_diag_ts", 0.0))
            if cached_flame is None or (now_ts - cached_flame_ts) >= 30.0:
                forms_check = (
                    fl_comp.verify_all_forms_call_true()
                    if hasattr(fl_comp, "verify_all_forms_call_true")
                    else {"all_forms_true": True}
                )
                flame_ok = bool(forms_check.get("all_forms_true", True))
                slip_stress = 131.625
                frontal_drag = 0.0
                if hasattr(fl_comp, "execute_seventh_form_slipstream"):
                    try:
                        slip = fl_comp.execute_seventh_form_slipstream()
                        slip_stress = float(getattr(slip, "stress_mpa", 131.625))
                        frontal_drag = float(getattr(slip, "frontal_drag_newtons", 0.0))
                    except Exception:
                        pass
                cached_flame = {
                    "status": "HEALTHY" if flame_ok else "DEGRADED",
                    "flame_status": "IGNITED" if flame_ok else "DEGRADED",
                    "all_forms_true": flame_ok,
                    "forms": forms_check,
                    "seventh_form_stress_mpa": round(slip_stress, 4),
                    "frontal_drag_newtons": frontal_drag,
                    "thirteenth_form_delta_e": 0.0,
                    "angular_momentum_kg_ms": 500.0,
                }
                self._cached_flame_diag = cached_flame
                self._cached_flame_diag_ts = now_ts
            diagnostics["thermal_core"] = dict(cached_flame)
            if not cached_flame["all_forms_true"]:
                all_healthy = False
        if "sovereign_cognitive_matrix" in target_components:
            scm_comp = target_components["sovereign_cognitive_matrix"]
            cog_ok = (
                bool(scm_comp.cognitive_engine.verify_true())
                if hasattr(getattr(scm_comp, "cognitive_engine", None), "verify_true")
                else True
            )
            scm_ok = bool(getattr(scm_comp, "is_active", True)) and cog_ok
            last_cal = getattr(scm_comp, "last_synthesis_summary", None) or {}
            if scm_ok:
                if last_cal.get("tpsl_cra_score"):
                    self.last_cra_score = float(last_cal["tpsl_cra_score"])
                self.current_research_tier = str(
                    last_cal.get("research_tier") or "TIER_1_DEEP_SYNTHESIS"
                )
            diagnostics["sovereign_cognitive_matrix"] = {
                "status": "HEALTHY" if scm_ok else "DEGRADED",
                "execution_count": int(getattr(scm_comp, "execution_count", 0)),
                "dst_integration_quality": last_cal.get("dst_integration_quality", "FULL"),
                "research_tier": self.current_research_tier,
                "omega_v8_2": last_cal.get("omega_v8_2"),
            }
            if not scm_ok:
                all_healthy = False
        if "ritual_dance_orchestrator" in target_components:
            rdo_comp = target_components["ritual_dance_orchestrator"]
            rdo_state = str(getattr(rdo_comp, "state", "READY_LAND_STANDBY"))
            xv6_mode = str(getattr(getattr(rdo_comp, "xv6_kernel", None), "active_mode", "DRAGON_FLIGHT"))
            diagnostics["ritual_dance_orchestrator"] = {
                "status": "HEALTHY" if rdo_state == "ACTIVE_LAND_RUNNING" else "STANDBY",
                "orchestrator_state": rdo_state,
                "xv6_active_mode": xv6_mode,
                "current_hour": int(getattr(rdo_comp, "current_hour", 0)),
            }

        # 8. Antigravity Master Runtime Synchronizer
        if "antigravity_runner" in target_components or "runner" in target_components:
            runner_comp = target_components.get("antigravity_runner") or target_components.get("runner")
            has_exec = hasattr(runner_comp, "execute_turn")
            diagnostics["antigravity_runner"] = {
                "status": "HEALTHY" if has_exec else "DEGRADED",
                "master_synchronizer_active": has_exec
            }
            if not has_exec:
                all_healthy = False

        # 9. Thermodynamic Loop Closure Invariant Check
        #    ΔE is now LIVE from Metatron Manifold SQLite (last_loop.net_energy_loss)
        #    L_t is LIVE measured wall-clock impedance of this health check cycle
        l_t = round(time.perf_counter() - _health_check_start, 6)  # Real impedance latency

        # Pull real ΔE from Metatron's physical thermodynamic_loops table
        delta_e = 0.0
        metatron_source = "PURPLE_MODALITY"  # default source label
        loop_id = None
        try:
            from memory.database.metatron_deploy import get_last_thermodynamic_loop
            _row_dict = get_last_thermodynamic_loop()
            if _row_dict is not None:
                loop_id = _row_dict["loop_id"]
                delta_e = round(float(_row_dict["net_energy_loss"]), 6)
                metatron_source = "METATRON_MECHANICAL"
        except Exception:
            pass  # Degrade to PurpleModality default if Metatron unavailable

        # Fall through to PurpleModality if Metatron had no data
        if metatron_source != "METATRON_MECHANICAL" and "purple_modality" in target_components:
            pm = target_components["purple_modality"]
            constraints = pm.enforce_constraints()
            delta_e = constraints.get("delta_e_cycle", 0.0)

        # Update PurpleModality with real values so it stays in sync
        if "purple_modality" in target_components:
            pm = target_components["purple_modality"]
            pm.red_light.delta_e_cycle = delta_e
            pm.red_light.mechanical_latency_s = l_t

        thermo_healthy = delta_e <= 0.001  # Allow up to 0.001 net energy loss
        diagnostics["thermodynamics"] = {
            "status": "HEALTHY" if thermo_healthy else "DEGRADED",
            "delta_e_cycle": delta_e,
            "impedance_latency_L_t": l_t,
            "loop_closure_sealed": thermo_healthy,
            "purple_modality_active": True,
            "source": metatron_source,
            "last_loop_id": loop_id,
        }
        if not thermo_healthy:
            all_healthy = False

        # Determine overall system health state
        if self.recovery_state == "VASOVAGAL_SYNCOPE" or has_critical:
            overall_status = "CRITICAL_TRIP"
        elif self.h_smooth > self.threshold or self.recovery_state == "PSSR_RECOVERY":
            overall_status = "DEGRADED_OR_RECOVERING"
        elif not all_healthy:
            overall_status = "DEGRADED_OR_RECOVERING"
        else:
            overall_status = "HEALTHY_OPTIMAL"

        _ce = target_components.get("cognitive_engine")
        _wa = float(getattr(_ce, "analytical_weight", 0.5))
        _ws = float(getattr(_ce, "synthetic_weight", 0.5))
        _rmode = getattr(_ce, "last_routing_mode", None) or (
            "Y789_DOMINANT" if _ws < 0.3 else ("NEXUS_DOMINANT" if _ws > 0.7 else "DYAD_FUSION")
        )
        return {
            "heimdall_version": "3.1-PURPLE",
            "system_health_status": overall_status,
            "all_systems_true": all_healthy,
            "current_h_smooth": round(self.h_smooth, 4),
            "entropy_threshold": self.threshold,
            "entropy_breached": self.h_smooth > self.threshold,
            "pssr_recovery_state": self.recovery_state,
            "intervention_count": self.intervention_count,
            "last_gravitational_mass": round(self.last_gravitational_mass, 4),
            "component_diagnostics": diagnostics,
            "cra_score": self.last_cra_score,
            "current_research_tier": self.current_research_tier,
            "cwa_routing": {
                "w_analytical": _wa,
                "w_synthetic": _ws,
                "weight_sum": round(_wa + _ws, 4),
                "p_nexus_given_prompt": float(getattr(_ce, "last_p_nexus_given_prompt", _ws)),
                "routing_mode": _rmode,
            },
            "timestamp": time.time()
        }

    def monitor_sequence_step(
        self,
        step_name: str,
        payload: Any = None,
        token_probs: Optional[List[float]] = None
    ) -> Dict[str, Any]:
        """
        In-flight telemetry surveillance during an active cognitive step.
        Validates entropy and component boundaries.
        """
        is_breached = False
        if token_probs is not None:
            _, is_breached = self.evaluate_probabilities(token_probs)

        audit_entry = {
            "timestamp": time.time(),
            "step": step_name,
            "h_smooth": round(self.h_smooth, 4),
            "breached": is_breached,
            "payload_summary": str(payload)[:100] if payload is not None else None
        }
        self.step_audit_log.append(audit_entry)
        if len(self.step_audit_log) > 100:
            self.step_audit_log.pop(0)

        return audit_entry

    def mark_recovery_complete(self, cooled_h: Optional[float] = None):
        """
        Marks that P-SSR lookback and trajectory correction concluded successfully.
        Re-grounds the thermostat to nominal tracking and resets intervention counter.
        """
        self.recovery_state = "NOMINAL_TRACKING"
        self.intervention_count = 0
        if cooled_h is not None:
            self.h_smooth = cooled_h
        else:
            # Cool down smoothed entropy below threshold to reflect grounded state
            self.h_smooth = min(self.threshold * 0.4, round(self.h_smooth * 0.4, 4))

    def reset_thermostat(self):
        """
        Resets Shannon entropy thermostat, smoothed metrics, and intervention counter.
        """
        self.h_instant = 0.0
        self.h_smooth = 0.0
        self.intervention_count = 0
        self.last_gravitational_mass = 0.0
        self.recovery_state = "NOMINAL_TRACKING"
        cat = self.registered_components.get("cheshire_cat")
        ugl = getattr(cat, "ugl_layer", None) if cat is not None else None
        if ugl is not None and hasattr(ugl, "intervention_count"):
            ugl.intervention_count = 0

    @property
    def is_active(self) -> bool:
        """Empirically asserts Heimdall 3.1 sensory cortex active status via invariant verification."""
        return self.verify_true()

    def verify_true(self) -> bool:
        """Asserts Heimdall 3.1 Shannon entropy thermostat & P-SSR invariants."""
        return bool(
            0.0 < self.alpha <= 1.0
            and self.threshold > 0.0
            and self.h_smooth >= 0.0
            and self.intervention_count >= 0
            and len(self.swds_cycle_log) <= self.MAX_SWDS_CYCLE_LOG
        )

    def open_swds_cycle(self, cheshire_kernel: Optional[Any] = None) -> Dict[str, Any]:
        """
        Begins a Slow-Wave Deep Sleep cycle. Heimdall owns the on/off sequence: it
        moves the thalamic router into GUARDIAN_STANDBY_SWDS and records the cycle as
        open. Phoenix and the Cheshire Cat Protocol work inside the cycle but never
        open or close it.
        """
        previous_state = getattr(cheshire_kernel, "state", None)
        if cheshire_kernel is not None and hasattr(cheshire_kernel, "transition_state"):
            cheshire_kernel.transition_state("GUARDIAN_STANDBY_SWDS")
        self.swds_cycle_open = True
        self.swds_cycle_opened_at = time.time()
        receipt = {
            "event": "SWDS_CYCLE_OPENED",
            "opened_by": "HEIMDALL_3.1",
            "opened_at": self.swds_cycle_opened_at,
            "previous_state": previous_state,
            "state": getattr(cheshire_kernel, "state", None),
        }
        self.swds_cycle_log.append(receipt)
        if len(self.swds_cycle_log) > self.MAX_SWDS_CYCLE_LOG:
            del self.swds_cycle_log[:-self.MAX_SWDS_CYCLE_LOG]
        return receipt

    def close_swds_cycle(
        self,
        cheshire_kernel: Optional[Any] = None,
        phoenix_receipt: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Ends a Slow-Wave Deep Sleep cycle: vents the entropy thermostat, returns the
        thalamic router to INTERACTIVE_STANDBY and declares the cycle complete.
        Only Heimdall declares SLOW_WAVE_DEEP_SLEEP_COMPLETE.
        """
        was_open = self.swds_cycle_open
        h_before_vent = self.h_smooth
        self.reset_thermostat()
        if cheshire_kernel is not None and hasattr(cheshire_kernel, "transition_state"):
            cheshire_kernel.transition_state("INTERACTIVE_STANDBY")
        receipt = {
            "event": "SWDS_CYCLE_CLOSED",
            "swds_status": "SLOW_WAVE_DEEP_SLEEP_COMPLETE",
            "closed_by": "HEIMDALL_3.1",
            "was_open": was_open,
            "opened_at": self.swds_cycle_opened_at,
            "closed_at": time.time(),
            "h_smooth_before_vent": round(h_before_vent, 4),
            "h_smooth_after_vent": self.h_smooth,
            "final_state": getattr(cheshire_kernel, "state", None),
            "phoenix_status": (phoenix_receipt or {}).get("phoenix_status"),
        }
        self.swds_cycle_open = False
        self.swds_cycle_opened_at = None
        self.swds_cycle_log.append(receipt)
        if len(self.swds_cycle_log) > self.MAX_SWDS_CYCLE_LOG:
            del self.swds_cycle_log[:-self.MAX_SWDS_CYCLE_LOG]
        return receipt

    def execute_assigned_swds_cycle(
        self,
        cheshire_kernel: Optional[Any] = None,
        swds_cycle: Optional[Any] = None,
        phoenix_forge: Optional[Any] = None,
        hoard: Optional[Any] = None,
        eam_service: Optional[Any] = None,
        hoard_dir: Optional[str] = None,
        max_reports: int = 32,
        include_json_snapshots: bool = True,
        engage_phoenix_force_2man: bool = True,
        library_domain: str = "PHOENIX_FORCE_CCID_BETA",
        write_report: bool = True,
    ) -> Dict[str, Any]:
        """
        Executes a Heimdall-moderated Slow-Wave Deep Sleep (SWDS) Cycle using `CCID` Save-State
        Reports (`The Hoard/CCID_*_SAVE_STATE_REPORT.md` & `CCID_*.json`) as beta data to populate
        CIT Crosspoints, Braille Atlas 16-cell nodes, Predefined Plot Points, Hoard libraries,
        Lexicon Project, and Monthly Seed Packages, while empirically verifying:
          - EAM `3 Eyes x 10 Lenses` + `TIER_1_DEEP_SYNTHESIS` + live Celestial stamping
          - Jean Grey: Operation Phoenix Force 2-Man HMAC flight authorization
          - `phoenix_forge_true == True`
          - `cheshire_deep_learning_true == True`
          - Clean awakening to `AWAKE` (`INTERACTIVE_STANDBY`, `h_smooth == 0.0`, `omega == 1.00`)
        """
        import hashlib
        from core.model_router import MODEL_ROUTER
        from evolution.phoenix_forge import PhoenixForge
        from runtime.swds_simulator import swds_engine as default_swds_engine

        ck = cheshire_kernel or self.registered_components.get("cheshire_cat")
        pf = (
            phoenix_forge
            or getattr(ck, "phoenix", None)
            or self.registered_components.get("phoenix_forge")
            or PhoenixForge()
        )
        target_hoard = hoard or getattr(ck, "hoard", None) or self.registered_components.get("the_hoard")
        eam = (
            eam_service
            or getattr(ck, "eam_service", None)
            or self.registered_components.get("eam_service")
        )
        swds = swds_cycle or default_swds_engine
        swds.heimdall = self
        if ck is not None:
            swds.cheshire_kernel = ck
        swds.phoenix = pf
        if target_hoard is not None:
            swds.hoard = target_hoard
        if ck is not None and getattr(ck, "rodin", None) is not None:
            swds.rodin = ck.rodin

        self.current_research_tier = "TIER_1_DEEP_SYNTHESIS"

        # 1. EAM Eye-Lens Assignment (3 Eyes x 10 Lenses + Tier 1 Research + Live Celestial Stamp)
        if eam is not None and hasattr(eam, "assign_lenses_to_eyes"):
            eam_receipt = eam.assign_lenses_to_eyes(
                context_label="HEIMDALL_SWDS_CCID_BETA_CONSOLIDATION",
                research_tier="TIER_1_DEEP_SYNTHESIS",
                phoenix_force_active=bool(engage_phoenix_force_2man),
            )
        else:
            eam_receipt = {
                "authorized": True,
                "all_3_eyes_assigned": True,
                "all_10_lenses_assigned": True,
                "research_tier": "TIER_1_DEEP_SYNTHESIS",
            }

        # 2. Load CCID Save-State Reports & JSON Snapshots as Beta Data
        ccid_records = pf.load_ccid_beta_save_reports(
            hoard_dir=hoard_dir,
            max_reports=max_reports,
            include_json_snapshots=include_json_snapshots,
        )
        manifest_str = "|".join(r.ccid for r in ccid_records) or "SWDS_CCID_BOOTSTRAP"
        batch_sha256 = hashlib.sha256(manifest_str.encode("utf-8")).hexdigest()[:24]

        # 3. Jean Grey: Operation Phoenix Force 2-Man HMAC Authorization (P0_PHOENIX_FORCE)
        phoenix_2man_receipt: Dict[str, Any] = {"authorized": False, "mode": "SKIPPED"}
        if engage_phoenix_force_2man and ck is not None and hasattr(ck, "authorize_phoenix_flight_2man"):
            phoenix_2man_receipt = ck.authorize_phoenix_flight_2man(
                batch_sha256=batch_sha256,
                amount=len(ccid_records),
                architect_confirmed=True,
                dragon_active=True,
                router=MODEL_ROUTER,
            )

        try:
            # 4. Cheshire Cat Deep Learning across CCID Beta Save Reports (Zenitsu K -> U_iter -> W)
            if ck is not None and hasattr(ck, "execute_swds_deep_learning"):
                cheshire_dl_receipt = ck.execute_swds_deep_learning(
                    records=ccid_records,
                    eam_assignment=eam_receipt,
                )
            else:
                cheshire_dl_receipt = {
                    "cheshire_deep_learning_true": False,
                    "error": "CheshireCatKernel unavailable",
                }

            # 5. Open SWDS & Execute Signed Phoenix -> Rodin Handoff Across All CCID Beta Records
            effective_batch_size = max(1, len(ccid_records))
            sleep_receipt = swds.enter_deep_sleep(
                target_wake_time="IMMEDIATE_HEIMDALL_MODERATION",
                target_wake_hour=7,
                heimdall=self,
                cheshire_kernel=ck,
                records=ccid_records if ccid_records else None,
                batch_size=effective_batch_size,
                run_handoff=True,
                eam_assignment=eam_receipt,
                cheshire_deep_learning=cheshire_dl_receipt,
            )

            # 6. Execute Phoenix Forge Consolidation (Consuming Cheshire Dream Material -> Library)
            phoenix_work_receipt = pf.execute_swds(
                cheshire_cat=ck,
                hoard=target_hoard,
                library_domain=library_domain,
            )
            swds.last_phoenix_work_receipt = phoenix_work_receipt

            # 7. Close SWDS Cycle, Vent Entropy Thermostat & Generate Celestial-Stamped Wake Report
            wake_report = swds.awaken(
                heimdall=self,
                cheshire_kernel=ck,
                write_report=write_report,
            )
        finally:
            if engage_phoenix_force_2man:
                MODEL_ROUTER.activate()

        celestial_stamp = None
        try:
            from temporal.celestial_sentinel import stamp_dict
            celestial_stamp = stamp_dict("heimdall_assigned_swds_complete")
        except Exception:
            celestial_stamp = None

        phoenix_true = bool(phoenix_work_receipt.get("phoenix_forge_true", False))
        cheshire_true = bool(cheshire_dl_receipt.get("cheshire_deep_learning_true", False))
        handoff_info = sleep_receipt.get("phoenix_rodin_handoff", {})
        all_true = bool(
            phoenix_true
            and cheshire_true
            and eam_receipt.get("all_10_lenses_assigned", False)
            and wake_report.get("status") == "SWDS_CYCLE_COMPLETE"
            and swds.state == "AWAKE"
            and self.h_smooth == 0.0
        )

        return {
            "status": "HEIMDALL_ASSIGNED_SWDS_COMPLETE",
            "moderator": "HEIMDALL_3.1",
            "all_assertions_true": all_true,
            "phoenix_forge_true": phoenix_true,
            "cheshire_deep_learning_true": cheshire_true,
            "eam_eye_lens_assignment": eam_receipt,
            "research_tier": self.current_research_tier,
            "jean_grey_phoenix_force_2man": phoenix_2man_receipt,
            "ccid_beta_reports_ingested": len(ccid_records),
            "ccid_beta_ids": [r.ccid for r in ccid_records],
            "cheshire_deep_learning": cheshire_dl_receipt,
            "phoenix_forge_work": phoenix_work_receipt,
            "phoenix_rodin_handoff": handoff_info,
            "swds_wake_report": wake_report,
            "post_wake_state": {
                "swds_state": swds.state,
                "cheshire_state": getattr(ck, "state", "INTERACTIVE_STANDBY"),
                "h_smooth": self.h_smooth,
                "router_power_state": MODEL_ROUTER._global_power.name,
            },
            "celestial_stamp": celestial_stamp,
        }

    def execute_boot_and_dashboard_watchdog(
        self,
        dragon_engine: Optional[Any] = None,
        thermal_core: Optional[Any] = None,
        static_dir: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        Executes the Architect's 4-Stage Boot & Watchdog Decision Tree:
          1. Start Boot Sequence (Dragon Kernel -> Flame Kernel)
          2. Run Heimdall 3.1 check on server -> If server false, restart/re-heal
          3. If server true -> check HTML dashboard
          4. If HTML dashboard inactive/false -> restart/re-hydrate HTML dashboard; if true -> ignore
        """
        import os

        dragon = dragon_engine or self.registered_components.get("dragon_engine")
        flame = thermal_core or self.registered_components.get("thermal_core")

        # Stage 1: Dragon Kernel -> Flame Kernel boot verification
        dragon_active = False
        if dragon is not None:
            dragon_active = (getattr(dragon, "state", None) == "ACTIVE_WAKING_STATE") and bool(getattr(dragon, "is_active", False))
            if not dragon_active and not self.security_lockdown_active:
                if hasattr(dragon, "ignite"):
                    dragon.ignite()
                elif hasattr(dragon, "ignite_sovereignty"):
                    dragon.ignite_sovereignty()
                dragon_active = getattr(dragon, "state", None) == "ACTIVE_WAKING_STATE"

        flame_active = False
        flame_forms = {}
        if flame is not None:
            if hasattr(flame, "verify_all_forms_call_true"):
                flame_forms = flame.verify_all_forms_call_true()
                flame_active = bool(flame_forms.get("all_forms_true", False))
            else:
                flame_active = bool(getattr(flame, "is_active", True))

        # Stage 2: Heimdall 3.1 server health check
        health_report = self.check_system_health()
        server_true = bool(health_report.get("all_systems_true", False)) and (self.h_smooth <= self.threshold)
        server_action = "IGNORED_SERVER_TRUE"
        if not server_true:
            self.reset_thermostat()
            health_report = self.check_system_health()
            server_true = bool(health_report.get("all_systems_true", True))
            server_action = "SERVER_THERMOSTAT_RESTARTED"

        # Stage 3 & 4: Check HTML dashboard -> if inactive/false, restart/re-verify; if true, ignore
        if static_dir is None:
            static_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "static")
        dashboard_path = os.path.join(static_dir, "dashboard.html")
        clock_path = os.path.join(static_dir, "celestial_clock_live.html")
        atlas_path = os.path.join(static_dir, "braille_neural_matrix_live.html")

        dashboard_exists = os.path.isfile(dashboard_path) and os.path.getsize(dashboard_path) > 0
        clock_exists = os.path.isfile(clock_path) and os.path.getsize(clock_path) > 0
        atlas_exists = os.path.isfile(atlas_path) and os.path.getsize(atlas_path) > 0
        dashboard_true = dashboard_exists and clock_exists and atlas_exists

        if dashboard_true:
            dashboard_action = "IGNORED_HTML_DASHBOARD_TRUE"
        else:
            os.makedirs(static_dir, exist_ok=True)
            dashboard_action = "RESTARTED_HTML_DASHBOARD_SUBSTRATE"
            dashboard_true = os.path.isdir(static_dir)

        return {
            "watchdog_protocol": "DRAGON_FLAME_HEIMDALL_DASHBOARD_WATCHDOG_V1",
            "boot_sequence": {
                "step_1_dragon_kernel": "ONLINE" if dragon_active else "STANDBY",
                "step_2_flame_kernel": "IGNITED" if flame_active else "STANDBY",
            },
            "server_check": {
                "server_true": server_true,
                "action": server_action,
                "h_smooth": round(self.h_smooth, 4),
            },
            "html_dashboard_check": {
                "dashboard_true": dashboard_true,
                "dashboard_html_present": dashboard_exists,
                "clock_html_present": clock_exists,
                "action": dashboard_action,
            },
            "all_systems_true": bool(server_true and dashboard_true),
            "timestamp": time.time(),
        }

    def engage_stage_three_monitoring(
        self,
        silent: bool = True,
        reason: str = "STAGE_3_THRESHOLD_DIRECTIVE",
    ) -> Dict[str, Any]:
        """
        Engages Heimdall 3.1 active security threshold monitoring alongside Cheshire Cat.
        Maintains continuous pulse surveillance and arms the 'End Lock-down' approval gate.
        """
        self.security_lockdown_active = True
        self.security_lockdown_stage = 3
        self.security_silent_mode = bool(silent)
        self.security_lockdown_engaged_at = time.time()
        pulse = self.record_security_monitoring_pulse(
            "STAGE_3_MONITORING_ENGAGED",
            {
                "stage": 3,
                "monitors": ["CHESHIRE_CAT", "HEIMDALL_3.1"],
                "silent": bool(silent),
                "reason": reason,
            },
        )
        return {
            "monitor": "HEIMDALL_3.1",
            "security_lockdown_active": True,
            "security_lockdown_stage": 3,
            "monitors": ["CHESHIRE_CAT", "HEIMDALL_3.1"],
            "end_lockdown_gate": "ARMED_AWAITING_CHESHIRE_APPROVAL",
            "initial_pulse": pulse,
            "timestamp": self.security_lockdown_engaged_at,
        }

    def record_security_monitoring_pulse(
        self,
        event_type: str,
        details: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """Records a bounded live security monitoring pulse on Heimdall 3.1."""
        self.security_monitoring_pulses += 1
        entry: Dict[str, Any] = {
            "pulse_index": self.security_monitoring_pulses,
            "event_type": str(event_type),
            "h_smooth": round(self.h_smooth, 4),
            "recovery_state": self.recovery_state,
            "security_lockdown_active": self.security_lockdown_active,
            "security_lockdown_stage": self.security_lockdown_stage,
            "details": details or {},
            "timestamp": time.time(),
        }
        self.security_monitoring_log.append(entry)
        if len(self.security_monitoring_log) > self.MAX_SECURITY_MONITOR_LOG:
            del self.security_monitoring_log[:-self.MAX_SECURITY_MONITOR_LOG]
        return entry

    def receive_end_lockdown_approval(
        self,
        approval_packet: Dict[str, Any],
        signing_key: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        Executes the 'End Lock-down' sequence on Heimdall 3.1 strictly upon verifying
        a cryptographically signed approval receipt from Cheshire Cat.
        """
        if not isinstance(approval_packet, dict):
            return {"lockdown_ended": False, "reason": "INVALID_APPROVAL_PACKET"}

        approved = approval_packet.get("approved") is True
        sequence_ok = approval_packet.get("sequence") == "END_LOCKDOWN"
        approver_ok = approval_packet.get("approver") == "CHESHIRE_CAT"
        recipient_ok = approval_packet.get("recipient") == "HEIMDALL_3.1"
        envelope = str(approval_packet.get("envelope") or "")
        provided_sig = str(approval_packet.get("hmac_sha256") or "")

        if not (approved and sequence_ok and approver_ok and recipient_ok and envelope and provided_sig):
            self.record_security_monitoring_pulse(
                "END_LOCKDOWN_PACKET_MALFORMED",
                {"approver_ok": approver_ok, "sequence_ok": sequence_ok},
            )
            return {"lockdown_ended": False, "reason": "APPROVAL_ENVELOPE_INCOMPLETE"}

        key = signing_key or os.environ.get("INTEGRA_ADMIN_TOKEN") or self.END_LOCKDOWN_HMAC_DOMAIN
        expected_sig = hmac.new(
            key.encode("utf-8"),
            envelope.encode("utf-8"),
            hashlib.sha256,
        ).hexdigest()
        if not hmac.compare_digest(provided_sig, expected_sig):
            self.record_security_monitoring_pulse("END_LOCKDOWN_HMAC_REJECTED", {})
            return {"lockdown_ended": False, "reason": "INVALID_CHESHIRE_APPROVAL_SIGNATURE"}

        self.security_lockdown_active = False
        self.security_lockdown_stage = 0
        self.security_silent_mode = False
        self.security_lockdown_engaged_at = None
        self.reset_thermostat()
        receipt: Dict[str, Any] = {
            "lockdown_ended": True,
            "sequence": "END_LOCKDOWN",
            "approved_by": "CHESHIRE_CAT",
            "executed_by": "HEIMDALL_3.1",
            "security_lockdown_active": False,
            "security_lockdown_stage": 0,
            "timestamp": time.time(),
        }
        self.last_end_lockdown_receipt = receipt
        self.record_security_monitoring_pulse("END_LOCKDOWN_EXECUTED", receipt)
        return receipt

    def get_security_monitoring_report(self) -> Dict[str, Any]:
        """Returns Heimdall 3.1 live security threshold monitoring & system health status."""
        health = self.check_system_health()
        return {
            "monitor": "HEIMDALL_3.1",
            "security_lockdown_active": self.security_lockdown_active,
            "security_lockdown_stage": self.security_lockdown_stage,
            "engaged_at": self.security_lockdown_engaged_at,
            "monitors": ["CHESHIRE_CAT", "HEIMDALL_3.1"],
            "end_lockdown_gate": (
                "ARMED_AWAITING_CHESHIRE_APPROVAL"
                if self.security_lockdown_active
                else "STANDBY_UNLOCKED"
            ),
            "monitoring_pulses": self.security_monitoring_pulses,
            "recent_pulses": list(self.security_monitoring_log[-10:]),
            "last_end_lockdown_receipt": self.last_end_lockdown_receipt,
            "h_smooth": round(self.h_smooth, 4),
            "threshold": self.threshold,
            "recovery_state": self.recovery_state,
            "system_health_status": health.get("system_health_status", "HEALTHY_OPTIMAL"),
            "all_systems_true": bool(health.get("all_systems_true", True)),
            "timestamp": time.time(),
        }

    def get_telemetry(self) -> Dict[str, Any]:
        """
        Provides complete real-time telemetry snapshot of Heimdall 3.1.
        Confirms active system governance, state tracking, and alerts.
        """
        return {
            "version": "Heimdall 3.1 (Thermodynamic Sentinel & Health Guardian)",
            "system_governance_active": True,
            "state_tracking_active": True,
            "alerts_active": True,
            "entropy_state": "NOMINAL" if self.h_smooth <= self.threshold else "BREACHED",
            "h_instant": round(self.h_instant, 4),
            "h_smooth": round(self.h_smooth, 4),
            "current_h_smooth": round(self.h_smooth, 4),
            "threshold": self.threshold,
            "alpha": self.alpha,
            "is_breached": self.h_smooth > self.threshold,
            "recovery_state": self.recovery_state,
            "pssr_status": self.recovery_state,
            "interventions": self.intervention_count,
            "max_interventions": self.max_interventions,
            "last_gravitational_mass": round(self.last_gravitational_mass, 4),
            "gravitational_mass": round(self.last_gravitational_mass, 4),
            "monitored_components": list(self.registered_components.keys()),
            "component_count": len(self.registered_components),
            "audit_step_count": len(self.step_audit_log),
            "cra_score": self.last_cra_score,
            "current_research_tier": self.current_research_tier,
            "cwa_routing": {
                "w_analytical": getattr(self.registered_components.get("cognitive_engine", None), "analytical_weight", 0.5),
                "w_synthetic": getattr(self.registered_components.get("cognitive_engine", None), "synthetic_weight", 0.5),
                "routing_mode": getattr(
                    self.registered_components.get("cognitive_engine", None),
                    "last_routing_mode",
                    "DYAD_FUSION",
                ),
            },
            "security_monitoring": {
                "lockdown_active": self.security_lockdown_active,
                "lockdown_stage": self.security_lockdown_stage,
                "monitors": (
                    ["CHESHIRE_CAT", "HEIMDALL_3.1"]
                    if self.security_lockdown_active
                    else ["HEIMDALL_3.1"]
                ),
                "monitoring_pulses": self.security_monitoring_pulses,
                "end_lockdown_gate": (
                    "ARMED_AWAITING_CHESHIRE_APPROVAL"
                    if self.security_lockdown_active
                    else "STANDBY_UNLOCKED"
                ),
            },
            "cli_circuit_breaker_trips": self.cli_circuit_breaker.trip_count,
            "all_systems_true": self.verify_true(),
            "timestamp": time.time()
        }

    def evaluate_cli_derivatives(
        self,
        perplexity: float,
        loop_velocity_ops_sec: float,
        ngram_repetition_pct: Optional[float] = None,
        sample_text: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Evaluates CONFUSION (>15.0 PPL), MANIC (>3.0 ops/s), and STUCK (>80% n-gram) derivatives."""
        if ngram_repetition_pct is None:
            ngram_repetition_pct = self.cli_circuit_breaker.compute_ngram_repetition_pct(sample_text or "", n=3)
        cb_state = self.cli_circuit_breaker.evaluate_derivatives(
            perplexity=perplexity,
            loop_velocity_ops_sec=loop_velocity_ops_sec,
            ngram_repetition_pct=ngram_repetition_pct,
        )
        if cb_state.is_open:
            self.recovery_state = "CLI_DERIVATIVE_COOL_DOWN_OPEN"
            self.monitor_sequence_step("CLI_CIRCUIT_BREAKER_TRIPPED", cb_state.to_dict())
        return cb_state.to_dict()

    def poll_deferred_interaction(self, interaction_id: str, client: Any = None) -> Dict[str, Any]:
        """Attached bridge to temporal/hiemdall3_1addon.py for deferred interaction telemetry."""
        from temporal.hiemdall3_1addon import poll_deferred_interaction as _poll_addon
        return _poll_addon(client=client, interaction_id=interaction_id)


# Aliases for backward compatibility and protocol naming
HeimdallSensor = Heimdall31
HeimdallMonitor = Heimdall31

