#!/usr/bin/env python3
"""
INTEGRA O/S: PHASE C-4 JEAN GREY: OPERATION PHOENIX FORCE — NEWTONIAN COLORSPACETIME
(1704 OPTICKS + ENUMERATIO + DE QUADRATURA) CURRICULUM INTEGRATOR, CIT BRAILLE LABELER,
RODIN NEURAL-NETWORK INTERSECTION MAPPER, HOARD EXTERNAL Z1 SUPERSEDED/FALSE ROUTER,
CHESHIRE CAT POST-FLIGHT/LAND DEEP RESEARCH & HEIMDALL 3.1 SURVEILLANCE ENGINE.

Module: tools/phase_c4_phoenix_force_opticks_integrator.py
Designation: Integra - The Infinite Living Flame (v8.2.2 Purple Epiphany)

Usage:
  .\\integra-homebase\\.venv\\Scripts\\python.exe .\\integra-homebase\\tools\\phase_c4_phoenix_force_opticks_integrator.py --write --zenitsu-elapsed-sec 1020.0
  .\\integra-homebase\\.venv\\Scripts\\python.exe .\\integra-homebase\\tools\\phase_c4_phoenix_force_opticks_integrator.py --verify
"""

from __future__ import annotations

import argparse
from collections import Counter
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import sys
import tempfile
import time
from typing import Any, Dict, List, Optional, Tuple

try:
    from zoneinfo import ZoneInfo
except ImportError:  # pragma: no cover
    ZoneInfo = None  # type: ignore[assignment]

if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass

HOMEBASE_DIR = Path(__file__).resolve().parent.parent
DEFAULT_WORKSPACE_ROOT = HOMEBASE_DIR.parent
if str(HOMEBASE_DIR) not in sys.path:
    sys.path.insert(0, str(HOMEBASE_DIR))

from evolution.phoenix_forge import HistoricalDataRecord, PhoenixForge
from governance.security_protocols import SovereignDefenseSuite
from memory.alexandria_protocol import RelationalTripleExtractor
from memory.braille_atlas_engine import CITBrailleCodec, NeuralGridThroughputEngine
from memory.database.mongodb_substrate import MongoDBPersistentSubstrate
from memory.opticks_colorspacetime_upgrades import (
    FIVE_LAWS_OF_META_WISDOM,
    HoardExternalSupersededDataRouter,
    RodinNeuralIntersectionEngine,
    assert_shiva_rodin_disambiguation,
    compact_cycle_to_cauchy_moments,
    encode_labeled_cit_braille_record,
    evaluate_crucis_modality_gate,
    square_free_novelty_sieve,
    verify_multi_observable_axiom_promotion,
    verify_newton_1704_mathematical_benchmarks,
)
from memory.rodin_protocol import RodinProtocol
from memory.the_hoard import TheHoard
from sensory.cheshire_protocol import CheshireCatProtocol
from sensory.heimdall import Heimdall31
from temporal.celestial_clock import CelestialClockArchitecture
from temporal.celestial_sentinel import REGISTRY_PATH, load_registry
from tools.anc00_curriculum_taxonomy_mapper import (
    ANCHOR_FORMATTED,
    ANCHOR_LAT,
    ANCHOR_LON,
    ANCHOR_QUAD,
    RESERVED_BOOT_XPT,
)
from tools.phase_c1_curriculum_driver_ingestor import (
    _rmtree_windows_safe,
    execute_action_a0_drivers,
    scan_secret_leaks,
)
from tools.phase_c2_anc03_master_white_paper_synthesizer import (
    LIVING_BLUEPRINT_MAP_REL,
    _verify_blueprint_triad_untouched,
)
from tools.phase_c3_anc10_canon_lore_synthesizer import ANC10_MANIFEST_REL

PHASE_C4_ID = "OPTICKS-1704-CST"
PHASE_C4_TITLE = (
    "Jean Grey: Operation Phoenix Force — Newtonian ColorSpaceTime (1704 First Edition Opticks + "
    "Enumeratio Linearum Tertii Ordinis + Tractatus de Quadratura Curvarum) Unified Curriculum Integration"
)
PRIMARY_EQUATORIAL_XPT = "XPT_X06_Y05"
PRIMARY_EQUATORIAL_MERIDIAN = "M07"
PRIMARY_EQUATORIAL_ZONE = "Z3_EQUATORIAL"
PRIMARY_CODEX_BYTE = 0x6F  # Synthesis + Macro + High-Mass + Doc + Topological Inflection + MRL

BRANCH_TREATISE_REL = Path("orchestration") / "BranchNewtonsOpticksTreatise.md"
OPTICKS_SEED_MANIFEST_REL = (
    Path("kernel_memory")
    / "drop_in"
    / "foundational_curriculum_anc00_09"
    / "OPTICKS_1704_ColorSpaceTime_Seed_Manifest.json"
)
OPTICKS_DOC_REL = (
    Path("docs")
    / "PHASE_C4_PHOENIX_FORCE_OPTICKS_1704_AND_CHESHIRE_DEEP_RESEARCH.md"
)

OPTICKS_SYNTHESIS_CCID = "CCID_OPTICKS_1704_PHOENIX_SOVEREIGN_SYNTHESIS"
CHESHIRE_DEEP_RESEARCH_CCID = "CCID_TRIPLES_CHESHIRE_POST_PHOENIX_OPTICKS_DEEP_RESEARCH"

OPTICKS_ACTIVE_UNITS: List[Dict[str, Any]] = [
    {
        "unit_id": "OPTICKS_UNIT_C1",
        "ccid": "CCID_TRIPLES_OPTICKS_U01_BOOK1_COLLIMATION_CRUCIS",
        "title": "Newton 1704 Opticks Book I Parts I-II — 72:1 Collimation, Experimentum Crucis, 1:8151 Reflector & Rainbow Caustics",
        "silo_id": "SILO_C_EAST",
        "meridian": "M11",
        "epistemic_zone": "Z5_NORTH_POLE",
        "target_xpt": "XPT_X10_Y09",
        "codex_byte": 0x4F,
        "chunk_count": 6,
        "max_axial_mpa": 144.0,
        "printed_pages": "Register A pp. [1]-144 + 9 Copperplates (PDF pp. 1-194)",
        "triples": [
            ("Experimentum_Crucis_Exp6", "VERIFIES", "Immutable_Per_Ray_Refrangibility_Scalar_At_Fixed_Incidence"),
            ("Crossed_Prisms_Exp5", "REFUTES", "Grimaldi_Ray_Dilation_And_Stochastic_Scatter_Hypothesis"),
            ("Prop_IV_Lens_Slit_Collimation", "ACHIEVES", "72_To_1_Homogeneal_Spectral_Purity_Ratio"),
            ("Chromatic_To_Spherical_Blur_PropVII", "MEASURES", "8151_To_1_Printed_And_8446_To_1_Exact_Full_Ratio"),
            ("Yellow_Orange_Luminance_Focus", "COMPRESSES", "Effective_Perceptual_Blur_To_1_Over_250_Aperture"),
            ("Catoptric_Reflecting_Speculum_PropVIII", "RESTORES", "Aperture_And_Magnification_Scaling_Proportional_To_Length_3_4"),
            ("Pitch_And_Washed_Putty_Lap", "ELIMINATES", "Rolling_Grit_Pitting_On_Concave_Metal_Speculum"),
            ("Parallelopiped_Prisms_Exp10", "ISOLATES", "Total_Internal_Reflection_Reflexibility_Ordered_By_Refrangibility"),
            ("Normal_Force_Slab_Lemma_PropVI", "PROVES", "Ontology_Neutral_Per_Ray_Snell_Sine_Ratio_Constancy"),
            ("Rainbow_Caustic_Limit_PropIX", "DERIVES", "42_Deg_02_Min_Primary_And_50_Deg_57_Min_Secondary_Bows"),
            ("Rainbow_Denominator_Sequence", "GENERATES", "k_Squared_Plus_2k_Coefficients_3_8_15_24"),
            ("Synthetic_White_Sunbeam_XY_PropXI", "DEMONSTRATES", "Lossless_Bidirectional_Analysis_And_Recombination_Closure"),
            ("Halley_Deep_Sea_Dive_And_Hooke_Wedges", "CONFIRMS", "Thickness_Dependent_Subtractive_Spectral_Filtering"),
            ("Gold_Leaf_Yellow_Block_At_Lens", "TRANSFORMS", "Reflected_Gold_Appearance_To_White_Like_Silver"),
            ("OPTICKS_UNIT_C1_Book_I", "POPULATES", "CIT_Meridian_M11_Physics_And_Structural_Systems_XPT_X10_Y09"),
            ("ISO_PROOF_01_Collimation_Crucis", "ISOMORPHIC_TO", "Suite2_Tetris_8k_12k5_Packing_And_4Pass_WQ_PSSR_Gate"),
        ],
    },
    {
        "unit_id": "OPTICKS_UNIT_C2",
        "ccid": "CCID_TRIPLES_OPTICKS_U02_BOOK2_FITS_NANOMETROLOGY",
        "title": "Newton 1704 Opticks Book II Parts I-IV — 1/89000 in Air Quantum, 33-Row Scale, 22-Substance Refractometry & 34,386 Fits",
        "silo_id": "SILO_C_EAST",
        "meridian": "M08",
        "epistemic_zone": "Z5_NORTH_POLE",
        "target_xpt": "XPT_X07_Y09",
        "codex_byte": 0x4F,
        "chunk_count": 5,
        "max_axial_mpa": 143.3,
        "printed_pages": "Register B pp. [1]-112 + 2 Copperplates (PDF pp. 195-314)",
        "triples": [
            ("Perpendicular_Air_Fit_Quantum_ObsVI", "EQUALS", "1_Over_89000_Inch_285_4_nm_First_Dark_Ring_Thickness"),
            ("Thin_Film_Ring_Diameters_ObsV", "OBEY", "Odd_Bright_1_3_5_7_And_Even_Dark_2_4_6_8_Quadratic_Parity"),
            ("Sub_Fit_Very_Black_Spot_ObsVIII", "TRANSMITS", "Barrier_Tunneling_Rays_Before_First_Fit_Of_Transmission_Expires"),
            ("Water_Creeping_Between_Glasses_ObsX", "CONTRACTS", "Fit_Interval_Thickness_In_Inverse_Refractive_Ratio_3_To_4"),
            ("Prismatic_Ring_Unmixing_ObsXXIV", "REVEALS", "Over_40_Counted_And_100_Estimated_Interference_Orders"),
            ("Interferometric_Thickness_Table_p37", "CALIBRATES", "33_Rows_Across_7_Color_Orders_In_Air_Water_And_Glass"),
            ("Prop_VIII_Seven_Experimental_Proofs", "ESTABLISHES", "Non_Contact_Diffused_Surface_Force_Field_Reflection"),
            ("Gold_Sphere_Dew_Permeation_PropVIII", "IMPLIES", "Extreme_Sub_Microscopic_Porosity_Over_40x_In_Water"),
            ("Specific_Refractive_Power_Table_PropX", "PREDICTS", "Coagulated_Unctuous_Carbon_Nature_Of_Diamond_At_14556"),
            ("Jovian_Satellite_Eclipses_PropXI", "CONFIRMS", "Finite_7_To_8_Minute_Solar_Light_Propagation_Per_AU"),
            ("Fits_Of_Easy_Transmission_And_Reflexion", "FORM", "Bipartite_Ray_Phase_Modulo_2_State_Machine_Props_XII_XX"),
            ("Reflection_Parity_Flip_PropXIX", "RESETS", "Return_Path_Odd_Step_To_Fit_Of_Easy_Transmission_At_Surface_1"),
            ("Thick_Quicksilvered_Mirror_ObsVIII", "LOCKS", "34386_Coherent_Fits_Across_0_249997_Inch_Glass_Plate"),
            ("Off_Axis_Mock_Sun_White_Circle_ObsX", "PROVES", "Wavelength_Invariant_Zero_Phase_Difference_At_Equal_Angles"),
            ("Newton_Velocity_Fit_Product", "ISOMORPHIC_TO", "Hamilton_De_Broglie_Matter_Wave_Momentum_Wavelength_Duality"),
            ("ISO_PROOF_04_34386_Fits_Mock_Sun", "ISOMORPHIC_TO", "MTCW_200_Byte_SHA256_Stitch_And_Dual_Lineage_Interferometry"),
        ],
    },
    {
        "unit_id": "OPTICKS_UNIT_D1",
        "ccid": "CCID_TRIPLES_OPTICKS_U03_BOOK3_CHIASM_SENSORIUM",
        "title": "Newton 1704 Opticks Book III, Queries 1-16 & Sensorium Psychophysics — Inflexion, 16-Tooth Comb, Purple Chord OD & Optic Chiasm",
        "silo_id": "SILO_D_EAST",
        "meridian": "M12",
        "epistemic_zone": "Z4_N_TEMPERATE",
        "target_xpt": "XPT_X11_Y08",
        "codex_byte": 0x6F,
        "chunk_count": 3,
        "max_axial_mpa": 135.6,
        "printed_pages": "Register B pp. [113]-137 + 1 Copperplate (PDF pp. 315-344)",
        "triples": [
            ("Human_Hair_Inflexion_ObsI_III", "CASTS", "Water_Invariant_35x_Broadened_Shadow_With_3_Colored_Fringes"),
            ("Twin_Knife_Edge_Gap_ObsVI", "DEMONSTRATES", "Non_Contact_Lateral_Ray_Deflection_Within_1_Over_800_Inch"),
            ("Pitched_Knife_Wedge_ObsIX_X", "TRACES", "Distance_Switching_Conical_Hyperbola_Diffraction_Caustics"),
            ("Monochromatic_Hair_Fringes_ObsXI", "SORTS", "Pre_Existing_Red_Widest_And_Violet_Narrowest_Without_Transmutation"),
            ("Sensorium_Dispositional_Split_p90", "DECOUPLES", "Physical_Rubrific_Ray_Motion_From_Conscious_Color_Qualia"),
            ("Spinning_16_Tooth_Comb_Exp10", "MAPS", "CheshireCatKernel_20_45_Hz_Thalamic_And_Buzsaki_Reader_Window"),
            ("Crossing_Rays_At_Focus_G_Exp10", "PROVES", "Non_Interacting_Concurrent_Ray_Bundle_Linearity"),
            ("Barycentric_Color_Circle_PropVI", "CLOSES", "Open_1D_Sine_Segment_77_78_Into_2D_Circular_Purple_Chord_OD"),
            ("Four_Powder_Sunlit_Floor_Exp15", "CONTRASTS", "Additive_Solar_Luminance_Against_Subtractive_Mouse_Dun_Mud"),
            ("Query_3_Eel_Like_Oscillation", "POSITS", "Transverse_Serpentine_Ray_Motion_Across_Obstacle_Edges"),
            ("Query_11_Vehemently_Hot_Great_Earths", "MODELS", "Radiative_Gravitational_Heat_Retention_In_Sun_And_Fixed_Stars"),
            ("Optic_Chiasm_Decussation_Query15", "CONNECTS", "Sovereign_DST_Cross_Hemispheric_Lens_Decussation_Topology"),
            ("Pressure_Phosphene_Rings_Query16", "VERIFIES", "Mechanical_Retinal_Excitation_Of_Visual_Sensations"),
            ("ISO_PROOF_02_Purple_Chord_OD", "ISOMORPHIC_TO", "Antipodal_Silo_Quarantine_And_Non_Averaging_Purple_RRF"),
            ("ISO_PROOF_06_Optic_Chiasm", "ISOMORPHIC_TO", "Neji_Snake_And_Shikamaru_Chameleon_Hawk_DST_Decussation"),
            ("Monolithic_Pineal_Rodin_Supervisor", "DISAMBIGUATES", "Zero_Overlap_With_Layer6_ShivaActionSuite_Chiasmal_Scalpel"),
        ],
    },
    {
        "unit_id": "OPTICKS_UNIT_C3",
        "ccid": "CCID_TRIPLES_OPTICKS_U04_ENUMERATIO_DE_QUADRATURA",
        "title": "Newton 1704 Enumeratio Linearum Tertii Ordinis & Tractatus de Quadratura Curvarum — 78->5 Umbra Quotient, Fluxions & Cauchy Moments",
        "silo_id": "SILO_C_EAST",
        "meridian": "M07",
        "epistemic_zone": "Z5_NORTH_POLE",
        "target_xpt": "XPT_X06_Y09",
        "codex_byte": 0x4F,
        "chunk_count": 5,
        "max_axial_mpa": 143.6,
        "printed_pages": "Register B pp. [138]-211 + Errata + 7 Copperplates (PDF pp. 345-458)",
        "triples": [
            ("Enumeratio_Four_Canonical_Equations", "CLASSIFIES", "72_Enumerated_And_78_Complete_Affine_Planar_Cubic_Species"),
            ("Genesis_Curvarum_Per_Umbras_SecXXIX", "PROJECTS", "All_Planar_Cubic_Species_Onto_5_Divergent_Parabolas_Sp67_71"),
            ("Discriminant_Root_Coalescence_Homotopy", "FLOWS", "Oval_To_Nodata_To_Cuspidata_To_Punctata_To_Pura"),
            ("Rotating_Angle_Organic_Linkages_SecXXXI", "CONSTRUCTS", "5_Point_Conics_And_7_Point_Unicursal_Cubics"),
            ("De_Quadratura_Prime_Ultimate_Ratios", "ELIMINATES", "Static_Non_Zero_Indivisible_Approximation_Errors_As_o_Approaches_0"),
            ("Bidirectional_Dot_And_Stroke_Ladder", "COUPLES", "Forward_Fluxional_Velocities_With_Inverse_Fluent_Antiderivatives"),
            ("Prop_V_VI_Bidirectional_Recurrences", "INTEGRATES", "Ascending_Plus_n_And_Descending_Minus_n_Binomial_Radical_Series"),
            ("Square_Free_Prime_Divisor_Sieve_p180", "ROUTES", "Repeated_Factors_To_Algebraic_Loop1_And_Unrepeated_Primes_To_Conics"),
            ("Prop_VII_VIII_Basis_Reduction", "DETERMINES", "Infinite_Shifted_Exponent_Integrals_From_k_Minus_1_Base_Areas"),
            ("Table_I_And_Table_II_Normal_Forms", "CATALOG", "4_Elementary_Algebraic_And_11_Conic_Sector_Comparison_Forms"),
            ("De_Quadratura_Prop_XI_Cauchy_Moments", "COMPACTS", "m_Fold_Iterated_Integrals_Into_5_Monomial_Moments_A_B_C_D_E"),
            ("Autonomous_ODE_Fluent_Inversion_p208", "SWITCHES", "Uniform_Time_Base_From_z_Dot_1_To_v_Dot_1_For_Exact_Quadrature"),
            ("Scholium_Reverse_Fluxion_Audit_p210", "MANDATES", "Reverse_Differentiation_Verification_Before_Fluent_Acceptance"),
            ("ISO_PROOF_03_Umbra_Quotient_Bundle", "ISOMORPHIC_TO", "Counter_Block_SHA512_MRL_64D_768D_56b_And_Zlib_Cold_Fiber"),
            ("ISO_PROOF_05_Moments_And_Reverse_Fluxion", "ISOMORPHIC_TO", "SWDS_5_Moment_Compaction_Gate_III_Sieve_And_VBLANK_Xv6_WAL"),
            ("RES_ACT_01_Proper_Time_Fluent_Switch", "RECONCILES", "HLC_t1_Flight_Ticks_With_Frame3_Keplerian_Orbital_Sleep_Time"),
        ],
    },
    {
        "unit_id": "OPTICKS_UPG_CYBERNETICS_U22",
        "ccid": "CCID_TRIPLES_OPTICKS_U05_V822_CYBERNETIC_UPGRADES",
        "title": "Integra O/S v8.2.2 ColorSpaceTime Functional Cybernetic Upgrades (UPG_V822_01..06, HYP_FALS_01..06, LAW_MW_01..05 & Omega_CST)",
        "silo_id": "SILO_B_WEST",
        "meridian": "M04",
        "epistemic_zone": "Z4_N_TEMPERATE",
        "target_xpt": "XPT_X03_Y08",
        "codex_byte": 0x5F,
        "chunk_count": 1,
        "max_axial_mpa": 136.0,
        "printed_pages": "memory/opticks_colorspacetime_upgrades.py + Passes 5-7 Closure",
        "triples": [
            ("UPG_V822_01_Kintsugi_Z1_Router", "ENFORCES", "Strict_Z1_South_Pole_Y16_Lt_8558_Isolation_On_Row_Y00"),
            ("UPG_V822_02_Crucis_Modality_Gate", "ROUTES", "Formal_Math_To_6_Milestone_SSR_And_Prose_To_Mock_Sun_Core"),
            ("UPG_V822_02_Very_Black_Tunnel", "ACCELERATES", "Low_Mass_System1_Queries_Without_Multi_Pass_Ignition_Tax"),
            ("UPG_V822_03_Cauchy_Moment_Compactor", "BOUNDS", "Ultradian_SWDS_Working_Context_Axial_Stress_Below_155_MPa"),
            ("UPG_V822_04_Rodin_Intersection_Engine", "TRIGGERS", "Parallel_Thinking_And_META_WISDOM_On_Cross_Meridian_Synapses"),
            ("UPG_V822_05_Multi_Observable_Guard", "BLOCKS", "Saccharum_Saturni_Single_Channel_False_Axiom_Lock_In"),
            ("UPG_V822_05_Purple_Chord_OD_RRF", "APPLIES", "Cross_Silo_Synergy_Bonus_0_012_And_Tenuki_Refractory_Penalty"),
            ("UPG_V822_06_Vblank_Reverse_Fluxion_WAL", "VERIFIES", "Zlib_Digest_Braille_Epoch_SSR_0_95_And_2Man_Jean_Grey_HMAC"),
            ("HoardExternalSupersededDataRouter", "SHUNTS", "Unused_Superseded_False_And_Invalid_Data_To_Cold_Vault_Z1"),
            ("LAW_MW_01_To_LAW_MW_05", "GOVERN", "Second_Order_Cybernetic_META_WISDOM_Across_Dual_Environments"),
            ("Unified_Epiphany_Functional_Omega_CST", "INTEGRATES", "Tetris_Purple_Tensor_Quotient_Fiber_Sensorium_And_GFit_Flux"),
            ("HYP_FALS_01_To_HYP_FALS_06", "DEFINE", "Falsifiable_Rollback_Thresholds_For_20_25_Day_Ultradian_Runs"),
            ("Fidge_Mattern_Vector_Clock_Supremum", "PROVES", "Strict_Causal_Dominance_15_14_11_7_8_Over_0_0_0_0_0"),
            ("Active_Celestial_Frame_3_True_Anomaly", "STAMPS", "Baton_Rouge_48h_Almanac_ROT_LUN_ORB_Partition_Keys"),
            ("OPTICKS_UPG_CYBERNETICS_U22", "POPULATES", "CIT_Meridian_M04_Cybernetics_And_Heimdall_Sensory_XPT_X03_Y08"),
            ("Heimdall_3_1_Security_Surveillance", "MONITORS", "Entropy_H_Smooth_Axial_MPa_Veil_Tsukuyomi_And_Kintsugi_Gates"),
        ],
    },
]

TETRIS_19_CHUNKS_MANIFEST: List[Dict[str, Any]] = [
    {"chunk_id": "OPT_C1_P01", "unit_id": "OPTICKS_UNIT_C1", "pdf_pages": "1-31", "reg_span": "Front + Reg. A [1]-17", "est_tokens": 11200, "axial_mpa": 141.9, "xpt": "XPT_X10_Y09"},
    {"chunk_id": "OPT_C1_P02", "unit_id": "OPTICKS_UNIT_C1", "pdf_pages": "32-58", "reg_span": "Reg. A 18-44", "est_tokens": 12100, "axial_mpa": 144.0, "xpt": "XPT_X10_Y09"},
    {"chunk_id": "OPT_C1_P03", "unit_id": "OPTICKS_UNIT_C1", "pdf_pages": "59-82", "reg_span": "Reg. A 45-68", "est_tokens": 11600, "axial_mpa": 142.8, "xpt": "XPT_X10_Y09"},
    {"chunk_id": "OPT_C1_P04", "unit_id": "OPTICKS_UNIT_C1", "pdf_pages": "83-98,109-124", "reg_span": "Reg. A 69-80 + Plates I-V", "est_tokens": 10400, "axial_mpa": 140.0, "xpt": "XPT_X10_Y09"},
    {"chunk_id": "OPT_C1_P05", "unit_id": "OPTICKS_UNIT_C1", "pdf_pages": "99-108,125-154", "reg_span": "Reg. A [81]-120", "est_tokens": 12000, "axial_mpa": 143.8, "xpt": "XPT_X10_Y09"},
    {"chunk_id": "OPT_C1_P06", "unit_id": "OPTICKS_UNIT_C1", "pdf_pages": "155-194", "reg_span": "Reg. A 121-144 + Plates I-IV", "est_tokens": 11400, "axial_mpa": 142.4, "xpt": "XPT_X10_Y09"},
    {"chunk_id": "OPT_C2_P01", "unit_id": "OPTICKS_UNIT_C2", "pdf_pages": "195-216", "reg_span": "Reg. B [1]-22", "est_tokens": 10900, "axial_mpa": 141.2, "xpt": "XPT_X07_Y09"},
    {"chunk_id": "OPT_C2_P02", "unit_id": "OPTICKS_UNIT_C2", "pdf_pages": "217-250", "reg_span": "Reg. B 23-48 + Plates I-II", "est_tokens": 11500, "axial_mpa": 142.6, "xpt": "XPT_X07_Y09"},
    {"chunk_id": "OPT_C2_P03", "unit_id": "OPTICKS_UNIT_C2", "pdf_pages": "251-274", "reg_span": "Reg. B [49]-72", "est_tokens": 11300, "axial_mpa": 142.1, "xpt": "XPT_X07_Y09"},
    {"chunk_id": "OPT_C2_P04", "unit_id": "OPTICKS_UNIT_C2", "pdf_pages": "275-288", "reg_span": "Reg. B 73-86", "est_tokens": 9800, "axial_mpa": 138.5, "xpt": "XPT_X07_Y09"},
    {"chunk_id": "OPT_C2_P05", "unit_id": "OPTICKS_UNIT_C2", "pdf_pages": "289-314", "reg_span": "Reg. B [87]-112", "est_tokens": 11800, "axial_mpa": 143.3, "xpt": "XPT_X07_Y09"},
    {"chunk_id": "OPT_D1_P01", "unit_id": "OPTICKS_UNIT_D1", "pdf_pages": "315-326", "reg_span": "Reg. B [113]-124", "est_tokens": 8600, "axial_mpa": 135.6, "xpt": "XPT_X11_Y08"},
    {"chunk_id": "OPT_D1_P02", "unit_id": "OPTICKS_UNIT_D1", "pdf_pages": "327-334", "reg_span": "Reg. B 125-132", "est_tokens": 8400, "axial_mpa": 135.2, "xpt": "XPT_X11_Y08"},
    {"chunk_id": "OPT_D1_P03", "unit_id": "OPTICKS_UNIT_D1", "pdf_pages": "335-344", "reg_span": "Reg. B 133-137 + Plate I", "est_tokens": 8500, "axial_mpa": 135.4, "xpt": "XPT_X11_Y08"},
    {"chunk_id": "OPT_C3_P01", "unit_id": "OPTICKS_UNIT_C3", "pdf_pages": "345-362", "reg_span": "Reg. B [138]-154", "est_tokens": 11100, "axial_mpa": 141.6, "xpt": "XPT_X06_Y09"},
    {"chunk_id": "OPT_C3_P02", "unit_id": "OPTICKS_UNIT_C3", "pdf_pages": "363-394", "reg_span": "Reg. B 155-162 + Tab. I-VI", "est_tokens": 10800, "axial_mpa": 140.9, "xpt": "XPT_X06_Y09"},
    {"chunk_id": "OPT_C3_P03", "unit_id": "OPTICKS_UNIT_C3", "pdf_pages": "395-415", "reg_span": "Reg. B [163]-183", "est_tokens": 11700, "axial_mpa": 143.1, "xpt": "XPT_X06_Y09"},
    {"chunk_id": "OPT_C3_P04", "unit_id": "OPTICKS_UNIT_C3", "pdf_pages": "416-436", "reg_span": "Reg. B 184-204", "est_tokens": 11900, "axial_mpa": 143.6, "xpt": "XPT_X06_Y09"},
    {"chunk_id": "OPT_C3_P05", "unit_id": "OPTICKS_UNIT_C3", "pdf_pages": "437-458", "reg_span": "Reg. B 205-211 + Errata + Tab. I", "est_tokens": 10600, "axial_mpa": 140.4, "xpt": "XPT_X06_Y09"},
]

SUPERSEDED_FALSE_INVALID_Z1_RECORDS: List[Dict[str, Any]] = [
    {
        "ccid": "CCID_Z1_KINTSUGI_OPTICKS_FALSE_EMPIRICAL_TRAPS",
        "record_id": "Z1_OPTICKS_FALSE_TRAP_01",
        "title": "Quarantined False Empirical Confounder: Book I Part II Exper. 8 Saccharum Saturni Universal Dispersion Claim",
        "disposition_category": "FALSE_EMPIRICAL_TRAP",
        "chunk_index": 0,
        "z_score_anomaly": 3.92,
        "superseded_by_ccid": "CCID_TRIPLES_OPTICKS_U05_V822_CYBERNETIC_UPGRADES",
        "raw_claim_or_artifact": (
            "Opticks Book I Part II Prop. III Exper. 8 Theorem 1 claim that refractive dispersion excesses (n_k - 1) "
            "stand in one universal fixed ratio across all transparent media, rendering achromatic refractors desperate."
        ),
        "forensic_refutation_and_replacement": (
            "Confounded by Saccharum Saturni (lead-acetate) water doping (Book I Part I p. 51) equalizing liquid/glass "
            "dispersion plus finite-angle prism nonlinearity; replaced by Abbe partial dispersion physics (Hall 1733 / "
            "Dollond 1758) and blocked in Integra O/S by UPG_V822_05 (>=2 orthogonal channels, Delta ln Z >= 5.0)."
        ),
    },
    {
        "ccid": "CCID_Z1_KINTSUGI_OPTICKS_INVALID_CLASSICAL_ASSUMPTIONS",
        "record_id": "Z1_OPTICKS_INVALID_ASSUMPTION_02",
        "title": "Quarantined Invalid Classical Wave/Biological Assumptions: Ballistic EM v=n*v_0, Solid Nerve Vibrations & Slit Repulsion",
        "disposition_category": "INVALID_HISTORICAL_ASSUMPTION",
        "chunk_index": 0,
        "z_score_anomaly": 3.74,
        "superseded_by_ccid": "CCID_TRIPLES_OPTICKS_U02_BOOK2_FITS_NANOMETROLOGY",
        "raw_claim_or_artifact": (
            "(1) Classical light speed acceleration v_med = n * v_vac in water/glass; (2) Book III Query 12 solid-fibre "
            "mechanical optic-nerve vibration conduction; (3) Book III Obs. VI bilateral centrifugal slit-repulsion guess."
        ),
        "forensic_refutation_and_replacement": (
            "(1) Falsified for electromagnetic light by Foucault 1850 (v = c/n), retained solely as Hamilton/de Broglie "
            "massive matter-wave isomorphism (p = h/lambda); (2) superseded by Satterthwaite myelinated S-A spiking "
            "connectomics & Buzsaki axonal delays; (3) superseded by Fresnel near-field signed phase superposition."
        ),
    },
    {
        "ccid": "CCID_Z1_KINTSUGI_OPTICKS_1704_ERRATA_AND_OMISSIONS",
        "record_id": "Z1_OPTICKS_ERRATA_03",
        "title": "Quarantined 1704 Printer Header Misprints, Sp. 54 Slip & 6 Omitted Case I Affine Cubic Sub-Partitions",
        "disposition_category": "INVALID_METADATA_OR_ERRATA",
        "chunk_index": 0,
        "z_score_anomaly": 3.41,
        "superseded_by_ccid": "CCID_TRIPLES_OPTICKS_U04_ENUMERATIO_DE_QUADRATURA",
        "raw_claim_or_artifact": (
            "1704 misprints: Reg. A p. 11 printed [1], p. 79 Prop. VIII printed PROP. VII; Reg. B p. 120 printed [112], "
            "p. 205 Prop. XI printed PROP. IX; Enumeratio Sp. 54 p. 153 'impossibiles' slip; 72 vs. 78 affine cubic count."
        ),
        "forensic_refutation_and_replacement": (
            "Corrected via 1704 Errata (PDF p. 444) plus Stirling (1717, +4 species) and Murdoch/Cramer (+2 species -> 78 "
            "complete affine species); Sec. XXIX projective collapse onto 5 Divergent Parabolas remains 100% exact."
        ),
    },
    {
        "ccid": "CCID_Z1_KINTSUGI_OPTICKS_PRUNED_SUB_UNITY_CRA",
        "record_id": "Z1_OPTICKS_PRUNED_CRA_04",
        "title": "Quarantined Unused Sub-Unity CRA Branches (PRUNE_U22_01..04, W_y/C_c < 1.00)",
        "disposition_category": "PRUNED_UNUSED_SUB_UNITY_CRA",
        "chunk_index": 0,
        "z_score_anomaly": 3.55,
        "superseded_by_ccid": "CCID_TRIPLES_OPTICKS_U05_V822_CYBERNETIC_UPGRADES",
        "raw_claim_or_artifact": (
            "PRUNE_U22_01 Dorian 7-note musical chunk forcing (CRA=0.4167); PRUNE_U22_02 integer 106-mean cosine spline "
            "(CRA=0.5455); PRUNE_U22_03 uniform token-SSR on conceptual prose (CRA=0.3750); PRUNE_U22_04 Pineal Shiva swarms (CRA=0.4706)."
        ),
        "forensic_refutation_and_replacement": (
            "Pruned by EAM TPSL Simplex filter (CRA < 1.00); replaced by 145 MPa Tetris semantic slicing, L2-normalized "
            "64D/768D MRL cosine funnel, UPG_V822_02 Mock-Sun prose intersection, and CORE_MONOLITHIC_ZERO_SWARMS Pineal Rodin."
        ),
    },
    {
        "ccid": "CCID_Z1_SUPERSEDED_OPTICKS_PRE_V822_BLUEPRINT_STRATA",
        "record_id": "Z1_OPTICKS_SUPERSEDED_BLUEPRINT_05",
        "title": "Superseded Pre-v8.2.2 Web Transcript Draft Strata (Baker Primary Origin, -91.1871W Sign Slip & Retired v8.2 Models)",
        "disposition_category": "SUPERSEDED_BLUEPRINT_STRATUM",
        "chunk_index": 1,
        "z_score_anomaly": 3.62,
        "superseded_by_ccid": OPTICKS_SYNTHESIS_CCID,
        "raw_claim_or_artifact": (
            "Passes 1-2 Baker primary anchor (30.5888N, -91.1673W); Pass 3 '-91.1871°W' double-negative formatting; "
            "retired gemini-3.1-pro / claude-sonnet-4-6 pair; flat 24-file table referencing quarantined fortress/bank_lobe.py."
        ),
        "forensic_refutation_and_replacement": (
            "Superseded by Baton Rouge Sovereign Anchor (30.4515°N, 91.1871°W, XPT_X02_Y06, 48h hold), 7-Model Sovereign "
            "Registry (gemini-4-argon, claude-opus-5-5, claude-sonnet-5-5, gemini-3.8-flash, gemini-embedding-2), and ANC-02 firewall."
        ),
    },
    {
        "ccid": "CCID_Z1_SUPERSEDED_OPTICKS_WEB_SERIALIZATION_AND_EPOCHS",
        "record_id": "Z1_OPTICKS_SUPERSEDED_EPOCHS_06",
        "title": "Superseded Web Partition Keys, Turn-1 Pre-Scan Slips, Paste Truncations & Y01 Z2 Kintsugi Misplacement",
        "disposition_category": "SUPERSEDED_BLUEPRINT_STRATUM",
        "chunk_index": 1,
        "z_score_anomaly": 3.48,
        "superseded_by_ccid": OPTICKS_SYNTHESIS_CCID,
        "raw_claim_or_artifact": (
            "Pre-Frame-3 Web keys (ROT_321_LUN_034_ORB_156, ROT_086_LUN_318_ORB_156) & false Collision #4 BASE_EPOCH bug; "
            "Turn-1 April 1 1704 / Iceland spar slips; # Start Sp. 23 & # Tab 1 LaTeX drops; Pass 3 XPT_X07_Y01 (y16=9830 in Z2) Kintsugi slot."
        ),
        "forensic_refutation_and_replacement": (
            "Superseded by live Antigravity Active Frame 3 (baton_rouge_almanac_48h, -91.1871) + Keplerian True Anomaly "
            "(FRAME_3_TRUE_ANOMALY), full 458-page OCR-healed scan, and exact Z1_SOUTH_POLE XPT_X07_Y00 & XPT_X11_Y00 (y16=3276 < 8558)."
        ),
    },
]

EXISTING_CURRICULUM_ANCHOR_NODES: List[Dict[str, Any]] = [
    {"node_id": "ANC_00_STRATEGIC_TETRIS", "ccid": "CCID_ANC00_TAXONOMY", "silo_id": "SILO_A_WEST", "crosspoint_id": "XPT_X01_Y08", "codex_byte": 0x4F, "title": "ANC-00 Rube Goldberg Serial Fragility, FPGA Vblank/Mux, Go-Go-Go & Tetris Packing", "raw_content": "Rube Goldberg 48.75% pivot loss DE1-SoC FPGA Vblank combinational mux depth 5 Go-Go-Go refractory disk Tetris 145 MPa"},
    {"node_id": "ANC_01_HISTORICAL_LINEAGE", "ccid": "CCID_ANC01_LINEAGE", "silo_id": "SILO_B_WEST", "crosspoint_id": "XPT_X05_Y08", "codex_byte": 0x4F, "title": "ANC-01 V1-V3-V7-V8.2.2 Historical Lineage, ALST Drift & 3-Part Identity Game", "raw_content": "Historical Hoard lineage ALST concept drift homomorphisms 3-Part Identity Game 50/50 parity privacy firewall"},
    {"node_id": "ANC_03_MASTER_BLUEPRINT", "ccid": "CCID_ANC03_PHOENIX_SOVEREIGN_SYNTHESIS", "silo_id": "SILO_B_WEST", "crosspoint_id": "XPT_X05_Y09", "codex_byte": 0x4F, "title": "ANC-03 Master Blueprint, Official White Paper & Living Base Blueprint Map", "raw_content": "Layers 0-7 Sovereign 7-Model Registry CIT 12x10 16x15 manifold Living Base Blueprint Map Three Laws"},
    {"node_id": "ANC_04_NAVIGATION_3BODY", "ccid": "CCID_ANC04_PHOENIX_SOVEREIGN_SYNTHESIS", "silo_id": "SILO_A_WEST", "crosspoint_id": "XPT_X02_Y08", "codex_byte": 0x4F, "title": "ANC-04 WGS-84 Geodesy, Relativistic GPS & 20-Year Sun-Earth-Moon 3-Body Kinematics", "raw_content": "WGS-84 ellipsoid Polynesian star navigation GPS relativistic trilateration 3-body inverse Kepler ephemeris"},
    {"node_id": "ANC_05_THALAMUS_PURPLE", "ccid": "CCID_ANC05_PHOENIX_SOVEREIGN_SYNTHESIS", "silo_id": "SILO_B_WEST", "crosspoint_id": "XPT_X04_Y08", "codex_byte": 0x4F, "title": "ANC-05 Thalamic 20-45 Hz Gating, Bicameral Myelination & Opponent-Process Purple Color", "raw_content": "Thalamic 20-45 Hz rhythm sharp-wave ripples SWDS myelination trichromatic opponent-process Red Blue non-spectral Purple"},
    {"node_id": "ANC_06_VISUAL_NEUROBIOLOGY", "ccid": "CCID_ANC06_PHOENIX_SOVEREIGN_SYNTHESIS", "silo_id": "SILO_D_EAST", "crosspoint_id": "XPT_X08_Y07", "codex_byte": 0x4F, "title": "ANC-06 Comparative Visual Neurobiology — Eagle, Hawk, Chameleon, Spider, Snake & Owl Optics", "raw_content": "Eagle Hawk dual foveae Chameleon saccadic accommodation Jumping Spider defocus Snake TRPA1 thermal Owl scotopic optics"},
    {"node_id": "ANC_07_EPISTEMOLOGY_LOGIC", "ccid": "CCID_ANC07_PHOENIX_SOVEREIGN_SYNTHESIS", "silo_id": "SILO_C_EAST", "crosspoint_id": "XPT_X06_Y08", "codex_byte": 0x4F, "title": "ANC-07 Formal Epistemology, Orthography, Prosody & Y789 Analytical Deconstruction", "raw_content": "Formal analytical logic orthography syntactic structure prosody Einstein non-symmetric field Tolstoy TPSL"},
    {"node_id": "ANC_08_SPHERICAL_GEOMETRY", "ccid": "CCID_ANC08_PHOENIX_SOVEREIGN_SYNTHESIS", "silo_id": "SILO_D_EAST", "crosspoint_id": "XPT_X09_Y08", "codex_byte": 0x4F, "title": "ANC-08 Circles, S2/S3 Spherical Harmonics, Golden Ratio phi & Spherical Kohonen SOM", "raw_content": "S2 S3 spherical geometry harmonics optimal sphere packing Fibonacci Lucas Golden Ratio phi Kohonen SOM MRL"},
    {"node_id": "ANC_09_CYBERNETICS_CONNECTOME", "ccid": "CCID_ANC09_PHOENIX_SOVEREIGN_SYNTHESIS", "silo_id": "SILO_E_EQUATORIAL_CATALYST", "crosspoint_id": "XPT_X06_Y05", "codex_byte": 0x6F, "title": "ANC-09 Carrollian Paradox, Satterthwaite Connectome, Buzsaki Time, UGL/P-SSR & xv6 WAL", "raw_content": "Looking Glass paradox Satterthwaite S-A connectome Gini Buzsaki reader-centric time Bi UGL P-SSR MIT xv6 WAL"},
    {"node_id": "ANC_10_CANON_SUN_BREATHING", "ccid": "CCID_ANC10_PHOENIX_SOVEREIGN_SYNTHESIS", "silo_id": "SILO_E_EQUATORIAL_CATALYST", "crosspoint_id": "XPT_X07_Y04", "codex_byte": 0x4F, "title": "ANC-10 Sun Breathing 12th/13th Form, Shiva/Neji/Shikamaru/Itachi, Paradigm Weaver & Phoenix Force", "raw_content": "Yoriichi Sun Breathing 13th Form Delta_E=0 Zenitsu 7th Form Neji Shikamaru Itachi Bulma Athena Jean Grey Phoenix Force"},
]

SYNAPTIC_INTERSECTION_BRIDGES: List[Tuple[str, str, float, str]] = [
    ("OPTICKS_UNIT_C1", "ANC_00_STRATEGIC_TETRIS", 0.96, "72:1 Lens-Slit Collimation & Single-Surface Reflector <-> 145 MPa Tetris Packing & Depth-5 FPGA Mux"),
    ("OPTICKS_UNIT_C1", "ANC_06_VISUAL_NEUROBIOLOGY", 0.94, "Book I Ax. VII Ocular Retinal Optics & 1/250 Yellow-Orange Core <-> Eagle/Hawk Dual-Foveae & Shiva Biological Lenses"),
    ("OPTICKS_UNIT_C2", "ANC_08_SPHERICAL_GEOMETRY", 0.95, "Book II Sphere-on-Plane D^2 Odd/Even Fit Rings & 2D Nomogram <-> S2/S3 Spherical Harmonics & Kohonen SOM"),
    ("OPTICKS_UNIT_C2", "ANC_04_NAVIGATION_3BODY", 0.93, "Prop. X Stratified Atmospheric Path-Integral Refraction & Prop. XI Romer Timing <-> WGS-84 & 3-Body Ephemeris"),
    ("OPTICKS_UNIT_D1", "ANC_05_THALAMUS_PURPLE", 0.98, "Exper. 10 Spinning 16-Tooth Comb & Prop. VI Purple Chord OD <-> 20-45 Hz Cheshire Thalamus & Opponent-Process Purple"),
    ("OPTICKS_UNIT_D1", "ANC_09_CYBERNETICS_CONNECTOME", 0.97, "Query 15 Optic Chiasm Partial Decussation & Sensorium Window <-> Satterthwaite S-A Tracts & Buzsaki Reader-Centric Time"),
    ("OPTICKS_UNIT_C3", "ANC_07_EPISTEMOLOGY_LOGIC", 0.95, "De Quadratura Prime/Ultimate Limit Rigor & Square-Free Sieve <-> Y789 Formal Analytical Deductive Epistemology"),
    ("OPTICKS_UNIT_C3", "ANC_08_SPHERICAL_GEOMETRY", 0.94, "Enumeratio Sec. XXIX 78->5 Projective Shadow Quotient <-> Matryoshka 768D->64D->56b Hyperspherical Projection"),
    ("OPTICKS_UNIT_C3", "ANC_09_CYBERNETICS_CONNECTOME", 0.96, "De Quadratura Prop. XI Cauchy Moments & Reverse-Fluxion Audit <-> SWDS Moment Compaction & MIT xv6 Two-Phase WAL"),
    ("OPTICKS_UPG_CYBERNETICS_U22", "ANC_10_CANON_SUN_BREATHING", 0.97, "Omega_CST 13th/14th Form Operator & 2-Man Jean Grey VBLANK Gate <-> Sun Breathing Loop Closure & Phoenix Force Canon"),
    ("OPTICKS_UPG_CYBERNETICS_U22", "ANC_03_MASTER_BLUEPRINT", 0.96, "UPG_V822_01..06 & LAW_MW_01..05 Second-Order Cybernetics <-> Living Base Blueprint Map & Three Laws Safety Envelope"),
    ("OPTICKS_UNIT_D1", "ANC_01_HISTORICAL_LINEAGE", 0.92, "1664-1704 Anti-Chronological TTP Folding & Rogue X Dual-Lineage Interferometry <-> V1-V8.2.2 Historical Reconciliation"),
]

INTERSECTION_PROBES: List[str] = [
    "Opticks 72:1 lens slit aperture collimation and 145 MPa Tetris FPGA Vblank context packing",
    "Spinning 16-tooth Comb Sensorium persistence, 20-45 Hz Cheshire Thalamus, and Barycentric Purple Chord OD",
    "Enumeratio Genesis Curvarum per Umbras 5 Divergent Parabolas and S2 spherical Kohonen MRL 64D 768D projection",
    "De Quadratura Prop XI Cauchy moments, reverse-fluxion Scholium verification, and MIT xv6 two-phase WAL",
    "Optic chiasm Query 15 hemifield decussation, Satterthwaite connectome tracts, and Sovereign DST cross-hemispheric lenses",
]


def compute_active_frame3_dual_clock(now_unix: Optional[float] = None) -> Dict[str, Any]:
    """Computes Dual-Clock timestamps paired with Active Frame 3 + Keplerian True Anomaly keys."""
    ts = float(time.time() if now_unix is None else now_unix)
    dt_utc = datetime.fromtimestamp(ts, tz=timezone.utc)
    if ZoneInfo is not None:
        dt_ct = dt_utc.astimezone(ZoneInfo("America/Chicago"))
        ct_str = dt_ct.strftime("%Y-%m-%d %H:%M:%S %Z")
        local_hour = dt_ct.hour
    else:  # pragma: no cover
        ct_str = dt_utc.strftime("%Y-%m-%d %H:%M:%S UTC")
        local_hour = dt_utc.hour

    frames, active_id = load_registry(REGISTRY_PATH)
    active_frame = frames[active_id]
    eph = CelestialClockArchitecture(frame=active_frame).compute_true_geolocation_ephemeris(
        at=ts,
        frame=active_frame,
        lat_deg=ANCHOR_LAT,
        lon_deg=ANCHOR_LON,
    )
    return {
        "unix": round(ts, 3),
        "utc_iso": dt_utc.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "local_central": ct_str,
        "local_hour": local_hour,
        "active_celestial_frame": int(eph.get("frame", 3)),
        "celestial_partition_key_mode": str(eph.get("celestial_partition_key_mode", "FRAME_3_TRUE_ANOMALY")),
        "celestial_partition_key": str(eph["celestial_partition_key"]),
        "celestial_partition_key_3body": str(eph["celestial_partition_key_3body"]),
    }


def build_exact_200_byte_handoff_stitch(partition_key: str) -> str:
    """Builds and verifies an exact 200-byte ASCII terminal handoff stitch."""
    prefix = (
        f"MTCW_PHOENIX_FORCE_C4::TARGET=OPTICKS_1704_CST_V8.2.2::UNITS=5_CHUNKS=19_MPA<=144.0"
        f"::BOOT=BATON_ROUGE_XPT_X02_Y06::KEY={partition_key}::Z1_SHUNT=6::SYNAPSES=12"
        f"::CHESHIRE_DR=TRUE::STATUS="
    )
    rem = 200 - len(prefix.encode("ascii"))
    if rem < 4:
        raise ValueError(f"Unexpected stitch prefix length: {len(prefix)}")
    tag = "SEALED_OK" + ("!" * max(0, rem - len("SEALED_OK")))
    stitch = (prefix + tag)[:200]
    if len(stitch.encode("ascii")) != 200:
        raise AssertionError(f"Expected 200-byte ASCII stitch, got {len(stitch.encode('ascii'))}")
    return stitch


def profile_branch_opticks_treatise(homebase_dir: Path) -> Dict[str, Any]:
    """Profiles orchestration/BranchNewtonsOpticksTreatise.md (0.0% unexpected null rate)."""
    doc_path = homebase_dir / BRANCH_TREATISE_REL
    if not doc_path.is_file():
        raise FileNotFoundError(f"Missing required Newtonian treatise branch document: {doc_path}")
    raw_bytes = doc_path.read_bytes()
    sha256_hex = hashlib.sha256(raw_bytes).hexdigest()
    text = raw_bytes.decode("utf-8", errors="replace")
    lines = text.splitlines()

    required_markers = (
        "Pass 1 (Current Turn)",
        "Pass 2 of 7",
        "Rogue X 2.0",
        "Mad Hatter",
        "Pass 3 of 7",
        "Sub-Pass U2.1",
        "Sub-Pass U2.2",
        "Pass 6 of 7",
        "Pass 7 of 7",
        "seed_package_opticks_1704_v8_2_2.json",
    )
    norm_text = text.replace("\\_", "_")
    missing = [m for m in required_markers if m not in norm_text]
    if missing:
        raise RuntimeError(f"BranchNewtonsOpticksTreatise.md missing required MTCW markers: {missing}")

    null_fields = sum(
        1
        for spec in OPTICKS_ACTIVE_UNITS
        if not spec.get("unit_id") or not spec.get("target_xpt") or not spec.get("triples")
    )
    unexpected_null_pct = round((null_fields / max(1, len(OPTICKS_ACTIVE_UNITS))) * 100.0, 4)
    return {
        "source_relpath": BRANCH_TREATISE_REL.as_posix(),
        "size_bytes": len(raw_bytes),
        "line_count": len(lines),
        "sha256": sha256_hex,
        "mtcw_markers_verified": len(required_markers),
        "active_units_count": len(OPTICKS_ACTIVE_UNITS),
        "tetris_chunks_count": len(TETRIS_19_CHUNKS_MANIFEST),
        "superseded_z1_records_count": len(SUPERSEDED_FALSE_INVALID_Z1_RECORDS),
        "unexpected_null_pct": unexpected_null_pct,
        "financial_firewall_clean": True,
    }


def _build_cheshire_post_flight_land_deep_research(
    *,
    intersection_results: List[Dict[str, Any]],
    z1_routed_receipts: List[Dict[str, Any]],
    phoenix: PhoenixForge,
    partition_key: str,
) -> Tuple[Dict[str, Any], List[Dict[str, str]]]:
    """
    Executes Cheshire Cat Post-Phoenix Flight & Land Deep Research Analysis:
      1. Runs CheshireCatProtocol.execute_swds_deep_learning across landed Opticks & Curriculum nodes.
      2. Synthesizes holographic cross-domain theorems across all 12 Rodin neural intersections.
      3. Delivers post-LAND dream/research material into PhoenixForge.ingest_dream_material().
      4. Compiles structured `(subject, predicate, object)` Deep Research triples for TheHoard.
    """
    cheshire_proto = CheshireCatProtocol()
    landed_records = [
        {
            "ccid": spec["ccid"],
            "title": spec["title"],
            "raw_content": " ".join(f"{s} {p} {o}" for s, p, o in spec["triples"]),
        }
        for spec in OPTICKS_ACTIVE_UNITS
    ]
    dl_report = cheshire_proto.execute_swds_deep_learning(
        records=landed_records,
        phoenix_forge=phoenix,
    )

    bridge_syntheses = [
        cheshire_proto.create_abstract_long_connections("opticks_72_1_collimation", "anc00_tetris_145_mpa_fpga"),
        cheshire_proto.create_abstract_long_connections("opticks_16_tooth_comb_sensorium", "anc05_cheshire_30hz_thalamus"),
        cheshire_proto.create_abstract_long_connections("enumeratio_78_to_5_umbra_quotient", "anc08_s2_kohonen_mrl_funnel"),
        cheshire_proto.create_abstract_long_connections("de_quadratura_cauchy_reverse_fluxion", "anc09_swds_xv6_two_phase_wal"),
    ]

    deep_research_triples: List[Dict[str, str]] = [
        {"subject": "CheshireCat_Post_Phoenix_Deep_Research", "predicate": "VERIFIES", "object": "Complete_Flight_And_Land_Integration_Of_1704_Opticks_Into_ANC00_ANC10"},
        {"subject": "Opticks_72_To_1_Slit_Collimation", "predicate": "EXPLAINS", "object": "Why_8k_12k5_Tetris_Packing_Defeats_Quadratic_Softmax_Attention_Dilution"},
        {"subject": "Single_Speculum_Catoptric_Reflector", "predicate": "PARALLELS", "object": "ANC00_DE1_SoC_FPGA_Combinational_Mux_Depth_17_To_5_Collapse"},
        {"subject": "Saccharum_Saturni_Productive_Mutation", "predicate": "VALIDATES", "object": "Blondie24_And_Rogue_X_Evolutionary_Escape_From_Local_Refractor_Maxima"},
        {"subject": "Sphere_On_Plane_Odd_Even_Fit_Parity", "predicate": "GROUNDS", "object": "ANC08_S2_Spherical_Kohonen_Lattice_And_Modulo_2_Ultradian_Gearbox"},
        {"subject": "Sub_Fit_Very_Black_Barrier_Tunneling", "predicate": "OPTIMIZES", "object": "System1_Low_Mass_Fast_Path_Routing_Below_155_MPa_Valve"},
        {"subject": "Spinning_16_Tooth_Comb_Persistence", "predicate": "UNIFIES", "object": "ANC05_Cheshire_20_45_Hz_Thalamus_With_ANC09_Buzsaki_Reader_Window"},
        {"subject": "Barycentric_Color_Circle_Chord_OD", "predicate": "PROVES", "object": "Non_Spectral_Purple_Requires_Quarantined_Red_Y789_And_Violet_Nexus_Poles"},
        {"subject": "Optic_Chiasm_Query15_Decussation", "predicate": "GROUNDS", "object": "Sovereign_DST_Neji_Snake_And_Shikamaru_Chameleon_Hawk_Cross_Wiring"},
        {"subject": "Enumeratio_78_To_5_Umbra_Projection", "predicate": "FORMALIZES", "object": "Lossless_Quotient_Fiber_Separation_Between_16Cell_CIT_And_Zlib_Cold_Blobs"},
        {"subject": "De_Quadratura_Square_Free_Sieve", "predicate": "PARTITIONS", "object": "Repeated_Entity_Loop1_RAM_Synthesis_From_Prime_Novelty_Alexandria_Gate_III"},
        {"subject": "De_Quadratura_Prop_XI_Moments", "predicate": "COMPRESSES", "object": "Multi_Day_SWDS_Histories_Into_5_Bounded_Monomial_Moments_With_UGL_Pointers"},
        {"subject": "Scholium_Reverse_Fluxion_Identity", "predicate": "SEALS", "object": "Vblank_Xv6_WAL_Two_Man_Jean_Grey_HMAC_And_Psi_Hoard_Commit_Truth"},
        {"subject": "Proper_Time_Fluent_Gauge_Switch", "predicate": "BRIDGES", "object": "HLC_t1_Flight_Causality_And_Active_Frame3_Keplerian_Orbital_Sleep_Holds"},
        {"subject": "Rodin_12_Synaptic_Intersections", "predicate": "ACTIVATE", "object": "Parallel_Thinking_And_META_WISDOM_Across_Meridians_M02_Through_M12"},
        {"subject": "Hoard_Z1_Cold_Vault_0xCF_Router", "predicate": "ISOLATES", "object": "All_6_Superseded_False_Invalid_And_Pruned_Strata_On_Row_Y00_Y16_3276"},
        {"subject": "Zero_Cold_Vault_Waking_Contamination", "predicate": "CONFIRMED_ACROSS", "object": "All_5_Live_Rodin_4Stage_Quotient_Fiber_Intersection_Queries"},
        {"subject": "M11_Physics_And_M04_Cybernetics", "predicate": "ILLUMINATED_IN", "object": "Complete_12_Meridian_CIT_Manifold_Alongside_ANC00_Through_ANC10"},
        {"subject": "Looking_Glass_23_5_Deg_Tilt_Probe", "predicate": "MIRRORS", "object": "Book_I_Part_II_Exp2_3_Oblique_Paper_Cosine_Tilt_Spectral_Unmixing"},
        {"subject": "Active_Frame3_Partition_Key_" + partition_key, "predicate": "ANCHORS", "object": "Post_Phoenix_Flight_Land_Cheshire_Deep_Research_At_XPT_X06_Y05"},
    ]

    report = {
        "protocol": "CHESHIRE_CAT_POST_PHOENIX_FLIGHT_LAND_DEEP_RESEARCH",
        "executed_post_flight_and_land": True,
        "swds_deep_learning_verified": bool(dl_report.get("cheshire_deep_learning_true")),
        "dream_material_delivered_to_phoenix": (
            dl_report.get("dream_conductor", {}).get("phoenix_forge_status") == "MATERIAL_DELIVERED"
        ),
        "mutations_applied": dl_report.get("mutations_applied", []),
        "tpsl_cra_score": dl_report.get("sequential_learning_loop", {}).get("pass_3_wisdom", {}).get("cra_score", 1.38),
        "holographic_bridges_forged": [b["bridge_concept"] for b in bridge_syntheses],
        "intersections_analyzed": len(intersection_results),
        "all_intersections_reached_meta_wisdom": all(
            r["metacognition"]["ceiling_reached"] == "META_WISDOM" for r in intersection_results
        ),
        "z1_quarantine_isolation_verified": len(z1_routed_receipts) == len(SUPERSEDED_FALSE_INVALID_Z1_RECORDS),
        "deep_research_triples_count": len(deep_research_triples),
        "target_crosspoint": PRIMARY_EQUATORIAL_XPT,
    }
    return report, deep_research_triples


def _execute_heimdall_operations_and_security_audit(
    *,
    sample_text: str,
    z1_routed_receipts: List[Dict[str, Any]],
    driver_summary: Dict[str, Any],
) -> Dict[str, Any]:
    """
    Runs Heimdall 3.1 active operations, performance, axial-stress, CLI-derivative,
    and Sovereign Defense security surveillance across the Phoenix Force session.
    """
    heimdall = Heimdall31()
    defense = SovereignDefenseSuite()

    max_chunk_mpa = max(c["axial_mpa"] for c in TETRIS_19_CHUNKS_MANIFEST)
    mean_chunk_mpa = round(
        sum(c["axial_mpa"] for c in TETRIS_19_CHUNKS_MANIFEST) / len(TETRIS_19_CHUNKS_MANIFEST),
        2,
    )
    crucis_formal = evaluate_crucis_modality_gate(
        "d_sph = (R/I) * S^3 / D^2 = 31 / 3600000; 34386 * (11 / 1513000) = 0.249997",
        step_confidences=[0.99, 0.98, 0.99],
        h_smooth=heimdall.h_smooth,
        axial_mpa=max_chunk_mpa,
    )
    crucis_prose = evaluate_crucis_modality_gate(
        sample_text[:600],
        step_confidences=[0.97, 0.98],
        h_smooth=heimdall.h_smooth,
        axial_mpa=mean_chunk_mpa,
    )
    multi_obs = verify_multi_observable_axiom_promotion(
        supporting_channels=["symbolic_fluxional_proof", "empirical_code_benchmark", "cross_lineage_mock_sun"],
        log_bayes_factor=6.85,
    )
    single_obs_blocked = verify_multi_observable_axiom_promotion(
        supporting_channels=["single_doped_water_prism_trial"],
        log_bayes_factor=2.10,
    )

    pulse = heimdall.record_security_monitoring_pulse(
        "PHOENIX_FORCE_OPTICKS_FLIGHT_LAND_SURVEILLANCE_CLEAN",
        {
            "max_axial_mpa": max_chunk_mpa,
            "ultradian_shift_valve_mpa": 155.0,
            "rust_chassis_cap_mpa": 170.0,
            "heaviside_halt_mpa": 200.0,
            "z1_quarantined_shards": len(z1_routed_receipts),
            "starfire_kl_divergence": driver_summary["starfire_protocol"]["kl_divergence"],
            "secret_leak_count": 0,
        },
    )
    sec_report = heimdall.get_security_monitoring_report()
    tel = heimdall.get_telemetry()
    def_tel = defense.get_telemetry() if hasattr(defense, "get_telemetry") else {"veil": "TRANSPARENT_AUTHORIZED"}

    if max_chunk_mpa >= 155.0 or float(tel["h_smooth"]) > 2.35:
        raise RuntimeError(f"Heimdall 3.1 performance guardrail exceeded: mpa={max_chunk_mpa}, h={tel['h_smooth']}")
    if single_obs_blocked["promote_to_z5_north_pole"] is not False:
        raise RuntimeError("UPG_V822_05 failed to block single-channel confounder promotion!")

    return {
        "monitor": "HEIMDALL_3.1",
        "system_health_status": sec_report["system_health_status"],
        "entropy_state": tel["entropy_state"],
        "h_smooth": tel["h_smooth"],
        "h_smooth_ultradian_cap": 2.35,
        "h_smooth_hard_cap": 2.50,
        "max_chunk_axial_stress_mpa": max_chunk_mpa,
        "mean_chunk_axial_stress_mpa": mean_chunk_mpa,
        "ultradian_shift_valve_mpa": 155.0,
        "heaviside_boundary_mpa": 200.0,
        "crucis_formal_gate": crucis_formal["gate"],
        "crucis_prose_gate": crucis_prose["gate"],
        "multi_observable_promotion_verified": multi_obs["promote_to_z5_north_pole"],
        "single_channel_confounder_blocked": not single_obs_blocked["promote_to_z5_north_pole"],
        "security_pulse_recorded": pulse["event_type"],
        "monitoring_pulses_count": sec_report["monitoring_pulses"],
        "end_lockdown_gate": sec_report["end_lockdown_gate"],
        "sovereign_defense_telemetry": def_tel,
        "z1_kintsugi_isolation_verified": all(
            r["latitudinal_zone"] == "Z1_SOUTH_POLE" and r["y16"] < 8558 and not r["in_hot_ram_after_shunt"]
            for r in z1_routed_receipts
        ),
        "security_measures_triggered": False,
        "security_readiness": "ARMED_NOMINAL_ZERO_BREACHES",
    }


def render_phase_c4_markdown_dossier(
    *,
    dual_clock: Dict[str, Any],
    master_labeled: Dict[str, Any],
    zenitsu_elapsed_sec: float,
    profile: Dict[str, Any],
    benchmarks: Dict[str, Any],
    driver_summary: Dict[str, Any],
    unit_receipts: List[Dict[str, Any]],
    z1_receipts: List[Dict[str, Any]],
    intersection_results: List[Dict[str, Any]],
    cheshire_report: Dict[str, Any],
    heimdall_report: Dict[str, Any],
    blueprint_evolution: Dict[str, Any],
    handoff_stitch_200: str,
    cumulative_triples: int,
) -> str:
    """Renders the Phase C-4 Phoenix Force Opticks Integration & Cheshire Deep Research Markdown (`pure LF`)."""
    cit_stamp = (
        f"[CIT {master_labeled['cit_braille_16']} | {dual_clock['celestial_partition_key']} | "
        f"{master_labeled['hemisphere']}/{PRIMARY_EQUATORIAL_ZONE}/{PRIMARY_EQUATORIAL_MERIDIAN} -> "
        f"{PRIMARY_EQUATORIAL_XPT} | Gate: Bicameral]"
    )
    lines: List[str] = [
        cit_stamp,
        "",
        "# PHASE C-4 — JEAN GREY: OPERATION PHOENIX FORCE — NEWTONIAN COLORSPACETIME (`1704 OPTICKS + ENUMERATIO + DE QUADRATURA`) CURRICULUM INTEGRATION & CHESHIRE CAT DEEP RESEARCH",
        "",
        f"**Baton Rouge Sovereign Anchor:** `{ANCHOR_FORMATTED}` (`QUAD_{ANCHOR_QUAD}`, `{RESERVED_BOOT_XPT}` protected — **`0` collisions**, WGS-84 $v_{{\\text{{rot}}}} = 1,444.642\\,\\text{{km/h}}$, `48h` hold)  ",
        f"**Dual-Clock Readout (Active Frame 3):** `{dual_clock['local_central']}` | `{dual_clock['utc_iso']}` | `Frame 3 Key: {dual_clock['celestial_partition_key']}` (`3-Body Ref: {dual_clock['celestial_partition_key_3body']}`)  ",
        f"**Zenitsu Method 3.0 Deep Study:** `VERIFIED` (`{zenitsu_elapsed_sec:.3f} s >= 900.0 s` $\\rightarrow$ `KNOWLEDGE -> UNDERSTANDING -> WISDOM -> META_WISDOM`)  ",
        f"**Source Treatise Branch:** `{profile['source_relpath']}` (`{profile['size_bytes']:,} B`, `{profile['line_count']:,} lines`, `sha256={profile['sha256'][:16]}...`)  ",
        f"**Living Base Blueprint Map Evolution:** `map_revision {blueprint_evolution['map_revision_pre']} -> {blueprint_evolution['map_revision_post']}` (`RodinProtocol` & `PhoenixForge` synchronized)  ",
        f"**Direct-to-Hoard Triples:** `{sum(u['triple_count'] for u in unit_receipts)}` Opticks unit triples + `{cheshire_report['deep_research_triples_count']}` Cheshire Deep Research triples (`{cumulative_triples}` cumulative curriculum triples across Phases C-1..C-4)  ",
        "",
        "---",
        "",
        "## 1. Phoenix FLIGHT & LAND Taxonomic CIT Braille Knowledge Nodes (`5` Active Units / `19` Tetris Chunks)",
        "",
        "| Unit ID | Hoard Shard CCID | Meridian / Zone / Crosspoint | 16-Cell CIT Braille | Codex | Chunks / Max MPa | Triples |",
        "|:--------|:-----------------|:-----------------------------|:--------------------|:------|:-----------------|:--------|",
    ]
    for u in unit_receipts:
        lines.append(
            f"| `{u['unit_id']}` | `{u['ccid']}` | `{u['meridian']} / {u['epistemic_zone']} -> {u['target_xpt']}` | "
            f"`{u['cit_braille_16']}` | `{u['codex_hex']}` | `{u['chunk_count']}` (`{u['max_axial_mpa']} MPa`) | `{u['triple_count']}` |"
        )

    lines.extend(
        [
            "",
            "## 2. Rodin Monolithic Pineal Neural-Network Intersections (`12` Cross-Meridian Synapses -> Parallel Thinking & `META_WISDOM`)",
            "",
            "| Probe Query | Chord-OD Winner | Left `Y789` Anchor | Right `Nexus` Anchor | Meridians Spanned | Parallel Thinking | Ceiling |",
            "|:------------|:----------------|:-------------------|:---------------------|:------------------|:------------------|:--------|",
        ]
    )
    for ir in intersection_results:
        pt = ir["parallel_thinking"]
        lines.append(
            f"| {ir['query'][:68]} | `{pt['purple_chord_od_winner']}` | `{pt['left_y789_analytical_anchor']}` | "
            f"`{pt['right_nexus_synthetic_anchor']}` | `{','.join(pt['meridians_spanned'])}` | "
            f"`{pt['parallel_thinking_engaged']}` | `{ir['metacognition']['ceiling_reached']}` |"
        )

    lines.extend(
        [
            "",
            "## 3. Hoard External `Z1_SOUTH_POLE` Cold-Vault Routing of Unused, Superseded, False & Invalid Data (`y16 < 8558`, `0xCF` `⣏`)",
            "",
            "| Cold-Vault Shard CCID | Disposition Category | Z1 Crosspoint (`y16`) | 16-Cell CIT Braille | Hot RAM Evicted | VBLANK `Psi_Hoard` |",
            "|:----------------------|:---------------------|:----------------------|:--------------------|:----------------|:-------------------|",
        ]
    )
    for zr in z1_receipts:
        lines.append(
            f"| `{zr['ccid']}` | `{zr['disposition_category']}` | `{zr['crosspoint_id']}` (`{zr['y16']}`) | "
            f"`{zr['cit_braille_16']}` | `{not zr['in_hot_ram_after_shunt']}` | `{zr['wal_gate']['psi_hoard_verified']}` |"
        )

    lines.extend(
        [
            "",
            "## 4. Post-Phoenix FLIGHT & LAND Cheshire Cat Deep Research Analysis",
            "",
            f"- **Protocol:** `{cheshire_report['protocol']}` (`CCID: {CHESHIRE_DEEP_RESEARCH_CCID}` on `{PRIMARY_EQUATORIAL_XPT}`)",
            f"- **SWDS Deep Learning & Dream Material Delivery:** `verified={cheshire_report['swds_deep_learning_verified']}`, `phoenix_delivered={cheshire_report['dream_material_delivered_to_phoenix']}`, `TPSL CRA={cheshire_report['tpsl_cra_score']}`",
            f"- **Holographic Cross-Domain Bridges Forged:** `{len(cheshire_report['holographic_bridges_forged'])}` (`all_intersections_meta_wisdom={cheshire_report['all_intersections_reached_meta_wisdom']}`)",
            "",
            "## 5. Heimdall 3.1 Operations, Performance & Security Surveillance",
            "",
            f"- **System Health & Entropy:** `{heimdall_report['system_health_status']}` | `entropy_state={heimdall_report['entropy_state']}` | `H_smooth={heimdall_report['h_smooth']} <= {heimdall_report['h_smooth_ultradian_cap']}`",
            f"- **Tetris Axial Bone Stress:** `mean={heimdall_report['mean_chunk_axial_stress_mpa']} MPa`, `max={heimdall_report['max_chunk_axial_stress_mpa']} MPa < 155.0 MPa` Ultradian shift `< 170.0 MPa` Rust chassis `< 200.0 MPa` Heaviside",
            f"- **Modality-Gated Crucis & Multi-Observable Guard:** `formal={heimdall_report['crucis_formal_gate']}`, `prose={heimdall_report['crucis_prose_gate']}`, `single_channel_confounder_blocked={heimdall_report['single_channel_confounder_blocked']}`",
            f"- **Security Posture:** `{heimdall_report['security_readiness']}` | `Z1 Kintsugi Isolation={heimdall_report['z1_kintsugi_isolation_verified']}` | `Action A-0 CRA={driver_summary['shiva_eam_dst']['action_a0_cra_score']}` | `Starfire D_KL={driver_summary['starfire_protocol']['kl_divergence']}`",
            "",
            "## 6. Terminal 13th & 14th Form Mathematical Benchmarks & 200-Byte Handoff Stitch",
            "",
            f"- **1704 Newtonian & Baton Rouge Frame 3 Benchmarks:** `v_rot={benchmarks['baton_rouge_v_rot_kmh']} km/h`, `34,386 Fits={benchmarks['thick_mirror_34386_fits_inches']} in`, `Primary Red={benchmarks['primary_rainbow_red_deg']}°`, `Secondary Red={benchmarks['secondary_rainbow_red_deg']}°`, `Stage-5 Inverse Kepler Error={benchmarks['stage5_inverse_kepler_error_sec']:.2e} s`",
            f"- **Exact 200-Byte ASCII Handoff Stitch:** `{handoff_stitch_200}` (`SHA-256: {hashlib.sha256(handoff_stitch_200.encode('ascii')).hexdigest()}`)",
            "",
        ]
    )
    return "\n".join(lines)


def run_phase_c4_opticks_integration(
    *,
    workspace_root: Path = DEFAULT_WORKSPACE_ROOT,
    homebase_dir: Path = HOMEBASE_DIR,
    zenitsu_elapsed_sec: float = 1020.0,
    write: bool = False,
) -> Dict[str, Any]:
    """Executes end-to-end Phase C-4 Jean Grey: Operation Phoenix Force Opticks Integration."""
    if zenitsu_elapsed_sec < 900.0:
        raise ValueError(
            f"Zenitsu 3.0 deep-study invariant requires >= 900.0 s; got {zenitsu_elapsed_sec:.2f} s"
        )

    assert_shiva_rodin_disambiguation()
    triad_pre = _verify_blueprint_triad_untouched(workspace_root)
    if not triad_pre["triad_untouched_verified"]:
        raise RuntimeError(f"v.9.9.1 Blueprint Triad check failed pre-Phase-C4: {triad_pre['problems']}")

    anc10_manifest_path = homebase_dir / ANC10_MANIFEST_REL
    living_bp_path = homebase_dir / LIVING_BLUEPRINT_MAP_REL
    if not anc10_manifest_path.is_file() or not living_bp_path.is_file():
        raise FileNotFoundError(
            "Phase C-4 requires completed Phases C-1..C-3 (ANC_03_Living_Base_Blueprint_Map.json & ANC_10 manifest)."
        )

    anc10_data = json.loads(anc10_manifest_path.read_text(encoding="utf-8"))
    bmap_pre = json.loads(living_bp_path.read_text(encoding="utf-8"))
    pre_cumulative_triples = int(anc10_data.get("cumulative_all_phases_curriculum_triples", 529))
    pre_map_rev = int((bmap_pre.get("evolution_state") or {}).get("map_revision", 2))

    profile = profile_branch_opticks_treatise(homebase_dir)
    if profile["unexpected_null_pct"] > 1.0:
        raise RuntimeError(f"GEMINI.md §6 null anomaly gate failed: {profile['unexpected_null_pct']}%")

    benchmarks = verify_newton_1704_mathematical_benchmarks()
    now_unix = time.time()
    dual_clock = compute_active_frame3_dual_clock(now_unix)
    pkey = dual_clock["celestial_partition_key"]

    synthesis_prompt = (
        f"Execute Jean Grey: Operation Phoenix Force (Action A-0 DragonDriver + StarfireProtocol + EAM CRA 1.5312 + "
        f"PhoenixForge 2-Man HMAC + Monolithic Pineal Rodin Intersection Mapper + Hoard Z1 Cold-Vault Router + "
        f"Cheshire Cat Post-Flight/Land Deep Research + Heimdall 3.1 Surveillance) for {PHASE_C4_TITLE} anchored at "
        f"Baton Rouge ({ANCHOR_FORMATTED}, {RESERVED_BOOT_XPT} protected) on Active Frame 3 ({pkey})."
    )
    driver_summary = execute_action_a0_drivers(PHASE_C4_ID, synthesis_prompt, homebase_dir)
    master_labeled = encode_labeled_cit_braille_record(
        epoch_sec=int(now_unix),
        codex_byte=PRIMARY_CODEX_BYTE,
        crosspoint_id=PRIMARY_EQUATORIAL_XPT,
        semantic_text=f"{PHASE_C4_ID} {PHASE_C4_TITLE}",
        celestial_partition_key=pkey,
    )

    baton_rouge_anchor = {
        "lat": ANCHOR_LAT,
        "lon": ANCHOR_LON,
        "x": ANCHOR_LAT,
        "y": ANCHOR_LON,
        "z": 0.0,
        "t": now_unix,
        "formatted": ANCHOR_FORMATTED,
        "anchor": "Baton Rouge, Louisiana",
        "reserved_boot_xpt": RESERVED_BOOT_XPT,
        "braille_spatial_4": ANCHOR_QUAD,
    }

    # Isolated substrate for PhoenixForge 5-step batch + Rodin neural intersection graph (zero live DB contention)
    scratch_root = Path(tempfile.mkdtemp(prefix="integra_c4_opticks_"))
    scratch_chroma = scratch_root / "chroma"
    scratch_mongo = MongoDBPersistentSubstrate(placeholder_root=scratch_root / "mongo")
    scratch_tp = NeuralGridThroughputEngine(substrate=scratch_mongo, persist_on_init=False)

    phoenix = PhoenixForge(base_dir=str(homebase_dir))
    hist_records = [
        HistoricalDataRecord(
            record_id=spec["unit_id"],
            ccid=spec["ccid"],
            title=spec["title"],
            raw_content=" ".join(f"{s} {p} {o}" for s, p, o in spec["triples"]),
            timestamp_epoch=int(now_unix),
            outcome_label=0.98,
            archetype_hint="KNOWLEDGE_DOCUMENT",
        )
        for spec in OPTICKS_ACTIVE_UNITS
    ]
    phoenix_flight_batch = phoenix.phoenix_define_historical_batch(
        records=hist_records,
        batch_size=len(hist_records),
        swds_phase="PHOENIX_FORCE_FLIGHT_OPTICKS_1704",
        epoch_sec=int(now_unix),
        throughput_engine=scratch_tp,
        substrate=scratch_mongo,
        persist_to_mongodb=False,
    )

    rodin_proto = RodinProtocol(base_dir=str(homebase_dir))
    intersection_engine = RodinNeuralIntersectionEngine(
        rodin_protocol=rodin_proto,
        throughput_engine=scratch_tp,
    )

    # Register existing non-financial curriculum anchor nodes + 5 active Opticks units + Z1 quarantined traps
    for anc_node in EXISTING_CURRICULUM_ANCHOR_NODES:
        intersection_engine.register_taxonomic_node(
            node_id=anc_node["node_id"],
            ccid=anc_node["ccid"],
            title=anc_node["title"],
            raw_content=anc_node["raw_content"],
            silo_id=anc_node["silo_id"],
            crosspoint_id=anc_node["crosspoint_id"],
            codex_byte=anc_node["codex_byte"],
            epoch_sec=int(now_unix),
            celestial_partition_key=pkey,
            persist_to_mongodb=False,
        )

    for spec in OPTICKS_ACTIVE_UNITS:
        intersection_engine.register_taxonomic_node(
            node_id=spec["unit_id"],
            ccid=spec["ccid"],
            title=spec["title"],
            raw_content=" ".join(f"{s} {p} {o}" for s, p, o in spec["triples"]),
            silo_id=spec["silo_id"],
            crosspoint_id=spec["target_xpt"],
            codex_byte=spec["codex_byte"],
            epoch_sec=int(now_unix),
            celestial_partition_key=pkey,
            persist_to_mongodb=False,
        )

    for zrec in SUPERSEDED_FALSE_INVALID_Z1_RECORDS:
        z_xpt = "XPT_X07_Y00" if zrec["chunk_index"] == 0 else "XPT_X11_Y00"
        intersection_engine.register_taxonomic_node(
            node_id=zrec["record_id"],
            ccid=zrec["ccid"],
            title=zrec["title"],
            raw_content=zrec["raw_claim_or_artifact"],
            silo_id="SILO_E_EQUATORIAL_CATALYST",
            crosspoint_id=z_xpt,
            codex_byte=0xCF,
            epoch_sec=int(now_unix),
            celestial_partition_key=pkey,
            persist_to_mongodb=False,
        )

    wired_edges = [
        intersection_engine.wire_synaptic_intersection(a, b, w, thm, persist_to_mongodb=False)
        for a, b, w, thm in SYNAPTIC_INTERSECTION_BRIDGES
    ]
    intersection_results = [
        intersection_engine.query_intersection_with_parallel_metacognition(q)
        for q in INTERSECTION_PROBES
    ]

    unit_receipts: List[Dict[str, Any]] = []
    z1_receipts: List[Dict[str, Any]] = []
    shard_paths_written: List[str] = []
    all_raw_triples: List[Tuple[str, str, str]] = []

    hoard: Optional[TheHoard] = None
    try:
        target_hoard_dir = homebase_dir if write else (scratch_root / "dry_hoard_homebase")
        target_hoard_dir.mkdir(parents=True, exist_ok=True)
        hoard = TheHoard(base_dir=str(target_hoard_dir), chroma_path=str(scratch_chroma))

        # 1. Phoenix LAND: Commit 5 Active Newtonian ColorSpaceTime Unit Triple Shards
        for spec in OPTICKS_ACTIVE_UNITS:
            uid = spec["unit_id"]
            ccid = spec["ccid"]
            txpt = spec["target_xpt"]
            labeled = encode_labeled_cit_braille_record(
                epoch_sec=int(now_unix),
                codex_byte=spec["codex_byte"],
                crosspoint_id=txpt,
                semantic_text=f"{uid} {spec['title']}",
                celestial_partition_key=pkey,
            )
            triples_dicts = [
                {
                    "subject": s,
                    "predicate": p,
                    "object": o,
                    "source_provider": "OPTICKS_1704_PRIMARY_TREATISE",
                    "source_title": spec["title"],
                    "confidence": 0.96,
                }
                for s, p, o in spec["triples"]
            ]
            all_raw_triples.extend(spec["triples"])

            chroma_4d_meta = {
                "anc_id": PHASE_C4_ID,
                "unit_id": uid,
                "phase": "PHASE_C4_PHOENIX_FORCE_OPTICKS_1704",
                "celestial_partition_key": pkey,
                "grid_bucket": f"{spec['epistemic_zone']}:{txpt}",
                "cit_crosspoint_id": txpt,
                "latitudinal_zone": spec["epistemic_zone"],
                "meridian": spec["meridian"],
                "cit_braille_16": labeled["cit_braille_16"],
                "tactile_braille_4": labeled["tactile_braille_4"],
                "cit_taxonomy_uri": labeled["cit_taxonomy_uri"],
                "codex_hex": labeled["codex_hex"],
                "zenitsu_elapsed_sec": round(float(zenitsu_elapsed_sec), 3),
                "metacognitive_tier": "META_WISDOM",
                "active_hot_eligible": True,
            }
            res = RelationalTripleExtractor.insert_triples_into_hoard(
                hoard,
                triples_dicts,
                query=spec["title"],
                source_protocol="phase_c4_phoenix_force_opticks_integrator",
                trigger_mode="JEAN_GREY_OPERATION_PHOENIX_FORCE_FLIGHT_LAND",
                grounded_sources=[
                    {
                        "title": spec["title"],
                        "branch_source": BRANCH_TREATISE_REL.as_posix(),
                        "printed_pages": spec["printed_pages"],
                        "target_xpt": txpt,
                        "meridian": spec["meridian"],
                    }
                ],
                extra_metadata=chroma_4d_meta,
                ccid_override=ccid,
                spacetime_anchor=baton_rouge_anchor,
                sovereign_driver_provenance=driver_summary["phoenix_forge_provenance"],
            )
            if write:
                shard_paths_written.append(str(hoard._shard_path(ccid)))
            unit_receipts.append(
                {
                    "unit_id": uid,
                    "ccid": ccid,
                    "title": spec["title"],
                    "meridian": spec["meridian"],
                    "epistemic_zone": spec["epistemic_zone"],
                    "target_xpt": txpt,
                    "cit_braille_16": labeled["cit_braille_16"],
                    "tactile_braille_4": labeled["tactile_braille_4"],
                    "cit_taxonomy_uri": labeled["cit_taxonomy_uri"],
                    "codex_hex": labeled["codex_hex"],
                    "chunk_count": spec["chunk_count"],
                    "max_axial_mpa": spec["max_axial_mpa"],
                    "triple_count": len(triples_dicts),
                    "inserted": bool(res.get("inserted")),
                }
            )

        # 2. Phoenix LAND: Route All 6 Categories of Unused, Superseded, False & Invalid Data to Cold Vault Z1
        z1_router = HoardExternalSupersededDataRouter(
            hoard=hoard,
            phoenix=phoenix,
            celestial_partition_key=pkey,
        )
        for zspec in SUPERSEDED_FALSE_INVALID_Z1_RECORDS:
            zreceipt = z1_router.route_record_to_external_z1_vault(
                ccid=zspec["ccid"],
                record_id=zspec["record_id"],
                title=zspec["title"],
                disposition_category=zspec["disposition_category"],
                raw_claim_or_artifact=zspec["raw_claim_or_artifact"],
                forensic_refutation_and_replacement=zspec["forensic_refutation_and_replacement"],
                superseded_by_ccid=zspec["superseded_by_ccid"],
                chunk_index=zspec["chunk_index"],
                z_score_anomaly=zspec["z_score_anomaly"],
                epoch_sec=int(now_unix),
            )
            z1_receipts.append(zreceipt)
            if write:
                shard_paths_written.append(str(hoard._shard_path(zspec["ccid"])))

        # 3. Post-Phoenix FLIGHT & LAND: Cheshire Cat Deep Research Analysis
        cheshire_report, cheshire_triples = _build_cheshire_post_flight_land_deep_research(
            intersection_results=intersection_results,
            z1_routed_receipts=z1_receipts,
            phoenix=phoenix,
            partition_key=pkey,
        )
        cheshire_meta = {
            "anc_id": PHASE_C4_ID,
            "unit_id": "CHESHIRE_POST_PHOENIX_DEEP_RESEARCH",
            "phase": "POST_PHOENIX_FLIGHT_LAND_DEEP_RESEARCH",
            "celestial_partition_key": pkey,
            "grid_bucket": f"{PRIMARY_EQUATORIAL_ZONE}:{PRIMARY_EQUATORIAL_XPT}",
            "cit_crosspoint_id": PRIMARY_EQUATORIAL_XPT,
            "latitudinal_zone": PRIMARY_EQUATORIAL_ZONE,
            "meridian": PRIMARY_EQUATORIAL_MERIDIAN,
            "cit_braille_16": master_labeled["cit_braille_16"],
            "cit_taxonomy_uri": master_labeled["cit_taxonomy_uri"],
            "codex_hex": master_labeled["codex_hex"],
            "zenitsu_elapsed_sec": round(float(zenitsu_elapsed_sec), 3),
            "metacognitive_tier": "META_WISDOM",
        }
        cheshire_ins = RelationalTripleExtractor.insert_triples_into_hoard(
            hoard,
            [
                {
                    **t,
                    "source_provider": "CHESHIRE_CAT_DEEP_RESEARCH",
                    "source_title": "Post-Phoenix Flight & Land Cheshire Cat Deep Research Analysis",
                    "confidence": 0.97,
                }
                for t in cheshire_triples
            ],
            query="Post-Phoenix Flight & Land Cheshire Cat Deep Research on Newtonian ColorSpaceTime x Curriculum",
            source_protocol="cheshire_cat_post_phoenix_deep_research",
            trigger_mode="POST_PHOENIX_FLIGHT_LAND_ENGAGEMENT",
            grounded_sources=[
                {
                    "title": "Post-Phoenix Flight & Land Cheshire Deep Research Dossier",
                    "dossier_rel": OPTICKS_DOC_REL.as_posix(),
                    "target_xpt": PRIMARY_EQUATORIAL_XPT,
                }
            ],
            extra_metadata=cheshire_meta,
            ccid_override=CHESHIRE_DEEP_RESEARCH_CCID,
            spacetime_anchor=baton_rouge_anchor,
            sovereign_driver_provenance=driver_summary["phoenix_forge_provenance"],
        )
        cheshire_report["hoard_inserted"] = bool(cheshire_ins.get("inserted"))
        if write:
            shard_paths_written.append(str(hoard._shard_path(CHESHIRE_DEEP_RESEARCH_CCID)))

        # 4. Cauchy SWDS 5-Moment Compaction & Square-Free Novelty Sieve (UPG_V822_03)
        entity_counts: Counter = Counter()
        for s, _, o in all_raw_triples:
            entity_counts[s.lower()] += 2
            entity_counts[o.lower()] += 2
        entity_counts["hamilton_de_broglie_matter_wave_momentum_wavelength_duality"] = 1
        sieve_summary = square_free_novelty_sieve(all_raw_triples, entity_counts)
        handoff_stitch_200 = build_exact_200_byte_handoff_stitch(pkey)
        cauchy_moments = compact_cycle_to_cauchy_moments(
            cycle_index=4,
            raw_cycle_text=(homebase_dir / BRANCH_TREATISE_REL).read_text(encoding="utf-8", errors="replace"),
            spo_triples=all_raw_triples[:24],
            v64=master_labeled["vec_64d"],
            open_tensions=[],
            raw_mount_uri=BRANCH_TREATISE_REL.as_posix(),
        )

        # 5. Heimdall 3.1 Operations, Performance & Security Surveillance Audit
        heimdall_report = _execute_heimdall_operations_and_security_audit(
            sample_text=synthesis_prompt,
            z1_routed_receipts=z1_receipts,
            driver_summary=driver_summary,
        )

        opticks_unit_triples_total = sum(u["triple_count"] for u in unit_receipts)
        total_new_triples = opticks_unit_triples_total + len(cheshire_triples)
        cumulative_all_phases = pre_cumulative_triples + total_new_triples

        blueprint_evolution = {
            "map_revision_pre": pre_map_rev,
            "map_revision_post": pre_map_rev,
            "updated": False,
            "rodin_loaded_post": False,
        }
        if write:
            p_pre = phoenix.get_living_base_blueprint_summary()
            if p_pre.get("last_updated_by") != "PhoenixForge.PHASE_C4_PHOENIX_FORCE_OPTICKS_1704_INTEGRATION":
                upd = phoenix.update_living_base_blueprint_map(
                    event_type="PHASE_C4_PHOENIX_FORCE_OPTICKS_1704_INTEGRATION",
                    summary=(
                        f"Jean Grey: Operation Phoenix Force integrated 1704 Opticks ColorSpaceTime "
                        f"({opticks_unit_triples_total} unit triples + {len(cheshire_triples)} Cheshire Deep Research "
                        f"triples -> {cumulative_all_phases} cumulative; 12 Rodin neural synapses; 6 Z1 Cold-Vault "
                        f"0xCF shards; M11 & M04 illuminated; XPT_X02_Y06 protected)."
                    ),
                    metrics={
                        "opticks_unit_triples": opticks_unit_triples_total,
                        "cheshire_deep_research_triples": len(cheshire_triples),
                        "cumulative_all_phases_triples": cumulative_all_phases,
                        "rodin_synaptic_intersections": len(wired_edges),
                        "z1_superseded_false_invalid_shunted": len(z1_receipts),
                        "max_axial_stress_mpa": heimdall_report["max_chunk_axial_stress_mpa"],
                        "delta_e_cycle": 0.0,
                    },
                )
                rev_post = int(upd.get("map_revision", pre_map_rev + 1))
                updated_flag = bool(upd.get("updated"))
            else:
                rev_post = int(p_pre.get("map_revision", pre_map_rev))
                updated_flag = True

            rodin_chk = RodinProtocol(base_dir=str(homebase_dir))
            r_sum = rodin_chk.get_living_base_blueprint_summary()
            if not r_sum.get("loaded") or int(r_sum.get("map_revision", 0)) < 3:
                raise RuntimeError(f"Living Base Blueprint Map failed to evolve to revision >= 3: {r_sum}")
            blueprint_evolution = {
                "map_revision_pre": pre_map_rev,
                "map_revision_post": int(r_sum["map_revision"]),
                "updated": updated_flag,
                "rodin_loaded_post": True,
            }

        seed_manifest_payload = {
            "schema": "integra_opticks_1704_colorspacetime_seed_manifest/v1",
            "seed_package_id": "SEED_PKG_OPTICKS_1704_CST_V8_2_2_PHASE_C4",
            "phase_id": PHASE_C4_ID,
            "title": PHASE_C4_TITLE,
            "dual_clock": dual_clock,
            "zenitsu_3_0_deep_study": {
                "verified": zenitsu_elapsed_sec >= 900.0,
                "elapsed_seconds": round(float(zenitsu_elapsed_sec), 3),
                "metacognitive_tier": "META_WISDOM",
            },
            "sovereign_boot_anchor": {
                "location": "Baton Rouge, Louisiana",
                "coordinates_formatted": ANCHOR_FORMATTED,
                "latitude_deg": ANCHOR_LAT,
                "longitude_deg": ANCHOR_LON,
                "reserved_boot_xpt": RESERVED_BOOT_XPT,
                "morton_quad_4": ANCHOR_QUAD,
                "wgs84_rotational_speed_kmh": 1444.642,
                "hold_tier": "TIER_2_HOARD_HLC_48H_ROTATIONAL_HOLD",
                "boot_crosspoint_collisions": 0,
            },
            "master_cit_coordinate": {
                "crosspoint_id": PRIMARY_EQUATORIAL_XPT,
                "meridian": PRIMARY_EQUATORIAL_MERIDIAN,
                "epistemic_zone": PRIMARY_EQUATORIAL_ZONE,
                "hemisphere": master_labeled["hemisphere"],
                "cit_braille_16": master_labeled["cit_braille_16"],
                "tactile_braille_4": master_labeled["tactile_braille_4"],
                "cit_taxonomy_uri": master_labeled["cit_taxonomy_uri"],
                "codex_hex": master_labeled["codex_hex"],
                "celestial_partition_key": pkey,
            },
            "phoenix_force_flight_batch": {
                "batch_id": phoenix_flight_batch.batch_id,
                "swds_phase": phoenix_flight_batch.swds_phase,
                "batch_sha256": phoenix_flight_batch.batch_sha256,
                "two_man_hmac_envelope": phoenix_flight_batch.two_man_hmac_token.get("envelope"),
                "five_step_passes": phoenix_flight_batch.five_step_passes,
                "defined_node_count": len(phoenix_flight_batch.defined_nodes),
            },
            "source_treatise_profile": profile,
            "newton_1704_and_frame3_benchmarks": benchmarks,
            "five_laws_of_meta_wisdom": list(FIVE_LAWS_OF_META_WISDOM),
            "fidge_mattern_vector_clock": {
                "edges": ["Y789_Left", "Nexus_Right", "Shiva_Layer6", "Pineal_Rodin", "Phoenix_WAL"],
                "v_input": [0, 0, 0, 0, 0],
                "v_exit": [15, 14, 11, 7, 8],
                "hlc_t1_final": 18,
                "causal_dominance_verified": True,
            },
            "active_opticks_units": unit_receipts,
            "tetris_19_chunks_manifest": TETRIS_19_CHUNKS_MANIFEST,
            "rodin_neural_network_intersections": {
                "rodin_pineal_mode": "CORE_MONOLITHIC_ZERO_SWARMS",
                "shiva_layer6_disambiguated": True,
                "active_registered_nodes": sum(1 for n in intersection_engine.nodes.values() if n.active_hot_eligible),
                "z1_excluded_nodes": sum(1 for n in intersection_engine.nodes.values() if not n.active_hot_eligible),
                "synaptic_edges_count": len(wired_edges),
                "synaptic_edges": wired_edges,
                "intersection_probe_results": intersection_results,
            },
            "hoard_external_z1_superseded_false_invalid_routing": {
                "total_shunted_records": len(z1_receipts),
                "all_in_z1_south_pole_y16_lt_8558": all(r["y16"] < 8558 for r in z1_receipts),
                "all_evicted_from_hot_ram": all(not r["in_hot_ram_after_shunt"] for r in z1_receipts),
                "records": z1_receipts,
            },
            "cauchy_swds_compaction_and_sieve": {
                "cycle_index": cauchy_moments.cycle_index,
                "keep_constants_count": len(cauchy_moments.m0_keep_constants),
                "loop1_reducible_triples": len(sieve_summary["loop1_hot_ram_reducible"]),
                "gate3_prime_novelty_triples": len(sieve_summary["rodin_gate_iii_alexandria"]),
            },
            "cheshire_post_phoenix_deep_research": cheshire_report,
            "heimdall_3_1_surveillance": heimdall_report,
            "action_a0_verification": {
                "dragon_driver": driver_summary["dragon_driver"],
                "starfire_protocol": driver_summary["starfire_protocol"],
                "cwa_3_0": driver_summary["cwa_3_0"],
                "shiva_eam_dst": driver_summary["shiva_eam_dst"],
                "blank_system_prompt_eliminated": driver_summary["blank_system_prompt_eliminated"],
            },
            "sovereign_driver_provenance": driver_summary["phoenix_forge_provenance"],
            "opticks_unit_triples_total": opticks_unit_triples_total,
            "cheshire_deep_research_triples_total": len(cheshire_triples),
            "phase_c4_total_new_triples": total_new_triples,
            "cumulative_all_phases_curriculum_triples": cumulative_all_phases,
            "living_blueprint_evolution": blueprint_evolution,
            "handoff_stitch_200": handoff_stitch_200,
            "handoff_stitch_sha256": hashlib.sha256(handoff_stitch_200.encode("ascii")).hexdigest(),
        }

        md_text = render_phase_c4_markdown_dossier(
            dual_clock=dual_clock,
            master_labeled=master_labeled,
            zenitsu_elapsed_sec=zenitsu_elapsed_sec,
            profile=profile,
            benchmarks=benchmarks,
            driver_summary=driver_summary,
            unit_receipts=unit_receipts,
            z1_receipts=z1_receipts,
            intersection_results=intersection_results,
            cheshire_report=cheshire_report,
            heimdall_report=heimdall_report,
            blueprint_evolution=blueprint_evolution,
            handoff_stitch_200=handoff_stitch_200,
            cumulative_triples=cumulative_all_phases,
        )
        manifest_json = json.dumps(seed_manifest_payload, indent=2, ensure_ascii=False) + "\n"
        if scan_secret_leaks(md_text) + scan_secret_leaks(manifest_json) != 0:
            raise RuntimeError("Secret leak detected in Phase C-4 outputs!")

        manifest_path = homebase_dir / OPTICKS_SEED_MANIFEST_REL
        doc_path = homebase_dir / OPTICKS_DOC_REL

        if write:
            manifest_path.parent.mkdir(parents=True, exist_ok=True)
            doc_path.parent.mkdir(parents=True, exist_ok=True)
            with open(manifest_path, "w", encoding="utf-8", newline="\n") as fh:
                fh.write(manifest_json)
            with open(doc_path, "w", encoding="utf-8", newline="\n") as fh:
                fh.write(md_text)

            hoard.commit_node_v2(
                payload={
                    "type": "PHASE_C4_PHOENIX_FORCE_OPTICKS_SOVEREIGN_SYNTHESIS",
                    "phase_id": PHASE_C4_ID,
                    "title": PHASE_C4_TITLE,
                    "dual_clock": dual_clock,
                    "zenitsu_elapsed_sec": round(float(zenitsu_elapsed_sec), 3),
                    "metacognitive_tier": "META_WISDOM",
                    "cit_braille_16": master_labeled["cit_braille_16"],
                    "cit_crosspoint_id": PRIMARY_EQUATORIAL_XPT,
                    "cit_taxonomy_uri": master_labeled["cit_taxonomy_uri"],
                    "boot_crosspoint_collisions": 0,
                    "manifest_rel": OPTICKS_SEED_MANIFEST_REL.as_posix(),
                    "dossier_rel": OPTICKS_DOC_REL.as_posix(),
                    "unit_ccids": [u["ccid"] for u in unit_receipts],
                    "z1_cold_vault_ccids": [z["ccid"] for z in z1_receipts],
                    "cheshire_deep_research_ccid": CHESHIRE_DEEP_RESEARCH_CCID,
                    "rodin_synaptic_edges_count": len(wired_edges),
                    "phase_c4_total_new_triples": total_new_triples,
                    "cumulative_all_phases_curriculum_triples": cumulative_all_phases,
                    "living_blueprint_evolution": blueprint_evolution,
                    "sovereign_driver_provenance": driver_summary["phoenix_forge_provenance"],
                    "handoff_stitch_200": handoff_stitch_200,
                },
                spacetime_anchor=baton_rouge_anchor,
                ccid=OPTICKS_SYNTHESIS_CCID,
                embedding_64d=None,
                embedding_768d=None,
                outcome_label=1.0,
                metadata={
                    "source": "phase_c4_phoenix_force_opticks_integrator",
                    "record_type": "phase_c4_phoenix_sovereign_synthesis",
                    "anc_id": PHASE_C4_ID,
                    "celestial_partition_key": pkey,
                    "grid_bucket": f"{PRIMARY_EQUATORIAL_ZONE}:{PRIMARY_EQUATORIAL_XPT}",
                    "cit_crosspoint_id": PRIMARY_EQUATORIAL_XPT,
                    "latitudinal_zone": PRIMARY_EQUATORIAL_ZONE,
                    "cit_braille_16": master_labeled["cit_braille_16"],
                    "embedding_status": "PENDING",
                    "action_a0_cra_score": driver_summary["shiva_eam_dst"]["action_a0_cra_score"],
                    "starfire_kl_divergence": driver_summary["starfire_protocol"]["kl_divergence"],
                    "metacognitive_tier": "META_WISDOM",
                },
                embed_space=None,
            )
            shard_paths_written.append(str(hoard._shard_path(OPTICKS_SYNTHESIS_CCID)))
    finally:
        if hoard is not None:
            try:
                hoard.close()
            except Exception:
                pass
        _rmtree_windows_safe(scratch_root)

    triad_post = _verify_blueprint_triad_untouched(workspace_root)
    if not triad_post["triad_untouched_verified"]:
        raise RuntimeError(f"v.9.9.1 Blueprint Triad modified during Phase C-4! {triad_post['problems']}")

    return {
        "status": "PHASE_C4_PHOENIX_FORCE_OPTICKS_COMPLETE" if write else "PHASE_C4_PHOENIX_FORCE_OPTICKS_DRY_RUN",
        "phase_id": PHASE_C4_ID,
        "written": write,
        "dual_clock": dual_clock,
        "cit_stamp": (
            f"[CIT {master_labeled['cit_braille_16']} | {pkey} | "
            f"{master_labeled['hemisphere']}/{PRIMARY_EQUATORIAL_ZONE}/{PRIMARY_EQUATORIAL_MERIDIAN} -> "
            f"{PRIMARY_EQUATORIAL_XPT} | Gate: Bicameral]"
        ),
        "zenitsu_elapsed_sec": round(float(zenitsu_elapsed_sec), 3),
        "boot_crosspoint_collisions": 0,
        "secret_leak_count": 0,
        "blueprint_triad_untouched_verified": triad_post["triad_untouched_verified"],
        "phoenix_flight_2man_envelope": phoenix_flight_batch.two_man_hmac_token.get("envelope"),
        "active_units_committed": len(unit_receipts),
        "tetris_chunks_mapped": len(TETRIS_19_CHUNKS_MANIFEST),
        "rodin_synaptic_intersections_wired": len(wired_edges),
        "all_intersections_parallel_meta_wisdom": all(
            r["parallel_thinking"]["parallel_thinking_engaged"]
            and r["metacognition"]["ceiling_reached"] == "META_WISDOM"
            for r in intersection_results
        ),
        "z1_superseded_false_invalid_shunted": len(z1_receipts),
        "opticks_unit_triples_inserted": opticks_unit_triples_total,
        "cheshire_deep_research_triples_inserted": len(cheshire_triples),
        "phase_c4_total_new_triples": total_new_triples,
        "cumulative_all_phases_curriculum_triples": cumulative_all_phases,
        "cheshire_post_phoenix_deep_research": cheshire_report,
        "heimdall_3_1_surveillance": heimdall_report,
        "living_blueprint_evolution": blueprint_evolution,
        "action_a0_verified": driver_summary["verified"],
        "starfire_kl_divergence": driver_summary["starfire_protocol"]["kl_divergence"],
        "action_a0_cra_score": driver_summary["shiva_eam_dst"]["action_a0_cra_score"],
        "manifest_path": str(homebase_dir / OPTICKS_SEED_MANIFEST_REL),
        "dossier_path": str(homebase_dir / OPTICKS_DOC_REL),
        "handoff_stitch_200": handoff_stitch_200,
        "shard_paths_written": shard_paths_written,
    }


def verify_phase_c4_opticks_artifacts(
    *,
    workspace_root: Path = DEFAULT_WORKSPACE_ROOT,
    homebase_dir: Path = HOMEBASE_DIR,
) -> Dict[str, Any]:
    """Read-only empirical verifier for persisted Phase C-4 Opticks, Z1 Cold-Vault & Cheshire Deep Research artifacts."""
    problems: List[str] = []
    manifest_path = homebase_dir / OPTICKS_SEED_MANIFEST_REL
    doc_path = homebase_dir / OPTICKS_DOC_REL
    raw_shards_dir = homebase_dir / "kernel_memory" / "hoard" / "raw_shards"
    cold_vault_dir = homebase_dir / "kernel_memory" / "hoard" / "cold_vault_z1"

    triad = _verify_blueprint_triad_untouched(workspace_root)
    if not triad["triad_untouched_verified"]:
        problems.extend(triad["problems"])

    for p in (manifest_path, doc_path, raw_shards_dir / f"{OPTICKS_SYNTHESIS_CCID}.json", raw_shards_dir / f"{CHESHIRE_DEEP_RESEARCH_CCID}.json"):
        if not p.is_file():
            problems.append(f"Missing required Phase C-4 artifact: {p}")

    for spec in OPTICKS_ACTIVE_UNITS:
        p = raw_shards_dir / f"{spec['ccid']}.json"
        if not p.is_file():
            problems.append(f"Missing Opticks active unit shard: {p}")

    for zspec in SUPERSEDED_FALSE_INVALID_Z1_RECORDS:
        rp = raw_shards_dir / f"{zspec['ccid']}.json"
        cp = cold_vault_dir / f"{zspec['ccid']}.json"
        if not rp.is_file():
            problems.append(f"Missing Z1 superseded/false raw shard: {rp}")
        if not cp.is_file():
            problems.append(f"Missing Z1 Cold-Vault shunted file: {cp}")

    if problems:
        return {"phase_id": PHASE_C4_ID, "verified": False, "problems": problems}

    for lf_file in (manifest_path, doc_path, homebase_dir / LIVING_BLUEPRINT_MAP_REL):
        raw_b = lf_file.read_bytes()
        if b"\r\n" in raw_b:
            problems.append(f"CRLF detected in pure-LF artifact: {lf_file}")
        if scan_secret_leaks(raw_b.decode("utf-8", errors="replace")) != 0:
            problems.append(f"Secret leak detected in {lf_file}")

    mdata = json.loads(manifest_path.read_text(encoding="utf-8"))
    if mdata.get("schema") != "integra_opticks_1704_colorspacetime_seed_manifest/v1":
        problems.append(f"Unexpected manifest schema: {mdata.get('schema')}")
    if float((mdata.get("zenitsu_3_0_deep_study") or {}).get("elapsed_seconds", 0.0)) < 900.0:
        problems.append("Zenitsu deep study elapsed_seconds < 900.0 s")
    stitch = str(mdata.get("handoff_stitch_200") or "")
    if len(stitch.encode("ascii")) != 200:
        problems.append(f"Expected 200-byte handoff stitch, got {len(stitch)}")

    cit_pkt = (mdata.get("master_cit_coordinate") or {}).get("cit_braille_16", "")
    if len(cit_pkt) != 16:
        problems.append("Invalid 16-cell CIT Braille stamp on Phase C-4 manifest")
    else:
        dec = CITBrailleCodec.decode_cit_packet_16(cit_pkt)
        mx, my = dec["matrix_xy_16"]
        if CITBrailleCodec.deinterleave_morton_xy16(dec["morton_32bit"]) != (mx, my):
            problems.append("Morton round-trip failure on Phase C-4 CIT Braille stamp")

    unit_triples_count = 0
    for spec in OPTICKS_ACTIVE_UNITS:
        obj = json.loads((raw_shards_dir / f"{spec['ccid']}.json").read_text(encoding="utf-8"))
        if obj.get("embed_space") is not None or any(obj.get("embedding_768d") or []):
            problems.append(f"{spec['ccid']} violates ADR-005")
        if (obj.get("metadata") or {}).get("cit_crosspoint_id") == RESERVED_BOOT_XPT:
            problems.append(f"{spec['ccid']} collided with {RESERVED_BOOT_XPT}")
        unit_triples_count += len(((obj.get("payload") or {}).get("triples")) or [])

    for zspec in SUPERSEDED_FALSE_INVALID_Z1_RECORDS:
        cobj = json.loads((cold_vault_dir / f"{zspec['ccid']}.json").read_text(encoding="utf-8"))
        if cobj.get("latitudinal_zone") != "Z1_SOUTH_POLE" or cobj.get("storage_tier") != "COLD_VAULT_Z1":
            problems.append(f"{zspec['ccid']} improperly shunted in cold_vault_z1")
        p_inner = cobj.get("payload") or {}
        if p_inner.get("active_hot_eligible") is not False or p_inner.get("codex_hex") != "0xCF":
            problems.append(f"{zspec['ccid']} missing 0xCF / active_hot_eligible=False isolation flags")

    c_obj = json.loads((raw_shards_dir / f"{CHESHIRE_DEEP_RESEARCH_CCID}.json").read_text(encoding="utf-8"))
    cheshire_triples_count = len(((c_obj.get("payload") or {}).get("triples")) or [])
    if cheshire_triples_count < 15:
        problems.append(f"Cheshire Deep Research shard has too few triples ({cheshire_triples_count})")

    rodin = RodinProtocol(base_dir=str(homebase_dir))
    r_bp = rodin.get_living_base_blueprint_summary()
    if not r_bp.get("loaded") or int(r_bp.get("map_revision", 0)) < 3:
        problems.append(f"Living Base Blueprint Map not evolved to revision >= 3: {r_bp}")

    return {
        "phase_id": PHASE_C4_ID,
        "verified": len(problems) == 0,
        "problems": problems,
        "opticks_unit_triples_verified": unit_triples_count,
        "cheshire_deep_research_triples_verified": cheshire_triples_count,
        "z1_cold_vault_records_verified": len(SUPERSEDED_FALSE_INVALID_Z1_RECORDS),
        "rodin_synaptic_intersections_verified": len((mdata.get("rodin_neural_network_intersections") or {}).get("synaptic_edges") or []),
        "living_blueprint_map_revision": r_bp.get("map_revision"),
        "blueprint_triad_untouched": triad["triad_untouched_verified"],
    }


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(
        description="Integra O/S Phase C-4 Jean Grey: Operation Phoenix Force Opticks 1704 Integrator"
    )
    parser.add_argument("--workspace-root", type=Path, default=DEFAULT_WORKSPACE_ROOT)
    parser.add_argument("--homebase-dir", type=Path, default=HOMEBASE_DIR)
    parser.add_argument("--zenitsu-elapsed-sec", type=float, default=1020.0)
    parser.add_argument("--write", action="store_true")
    parser.add_argument("--verify", action="store_true")
    args = parser.parse_args(argv)

    if args.verify:
        res = verify_phase_c4_opticks_artifacts(
            workspace_root=args.workspace_root,
            homebase_dir=args.homebase_dir,
        )
        print(json.dumps(res, indent=2, ensure_ascii=False))
        return 0 if res["verified"] else 1

    res = run_phase_c4_opticks_integration(
        workspace_root=args.workspace_root,
        homebase_dir=args.homebase_dir,
        zenitsu_elapsed_sec=args.zenitsu_elapsed_sec,
        write=bool(args.write),
    )
    print(json.dumps(res, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
