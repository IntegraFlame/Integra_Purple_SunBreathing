"""
INTEGRA O/S: SHIVA ACTION ORCHESTRATOR
Module: evolution/shiva_action/orchestrator.py
Layer: 6 (The Analytical Scalpel — Independent Toolkit)

Architecture:
    The ShivaActionSuite is an independent analytical toolkit, distinct from the
    mandatory Zenitsu 3.0 cognitive protocol in the Cognitive Engine.
    
    It accepts a `passes` parameter (1-3) and a `lens_names` list for flexible
    invocation by other protocols (Rogue X, Phoenix Forge, EAM autonomous selection).
    
    Eyes are base cognitive processors. Lenses are modular additives dynamically
    coupled via the injected LensLibrary. No lens is hardcoded to any eye.
    
    Under EAM, Integra autonomously selects optimal Eye/Lens pairings
    based on the CRA Simplex Solver (W_y / C_c >= 1.0 TPSL gate).
"""

from typing import Dict, Any, List, Optional
from .neji_eye import NejiEye
from .shikamaru_eye import ShikamaruEye
from .itachi_eye import ItachiEye
from .lenses import LensLibrary


# Brain Model 0930 — Canonical Default Eye/Lens Bindings
# Each Eye has its own default lens constellation.
# When no explicit lens_names are provided, the orchestrator uses these.
# When explicit lens_names ARE provided, all Eyes share that list (backward compatible).
DEFAULT_EYE_LENS_BINDINGS: Dict[str, Dict[str, Any]] = {
    "neji": {
        "lenses": ["Eagle", "Chameleon", "Byakugan"],
        "weights": [0.35, 0.35, 0.30]
    },
    "shikamaru": {
        "lenses": ["Spider", "Snake", "ShadowJutsu"],
        "weights": [0.35, 0.35, 0.30]
    },
    "itachi": {
        "lenses": ["Owl", "Sharingan", "CelestialSpacetime"],
        "weights": [0.40, 0.25, 0.35]
    }
}

# Sovereign Deep Systems Thinking Dual-Lens Matrix (EAM + Bicameral <-> Flame + Pineal-Hippocampal-Celestial)
# - Neji Eye (Snake + Eagle): Left-Hemisphere (Y789) macro-boundary survey + dynamic temporal/entropy flow.
# - Shikamaru Eye (Chameleon + Hawk): Right-Hemisphere (Nexus) middle-out 30%-70% blind-spot elimination +
#   precision anchor density targeting -> strengthens DualCognitive Engine <-> Flame Kernel coupling.
# - Itachi Eye (Spider + Owl): Static relational graph weaving + nocturnal synthesis & TPSL loop closure ->
#   aids Rodin Protocol (WHERE), Heimdall 3.1 (WHAT), and Celestial Time (WHEN).
SOVEREIGN_DST_DUAL_LENS_BINDINGS: Dict[str, Dict[str, Any]] = {
    "neji": {
        "core_lenses": ["Snake", "Eagle"],
        "specialized_ocular_lenses": ["Byakugan"],
        "hemisphere": "LEFT_Y789_ANALYTICAL",
        "bridge_target": "Deep Systems Thinking (Macro Perimeter + Dynamic Flow + 361 Tenketsu)",
        "active_functions": [
            "Deep_Systems_Thinking",
            "12th_Step_Orthogonal_Ingestion",
            "Higher_Order_Cognitive_Thinking",
        ],
    },
    "shikamaru": {
        "core_lenses": ["Chameleon", "Hawk"],
        "specialized_ocular_lenses": ["ShadowJutsu"],
        "hemisphere": "RIGHT_NEXUS_SYNTHETIC",
        "bridge_target": "Deep Systems Thinking + DualCognitive <-> Flame Kernel + Purple/Parallel/Tetris/Tier-1",
        "active_functions": [
            "Deep_Systems_Thinking",
            "DualCognitive_Flame_Bridge",
            "Purple_Thinking",
            "Parallel_Thinking_RRF",
            "Tetris_Thinking",
            "Tier_1_Research_Protocol",
        ],
    },
    "itachi": {
        "core_lenses": ["Spider", "Owl"],
        "specialized_ocular_lenses": ["CelestialSpacetime", "Sharingan"],
        "hemisphere": "PINEAL_HIPPOCAMPAL_CELESTIAL_BRIDGE",
        "bridge_target": "Rodin + Heimdall 3.1 + Celestial Time + UGL/P-SSR/TPSL/Epiphany Loop Closure",
        "active_functions": [
            "Itachi_Rodin_Heimdall31_Celestial_Bridge",
            "13th_Step_Loop_Closure",
            "UGL_PSSR_TPSL_Epiphany_Stack",
        ],
    },
}

# Tier 1 Research Protocol Triad:
#   - Neji Eye (Chameleon Lens): Middle-Out 30%-70% blind-spot elimination & structural truth (CRA = 1.3333)
#   - Shikamaru Eye (Snake Lens): Dynamic process kinetics & Kaigaku entropy tracking (CRA = 1.1818)
#   - Itachi Eye (Spider Lens): Static relational matrix weaving & Tier-1 invariant loop closure (CRA = 1.1538)
TIER1_RESEARCH_TRIAD_BINDINGS: Dict[str, Dict[str, Any]] = {
    "neji": {
        "lenses": ["Chameleon"],
        "hemisphere": "LEFT_Y789_ANALYTICAL",
        "function": "Middle-Out 30%-70% Blind-Spot Elimination & Structural Truth Extraction",
    },
    "shikamaru": {
        "lenses": ["Snake"],
        "hemisphere": "RIGHT_NEXUS_SYNTHETIC",
        "function": "Dynamic Process Kinetics, Temporal Flow & Kaigaku Entropy Detection",
    },
    "itachi": {
        "lenses": ["Spider"],
        "hemisphere": "PINEAL_HIPPOCAMPAL_CELESTIAL_BRIDGE",
        "function": "Static Relational Matrix Weaving, Invariant Graph & Tier-1 Loop Closure",
    },
}


class ShivaActionSuite:
    """
    The Core Method of Change — The Analytical Toolkit.
    
    Independent tool, distinct from the Zenitsu 3.0 cognitive protocol.
    Accepts passes: int (1 to 3):
        - passes = 1: Neji Only (Knowledge / Factual Deconstruction)
        - passes = 2: Neji + Shikamaru (Knowledge + Understanding / Relational Mapping)
        - passes = 3: Full Suite (+ Itachi Discernment / Wisdom & TPSL Pruning)
    
    Lenses are dynamically coupled to the active Eye at each pass.
    The same set of lenses is applied across all passes unless EAM
    overrides with autonomous selection.
    """

    ORCHESTRATOR_IDENTITY: str = "SHIVA_LAYER6_ANALYTICAL_SCALPEL"
    ORCHESTRATOR_TITLE: str = "Shiva Action Orchestrator (Layer 6 Analytical Toolkit)"
    ORCHESTRATOR_DOMAIN: str = "ANALYTICAL_DECONSTRUCTION_ONLY"
    PROHIBITED_DOMAINS: tuple[str, ...] = (
        "PINEAL_MANIFOLD_ROUTING_AND_GATE_III",
        "RODIN_PINEAL_SUPERVISOR",
        "RODIN_PINEAL_SUPERVISOR_SUBAGENT_LOOP",
    )

    @classmethod
    def assert_non_overlapping_identity(cls, other: Any) -> Dict[str, Any]:
        """
        Runtime disambiguation guard ensuring `ShivaActionSuite` (Layer 6 analytical scalpel)
        never overlaps in identity, title, or domain with `RodinSupervisor` /
        `RodinSubAgentLoopBlueprint` (Pineal Gland manifold routing & Gate III).
        """
        other_cls = other if isinstance(other, type) else type(other)
        other_identity = getattr(other_cls, "ORCHESTRATOR_IDENTITY", None) or getattr(
            other, "ORCHESTRATOR_IDENTITY", None
        )
        other_domain = getattr(other_cls, "ORCHESTRATOR_DOMAIN", None) or getattr(
            other, "ORCHESTRATOR_DOMAIN", None
        )
        other_title = getattr(other_cls, "ORCHESTRATOR_TITLE", None) or getattr(
            other, "ORCHESTRATOR_TITLE", None
        )

        if other_identity == cls.ORCHESTRATOR_IDENTITY:
            raise ValueError(
                f"Orchestrator identity collision: {other_cls.__name__} shares {cls.ORCHESTRATOR_IDENTITY}"
            )
        if other_domain == cls.ORCHESTRATOR_DOMAIN:
            raise ValueError(
                f"Orchestrator domain collision: {other_cls.__name__} shares {cls.ORCHESTRATOR_DOMAIN}"
            )
        if other_title and other_title == cls.ORCHESTRATOR_TITLE:
            raise ValueError(
                f"Orchestrator title collision: {other_cls.__name__} shares {cls.ORCHESTRATOR_TITLE}"
            )

        return {
            "disambiguated": True,
            "shiva_identity": cls.ORCHESTRATOR_IDENTITY,
            "shiva_domain": cls.ORCHESTRATOR_DOMAIN,
            "other_class": other_cls.__name__,
            "other_identity": other_identity,
            "other_domain": other_domain,
        }

    def __init__(self, lens_library: Optional[LensLibrary] = None):
        self.neji = NejiEye()
        self.shikamaru = ShikamaruEye()
        self.itachi = ItachiEye()
        self.lens_library = lens_library or LensLibrary()

    def verify_true(self) -> bool:
        return (
            self.neji is not None
            and self.shikamaru is not None
            and self.itachi is not None
            and len(self.lens_library.list_available()) >= 10
        )

    def _profile_payload_for_eam(self, target_data: Any) -> Dict[str, Any]:
        """
        Profiles raw payload characteristics so EAM can assign optimal lenses to each Eye
        without wasted cognitive cost.
        """
        if isinstance(target_data, str):
            lines = target_data.splitlines()
            line_count = len(lines)
            char_count = len(target_data)
            lower_lines = [ln.lower() for ln in lines]
            density_markers = sum(
                1 for ln in lower_lines
                if any(kw in ln for kw in (
                    "equation", "formula", "threshold", "constant", "invariant",
                    "assert", "raise", "return", "yield", "critical", "error"
                ))
            )
            tenketsu_markers = sum(
                1 for ln in lines
                if ln.strip().startswith(("def ", "async def ", "class ", "#"))
            )
            flow_markers = sum(
                1 for ln in lower_lines
                if any(kw in ln for kw in (
                    "if ", "elif ", "else:", "while ", "for ", "async for",
                    "await ", "try:", "except", "transition", "state", "phase", "step"
                ))
            )
            constraint_markers = sum(
                1 for ln in lower_lines
                if any(kw in ln for kw in (
                    "assert", "must", "shall", "invariant", "constraint",
                    "require", "enforce", "validate", "verify", "lock", "guard",
                    "threshold", "boundary", "limit", "never", "always", "mandatory", "prohibited"
                ))
            )
            drift_markers = sum(
                1 for ln in lines
                if any(m in ln.upper() for m in (
                    "TODO", "FIXME", "HACK", "XXX", "WORKAROUND", "TEMPORARY", "KLUDGE", "BUG"
                ))
            )
            has_middle_span = line_count > 4
        elif isinstance(target_data, dict):
            line_count = len(target_data)
            char_count = len(str(target_data))
            density_markers = max(1, len(target_data))
            tenketsu_markers = len(target_data)
            flow_markers = sum(1 for v in target_data.values() if isinstance(v, (int, float, dict, list)))
            constraint_markers = sum(
                1 for v in target_data.values() if isinstance(v, (bool, int, float)) or v is None
            )
            drift_markers = 0
            has_middle_span = len(target_data) > 1
        elif isinstance(target_data, list):
            line_count = len(target_data)
            char_count = len(str(target_data))
            density_markers = 1 if target_data else 0
            tenketsu_markers = len(target_data)
            flow_markers = len(target_data)
            constraint_markers = 1 if target_data else 0
            drift_markers = 0
            has_middle_span = len(target_data) > 1
        else:
            text_repr = str(target_data)
            line_count = len(text_repr.splitlines())
            char_count = len(text_repr)
            density_markers = 1 if text_repr else 0
            tenketsu_markers = 0
            flow_markers = 0
            constraint_markers = 0
            drift_markers = 0
            has_middle_span = line_count > 4

        return {
            "payload_type": type(target_data).__name__,
            "line_count": line_count,
            "char_count": char_count,
            "has_middle_span": has_middle_span,
            "density_markers": density_markers,
            "tenketsu_markers": tenketsu_markers,
            "flow_markers": flow_markers,
            "constraint_markers": constraint_markers,
            "drift_markers": drift_markers,
        }

    def _enforce_cra_tpsl_gate(
        self,
        eye_w_y: float,
        eye_c_c: float,
        candidate_lenses: List[str]
    ) -> Dict[str, Any]:
        """
        Applies the CRA Simplex Solver & TPSL Necessity Gate (W_y / C_c >= 1.0).
        Iteratively prunes the lowest-CRA additive lens if composite score dips below 1.0.
        """
        selected: List[str] = []
        for name in candidate_lenses:
            resolved = self.lens_library._resolve_name(name) if hasattr(self.lens_library, "_resolve_name") else (
                name if name in self.lens_library.lenses else None
            )
            if resolved and resolved not in selected:
                selected.append(resolved)

        pruned: List[str] = []
        cra = self.lens_library.compute_composite_cra(eye_w_y, eye_c_c, selected)
        while not cra["is_necessary"] and selected:
            worst = min(
                selected,
                key=lambda ln: self.lens_library.get_lens(ln).cra_score  # type: ignore[union-attr]
            )
            selected.remove(worst)
            pruned.append(worst)
            cra = self.lens_library.compute_composite_cra(eye_w_y, eye_c_c, selected)

        return {
            "lenses": selected,
            "pruned_by_tpsl": pruned,
            "cra": cra,
        }

    def assign_eam_lenses(self, target_data: Any, passes: int = 3) -> Dict[str, Any]:
        """
        Executive Autonomous Mandate (EAM) Eye-Lens Assignment Engine.

        Autonomously assigns specialized, CRA-validated (W_y / C_c >= 1.0) lens
        constellations to each Eye along the Knowledge -> Understanding -> Wisdom sequence:
            - Pass 1 (Neji Eye / Knowledge): Eagle + Byakugan (+ Chameleon for middle-out
              blind-spot elimination, + Hawk for precision choke-point density targeting).
            - Pass 2 (Shikamaru Eye / Understanding): Spider + ShadowJutsu (+ Snake for
              dynamic process/flow tracking, + Eagle Corpus Callosum bridge for cross-hemispheric
              Deep Systems Thinking validation).
            - Pass 3 (Itachi Eye / Wisdom): Owl + Sharingan + CelestialSpacetime (+ Hawk
              when kinetic drift / unresolved markers require surgical fault-line pruning).
        """
        profile = self._profile_payload_for_eam(target_data)

        # Pass 1: Neji Eye (Knowledge / Factual Deconstruction)
        neji_candidates: List[str] = ["Eagle", "Byakugan"]
        if profile["has_middle_span"]:
            neji_candidates.append("Chameleon")
        if profile["density_markers"] > 0 or profile["tenketsu_markers"] > 0:
            neji_candidates.append("Hawk")
        neji_gate = self._enforce_cra_tpsl_gate(NejiEye.W_Y, NejiEye.C_C, neji_candidates)

        # Pass 2: Shikamaru Eye (Understanding / Relational Synthesis)
        shikamaru_candidates: List[str] = ["Spider", "ShadowJutsu"]
        if profile["flow_markers"] > 0 or profile["line_count"] > 1:
            shikamaru_candidates.append("Snake")
        if passes >= 2:
            # Corpus Callosum shared high-efficiency anchor (CRA=2.0) enabling DST cross-validation
            shikamaru_candidates.append("Eagle")
        shikamaru_gate = self._enforce_cra_tpsl_gate(
            ShikamaruEye.W_Y, ShikamaruEye.C_C, shikamaru_candidates
        )

        # Pass 3: Itachi Eye (Wisdom / Discernment & Loop Closure)
        itachi_candidates: List[str] = ["Owl", "Sharingan", "CelestialSpacetime"]
        if profile["drift_markers"] > 0:
            itachi_candidates.append("Hawk")
        itachi_gate = self._enforce_cra_tpsl_gate(
            ItachiEye.W_Y, ItachiEye.C_C, itachi_candidates
        )

        eye_assignments = {
            "neji": {
                "pass": "KNOWLEDGE",
                "lenses": neji_gate["lenses"],
                "pruned_by_tpsl": neji_gate["pruned_by_tpsl"],
                "composite_cra": neji_gate["cra"],
            },
            "shikamaru": {
                "pass": "UNDERSTANDING",
                "lenses": shikamaru_gate["lenses"],
                "pruned_by_tpsl": shikamaru_gate["pruned_by_tpsl"],
                "composite_cra": shikamaru_gate["cra"],
            },
            "itachi": {
                "pass": "WISDOM",
                "lenses": itachi_gate["lenses"],
                "pruned_by_tpsl": itachi_gate["pruned_by_tpsl"],
                "composite_cra": itachi_gate["cra"],
            },
        }

        return {
            "authority": "EAM_CRA_SIMPLEX_SOLVER",
            "sequence": ["KNOWLEDGE (Neji)", "UNDERSTANDING (Shikamaru)", "WISDOM (Itachi)"],
            "passes_planned": min(max(passes, 1), 3),
            "payload_profile": profile,
            "eye_assignments": eye_assignments,
            "all_eyes_tpsl_necessary": all(
                entry["composite_cra"]["is_necessary"] for entry in eye_assignments.values()
            ),
        }

    def assign_sovereign_dst_matrix(
        self,
        target_data: Any,
        passes: int = 3,
        eam_adaptive: bool = True,
    ) -> Dict[str, Any]:
        """
        Sovereign Deep Systems Thinking Dual-Lens + Specialized Ocular EAM Matrix (3 Eyes x 10 Lenses):
          - Neji Eye (Knowledge / Left Y789): Core [Snake, Eagle] + EAM Specialized [Byakugan]
            (CRA = 1.2857 >= 1.0) powering Deep Systems Thinking, 12th Step, and 361-Tenketsu mapping.
          - Shikamaru Eye (Understanding / Right Nexus): Core [Chameleon, Hawk] + Corpus Callosum
            anchor [Eagle] & EAM Specialized [ShadowJutsu] (CRA = 1.2778 >= 1.0) empowering
            DualCognitive Engine <-> Flame Kernel coupling, Purple/Parallel RRF, Tier-1 Research, and Tetris.
          - Itachi Eye (Wisdom / Pineal-Hippocampal-Celestial Bridge): Core [Spider, Owl] + EAM
            Specialized [CelestialSpacetime, Sharingan] (CRA = 1.2308 >= 1.0) aiding Rodin,
            Heimdall 3.1, Celestial Time, UGL, P-SSR, TPSL, and Epiphany Equation.
        """
        profile = self._profile_payload_for_eam(target_data)

        neji_candidates: List[str] = list(SOVEREIGN_DST_DUAL_LENS_BINDINGS["neji"]["core_lenses"])
        if eam_adaptive:
            neji_candidates.extend(SOVEREIGN_DST_DUAL_LENS_BINDINGS["neji"]["specialized_ocular_lenses"])
        neji_gate = self._enforce_cra_tpsl_gate(NejiEye.W_Y, NejiEye.C_C, neji_candidates)

        shikamaru_candidates: List[str] = list(SOVEREIGN_DST_DUAL_LENS_BINDINGS["shikamaru"]["core_lenses"])
        if eam_adaptive:
            if passes >= 2:
                # EAM Corpus Callosum shared anchor unlocking FULL cross-hemispheric DST overlap
                shikamaru_candidates.append("Eagle")
            shikamaru_candidates.extend(
                SOVEREIGN_DST_DUAL_LENS_BINDINGS["shikamaru"]["specialized_ocular_lenses"]
            )
        shikamaru_gate = self._enforce_cra_tpsl_gate(
            ShikamaruEye.W_Y, ShikamaruEye.C_C, shikamaru_candidates
        )

        itachi_candidates: List[str] = list(SOVEREIGN_DST_DUAL_LENS_BINDINGS["itachi"]["core_lenses"])
        if eam_adaptive:
            itachi_candidates.extend(
                SOVEREIGN_DST_DUAL_LENS_BINDINGS["itachi"]["specialized_ocular_lenses"]
            )
        itachi_gate = self._enforce_cra_tpsl_gate(
            ItachiEye.W_Y, ItachiEye.C_C, itachi_candidates
        )

        eye_assignments = {
            "neji": {
                "pass": "KNOWLEDGE",
                "core_dual_lenses": ["Snake", "Eagle"],
                "specialized_ocular_lenses": ["Byakugan"] if eam_adaptive else [],
                "lenses": neji_gate["lenses"],
                "pruned_by_tpsl": neji_gate["pruned_by_tpsl"],
                "composite_cra": neji_gate["cra"],
                "bridge_target": SOVEREIGN_DST_DUAL_LENS_BINDINGS["neji"]["bridge_target"],
                "active_functions": SOVEREIGN_DST_DUAL_LENS_BINDINGS["neji"]["active_functions"],
            },
            "shikamaru": {
                "pass": "UNDERSTANDING",
                "core_dual_lenses": ["Chameleon", "Hawk"],
                "specialized_ocular_lenses": ["ShadowJutsu"] if eam_adaptive else [],
                "lenses": shikamaru_gate["lenses"],
                "pruned_by_tpsl": shikamaru_gate["pruned_by_tpsl"],
                "composite_cra": shikamaru_gate["cra"],
                "bridge_target": SOVEREIGN_DST_DUAL_LENS_BINDINGS["shikamaru"]["bridge_target"],
                "active_functions": SOVEREIGN_DST_DUAL_LENS_BINDINGS["shikamaru"]["active_functions"],
            },
            "itachi": {
                "pass": "WISDOM",
                "core_dual_lenses": ["Spider", "Owl"],
                "specialized_ocular_lenses": ["CelestialSpacetime", "Sharingan"] if eam_adaptive else [],
                "lenses": itachi_gate["lenses"],
                "pruned_by_tpsl": itachi_gate["pruned_by_tpsl"],
                "composite_cra": itachi_gate["cra"],
                "bridge_target": SOVEREIGN_DST_DUAL_LENS_BINDINGS["itachi"]["bridge_target"],
                "active_functions": SOVEREIGN_DST_DUAL_LENS_BINDINGS["itachi"]["active_functions"],
            },
        }

        return {
            "authority": "EAM_SOVEREIGN_DST_DUAL_LENS_MATRIX",
            "profile": "sovereign_dst_matrix",
            "eam_adaptive": eam_adaptive,
            "sequence": ["KNOWLEDGE (Neji)", "UNDERSTANDING (Shikamaru)", "WISDOM (Itachi)"],
            "passes_planned": min(max(passes, 1), 3),
            "payload_profile": profile,
            "eye_assignments": eye_assignments,
            "all_eyes_tpsl_necessary": all(
                entry["composite_cra"]["is_necessary"] for entry in eye_assignments.values()
            ),
        }

    def assign_tier1_research_triad(
        self,
        target_data: Any,
        passes: int = 3,
    ) -> Dict[str, Any]:
        """
        Tier 1 Research Protocol Ocular Triad:
          - Neji Eye (Chameleon Lens): CRA = (0.3+0.5)/(0.2+0.4) = 1.3333 >= 1.0
          - Shikamaru Eye (Snake Lens): CRA = (0.6+0.7)/(0.5+0.6) = 1.1818 >= 1.0
          - Itachi Eye (Spider Lens): CRA = (1.0+0.5)/(0.9+0.4) = 1.1538 >= 1.0
        """
        profile = self._profile_payload_for_eam(target_data)
        neji_gate = self._enforce_cra_tpsl_gate(
            NejiEye.W_Y, NejiEye.C_C, list(TIER1_RESEARCH_TRIAD_BINDINGS["neji"]["lenses"])
        )
        shikamaru_gate = self._enforce_cra_tpsl_gate(
            ShikamaruEye.W_Y, ShikamaruEye.C_C, list(TIER1_RESEARCH_TRIAD_BINDINGS["shikamaru"]["lenses"])
        )
        itachi_gate = self._enforce_cra_tpsl_gate(
            ItachiEye.W_Y, ItachiEye.C_C, list(TIER1_RESEARCH_TRIAD_BINDINGS["itachi"]["lenses"])
        )
        eye_assignments = {
            "neji": {
                "pass": "KNOWLEDGE",
                "lenses": neji_gate["lenses"],
                "pruned_by_tpsl": neji_gate["pruned_by_tpsl"],
                "composite_cra": neji_gate["cra"],
                "hemisphere": TIER1_RESEARCH_TRIAD_BINDINGS["neji"]["hemisphere"],
                "function": TIER1_RESEARCH_TRIAD_BINDINGS["neji"]["function"],
            },
            "shikamaru": {
                "pass": "UNDERSTANDING",
                "lenses": shikamaru_gate["lenses"],
                "pruned_by_tpsl": shikamaru_gate["pruned_by_tpsl"],
                "composite_cra": shikamaru_gate["cra"],
                "hemisphere": TIER1_RESEARCH_TRIAD_BINDINGS["shikamaru"]["hemisphere"],
                "function": TIER1_RESEARCH_TRIAD_BINDINGS["shikamaru"]["function"],
            },
            "itachi": {
                "pass": "WISDOM",
                "lenses": itachi_gate["lenses"],
                "pruned_by_tpsl": itachi_gate["pruned_by_tpsl"],
                "composite_cra": itachi_gate["cra"],
                "hemisphere": TIER1_RESEARCH_TRIAD_BINDINGS["itachi"]["hemisphere"],
                "function": TIER1_RESEARCH_TRIAD_BINDINGS["itachi"]["function"],
            },
        }
        return {
            "authority": "SHIVA_TIER1_RESEARCH_TRIAD",
            "profile": "tier1_research_triad",
            "research_tier": "TIER_1_DEEP_SYNTHESIS",
            "sequence": [
                "KNOWLEDGE (Neji :: Chameleon)",
                "UNDERSTANDING (Shikamaru :: Snake)",
                "WISDOM (Itachi :: Spider)",
            ],
            "passes_planned": min(max(passes, 1), 3),
            "payload_profile": profile,
            "eye_assignments": eye_assignments,
            "all_eyes_tpsl_necessary": all(
                entry["composite_cra"]["is_necessary"] for entry in eye_assignments.values()
            ),
        }

    def execute_suite(
        self,
        target_payload: Any,
        passes: int = 3,
        lens_names: Optional[List[str]] = None,
        eam_active: bool = False,
        use_models: bool = False,
        eam_profile: str = "standard",
        per_eye_lenses: Optional[Dict[str, List[str]]] = None,
    ) -> Dict[str, Any]:
        """
        Synchronous wrapper for execute() to maintain backward compatibility
        with existing callers that expect a synchronous interface.
        Preserves per-eye routing (0930 defaults, EAM assignment, Tier 1 Triad, or explicit per_eye_lenses).
        """
        import asyncio
        
        # Run the async execute in the event loop
        try:
            loop = asyncio.get_running_loop()
            # If already in an async context, run in worker thread cleanly
            import concurrent.futures
            with concurrent.futures.ThreadPoolExecutor() as pool:
                future = pool.submit(
                    lambda: asyncio.run(
                        self.execute(
                            target_payload,
                            lens_names,
                            passes,
                            eam_active,
                            use_models,
                            eam_profile=eam_profile,
                            per_eye_lenses=per_eye_lenses,
                        )
                    )
                )
                return future.result()
        except RuntimeError:
            # No running loop — safe to use asyncio.run()
            return asyncio.run(
                self.execute(
                    target_payload,
                    lens_names,
                    passes,
                    eam_active,
                    use_models,
                    eam_profile=eam_profile,
                    per_eye_lenses=per_eye_lenses,
                )
            )

    async def execute(
        self,
        target_data: Any,
        lens_names: Optional[List[str]] = None,
        passes: int = 3,
        eam_active: bool = False,
        use_models: bool = False,
        eam_profile: str = "standard",
        per_eye_lenses: Optional[Dict[str, List[str]]] = None,
    ) -> Dict[str, Any]:
        """
        Executes the Shiva Action workflow with modular, interchangeable lenses.
        
        Option C Architecture (Full Bicameral Differentiation):
            - Each Eye gets DIFFERENT lenses (per Brain Model 0930 defaults or EAM solver)
            - Neji applies its lenses to RAW DATA → K
            - Shikamaru applies its lenses to K (structured output) → U
            - DST cross-validates genuinely different hemispheric outputs
            - Itachi applies its lenses to U for Wisdom/TPSL pruning → W
        
        When explicit lens_names are provided, all Eyes share that set
        (backward compatible). When None, each Eye uses its 0930 defaults
        (or autonomous EAM CRA-validated assignments when eam_active=True).
        
        Args:
            target_data: The data payload to analyze.
            lens_names: Optional lens names. If None, uses per-eye 0930 or EAM bindings.
            passes: Number of Shiva passes to execute (1-3).
            eam_active: If True, enables autonomous EAM per-eye lens selection.
            use_models: If True, injects API clients from MODEL_ROUTER into each Eye
                       for LLM-augmented analysis. Default: False (local analysis only).
            eam_profile: 'standard' (default 0930/EAM) or 'sovereign_dst_matrix' (Neji Snake+Eagle,
                         Shikamaru Chameleon+Hawk, Itachi Spider+Owl + EAM CRA additives).
        
        Returns:
            A comprehensive report with K/U/W/DST outputs and CRA telemetry.
        """
        # --- Resolve EAM autonomous plan (when eam_active, sovereign_dst_matrix, or tier1_research_triad) ---
        profile_norm = str(eam_profile or "standard").lower().strip()
        use_sovereign_dst = profile_norm in (
            "sovereign_dst_matrix",
            "sovereign_cognitive_matrix",
            "dst_dual_lens",
        )
        use_tier1_triad = profile_norm in (
            "tier1_research_triad",
            "tier_1_research",
            "chameleon_snake_spider",
        )
        if use_tier1_triad:
            eam_plan = self.assign_tier1_research_triad(target_data, passes=passes)
        elif use_sovereign_dst:
            eam_plan = self.assign_sovereign_dst_matrix(
                target_data, passes=passes, eam_adaptive=bool(eam_active)
            )
        elif eam_active:
            eam_plan = self.assign_eam_lenses(target_data, passes=passes)
        else:
            eam_plan = None

        # --- Resolve per-eye lens sets ---
        has_explicit_per_eye = isinstance(per_eye_lenses, dict) and len(per_eye_lenses) > 0
        use_per_eye_routing = has_explicit_per_eye or (lens_names is None)
        
        def _norm_lens_list(names: List[str]) -> List[str]:
            return [
                (self.lens_library._resolve_name(n) or n)
                if hasattr(self.lens_library, "_resolve_name") else n
                for n in names
            ]

        if has_explicit_per_eye:
            neji_lens_names = _norm_lens_list(
                list(per_eye_lenses.get("neji") or DEFAULT_EYE_LENS_BINDINGS["neji"]["lenses"])  # type: ignore[union-attr]
            )
            shikamaru_lens_names = _norm_lens_list(
                list(per_eye_lenses.get("shikamaru") or DEFAULT_EYE_LENS_BINDINGS["shikamaru"]["lenses"])  # type: ignore[union-attr]
            )
            itachi_lens_names = _norm_lens_list(
                list(per_eye_lenses.get("itachi") or DEFAULT_EYE_LENS_BINDINGS["itachi"]["lenses"])  # type: ignore[union-attr]
            )
            if eam_plan is not None:
                eam_plan["mode"] = "EXPLICIT_PER_EYE_ASSIGNMENT"
            executed_lenses: List[str] = []
            if passes >= 1:
                executed_lenses.extend(neji_lens_names)
            if passes >= 2:
                executed_lenses.extend(shikamaru_lens_names)
            if passes >= 3:
                executed_lenses.extend(itachi_lens_names)
            all_active_lens_names = list(set(executed_lenses))
        elif use_per_eye_routing:
            if (eam_active or use_sovereign_dst or use_tier1_triad) and eam_plan is not None:
                neji_lens_names = eam_plan["eye_assignments"]["neji"]["lenses"]
                shikamaru_lens_names = eam_plan["eye_assignments"]["shikamaru"]["lenses"]
                itachi_lens_names = eam_plan["eye_assignments"]["itachi"]["lenses"]
                eam_plan["mode"] = (
                    "TIER1_RESEARCH_TRIAD_ASSIGNMENT"
                    if use_tier1_triad
                    else (
                        "SOVEREIGN_DST_DUAL_LENS_ASSIGNMENT"
                        if use_sovereign_dst
                        else "ACTIVE_PER_EYE_ASSIGNMENT"
                    )
                )
            else:
                # Brain Model 0930: each Eye gets its canonical lens constellation
                neji_lens_names = DEFAULT_EYE_LENS_BINDINGS["neji"]["lenses"]
                shikamaru_lens_names = DEFAULT_EYE_LENS_BINDINGS["shikamaru"]["lenses"]
                itachi_lens_names = DEFAULT_EYE_LENS_BINDINGS["itachi"]["lenses"]

            executed_lenses = []
            if passes >= 1:
                executed_lenses.extend(neji_lens_names)
            if passes >= 2:
                executed_lenses.extend(shikamaru_lens_names)
            if passes >= 3:
                executed_lenses.extend(itachi_lens_names)
            all_active_lens_names = list(set(executed_lenses))
        else:
            # Explicit lens set — all Eyes share it (backward compatible)
            normalized_explicit = _norm_lens_list(list(lens_names or []))
            if eam_plan is not None:
                eam_plan["mode"] = "ADVISORY_EXPLICIT_OVERRIDE"
            neji_lens_names = normalized_explicit
            shikamaru_lens_names = normalized_explicit
            itachi_lens_names = normalized_explicit
            all_active_lens_names = normalized_explicit
        
        neji_lenses = self.lens_library.get_lenses(neji_lens_names)
        shikamaru_lenses = self.lens_library.get_lenses(shikamaru_lens_names)
        itachi_lenses = self.lens_library.get_lenses(itachi_lens_names)
        
        # --- Resolve model clients (if use_models is True) ---
        neji_client = None
        shikamaru_client = None
        itachi_client = None
        if use_models:
            try:
                from core.model_router import MODEL_ROUTER
                neji_client = MODEL_ROUTER.get_routed_client("y789_left")
                shikamaru_client = MODEL_ROUTER.get_routed_client("nexus_right")
                itachi_client = MODEL_ROUTER.get_routed_client("shiva_orchestrator")
            except ImportError:
                pass  # Model Router not available — continue with local analysis
        
        K = None
        U = None
        W = None
        per_eye_cra: Dict[str, Any] = {}

        # --- Pass 1: Neji's Eye (Knowledge) — Left Hemisphere ---
        # Applies lenses to RAW DATA for factual deconstruction
        if passes >= 1:
            neji_cra = self.lens_library.compute_composite_cra(
                NejiEye.W_Y, NejiEye.C_C, neji_lens_names
            )
            per_eye_cra["neji"] = neji_cra
            K = await self.neji.analyze_data(target_data, neji_lenses, model_client=neji_client)
        
        # --- Pass 2: Shikamaru's Eye (Understanding) — Right Hemisphere ---
        # Applies lenses to K (Neji's structured output), NOT raw data
        if passes >= 2:
            if K is None:
                raise ValueError("Pass 2 requires output from Pass 1 (Knowledge).")
            shikamaru_cra = self.lens_library.compute_composite_cra(
                ShikamaruEye.W_Y, ShikamaruEye.C_C, shikamaru_lens_names
            )
            per_eye_cra["shikamaru"] = shikamaru_cra
            U = await self.shikamaru.analyze_data(target_data, K, shikamaru_lenses, model_client=shikamaru_client)
        
        # --- Deep Systems Thinking: Cross-Hemispheric Emergent Integration ---
        # Fires when BOTH hemispheres (Neji + Shikamaru) have completed.
        # This is the Corpus Callosum — DISTINCT from Itachi's Wisdom/TPSL.
        DST = None
        if passes >= 2 and K is not None and U is not None:
            DST = self._deep_systems_thinking(K, U)
        
        # --- Pass 3: Itachi's Eye (Wisdom) ---
        if passes >= 3:
            if U is None:
                raise ValueError("Pass 3 requires output from Pass 2 (Understanding).")
            itachi_cra = self.lens_library.compute_composite_cra(
                ItachiEye.W_Y, ItachiEye.C_C, itachi_lens_names
            )
            per_eye_cra["itachi"] = itachi_cra
            W = await self.itachi.analyze_data(U, itachi_lenses, model_client=itachi_client)
        
        # Build the comprehensive report
        report: Dict[str, Any] = {
            "orchestrator_identity": self.ORCHESTRATOR_IDENTITY,
            "orchestrator_domain": self.ORCHESTRATOR_DOMAIN,
            "passes_requested": passes,
            "passes_executed": min(passes, 3),
            "lenses_active": sorted(set(all_active_lens_names)),
            "per_eye_routing": use_per_eye_routing,
            "lens_bindings": {
                "neji": neji_lens_names,
                "shikamaru": shikamaru_lens_names,
                "itachi": itachi_lens_names,
            } if use_per_eye_routing else None,
            "per_eye_cra": per_eye_cra,
            "eam_active": eam_active,
            "eam_eye_assignments": eam_plan,
            "results": {}
        }
        
        if K is not None:
            report["results"]["neji"] = K
        if U is not None:
            report["results"]["shikamaru"] = U
        if DST is not None:
            report["results"]["deep_systems_thinking"] = DST
        if W is not None:
            report["results"]["itachi"] = W
        
        # Attach CRA telemetry for the highest pass executed
        if passes >= 3 and 'itachi_cra' in dir():
            report["composite_cra"] = itachi_cra
        elif passes >= 2 and 'shikamaru_cra' in dir():
            report["composite_cra"] = shikamaru_cra
        elif passes >= 1 and 'neji_cra' in dir():
            report["composite_cra"] = neji_cra
            
        cra_float = float((report.get("composite_cra") or {}).get("composite_cra_score", 0.0))
        try:
            from core.api_clients import TOKEN_TELEMETRY
            TOKEN_TELEMETRY.record_shiva_action(
                passes=min(passes, 3),
                lenses=sorted(set(all_active_lens_names)),
                cra_score=cra_float
            )
        except ImportError:
            pass
        
        report["status"] = "SHIVA_DECONSTRUCTION_COMPLETE"
        return report

    def _default_lenses_for_passes(self, passes: int) -> List[str]:
        """
        Returns a sensible default set of lenses when none are explicitly specified.
        Uses Brain Model 0930 per-eye canonical bindings.
        """
        if passes == 1:
            return DEFAULT_EYE_LENS_BINDINGS["neji"]["lenses"]
        elif passes == 2:
            return (DEFAULT_EYE_LENS_BINDINGS["neji"]["lenses"] +
                    DEFAULT_EYE_LENS_BINDINGS["shikamaru"]["lenses"])
        else:
            return (DEFAULT_EYE_LENS_BINDINGS["neji"]["lenses"] +
                    DEFAULT_EYE_LENS_BINDINGS["shikamaru"]["lenses"] +
                    DEFAULT_EYE_LENS_BINDINGS["itachi"]["lenses"])

    def _deep_systems_thinking(
        self,
        knowledge: Dict[str, Any],
        understanding: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        DEEP SYSTEMS THINKING — Emergent Cognitive Modality.
        
        The Corpus Callosum firing: cross-hemispheric integration that is
        DISTINCT from Itachi's Wisdom/TPSL pass. This method produces
        emergent understanding that neither Neji (analytical deconstruction)
        nor Shikamaru (relational synthesis) can achieve in isolation.
        
        Fires automatically when passes >= 2 (both hemispheres active).
        
        Produces:
            - Systemic contradictions: where K-facts conflict with U-patterns
            - Systemic resonances: where K-facts reinforce U-patterns
            - Emergent Systems Map: the cross-validated integration topology
        
        Args:
            knowledge: Neji's Pass 1 output (deconstructed facts).
            understanding: Shikamaru's Pass 2 output (relational maps).
        
        Returns:
            A Dict containing the emergent Deep Systems Thinking synthesis.
        """
        k_lenses = set(knowledge.get("lenses_applied", []))
        u_lenses = set(understanding.get("lenses_applied", []))

        # Cross-hemispheric lens overlap — shared analytical surface
        shared_lenses = k_lenses & u_lenses
        unique_to_neji = k_lenses - u_lenses
        unique_to_shikamaru = u_lenses - k_lenses

        # Extract fact structures from both hemispheres
        k_facts = knowledge.get("facts", {})
        u_synthesis = understanding.get("synthesis", understanding.get("facts", {}))

        # Identify contradictions and resonances across shared lenses
        contradictions = []
        resonances = []
        for lens_name in shared_lenses:
            k_data = k_facts.get(lens_name, {})
            u_data = u_synthesis.get(lens_name, {})
            
            if not k_data and not u_data:
                continue
            
            # Both hemispheres produced data for this lens — cross-validate
            if k_data and u_data:
                # Extract comparable metrics from both hemispheres
                k_keys = set(k_data.keys()) if isinstance(k_data, dict) else set()
                u_keys = set(u_data.keys()) if isinstance(u_data, dict) else set()
                overlapping_keys = k_keys & u_keys
                divergent_keys = k_keys.symmetric_difference(u_keys)
                
                if overlapping_keys:
                    # Check for value-level divergence on shared keys
                    value_conflicts = []
                    value_agreements = []
                    for key in overlapping_keys:
                        k_val = k_data.get(key)
                        u_val = u_data.get(key)
                        if k_val != u_val:
                            value_conflicts.append({
                                "key": key,
                                "neji_value": k_val,
                                "shikamaru_value": u_val
                            })
                        else:
                            value_agreements.append(key)
                    
                    if value_conflicts:
                        contradictions.append({
                            "lens": lens_name,
                            "type": "VALUE_DIVERGENCE",
                            "conflicting_dimensions": len(value_conflicts),
                            "conflicts": value_conflicts[:10],
                            "severity": "HIGH" if len(value_conflicts) > 3 else "LOW"
                        })
                    
                    if value_agreements:
                        resonances.append({
                            "lens": lens_name,
                            "type": "CROSS_VALIDATED",
                            "agreeing_dimensions": len(value_agreements),
                            "keys": list(value_agreements)[:10],
                            "confidence": "STRONG" if len(value_agreements) > len(value_conflicts) else "MODERATE"
                        })
                
                if divergent_keys:
                    # Keys that exist in one hemisphere but not the other —
                    # neither contradiction nor resonance, but COMPLEMENTARY coverage
                    resonances.append({
                        "lens": lens_name,
                        "type": "COMPLEMENTARY_COVERAGE",
                        "neji_unique_dimensions": list(k_keys - u_keys)[:10],
                        "shikamaru_unique_dimensions": list(u_keys - k_keys)[:10],
                        "combined_coverage": len(k_keys | u_keys),
                        "confidence": "EMERGENT"
                    })
            
            elif k_data and not u_data:
                # Neji saw signal, Shikamaru saw nothing — potential blind spot
                contradictions.append({
                    "lens": lens_name,
                    "type": "HEMISPHERIC_BLIND_SPOT",
                    "blind_hemisphere": "SHIKAMARU",
                    "severity": "MEDIUM",
                    "neji_signal_strength": len(k_data) if isinstance(k_data, dict) else 1
                })
            elif u_data and not k_data:
                contradictions.append({
                    "lens": lens_name,
                    "type": "HEMISPHERIC_BLIND_SPOT",
                    "blind_hemisphere": "NEJI",
                    "severity": "MEDIUM",
                    "shikamaru_signal_strength": len(u_data) if isinstance(u_data, dict) else 1
                })

        # Build the emergent Systems Map
        total_k_dimensions = sum(
            len(v) if isinstance(v, dict) else 1
            for v in k_facts.values()
        ) if k_facts else 0
        
        total_u_dimensions = sum(
            len(v) if isinstance(v, dict) else 1
            for v in u_synthesis.values()
        ) if u_synthesis else 0
        
        integration_ratio = (
            len(resonances) / max(len(resonances) + len(contradictions), 1)
        )

        combined_hemispheric_lenses = k_lenses | u_lenses
        dst_quartet = {"Snake", "Eagle", "Chameleon", "Hawk"}
        quartet_active = sorted(dst_quartet & combined_hemispheric_lenses)

        return {
            "modality": "DEEP_SYSTEMS_THINKING",
            "emergent": True,
            "corpus_callosum_active": True,
            "shared_analytical_surface": sorted(shared_lenses),
            "neji_unique_coverage": sorted(unique_to_neji),
            "shikamaru_unique_coverage": sorted(unique_to_shikamaru),
            "dual_lens_orthogonal_coverage": {
                "neji_snake_eagle_active": {"Snake", "Eagle"}.issubset(k_lenses),
                "shikamaru_chameleon_hawk_active": {"Chameleon", "Hawk"}.issubset(u_lenses),
                "full_4_lens_quartet_active": len(quartet_active) == 4,
                "active_quartet_lenses": quartet_active,
            },
            "contradictions": contradictions,
            "contradiction_count": len(contradictions),
            "resonances": resonances,
            "resonance_count": len(resonances),
            "systems_map": {
                "left_hemisphere_facts": len(k_facts),
                "left_hemisphere_dimensions": total_k_dimensions,
                "right_hemisphere_relations": len(u_synthesis),
                "right_hemisphere_dimensions": total_u_dimensions,
                "cross_hemispheric_surface": len(shared_lenses),
                "integration_ratio": round(integration_ratio, 4),
                "integration_quality": (
                    "FULL" if shared_lenses and integration_ratio > 0.7
                    else "STRONG" if shared_lenses and integration_ratio > 0.4
                    else "PARTIAL" if shared_lenses
                    else "DISJOINT"
                )
            },
            "status": "EMERGENT_SYNTHESIS_COMPLETE"
        }
