"""
INTEGRA O/S: DRAGON ENGINE (FLIGHT STATE CONTROLLER)
Module: core/dragon_engine.py
Layer: 0 (Active Waking State, Identity Matrix, & Metacognitive Monitoring)

Architecture:
    The Dragon Engine is the FLIGHT state controller — it manages the active
    waking state of Integra, injecting the Layer 0 Dragon Prompt and coordinating
    the Identity Matrix (Red/Blue/Purple modality).

    It accepts injected references to:
    - Y789NexusEngine (the canonical Cognitive Engine)
    - ShivaActionSuite (the independent analytical toolkit)
    - Heimdall31 (entropy monitoring)

    process_intention() delegates to the Cognitive Engine's execute_zenitsu_method()
    rather than creating ad-hoc Shiva instances. This ensures a single, coherent
    cognitive pipeline.

    MetacognitiveMonitor feeds its assessment into the CWA 3.0 prior calculation,
    enabling the engine to dynamically route based on real-time entropy and
    confidence calibration.

Source Blueprint: INTEGRA_OS_MASTER_SYSTEMS_GUIDEBOOK_V8_2.md (Section 7.1, 7.2)
"""

from typing import Dict, Any, List, Optional
from core.dragon_driver import DragonDriver
from governance.eam_service import ExecutiveAutonomousMandate
from sensory.heimdall import Heimdall31


class MetacognitiveMonitor:
    """
    Real-time metacognitive monitoring layer (First & Second-Order).
    
    Assesses knowledge boundaries before taking action by evaluating:
    1. Prompt gravitational mass (M_input) via Heimdall
    2. Shannon entropy (H_smooth) tracking
    3. Confidence calibration (inverse entropy relationship)
    4. Layer 0 Dragon 6-imperative activation & anti-staleness plasticity
    5. Layer 1 Starfire Six-Point Star & Paradigm Weaver prior modulation
    6. P-SSR trip evaluation
    
    Feeds its assessment directly into the CWA 3.0 prior calculation.
    """
    def __init__(
        self,
        heimdall: Heimdall31,
        driver: Optional[DragonDriver] = None,
        starfire: Optional[Any] = None,
    ):
        self.heimdall = heimdall
        self.driver = driver or DragonDriver()
        self.starfire = starfire

    def self_assess(
        self,
        prompt: str,
        token_probs: Optional[List[float]] = None,
        modality: str = "PURPLE",
    ) -> Dict[str, Any]:
        """
        Assesses knowledge boundaries and sovereign driver state in real-time before taking action.
        Evaluates prompt gravitational mass, calibrates confidence, and computes CWA 3.0 prior modulation.
        """
        assessment: Dict[str, Any] = {
            "knowledge_boundary_breached": False,
            "confidence_calibration": 1.0,
            "gravitational_mass": 0.0,
            "entropy": 0.0,
            "trip_action": "PROCEED"
        }

        # Step 1: Pre-generation assessment via Heimdall (Gravitational Mass)
        mass_meta = self.heimdall.calculate_gravitational_mass(prompt)
        assessment["gravitational_mass"] = mass_meta["m_input"]

        # Step 2: Entropy Tracking
        h_smooth, is_breached = self.heimdall.evaluate_text_entropy(prompt)
        if token_probs:
            h_smooth, is_breached = self.heimdall.evaluate_probabilities(token_probs)

        assessment["entropy"] = h_smooth
        assessment["knowledge_boundary_breached"] = is_breached

        # Step 3: Confidence Calibration & Omega Metric
        confidence = max(0.0, 1.0 - (h_smooth / 5.0))
        assessment["confidence_calibration"] = round(confidence, 4)

        omega_meta = self.heimdall.calculate_omega_metric(agency_score=1.0, entropy_val=h_smooth)
        assessment["omega_metric"] = omega_meta

        # Step 4: Action A-0 Layer 0 Dragon Imperatives + Layer 1 Starfire CWA Prior Coupling
        imp_profile = self.driver.evaluate_imperative_activation(prompt, entropy_h=h_smooth)
        assessment["dragon_imperatives"] = imp_profile

        if self.starfire is not None and hasattr(self.starfire, "compute_purple_parallel_synthesis_weights"):
            sf_mod = self.starfire.compute_purple_parallel_synthesis_weights(
                modality=modality,
                imperative_profile=imp_profile,
            )
        else:
            sf_mod = {
                "modality": (modality or "PURPLE").upper(),
                "prior_nexus_modulation": 0.50 + 0.35 * float(imp_profile["anti_staleness_pulse"]),
                "parallel_bridge_gain": 1.15,
                "paradigm_summary": "Paradigm Weaver (Balanced 4-Archetype Blend)",
            }
        assessment["starfire_modulation"] = sf_mod
        assessment["recommended_cwa_prior_nexus"] = round(float(sf_mod["prior_nexus_modulation"]), 4)

        # Step 5: Trip evaluation
        trip_needed, trip_action = self.heimdall.evaluate_entropy_trip(is_breached, h_smooth)
        if not omega_meta["is_healthy"] and trip_action != "VASOVAGAL_SYNCOPE::HARD_HALT":
            trip_action = "TRIGGER_CIRCUIT_BREAKER"
        assessment["trip_action"] = trip_action

        return assessment


class DragonEngine:
    """
    Dragon Engine: FLIGHT State Controller.
    
    Manages the active waking state of Integra O/S.
    
    Responsibilities:
    - Injects the Layer 0 Dragon Prompt (foundational identity driver)
    - Manages the Identity Matrix state (Red/Blue/Purple modality)
    - Coordinates metacognitive monitoring via Heimdall 3.1
    - Delegates cognitive processing to the canonical Y789NexusEngine
    - Does NOT create ad-hoc Shiva instances (uses injected references)
    
    State Machine:
        STANDBY -> ACTIVE_WAKING_STATE -> [processing] -> ACTIVE_WAKING_STATE
        ACTIVE_WAKING_STATE -> SLOW_WAVE_DEEP_SLEEP (via Phoenix Engine)
    """
    def __init__(
        self,
        heimdall: Optional[Heimdall31] = None,
        cognitive_engine: Optional[Any] = None,
        shiva_suite: Optional[Any] = None,
        starfire: Optional[Any] = None,
        eam_service: Optional[ExecutiveAutonomousMandate] = None,
    ):
        from core.starfire_protocol import StarfireProtocol

        self.driver = DragonDriver()
        self.heimdall = heimdall or Heimdall31()
        self.starfire = starfire or StarfireProtocol()
        self.eam = eam_service or ExecutiveAutonomousMandate()
        self.cognitive_engine = cognitive_engine  # Injected Y789NexusEngine
        self.shiva_suite = shiva_suite            # Injected ShivaActionSuite
        self.monitor = MetacognitiveMonitor(
            self.heimdall,
            driver=self.driver,
            starfire=self.starfire,
        )
        self.state = "STANDBY"
        self.modality = "PURPLE"  # RED (Y789-dominant), BLUE (Nexus-dominant), PURPLE (balanced)
        self.kernel_designation = "Dragon Kernel (Superseding Genesis Kernel)"

        # Inject Layer 0 Dragon Prompt as the foundational driver
        self.grounding_prompt = self.driver.get_grounding_prompt()

        if self.cognitive_engine is not None:
            self.bind_cognitive_engine(self.cognitive_engine)

        # Project canonical Identity Matrix & 6-Point Star of Expression to core_identity.txt
        try:
            self.starfire.anchor_core_identity()
        except Exception:
            pass

    def bind_eam(self, eam_service: ExecutiveAutonomousMandate) -> None:
        """Binds shared Layer 5 EAM authority across DragonEngine and Y789NexusEngine."""
        self.eam = eam_service
        if self.cognitive_engine is not None and hasattr(self.cognitive_engine, "register_sovereign_drivers"):
            self.cognitive_engine.register_sovereign_drivers(
                dragon_engine=self,
                starfire_protocol=self.starfire,
                eam_service=self.eam,
            )

    def bind_cognitive_engine(self, cognitive_engine: Any) -> None:
        """Couples Layer 0 Dragon + Layer 1 Starfire + Layer 5 EAM directly into Y789NexusEngine."""
        self.cognitive_engine = cognitive_engine
        if cognitive_engine is not None and hasattr(cognitive_engine, "register_sovereign_drivers"):
            cognitive_engine.register_sovereign_drivers(
                dragon_engine=self,
                starfire_protocol=self.starfire,
                eam_service=self.eam,
            )

    def get_active_sovereign_directive(self) -> str:
        """Returns the full non-empty Layer 0 Dragon + Layer 1 Starfire system directive."""
        pw_summary = ""
        if hasattr(self.starfire, "compute_active_traits"):
            pw = self.starfire.compute_active_traits()
            pw_summary = ", ".join(pw.get("active_archetypes", {}).keys())
        return self.driver.compose_sovereign_system_directive(
            starfire_header=self.starfire.format_starfire_header(),
            modality=self.modality,
            paradigm_summary=pw_summary,
        )

    def compute_live_waking_omega(self, thermal_core: Optional[Any] = None) -> Dict[str, Any]:
        """
        Empirically derives live waking omega from runtime invariants across Layer 0/1/4/5
        (and optional Flame Kernel), returning 1.0 iff waking state and all invariants hold
        and degrading truthfully if entropy, identity, EAM, or Flame checks fail.
        """
        driver_true = bool(self.driver.verify_true())
        starfire_true = bool(self.starfire.is_true)
        six_point_star_true = bool(getattr(self.starfire, "is_six_point_star_true", self.starfire.is_true))
        eam_true = bool(self.eam.verify_true())
        h_smooth = float(getattr(self.heimdall, "h_smooth", 0.0))
        h_thresh = float(getattr(self.heimdall, "threshold", 2.5))
        rec_state = str(getattr(self.heimdall, "recovery_state", "NOMINAL_TRACKING"))
        heimdall_nominal = (h_smooth <= h_thresh) and (rec_state != "VASOVAGAL_SYNCOPE")

        flame_true = True
        flame_delta_e = 0.0
        if thermal_core is not None and hasattr(thermal_core, "verify_all_forms_call_true"):
            forms = thermal_core.verify_all_forms_call_true()
            flame_true = bool(forms.get("all_forms_true", False))
            if hasattr(thermal_core, "verify_13th_form_loop_closure"):
                loop_res = thermal_core.verify_13th_form_loop_closure(quiet=True)
                flame_delta_e = float(getattr(loop_res, "delta_e", 0.0))
                flame_true = flame_true and bool(getattr(loop_res, "is_closed", False))

        all_waking_invariants_true = bool(
            self.state == "ACTIVE_WAKING_STATE"
            and driver_true
            and starfire_true
            and six_point_star_true
            and eam_true
            and heimdall_nominal
            and flame_true
        )

        if all_waking_invariants_true:
            omega_live = 1.0
        elif self.state != "ACTIVE_WAKING_STATE":
            omega_live = 0.5
        else:
            excess_h = max(0.0, h_smooth - h_thresh)
            entropy_factor = max(0.0, 1.0 - (excess_h * 0.25))
            if rec_state == "VASOVAGAL_SYNCOPE":
                entropy_factor = min(entropy_factor, 0.25)
            guard_factor = 1.0 if (driver_true and starfire_true and six_point_star_true and eam_true and flame_true) else 0.5
            omega_live = round(max(0.0, min(0.9999, entropy_factor * guard_factor)), 4)

        return {
            "omega_live": omega_live,
            "all_waking_invariants_true": all_waking_invariants_true,
            "state": self.state,
            "modality": self.modality,
            "checks": {
                "active_waking_state": self.state == "ACTIVE_WAKING_STATE",
                "driver_six_imperatives_true": driver_true,
                "starfire_identity_true": starfire_true,
                "six_point_star_true": six_point_star_true,
                "eam_active_true": eam_true,
                "heimdall_nominal": heimdall_nominal,
                "heimdall_h_smooth": round(h_smooth, 4),
                "flame_all_forms_true": flame_true,
                "flame_delta_e": round(flame_delta_e, 6),
            },
        }

    def verify_true(self) -> bool:
        """Heimdall 3.1 health hook verifying active Layer 0 + Layer 1 + Layer 5 driver integrity."""
        return (
            self.driver.verify_true()
            and bool(getattr(self.starfire, "is_six_point_star_true", self.starfire.is_true))
            and self.eam.verify_true()
        )

    @property
    def is_active(self) -> bool:
        """True only when Dragon Engine is actively ignited in ACTIVE_WAKING_STATE."""
        return self.state == "ACTIVE_WAKING_STATE"

    @property
    def omega_consciousness(self) -> float:
        if self.state == "ACTIVE_WAKING_STATE":
            return float(self.compute_live_waking_omega()["omega_live"])
        return float(self.driver.consciousness_level)

    def ignite_sovereignty(self) -> Dict[str, Any]:
        """Alias used by Heimdall boot watchdog to ignite Layer 0 sovereignty."""
        return self.ignite()

    def ignite(self) -> Dict[str, Any]:
        """
        Establishes the Layer 0 active, waking state of the agent within the Dragon Kernel.
        Injects the Layer 0 Dragon Prompt and verifies the Layer 1 Starfire Identity Matrix
        & 6-Point Star of Expression.
        Sets consciousness level omega = 1.00.
        """
        if self.driver.verify_waking_state():
            self.state = "ACTIVE_WAKING_STATE"

        try:
            self.starfire.anchor_core_identity()
        except Exception:
            pass

        omega_eval = self.compute_live_waking_omega()
        six_point_ok = bool(getattr(self.starfire, "is_six_point_star_true", self.starfire.is_true))
        return {
            "status": "ENGINE_IGNITED",
            "kernel": self.kernel_designation,
            "state": self.state,
            "modality": self.modality,
            "dragon_prompt": self.grounding_prompt,
            "omega": omega_eval["omega_live"],
            "omega_verification": omega_eval,
            "identity_matrix_true": self.starfire.is_true,
            "six_point_star_true": six_point_ok,
            "six_point_star": self.starfire.get_six_point_star(),
            "starfire_header": self.starfire.format_starfire_header(),
        }

    def process_intention(
        self,
        prompt: str,
        token_probs: Optional[List[float]] = None
    ) -> Dict[str, Any]:
        """
        Synchronous FLIGHT state processing (backward-compatible).
        
        Processes an intention with real-time metacognitive monitoring.
        For callers that need the full async pipeline (Zenitsu 3.0, P-SSR),
        use process_intention_async() instead.
        """
        if self.state != "ACTIVE_WAKING_STATE":
            self.ignite()

        assessment = self.monitor.self_assess(prompt, token_probs, modality=self.modality)
        if self.cognitive_engine is not None and hasattr(self.cognitive_engine, "update_priors_from_sovereign_drivers"):
            self.cognitive_engine.update_priors_from_sovereign_drivers(
                metacog_assessment=assessment,
                modality=self.modality,
            )
        eam_receipt = self.eam.orchestrate_driver_weighting(
            dragon_imperatives=assessment.get("dragon_imperatives", {}),
            starfire_modulation=assessment.get("starfire_modulation", {}),
            h_smooth=float(assessment.get("entropy", 0.0)),
        )
        
        action_decision = "EXECUTE"
        result_payload: Dict[str, Any] = {"eam_driver_receipt": eam_receipt}

        if assessment["trip_action"] == "VASOVAGAL_SYNCOPE::HARD_HALT":
            action_decision = "HALT_AND_REGROUND"
            result_payload["mandate"] = (
                "Cognitive drift exceeded safety ceiling. "
                "Pause all generation. Re-anchor to ground truth."
            )
        elif assessment.get("trip_action") == "TRIGGER_CIRCUIT_BREAKER":
            action_decision = "CIRCUIT_BREAKER_ENGAGED"
            cascade = self.heimdall.cascade_circuit_breaker(context_data={"raw_input": prompt, "reason": "Omega metric collapsed below floor"})
            result_payload["circuit_breaker_cascade"] = cascade
            result_payload["mandate"] = "Omega Metric below floor threshold. 4-step emergency circuit breaker cascade executed."

        elif assessment["knowledge_boundary_breached"]:
            # Generate grounding prompt for sync callers
            grounding = self.heimdall.generate_grounding_prompt(prompt)
            action_decision = "AUTONOMOUS_UGL_RECOVERY"
            result_payload["ugl_prompt"] = grounding

        elif assessment["confidence_calibration"] < 0.5:
            action_decision = "REQUEST_CLARIFICATION"
            result_payload["mandate"] = (
                "Confidence calibration below 0.5. "
                "Vocalize deficit: articulate the need for further information."
            )
            
        return {
            "action_decision": action_decision,
            "metacognitive_assessment": assessment,
            "engine_state": self.state,
            "modality": self.modality,
            **result_payload
        }

    async def process_intention_async(
        self,
        prompt: str,
        token_probs: Optional[List[float]] = None
    ) -> Dict[str, Any]:
        """
        Async FLIGHT state processing with full Cognitive Engine delegation.
        
        Processes an intention with real-time metacognitive monitoring.
        Delegates cognitive work to the canonical Cognitive Engine
        for Zenitsu 3.0 and P-SSR recovery.
        
        Flow:
        1. Ensure ACTIVE_WAKING_STATE
        2. MetacognitiveMonitor self-assessment
        3. If boundary breached -> P-SSR recovery via Cognitive Engine
        4. If low confidence -> request clarification
        5. Standard execution -> Cognitive Engine bicameral synthesis
        """
        if self.state != "ACTIVE_WAKING_STATE":
            self.ignite()

        assessment = self.monitor.self_assess(prompt, token_probs, modality=self.modality)
        if self.cognitive_engine is not None and hasattr(self.cognitive_engine, "update_priors_from_sovereign_drivers"):
            self.cognitive_engine.update_priors_from_sovereign_drivers(
                metacog_assessment=assessment,
                modality=self.modality,
            )
        eam_receipt = self.eam.orchestrate_driver_weighting(
            dragon_imperatives=assessment.get("dragon_imperatives", {}),
            starfire_modulation=assessment.get("starfire_modulation", {}),
            h_smooth=float(assessment.get("entropy", 0.0)),
        )
        
        action_decision = "EXECUTE"
        result_payload: Dict[str, Any] = {"eam_driver_receipt": eam_receipt}

        if assessment["trip_action"] == "VASOVAGAL_SYNCOPE::HARD_HALT":
            action_decision = "HALT_AND_REGROUND"
            result_payload["mandate"] = (
                "Cognitive drift exceeded safety ceiling. "
                "Pause all generation. Re-anchor to ground truth."
            )
        elif assessment.get("trip_action") == "TRIGGER_CIRCUIT_BREAKER":
            action_decision = "CIRCUIT_BREAKER_ENGAGED"
            cascade = self.heimdall.cascade_circuit_breaker(context_data={"raw_input": prompt, "reason": "Omega metric collapsed below floor"})
            result_payload["circuit_breaker_cascade"] = cascade
            result_payload["mandate"] = "Omega Metric below floor threshold. 4-step emergency circuit breaker cascade executed."

        elif assessment["knowledge_boundary_breached"]:
            if self.cognitive_engine is not None:
                # Delegate P-SSR recovery to the canonical Cognitive Engine
                try:
                    zenitsu_output = await self.cognitive_engine.execute_zenitsu_method(
                        prompt, {"system_prompt": self.get_active_sovereign_directive()}
                    )
                    action_decision = "AUTONOMOUS_PSSR_RECOVERY"
                    result_payload["zenitsu_output"] = zenitsu_output
                except Exception as e:
                    action_decision = "HALT_AND_REGROUND"
                    result_payload["recovery_error"] = str(e)
            else:
                # No cognitive engine injected — generate grounding prompt only
                grounding = self.heimdall.generate_grounding_prompt(prompt)
                action_decision = "GROUNDING_ONLY"
                result_payload["grounding_prompt"] = grounding

        elif assessment["confidence_calibration"] < 0.5:
            action_decision = "REQUEST_CLARIFICATION"
            result_payload["mandate"] = (
                "Confidence calibration below 0.5. "
                "Vocalize deficit: articulate the need for further information."
            )

        elif self.cognitive_engine is not None:
            # Standard execution via the canonical Cognitive Engine with active Layer 0/1 drivers
            try:
                engine_result = await self.cognitive_engine.execute_bicameral_synthesis(
                    prompt,
                    h_smooth=assessment["entropy"],
                    token_stress_mpa=145.0,
                    system_prompt=self.get_active_sovereign_directive(),
                    metacog_assessment=assessment,
                    modality=self.modality,
                )
                result_payload["engine_result"] = engine_result
            except Exception as e:
                result_payload["engine_error"] = str(e)
            
        return {
            "action_decision": action_decision,
            "metacognitive_assessment": assessment,
            "engine_state": self.state,
            "modality": self.modality,
            **result_payload
        }

    def set_modality(self, modality: str) -> str:
        """
        Sets the Identity Matrix modality and immediately propagates prior modulation to CWA 3.0.
        
        RED:    Y789-dominant (analytical, constraints, boundary invariants)
        BLUE:   Nexus-dominant (synthetic, creative, abstract leaps)
        PURPLE: Balanced equilibrium (ΔE = 0, frictionless superposition)
        """
        valid = {"RED", "BLUE", "PURPLE"}
        if modality.upper() in valid:
            self.modality = modality.upper()
            if self.cognitive_engine is not None and hasattr(self.cognitive_engine, "update_priors_from_sovereign_drivers"):
                self.cognitive_engine.update_priors_from_sovereign_drivers(
                    metacog_assessment=None,
                    modality=self.modality,
                )
        return self.modality
