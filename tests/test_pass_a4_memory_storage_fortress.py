"""
Pass A-4 Regression Suite — Memory, Storage & Fortress Organs Verification.

Verifies all Pass A-4 audit repairs strictly inside isolated temporary substrates (`tmp_path`):
  1. `PhoenixCelestialGridEngine` & `NeuralGridThroughputEngine` dynamic-node MongoDB startup
     rehydration (`cit_crosspoints` & `plot_points_state`), lossless 768D vector reconstruction,
     duplicate `dataset_id` in-place update, and `10x12` `vector_space_manifest.json` parity.
  2. `mongodb_substrate._get_temporal_cadence_keys()` real `CelestialClockArchitecture` Sacred
     Calendar & `encode_time_braille_4()` cadence keys + isolated `SeedPackageManager` root resolution.
  3. `metatron_deploy.record_loop()` pre-insert SQLite `BEFORE INSERT` tolerance gate preventing
     orphan MongoDB `thermodynamic_loops` records on rejection, and mirroring full Kintsugi schema
     fields (`source_loop_id`, `momentum_delta`, `action_taken`, `shannon_entropy_h`) on minor drift.
  4. `TheHoard` in-place CCID deduplication, `sync_all_save_states(overwrite_existing=False)`
     preserving existing embedded shards, atomic `mark_outcome()`, `HotStorageRAMCache` startup
     `cold_vault_index` discovery, and `get_hoard_directory_alignment()` / external RAM hydration.
  5. `TokenStitchingEngine` numbered stage-header stripping, `SeasonalPatternMatcher` circular
     wraparound (`359° <-> 1°`, `0.99 <-> 0.01`), `AlexandriaProtocol` zero-fake-vector invariant,
     `CompleteNeuralGridRouterV2` bounded monotonic `checkpoint_chain`, and `PhoenixRodin`
     `$rankFusion` hybrid search + allowlisted MQL `filter` evaluation over `MongoDBPersistentSubstrate`.
  6. `FridayFortressHunter` `DUAL_CLOCK_SYNCHRONIZED` temporal coordinates & clean cardinal anchor,
     atomic `FridayFortressBank` & `AutophagicHarvestProtocol` with `allocation_pct` rebalancing,
     `MasterEpiphanyEngine` non-negative Shannon entropy clamping & clean cardinal anchor,
     `generate_trade_order()` executable legs across all 4 active strategies, `EvolvedHunterBridge`
     dynamic `America/Chicago` timezone & atomic bounded trade log, package-safe `swds_second_pass`
     import, and `IBKRPortfolioConnector` paper-port / 75-20-5 Fortress safety invariants.
"""

from __future__ import annotations

import asyncio
from datetime import datetime
import json
from pathlib import Path
import pytest


def test_phoenix_cit_and_throughput_mongodb_startup_rehydration(tmp_path: Path):
    from memory.braille_atlas_engine import (
        DatasetArchetype,
        NeuralGridThroughputEngine,
        PhoenixCelestialGridEngine,
    )
    from memory.database.mongodb_substrate import MongoDBPersistentSubstrate

    manifest_path = Path(__file__).resolve().parent.parent / "kernel_memory" / "vectors" / "vector_space_manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    assert manifest["braille_atlas_som_grid"] == "10x12"

    sub = MongoDBPersistentSubstrate(placeholder_root=tmp_path / "mongo_rehydrate")

    cit_1 = PhoenixCelestialGridEngine(substrate=sub, persist_on_init=True)
    assert cit_1.grid_capacity_telemetry()["occupied_crosspoints"] == 30

    p_doc = cit_1.phoenix_orbital_place_dataset(
        dataset_id="DOC_REHYDRATE_01",
        title="Keplerian WGS-84 Geodesic Ephemeris",
        raw_content="wgs84 ellipsoid observer tangential velocity baker louisiana morton quadtree",
        archetype=DatasetArchetype.KNOWLEDGE_DOCUMENT,
        epoch_sec=1797695512,
        target_lat_hint=30.5888,
        target_lon_hint=-91.1673,
    )
    p_save = cit_1.phoenix_orbital_place_dataset(
        dataset_id="SAVE_REHYDRATE_02",
        title="SWDS Five Hour Prompt Gated Consolidation",
        raw_content="slow wave deep sleep 18000 seconds ignore scheduled wake time phoenix rodin",
        archetype=DatasetArchetype.SAVE_STATE_MEMORY,
        epoch_sec=1797695600,
        target_lat_hint=14.0,
        target_lon_hint=-25.0,
    )
    p_iso = cit_1.phoenix_orbital_place_dataset(
        dataset_id="ISO_REHYDRATE_03",
        title="Mirror Maze Outlier Quarantine",
        raw_content="kintsugi z score outlier rogue x mutation sandbox",
        archetype=DatasetArchetype.KNOWLEDGE_DOCUMENT,
        epoch_sec=1797695700,
        target_lat_hint=-74.0,
        target_lon_hint=140.0,
        z_score_anomaly=4.15,
    )
    assert cit_1.grid_capacity_telemetry()["occupied_crosspoints"] == 33

    # Placing an existing dataset_id again updates in place without consuming a 34th crosspoint
    p_doc_repeat = cit_1.phoenix_orbital_place_dataset(
        dataset_id="DOC_REHYDRATE_01",
        title="Keplerian WGS-84 Geodesic Ephemeris Updated",
        raw_content="wgs84 ellipsoid observer tangential velocity baker louisiana morton quadtree updated",
        archetype=DatasetArchetype.KNOWLEDGE_DOCUMENT,
        epoch_sec=1797695800,
        target_lat_hint=30.5888,
        target_lon_hint=-91.1673,
    )
    assert p_doc_repeat["assigned_crosspoint_id"] == p_doc["assigned_crosspoint_id"]
    assert cit_1.grid_capacity_telemetry()["occupied_crosspoints"] == 33

    # Fresh restart instance (even with persist_on_init=True!) must rehydrate all 3 dynamic nodes
    cit_2 = PhoenixCelestialGridEngine(substrate=sub, persist_on_init=True)
    cap_2 = cit_2.grid_capacity_telemetry()
    assert cap_2["occupied_crosspoints"] == 33
    assert cap_2["open_crosspoints_available"] == 87
    assert cap_2["breakdown_by_archetype"][DatasetArchetype.KNOWLEDGE_DOCUMENT.value] == 1
    assert cap_2["breakdown_by_archetype"][DatasetArchetype.SAVE_STATE_MEMORY.value] == 1
    assert cap_2["breakdown_by_archetype"][DatasetArchetype.ISOLATED_NODE.value] == 1

    cp_rehydrated = cit_2.get_crosspoint(p_doc["assigned_crosspoint_id"])
    assert cp_rehydrated is not None
    assert cp_rehydrated.stored_dataset_id == "DOC_REHYDRATE_01"
    assert cp_rehydrated.compressed_payload is not None
    assert len(cp_rehydrated.vec_768d) == 768

    sweep = cit_2.phoenix_orbital_locate_nodes(
        query_text="Keplerian WGS-84 Geodesic Ephemeris Updated wgs84 ellipsoid observer tangential velocity baker louisiana morton quadtree updated",
        search_epoch_sec=1797695800,
        top_k=3,
    )
    assert sweep["top_located_nodes"][0]["dataset_id"] == "DOC_REHYDRATE_01"
    assert sweep["top_located_nodes"][0]["hamming_distance_bits"] == 0
    assert sweep["top_located_nodes"][0]["mrl_768d_similarity"] > 0.99

    # Throughput engine startup rehydration
    tp_1 = NeuralGridThroughputEngine(substrate=sub, persist_on_init=True)
    d_a = tp_1.designate_and_quantify_data(
        node_id="TP_NODE_A",
        title="Baker Origin Geodesic Anchor",
        raw_content="baker louisiana geodesic crosspoint morton",
        target_lat=30.5888,
        target_lon=-91.1673,
    )
    d_b = tp_1.designate_and_quantify_data(
        node_id="TP_NODE_B",
        title="Thermodynamic Loop Invariant",
        raw_content="metatron delta e zero loop closure",
        target_lat=55.0,
        target_lon=20.0,
    )
    tp_1.link_plot_points(d_a.assigned_plot_point_id, d_b.assigned_plot_point_id, weight=0.94)

    tp_2 = NeuralGridThroughputEngine(substrate=sub, persist_on_init=True)
    pp_a = tp_2.plot_points[d_a.assigned_plot_point_id]
    assert "TP_NODE_A" in pp_a.designated_nodes
    assert pp_a.relational_edges.get(d_b.assigned_plot_point_id) == pytest.approx(0.94)
    assert p_save["assigned_crosspoint_id"] in cit_2.crosspoints
    assert p_iso["assigned_crosspoint_id"] in cit_2.crosspoints


def test_mongodb_temporal_cadence_sacred_calendar_and_isolated_seed_package(tmp_path: Path):
    from memory.database.mongodb_substrate import (
        MongoDBPersistentSubstrate,
        SeedPackageManager,
        _get_temporal_cadence_keys,
    )
    from memory.the_hoard import TheHoard

    cadence = _get_temporal_cadence_keys()
    assert cadence["time_braille_4"] != "⠋⠁⠁⠁"
    assert len(cadence["time_braille_4"]) == 4
    assert 1 <= cadence["sacred_month"] <= 13
    assert 1 <= cadence["sacred_day"] <= 28
    assert 1 <= cadence["sacred_quarter"] <= 4
    assert cadence["sacred_month_key"].startswith("SACRED_Y")

    iso_home = tmp_path / "iso_homebase"
    hoard = TheHoard(base_dir=str(iso_home), chroma_path=str(iso_home / "local_dbs" / "chroma"))
    hoard.commit_node_v2(
        payload={"topic": "isolated seed package shard"},
        spacetime_anchor={"x": 30.5888, "y": -91.1673, "z": 0.0},
        ccid="CCID_ISO_SEED_01",
    )
    hoard.hot_cache.shunt_to_cold_vault("CCID_ISO_COLD_01", {"payload": "cold z1 test"})

    sub = MongoDBPersistentSubstrate(placeholder_root=iso_home / "local_dbs" / "mongodb_placeholder")
    seed_mgr = SeedPackageManager(
        substrate=sub,
        seed_packages_dir=iso_home / "kernel_memory" / "hoard" / "seed_packages",
    )
    res = seed_mgr.build_and_sync_monthly_seed_package(month_key="2026_12", hoard_instance=hoard)
    assert res["status"] == "SEED_PACKAGE_LINKED_AND_MONTHLY_SYNCED"
    assert res["hoard_link"]["raw_shards_count"] == 1
    assert res["hoard_link"]["cold_vault_z1_count"] == 1
    pkg_doc = json.loads(Path(res["seed_package_file"]).read_text(encoding="utf-8"))
    assert pkg_doc["time_braille_4"] != "⠋⠁⠁⠁"


def test_metatron_record_loop_rejects_without_orphan_and_logs_kintsugi_anomaly(tmp_path: Path, monkeypatch):
    import memory.database.metatron_deploy as md
    from memory.database.mongodb_substrate import MongoDBPersistentSubstrate

    iso_db_path = tmp_path / "metatron_iso.db"
    iso_sub = MongoDBPersistentSubstrate(placeholder_root=tmp_path / "mongo_metatron")

    monkeypatch.setattr(md, "_DB_DIR", tmp_path)
    monkeypatch.setattr(md, "_DB_PATH", iso_db_path)
    monkeypatch.setattr(md, "_connection", None)
    monkeypatch.setattr(md, "MONGODB_SUBSTRATE", iso_sub)
    md._invalidate_metatron_caches()

    try:
        boot = asyncio.run(md.bootstrap(session_id="GENESIS_BOOT_001"))
        assert boot["active_session_id"] == "GENESIS_BOOT_001"

        summary = md.MASTER_BLUEPRINT_DB.hydrate_master_blueprint()
        anchor_03 = summary["schema_meta_rules_0_0"]["0.3"]["identify"]["anchor"]
        assert "30.5888°N, 91.1673°W" in anchor_03
        assert "-91.1673W" not in anchor_03

        loops_before = iso_sub.get_collection("thermodynamic_loops").count_documents()
        anoms_before = iso_sub.get_collection("entropy_inversion_anomalies").count_documents()

        # 1. Violation exceeding closure_tolerance (0.005 > 0.0001, <= 0.05) MUST reject in SQLite
        #    and write ZERO orphan loop documents to MongoDB!
        rejected = md.record_loop(
            session_id="GENESIS_BOOT_001",
            cycle_iteration=99,
            input_momentum=500.0,
            exit_momentum=499.995,
        )
        assert rejected["status"] == "REJECTED_CATASTROPHIC"
        assert iso_sub.get_collection("thermodynamic_loops").count_documents() == loops_before
        assert iso_sub.get_collection("entropy_inversion_anomalies").count_documents() == anoms_before

        # 2. Minor deviation within closure_tolerance (0.00005 <= 0.0001) MUST commit AND log full Kintsugi anomaly!
        minor = md.record_loop(
            session_id="GENESIS_BOOT_001",
            cycle_iteration=100,
            input_momentum=500.0,
            exit_momentum=500.00005,
        )
        assert minor["status"] == "RECORDED"
        assert iso_sub.get_collection("thermodynamic_loops").count_documents() == loops_before + 1
        assert iso_sub.get_collection("entropy_inversion_anomalies").count_documents() == anoms_before + 1

        anom_docs = iso_sub.get_collection("entropy_inversion_anomalies").find()
        latest_anom = anom_docs[-1]
        assert latest_anom["source_loop_id"] == minor["loop_id"]
        assert latest_anom["momentum_delta"] == pytest.approx(0.00005)
        assert latest_anom["shannon_entropy_h"] == pytest.approx(2.6)
        assert latest_anom["action_taken"] == "Re-routed via P-SSR"
    finally:
        if md._connection is not None:
            md._connection.close()
            md._connection = None


def test_the_hoard_dedup_preserve_vectors_cold_vault_scan_and_alignment(tmp_path: Path):
    from memory.embedding_service import EmbeddingService, EmbeddingSpace
    from memory.the_hoard import HotStorageRAMCache, TheHoard
    from tests.embedding_fakes import ScriptedBackend

    base = tmp_path / "hoard_ws"
    (base / "The_Hoard").mkdir(parents=True)
    (base / "The Hoard").mkdir(parents=True)

    # Pre-seed a shunted Z1 file before initializing TheHoard to test startup cold_vault_index scan
    cold_dir = base / "kernel_memory" / "hoard" / "cold_vault_z1"
    cold_dir.mkdir(parents=True, exist_ok=True)
    (cold_dir / "CCID_PREEXISTING_Z1.json").write_text(
        json.dumps({"ccid": "CCID_PREEXISTING_Z1", "latitudinal_zone": "Z1_SOUTH_POLE", "payload": "archived"}),
        encoding="utf-8",
    )

    cache_check = HotStorageRAMCache(cold_vault_dir=str(cold_dir))
    assert "CCID_PREEXISTING_Z1" in cache_check.cold_vault_index

    svc = EmbeddingService(ScriptedBackend(), EmbeddingSpace())
    hoard_embedded = TheHoard(
        base_dir=str(base),
        chroma_path=str(base / "local_dbs" / "chroma_a"),
        embedder=svc,
    )

    # 1. Duplicate CCID commit updates in place instead of appending duplicate cache entries
    hoard_embedded.commit_node_v2(
        payload={"v": 1},
        spacetime_anchor={"x": 30.5888, "y": -91.1673, "z": 0.0},
        ccid="CCID_DEDUP_01",
    )
    hoard_embedded.commit_node_v2(
        payload={"v": 2},
        spacetime_anchor={"x": 30.5888, "y": -91.1673, "z": 0.0},
        ccid="CCID_DEDUP_01",
    )
    matching = [n for n in hoard_embedded.local_sparse_cache if n.ccid == "CCID_DEDUP_01"]
    assert len(matching) == 1
    assert matching[0].payload == {"v": 2}

    # 2. Atomic mark_outcome updates both disk shard and hot_ram
    assert hoard_embedded.mark_outcome("CCID_DEDUP_01", 1.0) is True
    shard_json = json.loads((base / "kernel_memory" / "hoard" / "raw_shards" / "CCID_DEDUP_01.json").read_text(encoding="utf-8"))
    assert shard_json["outcome_label"] == 1.0
    assert hoard_embedded.hot_cache.hot_ram["CCID_DEDUP_01"]["outcome_label"] == 1.0

    # 3. Embedded save state in The_Hoard/ preserved untouched when a non-embedder Hoard runs sync_all_save_states()
    ss_file = base / "The_Hoard" / "CCID_1799000001.json"
    ss_file.write_text(
        json.dumps({
            "ccid": "CCID_1799000001",
            "celestial_stamp": {"unix_epoch": 1799000001.0, "anchor": "Baker, Louisiana"},
            "work_completed_this_session": ["Embedded Save State Preservation Test"],
        }),
        encoding="utf-8",
    )
    r_emb = hoard_embedded.sync_save_state(str(ss_file), overwrite_existing=True)
    assert r_emb["mrl_embeddings_created"] is True
    hoard_embedded.close()

    # Second Hoard instance WITHOUT an embedder must NOT wipe the persisted embedding on sync_all_save_states()
    (base / "The Hoard" / "CCID_1799000002.json").write_text(
        json.dumps({
            "ccid": "CCID_1799000002",
            "celestial_stamp": {"unix_epoch": 1799000002.0, "anchor": "Baker, Louisiana"},
            "work_completed_this_session": ["External Space Folder Save State"],
        }),
        encoding="utf-8",
    )
    hoard_plain = TheHoard(base_dir=str(base), chroma_path=str(base / "local_dbs" / "chroma_b"))
    receipts = hoard_plain.sync_all_save_states()
    assert len(receipts) == 1
    assert receipts[0]["ccid"] == "CCID_1799000001"
    assert receipts[0]["already_present"] is True
    assert receipts[0]["mrl_embeddings_created"] is True

    ext = hoard_plain.hydrate_external_save_states_to_ram()
    assert ext["external_save_states_hydrated_in_ram"] == 1
    assert not (base / "kernel_memory" / "hoard" / "raw_shards" / "CCID_1799000002.json").exists()

    align = hoard_plain.get_hoard_directory_alignment()
    assert align["inner_the_hoard_underscore_count"] == 1
    assert align["inner_the_hoard_space_count"] == 1
    assert align["latest_numeric_save_state_ccid"] == "CCID_1799000002"
    hoard_plain.close()


def test_token_stitching_alexandria_rodin_checkpoint_bound_and_phoenix_rodin_hybrid(tmp_path: Path):
    from memory import PhoenixRodin
    from memory._settings import DEFAULT_MONGODB_TOOL_SETTINGS
    from memory.alexandria_protocol import AlexandriaProtocol
    from memory.database.mongodb_substrate import MongoDBPersistentSubstrate
    from memory.rodin_protocol import CompleteNeuralGridRouterV2
    from memory.the_hoard import TheHoard
    from memory.token_stitching import SeasonalPatternMatcher, TokenStitchingEngine

    # 1. TokenStitchingEngine numbered continuation tag stripping
    stitcher = TokenStitchingEngine()
    assert stitcher.verify_true() is True
    h1 = stitcher.generate_continuation_header()
    h2 = stitcher.generate_continuation_header()
    stitcher.current_stage = 12
    h12 = stitcher.generate_continuation_header()
    stitcher.append_chunk(f"Alpha-{h1}")
    stitcher.append_chunk(f"Beta-{h2}")
    stitcher.append_chunk(f"Gamma-{h12}-Omega")
    assert stitcher.finalize_stitched_document() == "Alpha-Beta-Gamma--Omega"

    # 2. SeasonalPatternMatcher circular wraparound across 360 deg and 1.0 cycle boundaries
    matcher = SeasonalPatternMatcher()
    matcher.register_shard(
        "Solstice Boundary Shard",
        {"earth_rotation_deg": 359.2, "lunar_cycle_ratio": 0.99, "orbital_trajectory_pos": 0.005},
        orbit_id=1,
    )
    hits = matcher.query_concurrent_seasonal_shards(
        {"earth_rotation_deg": 0.8, "lunar_cycle_ratio": 0.01, "orbital_trajectory_pos": 0.995},
        tolerances={"earth_rot": 5.0, "lunar": 0.05, "orbit": 0.02},
    )
    assert len(hits) == 1
    assert hits[0]["payload"] == "Solstice Boundary Shard"

    # 3. AlexandriaProtocol fallback embeds ZERO fake constant [0.5]*768 vectors
    iso_hoard = TheHoard(base_dir=str(tmp_path / "alex_hoard"), chroma_path=str(tmp_path / "alex_chroma"))
    alex = AlexandriaProtocol(daily_planet=False, hoard=iso_hoard)
    alex._daily_planet = False  # force internal fallback routine
    staged = alex._embed_into_hoard("PHASE 1 KNOWLEDGE REPORT: KEPLERIAN EPHEMERIS")
    assert staged["embed_space"] is None
    assert staged["embedding_status"] == "PENDING"
    assert all(v == 0.0 for v in staged["vector_768d"])
    assert staged["hoard_receipt"]["status"] == "COMMITTED_TO_HOARD_V2"
    iso_hoard.close()

    # 4. CompleteNeuralGridRouterV2 bounded monotonic checkpoint_chain
    router = CompleteNeuralGridRouterV2()
    for _ in range(505):
        snap = router.execute_neuron_checkpoint("T_BOUND", "PLOT_01", ["W1"], active_context_tokens=50000)
    assert len(router.checkpoint_chain) == router.MAX_CHECKPOINT_CHAIN
    assert snap.step_index == 505
    assert router.checkpoint_chain[0].step_index == 6

    # 5. PhoenixRodin hybrid_search ($rankFusion + allowlisted MQL filter + output_fields)
    sub = MongoDBPersistentSubstrate(placeholder_root=tmp_path / "mongo_phoenix_rodin")
    col = sub.get_collection("knowledge_items")
    col.insert_one({
        "_id": "K1",
        "title": "Baker WGS84 Celestial Ephemeris",
        "domain": "temporal",
        "tier": 1,
        "embedding": PhoenixRodin._deterministic_embed("Baker WGS84 Celestial Ephemeris"),
    })
    col.insert_one({
        "_id": "K2",
        "title": "Friday Fortress SGOV Margin Floor",
        "domain": "fortress",
        "tier": 2,
        "embedding": PhoenixRodin._deterministic_embed("Friday Fortress SGOV Margin Floor"),
    })

    hybrid_res = asyncio.run(
        PhoenixRodin.hybrid_search(
            client=sub,
            database_name="integra_test",
            settings=DEFAULT_MONGODB_TOOL_SETTINGS,
            collection_name="knowledge_items",
            query="Baker WGS84 Celestial Ephemeris",
            text_search_field="title",
            filter={"domain": {"$eq": "temporal"}, "tier": {"$gte": 1}},
            output_fields=["title", "domain"],
            limit=3,
        )
    )
    assert hybrid_res["status"] == "SUCCESS"
    assert len(hybrid_res["rows"]) == 1
    assert hybrid_res["rows"][0]["_id"] == "K1"
    assert "embedding" not in hybrid_res["rows"][0]
    assert hybrid_res["rows"][0]["search_score"] > 0.0

    bad_filter_res = asyncio.run(
        PhoenixRodin.hybrid_search(
            client=sub,
            database_name="integra_test",
            settings=DEFAULT_MONGODB_TOOL_SETTINGS,
            collection_name="knowledge_items",
            query="Baker",
            text_search_field="title",
            filter={"$where": "this.tier > 0"},
        )
    )
    assert bad_filter_res["status"] == "ERROR"


def test_fortress_hunter_dual_clock_bank_harvest_epiphany_evolved_and_ibkr(tmp_path: Path):
    from fortress.autophagic_harvest import AutophagicHarvestProtocol
    from fortress.bank_lobe import FridayFortressBank
    from fortress.epiphany_core import EpiphanyParameters, MasterEpiphanyEngine
    from fortress.evolved_algorithm import (
        EvolvedStrategyRouter,
        FedDirection,
        MarketState,
        StrategyType,
        generate_trade_order,
    )
    from fortress.evolved_hunter_bridge import EvolvedHunterBridge
    from fortress.hunter_engine import FridayFortressHunter
    from fortress.ibkr_portfolio_connector import (
        CANONICAL_MATRIX_HOLDINGS,
        IBKRPortfolioConnector,
        parse_ibkr_flex_xml,
    )
    import fortress.swds_second_pass as swds_second_pass

    assert hasattr(swds_second_pass, "SPX_QUARTERLY_CLOSE")

    # Seed isolated portfolio_state.json
    pstate_path = tmp_path / "portfolio_state.json"
    pstate_path.write_text(
        json.dumps({
            "current_state": {
                "total_equity_usd": 26666.67,
                "bank": {"equity_usd": 20000.0, "allocation_pct": 75.0},
                "reactor": {"equity_usd": 5333.33, "allocation_pct": 20.0},
                "shield": {"equity_usd": 1333.34, "allocation_pct": 5.0},
            }
        }),
        encoding="utf-8",
    )

    # 1. FridayFortressHunter Dual-Clock synchronization & zero double-negative coordinates
    hunter = FridayFortressHunter(target_delta=0.08, state_file_path=str(pstate_path))
    ticket = hunter.generate_trade_ticket(
        underlying="/MES",
        spot_price=5750.0,
        sgov_equity=20000.0,
        iv=0.18,
        dte=7.0,
        sign_ticket=True,
    )
    assert ticket["temporal_coordinates"]["status"] == "DUAL_CLOCK_SYNCHRONIZED"
    assert ticket["spatial_anchor"] == "Baton Rouge, Louisiana (30.4515°N, 91.1871°W)"
    assert "-91.1871°W" not in json.dumps(ticket)
    assert "-91.1673°W" not in json.dumps(ticket)
    assert hunter.verify_signed_ticket(ticket)["is_valid"] is True

    # 2. FridayFortressBank & AutophagicHarvestProtocol atomic rebalancing + allocation_pct updates
    bank = FridayFortressBank(state_file_path=str(pstate_path))
    new_total = bank.process_weekly_inflow(200.0)
    assert new_total == pytest.approx(26866.67, abs=0.02)
    after_inflow = json.loads(pstate_path.read_text(encoding="utf-8"))["current_state"]
    pct_sum = (
        after_inflow["bank"]["allocation_pct"]
        + after_inflow["reactor"]["allocation_pct"]
        + after_inflow["shield"]["allocation_pct"]
    )
    assert pct_sum == pytest.approx(100.0, abs=0.05)

    harvester = AutophagicHarvestProtocol(state_file_path=str(pstate_path))
    h_res = harvester.execute_december_harvest()
    assert h_res["total_flushed_to_bank_usd"] > 0.0
    assert h_res["margin_lock_floor_satisfied"] is True
    after_harvest = json.loads(pstate_path.read_text(encoding="utf-8"))["current_state"]
    assert after_harvest["bank"]["equity_usd"] > 20000.0

    # 3. MasterEpiphanyEngine non-negative entropy clamping & clean cardinal anchor
    epi = MasterEpiphanyEngine()
    assert epi.verify_true() is True
    tripped, h_val = epi.monitor_in_flight_entropy(1.25)  # > 1.0 must clamp to 1.0 -> h_t = 0.0 >= 0.0
    assert tripped is False
    assert h_val >= 0.0
    epi_status = epi.get_status()
    assert epi_status["anchor"] == "30.4515°N, 91.1871°W"
    omega = epi.compute_epiphany_integral(
        EpiphanyParameters(0.98, 0.002, 0.01, 33.3, 10.0, 0.04, True, 1.0),
        delta_phi=0.00274,
    )
    assert omega > 0.0

    # 4. EvolvedStrategyRouter + generate_trade_order produces non-empty legs across all 4 strategies
    router = EvolvedStrategyRouter(account_size=25_000.0)
    scenarios = [
        (MarketState(datetime(2026, 12, 19, 10, 0), 4800.0, 42.0, 4.5, FedDirection.EASING, -16.0, prior_quarter_vix=28.0), StrategyType.CRISIS_ALPHA_CAPTURE),
        (MarketState(datetime(2026, 12, 19, 10, 0), 5100.0, 29.0, 5.25, FedDirection.TIGHTENING, -8.0, prior_quarter_vix=21.0), StrategyType.WISDOM_BEAR_SPREAD),
        (MarketState(datetime(2026, 12, 19, 10, 0), 5900.0, 11.5, 3.75, FedDirection.NEUTRAL, 5.0, prior_quarter_vix=12.0, low_vol_streak=3), StrategyType.WISDOM_PREMIUM_COMPOUND),
        (MarketState(datetime(2026, 12, 19, 10, 0), 5750.0, 18.5, 4.25, FedDirection.NEUTRAL, 3.5, prior_quarter_vix=17.0), StrategyType.WISDOM_MULTI_ASSET),
    ]
    for m_state, expected_strat in scenarios:
        strat, params = router.route_strategy(m_state)
        assert strat == expected_strat
        order = generate_trade_order(strat, params, m_state)
        assert len(order["legs"]) >= 1, f"Expected non-empty legs for {strat}"

    # 5. EvolvedHunterBridge PAPER mode execution + atomic save_trade_log
    hist_path = tmp_path / "trade_history.json"
    bridge = EvolvedHunterBridge(
        account_size=25_000.0,
        target_delta=0.08,
        state_file_path=str(pstate_path),
        history_file=str(hist_path),
        mode="PAPER",
    )
    cycle = bridge.execute_cycle(spx_price=5750.0, vix_level=18.5, sgov_equity=20000.0)
    assert cycle["status"] == "CYCLE_COMPLETE"
    assert cycle["trade_ticket"]["temporal_coordinates"]["status"] == "DUAL_CLOCK_SYNCHRONIZED"
    saved_to = bridge.save_trade_log()
    assert saved_to == str(hist_path)
    assert len(json.loads(hist_path.read_text(encoding="utf-8"))) == 1

    # 6. IBKRPortfolioConnector read-only & 75/20/5 Fortress alignment invariants
    total_target_pct = sum(float(h["portfolio_target_pct"]) for h in CANONICAL_MATRIX_HOLDINGS)
    assert total_target_pct == pytest.approx(100.0)
    with pytest.raises(ValueError):
        parse_ibkr_flex_xml("<!DOCTYPE foo><FlexQueryResponse/>")

    conn = IBKRPortfolioConnector()
    conn._probe_gateways_cached = lambda: {  # type: ignore[method-assign]
        "client_portal_5000": False,
        "tws_paper_7497": False,
        "tws_live_7496": False,
        "ibg_paper_4002": False,
        "ibg_live_4001": False,
    }
    enriched = conn.enrich_fortress_status(json.loads(pstate_path.read_text(encoding="utf-8")))
    assert enriched["ibkr_connection"]["read_only"] is True
    assert enriched["ibkr_connection"]["connected"] is False
    assert enriched["ibkr_connection"]["mode"] == "AWAITING_IBKR_CREDENTIALS"
    assert "planned_vs_actual" in enriched
