"""
Pass A-4.5 — Step A-4.5.2 Verification Suite:
  1. Full-Entropy 56-bit SimHash & 64D MRL Unfolding (zero 24-bit tail clone)
  2. Full-Entropy 768D MRL Unfolding & Bit-for-Bit Parity across PhoenixCelestialGridEngine
     and CompleteNeuralGridRouterV2 (zero 11x periodic cloning)
  3. South-Up LATITUDINAL_ZONES & Fibonacci-Sphere SphericalKohonenSOM, S^2 Geodesic SLERP,
     180-deg Polar Wrap Neighbors, shared_taxonomic_depth, Tactile Bijection,
     CelestialSpacetimeVector 32-bit header, ApophenicCodexEngine active_flags,
     CelestialOrbitalClock Baton Rouge 3-body delegation, and XPT_X02_Y06 reservation
  4. Chroma 1.5.9 4D Celestial & CIT Metadata Filtering (`where` + `$contains` + `where_document`)
  5. PhoenixRodin Loud EmbeddingService Provenance (live vs. degraded fallback)
  6. Shiva_Orchestrator vs. Rodin Orchestrator Disambiguation & Bounded RodinSubAgentLoopBlueprint
"""

from __future__ import annotations

import asyncio
import importlib.util
import math
from pathlib import Path
import sys
import warnings

import pytest


# ---------------------------------------------------------------------------
# 1. Full-Entropy 56-bit SimHash & 64D MRL Unfolding
# ---------------------------------------------------------------------------

def test_encode_mrl_vector_64d_eliminates_24bit_simhash_tail_cloning():
    from memory.braille_atlas_engine import BrailleCodec, NeuralGridThroughputEngine

    tail_clone_count = 0
    hamming_diffs = []
    for idx in range(200):
        payload = f"integra_purple_orbit_shard_{idx} quantum manifold resonance {idx * 17}"
        v64 = NeuralGridThroughputEngine.encode_mrl_vector_64d(payload)
        assert len(v64) == 64
        norm = math.sqrt(sum(x * x for x in v64))
        assert math.isclose(norm, 1.0, abs_tol=1e-5)

        simhash = BrailleCodec.compute_simhash_56bit(v64)
        top_24 = (simhash >> 32) & 0xFFFFFF
        bot_24 = simhash & 0xFFFFFF
        if top_24 == bot_24:
            tail_clone_count += 1
        hamming_diffs.append((top_24 ^ bot_24).bit_count())

    assert tail_clone_count == 0, f"Detected {tail_clone_count}/200 24-bit tail clones!"
    mean_hamming = sum(hamming_diffs) / len(hamming_diffs)
    assert 9.0 <= mean_hamming <= 15.0, f"Expected near-12 bit independence, got {mean_hamming:.2f}"


# ---------------------------------------------------------------------------
# 2. Full-Entropy 768D MRL Unfolding & Cross-Engine Bit Parity
# ---------------------------------------------------------------------------

def test_mrl_768d_zero_periodic_cloning_and_cross_engine_parity():
    from memory.braille_atlas_engine import PhoenixCelestialGridEngine
    from memory.rodin_protocol import CompleteNeuralGridRouterV2

    samples = [
        "Baton Rouge 30.4515 N 91.1871 W Sovereign Boot Anchor",
        "Starfire Protocol Six-Point Star Auteur King Prophet",
        "Heimdall 3.1 P-SSR Uncertainty Guided Lookback",
    ]
    for text in samples:
        p64, p768 = PhoenixCelestialGridEngine.unfold_mrl_768d_and_64d(text)
        r64, r768 = CompleteNeuralGridRouterV2.encode_mrl_768d_and_64d(text)
        assert len(p64) == 64 and len(p768) == 768
        assert len(r64) == 64 and len(r768) == 768

        # Exact cross-engine bit-for-bit parity
        for a, b in zip(p64, r64):
            assert math.isclose(a, b, rel_tol=1e-12, abs_tol=1e-12)
        for a, b in zip(p768, r768):
            assert math.isclose(a, b, rel_tol=1e-12, abs_tol=1e-12)

        # Zero periodic 64-slot cloning across blocks 1..11 (indices 64..767)
        blocks = [tuple(round(v, 8) for v in p768[b * 64 : (b + 1) * 64]) for b in range(1, 12)]
        assert len(set(blocks)) == 11, "Periodic cloning detected across 64-element blocks in 768D vector!"

        # Verify signs across blocks 1..11 are genuinely uncorrelated (not cloned)
        blk1_signs = [1 if x > 0 else -1 for x in p768[64:128]]
        blk2_signs = [1 if x > 0 else -1 for x in p768[128:192]]
        agreement = sum(1 for a, b in zip(blk1_signs, blk2_signs) if a == b)
        assert agreement < 56, f"Suspiciously high cross-block sign agreement: {agreement}/64"

        v64_s, v768_s, bq56, b_sem_7 = PhoenixCelestialGridEngine.encode_semantic_hash_and_vectors(text)
        assert v64_s == p64 and v768_s == p768
        assert 0 <= bq56 <= 0x00FFFFFFFFFFFFFF
        assert len(b_sem_7) == 7
        assert all(0x2800 <= ord(ch) <= 0x28FF for ch in b_sem_7)


# ---------------------------------------------------------------------------
# 3. South-Up SOM, Geodesic SLERP, Polar Wrap, Tactile Bijection, Codex,
#    CelestialSpacetimeVector, Baton Rouge Clock & XPT_X02_Y06 Reservation
# ---------------------------------------------------------------------------

def test_south_up_som_and_latitudinal_zones_parity():
    from memory.braille_atlas_engine import (
        CartographicTaxonomy,
        LATITUDINAL_ZONES,
        SphericalKohonenSOM,
    )

    zone_rows = {z[0]: z[3] for z in LATITUDINAL_ZONES}
    assert zone_rows["Z1_SOUTH_POLE"] == (0, 1)
    assert zone_rows["Z5_NORTH_POLE"] == (8, 9)

    south_carto = CartographicTaxonomy.compute_cartographic_coordinates(-81.0, -165.0)
    north_carto = CartographicTaxonomy.compute_cartographic_coordinates(81.0, 165.0)
    assert south_carto["macro_plot_point"]["row"] == 0
    assert north_carto["macro_plot_point"]["row"] == 9

    som = SphericalKohonenSOM(rows=10, cols=12, dim=64)
    assert som.neuron_latlon[(0, 0)][0] == -81.0
    assert som.neuron_latlon[(9, 0)][0] == 81.0

    bmu_south = som.find_bmu(SphericalKohonenSOM.spherical_to_prototype_vector(-81.0, -165.0, dim=64))
    bmu_north = som.find_bmu(SphericalKohonenSOM.spherical_to_prototype_vector(81.0, 165.0, dim=64))
    assert bmu_south["bmu_row"] == 0
    assert bmu_north["bmu_row"] == 9


def test_geodesic_slerp_polar_wrap_taxonomic_depth_and_tactile_bijection():
    from memory.braille_atlas_engine import (
        ApophenicCodexEngine,
        BrailleCodec,
        CITBrailleCodec,
        CITCodexFlag,
        CartographicTaxonomy,
        CelestialSpacetimeVector,
    )

    # SLERP across Antimeridian (+179 -> -179 crosses +/-180, NOT 0)
    mid_lat, mid_lon = CartographicTaxonomy.geodesic_slerp_lat_lon(0.0, 179.0, 0.0, -179.0, 0.5)
    assert abs(mid_lat) < 1e-4
    assert abs(mid_lon) > 179.9

    # Spherical matrix 8-way Moore neighbors with 180-deg polar reflection & Antimeridian wrap
    n_north = CartographicTaxonomy.get_spherical_matrix_neighbors(1, 9, grid_dim_x=12, grid_dim_y=10)
    assert n_north["N"] == (7, 9)
    n_south = CartographicTaxonomy.get_spherical_matrix_neighbors(1, 0, grid_dim_x=12, grid_dim_y=10)
    assert n_south["S"] == (7, 0)
    n_west = CartographicTaxonomy.get_spherical_matrix_neighbors(0, 5, grid_dim_x=12, grid_dim_y=10)
    assert n_west["W"] == (11, 5)

    # Shared taxonomic depth
    lca_same = CartographicTaxonomy.shared_taxonomic_depth("⢱⣻⠤⣽", "⢱⣻⠤⣽")
    assert lca_same["shared_quadtree_cells"] == 4
    assert lca_same["same_hemisphere"] is True
    assert "L4_EXACT_MICRO_ENDPOINT" in lca_same["lowest_common_ancestor"]

    # Tactile permutation bijection across all 256 bytes
    seen = set()
    for b in range(256):
        t = BrailleCodec.morton_byte_to_tactile_byte(b)
        assert 0 <= t <= 255
        seen.add(t)
        assert BrailleCodec.tactile_byte_to_morton_byte(t) == b
    assert len(seen) == 256
    tactile_br = BrailleCodec.morton_braille_to_tactile_braille("⢱⣻⠤⣽")
    assert BrailleCodec.tactile_braille_to_morton_braille(tactile_br) == "⢱⣻⠤⣽"

    # CelestialSpacetimeVector 32-bit T -> S round trip
    vec = CelestialSpacetimeVector(
        solar_true_anomaly_deg=142.5,
        lunar_synodic_phase_deg=210.0,
        earth_sidereal_era_deg=315.0,
    )
    b4 = vec.to_braille_4()
    assert len(b4) == 4
    decoded = CelestialSpacetimeVector.from_braille_4(b4)
    assert decoded.obliquity_lock_code == 0xEB
    assert abs(decoded.solar_true_anomaly_deg - 142.5) < 2.0
    assert abs(decoded.lunar_synodic_phase_deg - 210.0) < 2.0
    assert abs(decoded.earth_sidereal_era_deg - 315.0) < 2.0

    # ApophenicCodexEngine active_flags + namespace separation
    codex = ApophenicCodexEngine(theta_dc=0.03)
    res = codex.evaluate_series([100.0, 102.0, 105.0, 112.0])
    assert res["packet_namespace"] == "APOPHENIC"
    assert isinstance(res["active_flags"], list) and len(res["active_flags"]) >= 1
    assert "TREND_UP" in res["active_flags"]

    cit_pkt = CITBrailleCodec.encode_cit_packet_16(
        epoch_sec=1798076400,
        codex_flags=CITCodexFlag.DOT1_EXPANSION,
        x16=16167,
        y16=43855,
        semantic_bq_56bit=0x00123456789ABCDE,
    )
    cit_dec = CITBrailleCodec.decode_cit_packet_16(cit_pkt)
    assert cit_dec["packet_namespace"] == "CIT"
    assert cit_dec["matrix_xy_16"] == (16167, 43855)


def test_celestial_orbital_clock_baton_rouge_and_origin_crosspoint_reservation():
    from memory.braille_atlas_engine import (
        CelestialOrbitalClock,
        DatasetArchetype,
        PhoenixCelestialGridEngine,
    )

    clock = CelestialOrbitalClock()
    assert math.isclose(clock.ping_lat, 30.4515, abs_tol=1e-4)
    assert math.isclose(clock.ping_lon, -91.1871, abs_tol=1e-4)
    assert not hasattr(clock, "EPOCH_2025")

    state = clock.step_planetary_trajectory(1798076400)
    assert state.celestial_partition_key.startswith("ROT_")
    assert "_LUN_" in state.celestial_partition_key and "_ORB_" in state.celestial_partition_key
    assert len(state.braille_time_4) == 4

    engine = PhoenixCelestialGridEngine(rehydrate_on_init=False, persist_on_init=False)
    cap = engine.grid_capacity_telemetry()
    assert cap["total_xy_crosspoints"] == 120
    assert cap["occupied_crosspoints"] == 30
    assert cap["open_crosspoints_available"] == 90
    assert math.isclose(cap["seeded_capacity_pct"], 25.0, abs_tol=1e-4)
    assert math.isclose(cap["open_capacity_pct"], 75.0, abs_tol=1e-4)

    origin_cp = engine.get_crosspoint("XPT_X02_Y06")
    assert origin_cp is not None
    assert origin_cp.is_open is False
    assert origin_cp.stored_dataset_id == "BOOT_ORIGIN_ANCHOR_XPT_X02_Y06"

    placed = engine.phoenix_orbital_place_dataset(
        dataset_id="TEST_DYNAMIC_BATON_ROUGE_NEAR",
        title="Baton Rouge Nearby Dynamic Node",
        raw_content="Dynamic placement must never overwrite XPT_X02_Y06.",
        archetype=DatasetArchetype.KNOWLEDGE_DOCUMENT,
        epoch_sec=1798076400,
        target_lat_hint=30.4515,
        target_lon_hint=-91.1871,
        persist_to_mongodb=False,
    )
    assert placed["assigned_crosspoint_id"] != "XPT_X02_Y06"
    assert engine.get_crosspoint("XPT_X02_Y06").stored_dataset_id == "BOOT_ORIGIN_ANCHOR_XPT_X02_Y06"


# ---------------------------------------------------------------------------
# 4. Chroma 1.5.9 4D Celestial & CIT Metadata Filtering
# ---------------------------------------------------------------------------

def test_the_hoard_chroma_4d_celestial_where_and_document_filtering(tmp_path):
    from memory.embedding_service import EmbeddingSpace
    from memory.the_hoard import HoardNode, TheHoard

    space = EmbeddingSpace(model="gemini-embedding-2-preview", dim=768)
    hoard = TheHoard(
        base_dir=str(tmp_path),
        chroma_path=str(tmp_path / "chroma_4d"),
        space=space,
    )
    try:
        assert hoard.vector_search_available() is True

        v_base = [0.0] * 768
        v_base[0] = 1.0
        v_other = [0.0] * 768
        v_other[0] = 0.99
        v_other[1] = 0.141

        n1 = HoardNode(
            ccid="CCID_STEP2_NODE_A",
            payload="Baton Rouge Celestial Spine Dragon Engine",
            embedding_768d=v_base,
            embed_space=space.id,
            created_at=1798000100.0,
            outcome_label=0.95,
            spacetime_anchor={
                "celestial_partition_key": "ROT_210_LUN_350_ORB_351",
                "grid_bucket": "ROT_210_ORB_330",
                "cit_crosspoint_id": "XPT_X02_Y06",
                "latitudinal_zone": "Z4_N_TEMPERATE",
                "frame": 2,
            },
            metadata={"tags": ["dragon", "celestial"]},
        )
        n2 = HoardNode(
            ccid="CCID_STEP2_NODE_B",
            payload="Friday Fortress SGOV Treasury Floor",
            embedding_768d=v_other,
            embed_space=space.id,
            created_at=1798050000.0,
            outcome_label=0.80,
            spacetime_anchor={
                "celestial_partition_key": "ROT_090_LUN_700_ORB_120",
                "grid_bucket": "ROT_090_ORB_120",
                "cit_crosspoint_id": "XPT_X10_Y04",
                "latitudinal_zone": "Z3_EQUATORIAL",
                "frame": 2,
            },
            metadata={"tags": ["fortress", "sgov"]},
        )
        assert hoard.chroma_upsert(n1) is True
        assert hoard.chroma_upsert(n2) is True

        # Exact + range + array $contains filter
        where_a = TheHoard.build_celestial_chroma_where(
            embed_space=space.id,
            celestial_partition_key="ROT_210_LUN_350_ORB_351",
            cit_crosspoint_id="XPT_X02_Y06",
            created_at_gte=1798000000.0,
            created_at_lte=1798010000.0,
            array_contains={"tags": "celestial"},
        )
        hits_a = hoard.chroma_query(v_base, n_results=5, where=where_a)
        assert [h["ccid"] for h in hits_a] == ["CCID_STEP2_NODE_A"]
        assert hits_a[0]["metadata"]["cit_crosspoint_id"] == "XPT_X02_Y06"

        # $nin + $or + where_document filter via chroma_candidates
        where_b = TheHoard.build_celestial_chroma_where(
            exclude_partition_keys=["ROT_210_LUN_350_ORB_351"],
            any_of=[
                {"latitudinal_zone": {"$eq": "Z3_EQUATORIAL"}},
                {"cit_crosspoint_id": {"$in": ["XPT_X10_Y04"]}},
            ],
        )
        cands_b = hoard.chroma_candidates(
            v_base,
            n_results=5,
            space_id=space.id,
            where=where_b,
            where_document={"$contains": "SGOV"},
        )
        assert [c["ccid"] for c in cands_b] == ["CCID_STEP2_NODE_B"]
        assert cands_b[0]["metadata"]["grid_bucket"] == "ROT_090_ORB_120"
    finally:
        hoard.close()


# ---------------------------------------------------------------------------
# 5. PhoenixRodin Loud EmbeddingService Provenance
# ---------------------------------------------------------------------------

def test_phoenix_rodin_loud_embedding_live_vs_degraded():
    from memory.PhoenixRodin import (
        DEFAULT_MONGODB_TOOL_SETTINGS,
        hybrid_search,
        search_mongodb_substrate_sync,
        vector_search,
    )
    from memory.embedding_service import EmbeddingResult, EmbeddingSpace, EmbeddingUnavailable

    class _LiveMockEmbedder:
        def __init__(self):
            self.space = EmbeddingSpace(model="gemini-embedding-2-exp-03-07", dim=768)

        def embed_query(self, text: str) -> EmbeddingResult:
            vec = [0.0] * 768
            vec[0] = 1.0
            return EmbeddingResult(vector=vec, space=self.space)

    class _OfflineMockEmbedder:
        def __init__(self):
            self.space = EmbeddingSpace(model="gemini-embedding-2-exp-03-07", dim=768)

        def embed_query(self, text: str) -> EmbeddingResult:
            raise EmbeddingUnavailable("NO_KEY", "Offline test mode")

    live_res = search_mongodb_substrate_sync(
        collection_name="braille_atlas_nodes",
        query="Starfire Sovereign Identity",
        limit=3,
        settings=DEFAULT_MONGODB_TOOL_SETTINGS,
        embedder=_LiveMockEmbedder(),
    )
    assert live_res["status"] == "SUCCESS"
    assert live_res["embedding_degraded"] is False
    assert live_res["embedding_source"] == "EMBEDDING_SERVICE_LIVE"
    assert live_res["fallback_reason"] is None

    degraded_res = search_mongodb_substrate_sync(
        collection_name="braille_atlas_nodes",
        query="Starfire Sovereign Identity",
        limit=3,
        settings=DEFAULT_MONGODB_TOOL_SETTINGS,
        embedder=_OfflineMockEmbedder(),
    )
    assert degraded_res["status"] == "SUCCESS"
    assert degraded_res["embedding_degraded"] is True
    assert degraded_res["embedding_source"] == "DETERMINISTIC_SHA256_FALLBACK"
    assert "EMBEDDING_UNAVAILABLE:NO_KEY" in str(degraded_res["fallback_reason"])

    async_vec = asyncio.run(
        vector_search(
            collection_name="braille_atlas_nodes",
            query="Starfire Sovereign Identity",
            client=None,
            database_name="integra_os",
            settings=DEFAULT_MONGODB_TOOL_SETTINGS,
            index_name="vector_index",
            embedding_field="embedding_768d",
            limit=3,
            embedder=_OfflineMockEmbedder(),
        )
    )
    assert async_vec["status"] == "SUCCESS"
    assert async_vec["embedding_degraded"] is True
    assert "EMBEDDING_UNAVAILABLE:NO_KEY" in str(async_vec["fallback_reason"])

    async_hyb = asyncio.run(
        hybrid_search(
            collection_name="braille_atlas_nodes",
            query="Starfire Sovereign Identity",
            text_search_field="ccid",
            client=None,
            database_name="integra_os",
            settings=DEFAULT_MONGODB_TOOL_SETTINGS,
            vector_index_name="vector_index",
            search_index_name="default",
            embedding_field="embedding_768d",
            limit=3,
            embedder=_LiveMockEmbedder(),
        )
    )
    assert async_hyb["status"] == "SUCCESS"
    assert async_hyb["embedding_degraded"] is False
    assert async_hyb["embedding_source"] == "EMBEDDING_SERVICE_LIVE"


# ---------------------------------------------------------------------------
# 6. Shiva_Orchestrator vs. Rodin Orchestrator Disambiguation & Bounded Loop
# ---------------------------------------------------------------------------

def test_shiva_vs_rodin_disambiguation_and_bounded_blueprint():
    from evolution.shiva_action.orchestrator import ShivaActionSuite
    from memory.Rodin_orchestrator_sub_agents_blueprint import (
        LoopAgent,
        RodinSubAgentLoopBlueprint,
        verify_shiva_rodin_disambiguation,
    )
    from orchestration.rodin_supervisor import RodinSupervisor

    # 1. Verify legacy hyphenated file is a thin canonical re-export shim
    shim_path = Path(__file__).resolve().parents[1] / "orchestration" / "orchestrator-Shiva_Actiontrue12_26.py"
    spec = importlib.util.spec_from_file_location("shiva_canonical_shim_mod", str(shim_path))
    assert spec is not None and spec.loader is not None
    shim_mod = importlib.util.module_from_spec(spec)
    sys.modules["shiva_canonical_shim_mod"] = shim_mod
    spec.loader.exec_module(shim_mod)
    assert shim_mod.SHIVA_CANONICAL_SHIM is True
    assert shim_mod.ShivaActionSuite is ShivaActionSuite
    assert shim_mod.ORCHESTRATOR_IDENTITY == "SHIVA_LAYER6_ANALYTICAL_SCALPEL"

    # 2. Verify RodinSubAgentLoopBlueprint bounds & zero DeprecationWarning
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always", DeprecationWarning)
        default_loop = RodinSubAgentLoopBlueprint(name="rodin_default", sub_agents=[])
        none_loop = RodinSubAgentLoopBlueprint(name="rodin_none_norm", sub_agents=[], max_iterations=None)
        zero_loop = RodinSubAgentLoopBlueprint(name="rodin_zero", sub_agents=[], max_iterations=0)

    dep_warnings = [w for w in caught if issubclass(w.category, DeprecationWarning)]
    assert dep_warnings == [], f"Unexpected DeprecationWarning on RodinSubAgentLoopBlueprint: {dep_warnings}"
    assert default_loop.max_iterations == 3
    assert none_loop.max_iterations == 3
    assert zero_loop.max_iterations == 0
    assert issubclass(LoopAgent, RodinSubAgentLoopBlueprint)

    with pytest.raises(ValueError, match="MAX_ALLOWED_ITERATIONS"):
        RodinSubAgentLoopBlueprint(name="rodin_excess", sub_agents=[], max_iterations=13)

    # 3. Verify symmetric runtime non-overlap guards
    loop_disambig = verify_shiva_rodin_disambiguation()
    assert loop_disambig["disambiguated"] is True
    assert ShivaActionSuite.assert_non_overlapping_identity(RodinSupervisor)["disambiguated"] is True
    assert RodinSupervisor.assert_non_overlapping_identity(ShivaActionSuite)["disambiguated"] is True

    class _CollidingOrchestrator:
        ORCHESTRATOR_IDENTITY = ShivaActionSuite.ORCHESTRATOR_IDENTITY
        ORCHESTRATOR_DOMAIN = ShivaActionSuite.ORCHESTRATOR_DOMAIN

    with pytest.raises(ValueError, match="collision"):
        ShivaActionSuite.assert_non_overlapping_identity(_CollidingOrchestrator)

    # 4. Verify RodinSupervisor extension report exposes disambiguation & embedding provenance
    sup = RodinSupervisor()
    ext = sup.get_attached_rodin_extensions()
    assert ext["status"] == "LIVE_AND_ATTACHED"
    assert ext["orchestrator_identity"] == "RODIN_PINEAL_SUPERVISOR"
    assert ext["subagent_loop_identity"] == "RODIN_PINEAL_SUPERVISOR_SUBAGENT_LOOP"
    assert ext["subagent_loop_max_iterations"] == 3
    assert ext["loop_agent_alias_compatible"] is True
    assert ext["shiva_disambiguation_verified"] is True
    assert "embedding_degraded" in ext and "embedding_source" in ext
