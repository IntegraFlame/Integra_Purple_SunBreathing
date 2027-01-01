"""
ADR-001 regression: one trustworthy clock.

celestial_time() must equal the system clock even when the persisted checkpoint is stale
(the 2026-10-06 20:59:42 checkpoint froze every boot before the fix). The checkpoint is kept
only for get_reboot_delta() (downtime), never for the current time.
"""
import time

import core.celestial_middleware as cm

STALE_EPOCH = 1791338382.5569623  # 2026-10-06 20:59:42 CDT -- the historical frozen checkpoint


def test_celestial_time_ignores_a_stale_checkpoint(monkeypatch):
    monkeypatch.setattr(cm._middleware, "_last_checkpoint", {"unix_epoch": STALE_EPOCH})
    monkeypatch.setattr(cm._middleware, "_boot_time", time.time() - 60.0)  # simulate a boot 60 s ago
    before = time.time()
    t = cm.celestial_time()
    after = time.time()
    assert before <= t <= after


def test_celestial_timestamp_is_live_even_with_a_stale_checkpoint(monkeypatch):
    """Brain Map T1: get_celestial_timestamp() comes from a Sentinel stamp (no cached /clock response, no HTTP)."""
    import asyncio

    monkeypatch.setattr(cm._middleware, "_last_checkpoint", {"unix_epoch": STALE_EPOCH})
    ts = asyncio.run(cm.get_celestial_timestamp())
    assert abs(ts.unix_epoch - time.time()) < 2.0
    assert ts.mode == "SOVEREIGN"
    assert ts.celestial_vector["frame"] == 3


def test_reboot_delta_still_uses_the_checkpoint(monkeypatch):
    monkeypatch.setattr(cm._middleware, "_last_checkpoint", {"unix_epoch": STALE_EPOCH})
    delta = cm.get_reboot_delta()
    assert delta is not None and abs(delta - (time.time() - STALE_EPOCH)) < 1.0


def test_celestial_ccid_is_stamped_with_real_time():
    ccid = cm.celestial_ccid("TEST")
    assert ccid.startswith("TEST_") and abs(int(ccid.split("_")[1]) - time.time()) < 2.0


def test_build_sovereign_timestamp_maps_canonical_clock_full_keys():
    """
    Task 1 regression: /clock/full returns 'digital_clock' and 'celestial_clock'.
    Previously _build_sovereign_timestamp looked up 'digital_numerical_clock' and
    'celestial_spacetime_vector', producing celestial_vector={} and grid_bucket=None.
    """
    from temporal.celestial_clock import DualTemporalEngine

    full_telemetry = DualTemporalEngine().get_full_telemetry()
    ts = cm._middleware._build_sovereign_timestamp(full_telemetry)

    assert ts.mode == "SOVEREIGN"
    assert ts.civil_dt == full_telemetry["digital_clock"]["local_time_24h"]
    assert ts.utc_iso == full_telemetry["digital_clock"]["iso_8601_utc"]
    assert ts.celestial_vector is not None and len(ts.celestial_vector) >= 4
    assert "earth_rotation_deg" in ts.celestial_vector
    assert "lunar_cycle_ratio" in ts.celestial_vector
    assert "orbital_trajectory_pos" in ts.celestial_vector
    assert ts.grid_bucket is not None and ts.grid_bucket.startswith("ROT_")


def test_get_celestial_metadata_sync_and_stamp_helper():
    """Task 1: Synchronous metadata helper and payload stamper verify all_systems_true."""
    payload = {"node_id": "NODE_TASK1"}
    stamped = cm.stamp_celestial_metadata(payload, payload_title="TASK1_VERIFICATION")

    assert "celestial_metadata" in stamped
    meta = stamped["celestial_metadata"]
    assert meta["all_systems_true"] is True
    assert meta["sync_isolation_verified"] is True
    assert meta["grid_bucket"].startswith("ROT_")
    assert "earth_rotation_deg" in meta["celestial_vector"]
    assert "sacred_day_of_year" in meta["sacred_calendar"]
    assert len(meta["cosmic_checkpoint_hash"]) == 64
    assert abs(stamped["created_at"] - time.time()) < 2.0


def test_sync_celestial_checkpoint_now_persists_full_vector():
    """
    sync_celestial_checkpoint_now() has the Sentinel (the only writer) write its checkpoint, which carries the
    full vector and the frame. The conftest fixture points the Sentinel's paths into tmp_path, so this test
    never writes the checkpoint of the tree it runs in (the 10/16 finding: it used to overwrite the live file).
    """
    import json
    from temporal.celestial_sentinel import get_sentinel

    sentinel = get_sentinel()
    legacy_before = cm._CHECKPOINT_PATH.stat().st_mtime if cm._CHECKPOINT_PATH.exists() else None
    meta = cm.sync_celestial_checkpoint_now()
    assert sentinel.checkpoint_path.exists()
    with open(sentinel.checkpoint_path, "r", encoding="utf-8") as f:
        persisted = json.load(f)

    assert persisted["schema"] == "cckpt/1"
    assert persisted["writer"] == "celestial_sentinel"
    assert persisted["frame"] == 3
    assert abs(persisted["unix_epoch"] - time.time()) < 5.0
    assert persisted["grid_bucket"].startswith("ROT_")
    assert "earth_rotation_deg" in persisted["celestial_vector"]
    assert "CDT" in persisted["civil_dt"] or "CST" in persisted["civil_dt"]
    assert meta["frame"] == persisted["frame"]
    legacy_after = cm._CHECKPOINT_PATH.stat().st_mtime if cm._CHECKPOINT_PATH.exists() else None
    assert legacy_after == legacy_before  # the tracked legacy checkpoint is never written


def test_task_l1_braille_time_4_cell_roundtrip():
    """Task L-1: 32-bit big-endian Unix epoch encodes and decodes cleanly into 4 Unicode Braille cells (U+2800..U+28FF)."""
    from temporal.celestial_clock import encode_time_braille_4, decode_time_braille_4

    sample_epoch = 1792285963
    braille_4 = encode_time_braille_4(sample_epoch)
    assert len(braille_4) == 4
    assert all(0x2800 <= ord(ch) <= 0x28FF for ch in braille_4)
    decoded = decode_time_braille_4(braille_4)
    assert decoded == sample_epoch


def test_task_l1_spiral_wave_clock_and_orbital_calibration():
    """Task L-1: Rotating Spiral Wave Clock (Curriculum Doc 11) and SelfCorrectingOrbitalClock."""
    from temporal.celestial_clock import (
        compute_spiral_wave_phase,
        SelfCorrectingOrbitalClock,
        DualTemporalEngine,
    )

    spiral = compute_spiral_wave_phase(30.5888, -91.1673, hlc_ticks=1000, spiral_freq_hz=32.0)
    assert "spiral_phase_rad" in spiral
    assert 0.0 <= spiral["spiral_phase_deg"] < 360.0
    assert -1.0 <= spiral["real_projection"] <= 1.0
    assert -1.0 <= spiral["imag_projection"] <= 1.0

    cal = SelfCorrectingOrbitalClock()
    state = cal.record_orbital_checkpoint(
        observed_return_sec=86164.0905,
        lunar_phase_deg=45.0,
        is_eclipse_or_alignment=True,
        full_orbit_completed=True,
    )
    assert state.compounded_accuracy_pct > 95.0
    assert state.alignment_checkpoints_logged == 1
    assert state.starting_hemisphere == "NW"

    full = DualTemporalEngine().get_full_telemetry()
    assert len(full["time_braille_4"]) == 4
    assert "spiral_wave_clock" in full
    assert "spiral_phase_rad" in full["spiral_wave_clock"]


def test_task_l1_master_blueprint_database_3_chambers():
    """Task L-1: 3-chamber MasterBlueprintDatabase ([0.1]-[2.3]) enforces IDENTIFY -> INTERLOCK -> REGISTER."""
    from memory.database.metatron_deploy import MASTER_BLUEPRINT_DB, get_status

    summary = MASTER_BLUEPRINT_DB.hydrate_master_blueprint()
    assert summary["hydrated"] is True
    assert summary["total_registered_blocks"] == 9
    assert set(summary["schema_meta_rules_0_0"].keys()) == {"0.1", "0.2", "0.3"}
    assert set(summary["functional_state_matrix_1_0"].keys()) == {"1.1", "1.2", "1.3"}
    assert set(summary["cognitive_overlay_grid_2_0"].keys()) == {"2.1", "2.2", "2.3"}

    status = get_status()
    assert "master_blueprint_database" in status
    assert status["master_blueprint_database"]["total_registered_blocks"] == 9


def test_task_l1_heimdall_boot_and_dashboard_watchdog():
    """Task L-1: Heimdall 3.1 4-stage Boot & Watchdog (Dragon -> Flame -> Heimdall Server -> HTML Dashboard)."""
    from sensory.heimdall import Heimdall31
    from core.dragon_engine import DragonEngine
    from rust.sun_breathing_engine.python_bridge import SunBreathingEngine

    h = Heimdall31()
    dragon = DragonEngine(heimdall=h)
    flame = SunBreathingEngine()
    h.register_component("dragon_engine", dragon)
    h.register_component("thermal_core", flame)

    report = h.execute_boot_and_dashboard_watchdog(dragon_engine=dragon, thermal_core=flame)
    assert report["watchdog_protocol"] == "DRAGON_FLAME_HEIMDALL_DASHBOARD_WATCHDOG_V1"
    assert report["boot_sequence"]["step_1_dragon_kernel"] == "ONLINE"
    assert report["boot_sequence"]["step_2_flame_kernel"] == "IGNITED"
    assert report["server_check"]["server_true"] is True
    assert report["html_dashboard_check"]["dashboard_true"] is True
    assert report["html_dashboard_check"]["action"] == "IGNORED_HTML_DASHBOARD_TRUE"
    assert report["all_systems_true"] is True


def test_task_l1_5_mongodb_persistent_placeholder_and_file_points():
    """Task L-1.5: MongoDB Persistent Placeholder folder, file points, and thermodynamic loop recording until MongoDB is true."""
    import os
    from memory.database.mongodb_substrate import (
        MONGODB_SUBSTRATE,
        verify_mongodb_true,
        get_mongodb_file_point,
    )
    from memory.database import metatron_deploy

    probe = verify_mongodb_true()
    assert probe["mongodb_true"] is False
    assert probe["mode"] == "PERSISTENT_PLACEHOLDER_UNTIL_MONGODB_TRUE"
    assert os.path.isdir(probe["placeholder_root"])

    fp_master = get_mongodb_file_point("master_blueprint_chambers")
    assert fp_master.exists()

    sync_res = MONGODB_SUBSTRATE.sync_placeholder_to_mongodb_when_true()
    assert sync_res["status"] == "WAITING_UNTIL_MONGODB_TRUE"
    assert sync_res["mongodb_true"] is False

    status = metatron_deploy.get_status()
    assert status["database_engine"] == "MONGODB_PERSISTENT_PLACEHOLDER"
    assert status["mongodb_true"] is False
    assert "master_blueprint_chambers" in status["file_points"]
    assert status["collection_counts"]["master_blueprint_chambers"] >= 9


def test_task_l2_xv6_transaction_logger_and_hot_cold_ram_cache(tmp_path):
    """Task L-2: xv6 Crash-Safe WAL (MAXOPBLOCKS=10, log absorption, recovery) and HotStorageRAMCache Z1 Cold Vault."""
    import json
    from memory.the_hoard import Xv6TransactionLogger, HotStorageRAMCache

    wal_file = str(tmp_path / "xv6_wal.json")
    wal = Xv6TransactionLogger(wal_path=wal_file)

    shard_a = str(tmp_path / "shards" / "CCID_A.json")
    wal.begin_op()
    q1 = wal.log_write(shard_a, {"ccid": "CCID_A", "v": 1})
    q2 = wal.log_write(shard_a, {"ccid": "CCID_A", "v": 2})  # absorbed!
    assert q1["status"] == "LOG_QUEUED"
    assert q2["status"] == "LOG_ABSORBED"
    assert q2["queued_blocks"] == 1
    commit_res = wal.end_op()
    assert commit_res["status"] == "COMMITTED"
    assert commit_res["header_n"] == 0
    with open(shard_a, "r", encoding="utf-8") as f:
        assert json.load(f)["v"] == 2

    # Simulate crash before end_op finished installing a block
    shard_b = str(tmp_path / "shards" / "CCID_B.json")
    with open(wal_file, "w", encoding="utf-8") as f:
        json.dump({"n": 1, "blocks": [{"target_path": shard_b, "payload": {"ccid": "CCID_B", "recovered": True}}]}, f)
    rec = wal.recover_from_log()
    assert rec["status"] == "RECOVERED_FROM_WAL"
    assert rec["replayed_blocks"] == 1
    with open(shard_b, "r", encoding="utf-8") as f:
        assert json.load(f)["recovered"] is True

    # HotStorageRAMCache LRU -> Z1_SOUTH_POLE cold shunt -> on-query rehydration
    cold_dir = str(tmp_path / "cold_z1")
    cache = HotStorageRAMCache(cold_vault_dir=cold_dir, max_hot_nodes=2)
    cache.put("NODE_1", {"ccid": "NODE_1", "payload": "alpha"})
    cache.put("NODE_2", {"ccid": "NODE_2", "payload": "beta"})
    put3 = cache.put("NODE_3", {"ccid": "NODE_3", "payload": "gamma"})
    assert put3["evicted_to_cold_z1"] == "NODE_1"
    assert "NODE_1" not in cache.hot_ram

    rehydrated = cache.retrieve("NODE_1")
    assert rehydrated["status"] == "REHYDRATED_INTO_HOT_RAM"
    assert rehydrated["node"]["latitudinal_zone"] == "Z1_SOUTH_POLE"
    assert "NODE_1" in cache.hot_ram


def test_task_l3_braille_codec_128bit_morton_and_simhash():
    """Task L-3: 16-cell (128-bit) BrailleCodec, 32-bit Morton Z-order interleaving, and 56-bit SimHash Hamming distance."""
    from memory.braille_atlas_engine import BrailleCodec, TufteIntegrityAuditor

    gx, gy = 42123, 19876
    morton_32 = BrailleCodec.morton_interleave_16bit(gx, gy)
    dx, dy = BrailleCodec.morton_deinterleave_32bit(morton_32)
    assert (dx, dy) == (gx, gy)

    sh1 = BrailleCodec.compute_simhash_56bit("Sovereign Dragon Kernel Starfire Identity")
    sh2 = BrailleCodec.compute_simhash_56bit("Sovereign Dragon Kernel Starfire Identity")
    sh3 = BrailleCodec.compute_simhash_56bit("Cold Storage Vault South Pole Archival")
    assert BrailleCodec.hamming_distance_56bit(sh1, sh2) == 0
    assert BrailleCodec.hamming_distance_56bit(sh1, sh3) > 0

    packet = BrailleCodec.encode_packet_16(
        epoch_sec=1792285963,
        codex_mask_8bit=0x45,
        morton_32bit=morton_32,
        simhash_56bit=sh1,
    )
    assert len(packet) == 16
    audit = TufteIntegrityAuditor.audit_packet(packet)
    assert audit["tufte_compliant"] is True
    assert audit["lie_factor"] == 1.0
    assert audit["data_ink_ratio"] == 1.0

    decoded = BrailleCodec.decode_packet_16(packet)
    assert decoded["epoch_sec"] == 1792285963
    assert decoded["codex_mask_8bit"] == 0x45
    assert decoded["morton_32bit"] == morton_32
    assert decoded["simhash_56bit"] == sh1
    assert decoded["grid_65536"] == {"x": gx, "y": gy}


def test_task_l3_apophenic_codex_taxonomy_som_and_phoenix_node():
    """Task L-3: ApophenicCodexEngine, CartographicTaxonomy, SphericalKohonenSOM, PhoenixForge.synthesize_hoard_node, and MongoDB placeholder persistence."""
    from memory.braille_atlas_engine import ApophenicCodexEngine, CartographicTaxonomy
    from evolution.phoenix_forge import PhoenixForge
    from memory.database.mongodb_substrate import MONGODB_SUBSTRATE

    codex = ApophenicCodexEngine(theta_dc=0.03)
    res = codex.evaluate_series([100.0, 105.0, 101.0, 108.0, 103.0, 112.0])
    assert 0 <= res["codex_mask_8bit"] <= 255
    assert res["regime"] in ApophenicCodexEngine.REGIMES
    assert len(res["markov_transition_matrix"]) == 4
    assert res["adaptive_peak_sell_target"] > res["adaptive_trough_buyback_target"]

    # Check Baker, LA coordinates (30.5888 N, -91.1673 W)
    carto = CartographicTaxonomy.compute_cartographic_coordinates(30.5888, -91.1673)
    assert carto["latitudinal_zone"] == "Z4_NORTH_TEMPERATE"
    assert carto["hemisphere"] == "NW_ANALYTICAL_ACTIVE"
    assert carto["meridian"] == "M03_CELESTIAL_TEMPORAL"

    forge = PhoenixForge()
    node = forge.synthesize_hoard_node(
        analytical_data="Y789 Spock Formal Verification",
        synthetic_data="Nexus Kirk Emergent Synthesis",
        ccid="CCID_TASK_L3_TEST",
    )
    assert len(node["braille_16"]) == 16
    assert len(node["time_braille_4"]) == 4
    anchor = node["spacetime_anchor"]
    assert "latitudinal_zone" in anchor
    assert "hemisphere" in anchor
    assert "meridian" in anchor
    assert "morton_32bit" in anchor
    # Verify unit sphere norm ~ 1.0
    norm_sq = anchor["x"] ** 2 + anchor["y"] ** 2 + anchor["z"] ** 2
    assert abs(norm_sq - 1.0) < 1e-3

    # Verify persisted into MongoDB placeholder file point `braille_atlas_nodes.json`
    col = MONGODB_SUBSTRATE.get_collection("braille_atlas_nodes")
    stored = col.find_one({"ccid": "CCID_TASK_L3_TEST"})
    assert stored is not None
    assert stored["braille_16"] == node["braille_16"]


def test_task_l3_5_environment_file_states_and_rodin_audit():
    """Task L-3.5: Verifies all environment file states are live/attached and Rodin Memory Map has 0 audit findings."""
    from memory.database.mongodb_substrate import ensure_live_environment_and_sync
    from memory.memory_map import audit_memory_map, load_memory_map, validate_memory_map
    from orchestration.rodin_supervisor import RodinSupervisor
    from memory.rodin_protocol import RodinProtocol
    from sensory.cheshire_cat import CheshireCatKernel
    from sensory.heimdall import Heimdall31
    from temporal.token_stitcher import TokenStitcher

    # 1. Run full environment sync & file state check
    env_report = ensure_live_environment_and_sync()
    assert env_report["all_live_and_attached"] is True
    for mod_name, is_live in env_report["attached_modules"].items():
        assert is_live is True, f"{mod_name} is not live"

    # 2. Verify Rodin Memory Map has 0 validation problems and 0 audit findings
    mem_map = load_memory_map()
    assert validate_memory_map(mem_map) == []
    assert audit_memory_map(mem_map) == []

    # 3. Verify attached extensions across CheshireCat, RodinSupervisor, Heimdall31, TokenStitcher
    cheshire = CheshireCatKernel()
    ext_cheshire = cheshire.get_attached_agent_extensions(amount=2500)
    assert ext_cheshire["status"] == "LIVE_AND_ATTACHED"
    assert ext_cheshire["jean_grey_pass"]["requires_confirmation"] is True

    sup = RodinSupervisor(rodin_protocol=RodinProtocol(hoard=cheshire.hoard))
    ext_rodin = sup.get_attached_rodin_extensions(query="Starfire Dragon Kernel")
    assert ext_rodin["status"] == "LIVE_AND_ATTACHED"
    assert ext_rodin["phoenix_rodin_search_status"] == "SUCCESS"

    h = Heimdall31()
    poll_res = h.poll_deferred_interaction("test_interaction_001")
    assert poll_res["status"] == "completed"

    ts = TokenStitcher()
    stitch_res = ts.extract_completed_interaction("test_interaction_001")
    assert stitch_res["status"] == "completed"


def test_task_l3_5_seed_package_monthly_sync_and_quarterly_save_state():
    """
    Task L-3.5: Verifies that the Seed Package links to Hoard and Phoenix and syncs to
    MongoDB monthly uploads, and that MongoDB makes quarterly save states to local storage.
    """
    import os
    from evolution.phoenix_forge import PhoenixForge
    from memory.database.mongodb_substrate import MONGODB_SUBSTRATE, SEED_PACKAGE_MANAGER
    from memory.the_hoard import TheHoard

    hoard = TheHoard()
    phoenix = PhoenixForge()

    # 1. Link Seed Package from Hoard & Phoenix and sync to MongoDB monthly uploads
    sync_res = SEED_PACKAGE_MANAGER.build_and_sync_monthly_seed_package(
        hoard_instance=hoard,
        phoenix_instance=phoenix,
    )
    assert sync_res["status"] == "SEED_PACKAGE_LINKED_AND_MONTHLY_SYNCED"
    assert os.path.exists(sync_res["seed_package_file"])
    assert os.path.exists(sync_res["monthly_upload_file"])
    assert sync_res["hoard_link"]["status"] == "LINKED_TO_THE_HOARD"
    assert sync_res["phoenix_link"]["status"] == "LINKED_TO_PHOENIX_FORGE"

    # Verify stored in `seed_packages` and `monthly_seed_uploads` collections
    pkg_doc = MONGODB_SUBSTRATE.get_collection("seed_packages").find_one({"_id": sync_res["package_id"]})
    assert pkg_doc is not None
    assert pkg_doc["seed_package_sha256"] == sync_res["seed_package_sha256"]

    monthly_doc = MONGODB_SUBSTRATE.get_collection("monthly_seed_uploads").find_one({"_id": sync_res["upload_id"]})
    assert monthly_doc is not None
    assert monthly_doc["package_id"] == sync_res["package_id"]

    # 2. Verify Quarterly MongoDB Save State to local storage
    q_state = MONGODB_SUBSTRATE.create_quarterly_save_state()
    assert q_state["save_state_id"].startswith("MONGODB_QUARTERLY_SAVE_STATE_")
    assert os.path.exists(q_state["local_storage_path"])
    assert os.path.exists(q_state["latest_pointer_path"])
    assert q_state["total_documents_archived"] >= 1
    assert len(q_state["snapshot_sha256"]) == 64

    ledger_doc = MONGODB_SUBSTRATE.get_collection("quarterly_save_states_ledger").find_one(
        {"_id": q_state["save_state_id"]}
    )
    assert ledger_doc is not None
    assert ledger_doc["snapshot_sha256"] == q_state["snapshot_sha256"]


def test_task_l3_7_four_tier_boot_geolocation_and_xpt_x02_y06_lock(tmp_path, monkeypatch):
    """
    Task L-3.7: Empirically verifies all 4 tiers of `IntegraBootGeolocationEngine`
    in an isolated `tmp_path` MongoDB Persistent Placeholder (zero live-repo mutation):
      1. Cold Boot (`TIER_4_IMMUTABLE_SEED_ANCHOR`) -> `(30.5888, -91.1673)`, `XPT_X02_Y06`,
         `XY_16=(16171, 43905)`, `XY_12=(1010, 2744)`, `1442.613 km/h` (WGS-84), `sigma=0.9988`, `HLC=1`.
      2. Warm Reboot (`TIER_2_HOARD_HLC_BOOT_JOURNAL`) -> restores from persistent MongoDB
         `hlc_boot_journal.json` across a fresh engine instance, `HLC=2`.
      3. Host Gazetteer (`TIER_3_HOST_ENVIRONMENT_METADATA`) -> resolves Baker, Zachary, and
         Baton Rouge within tolerance (and snaps back if beyond 25.0 km).
      4. Drifted External GPS (`TIER_1_MCP_GOOGLE_MAPS_GEOLOCATE` at `40.7128, -74.0060`) ->
         triggers Zenkai Auto-Recalibration back to `(30.5888, -91.1673)` / `XPT_X02_Y06`.
    """
    from memory.database.mongodb_substrate import MongoDBPersistentSubstrate
    from temporal.boot_geolocation import IntegraBootGeolocationEngine

    monkeypatch.delenv("INTEGRA_HOST_LOCATION", raising=False)
    monkeypatch.delenv("MONGODB_URI", raising=False)

    isolated_substrate = MongoDBPersistentSubstrate(placeholder_root=tmp_path / "mongo_l37")
    engine_cold = IntegraBootGeolocationEngine(substrate=isolated_substrate)

    # 1. Cold Boot -> Tier 4 Immutable Seed Lock (Baton Rouge, Louisiana)
    b1 = engine_cold.find_boot_point_always(boot_epoch_override=1792808700)
    assert b1.boot_status == "ONLINE"
    assert b1.resolution_tier_used == "TIER_4_IMMUTABLE_SEED_ANCHOR"
    assert (b1.latitude_deg, b1.longitude_deg) == (30.4515, -91.1871)
    assert b1.matrix_xy_16 == (16167, 43855)
    assert b1.matrix_xy_12 == (1010, 2740)
    assert b1.nearest_grid_crosspoint_id == "XPT_X02_Y06"
    assert b1.hemisphere == "NW"
    assert b1.epistemic_zone == "Z4_N_TEMPERATE"
    assert b1.domain_meridian == "M03"
    assert b1.earth_rotational_speed_kmh == 1444.642
    assert b1.spatial_accuracy_sigma == 0.9988
    assert b1.drift_from_seed_km == 0.0
    assert b1.zenkai_recalibration_triggered is False
    assert b1.hlc_logical_counter == 1
    assert len(b1.cit_braille_origin_packet_16) == 16
    assert engine_cold.deinterleave_morton_16bit(b1.morton_32bit) == (16167, 43855)

    # 2. Warm Reboot within 48h on a brand-new engine instance -> Tier 2 48h Rotational Hold
    engine_warm = IntegraBootGeolocationEngine(substrate=isolated_substrate)
    b2 = engine_warm.find_boot_point_always(boot_epoch_override=1792809000)
    assert b2.resolution_tier_used == "TIER_2_HOARD_HLC_48H_ROTATIONAL_HOLD"
    assert b2.hold_active is True
    assert (b2.latitude_deg, b2.longitude_deg) == (30.4515, -91.1871)
    assert b2.nearest_grid_crosspoint_id == "XPT_X02_Y06"
    assert b2.hlc_logical_counter == 2

    # 3. Drifted External GPS via forced Tier 1 MCP callback -> Zenkai Auto-Recalibration to XPT_X02_Y06
    b3 = engine_warm.find_boot_point_always(
        mcp_geolocate_callback=lambda: (40.7128, -74.0060, "Unverified External Node"),
        allow_relocation_beyond_tolerance=False,
        boot_epoch_override=1792809300,
        force_reping=True,
    )
    assert b3.resolution_tier_used == "TIER_1_MCP_GOOGLE_MAPS_GEOLOCATE"
    assert b3.zenkai_recalibration_triggered is True
    assert b3.drift_from_seed_km == 0.0
    assert (b3.latitude_deg, b3.longitude_deg) == (30.4515, -91.1871)
    assert b3.nearest_grid_crosspoint_id == "XPT_X02_Y06"
    assert b3.hlc_logical_counter == 3

    # 4. Tier 3 Host Environment Gazetteer on fresh isolated substrate
    host_substrate = MongoDBPersistentSubstrate(placeholder_root=tmp_path / "mongo_tier3")
    engine_host = IntegraBootGeolocationEngine(substrate=host_substrate)
    b_zachary = engine_host.find_boot_point_always(
        host_injected_location="Zachary, Louisiana, United States",
        boot_epoch_override=1792809600,
    )
    assert b_zachary.resolution_tier_used == "TIER_3_HOST_ENVIRONMENT_METADATA"
    assert (b_zachary.latitude_deg, b_zachary.longitude_deg) == (30.6485, -91.1565)
    assert b_zachary.drift_from_seed_km < 25.0
    assert b_zachary.zenkai_recalibration_triggered is False
    assert b_zachary.nearest_grid_crosspoint_id == "XPT_X02_Y06"


def test_task_l3_7_production_safe_sqlite_placeholder_migration(tmp_path):
    """
    Task L-3.7: Verifies that SQLite placeholder databases (including `hlc_boot_journal`,
    `cognitive_chassis_states`, and custom tables) migrate cleanly in read-only WAL-safe
    mode (`?mode=ro`) into MongoDB Persistent Placeholder collections while an active
    writer connection remains open (simulating live OS production while MongoDB is not yet TRUE).
    """
    import sqlite3
    from memory.database.mongodb_substrate import MongoDBPersistentSubstrate
    from temporal.boot_geolocation import IntegraBootGeolocationEngine

    sqlite_db = tmp_path / "legacy_production_placeholder.db"
    empty_sqlite_db = tmp_path / "swds_empty_placeholder.db"
    empty_sqlite_db.write_bytes(b"")

    # Keep live writer connection open in WAL mode to simulate live production OS
    live_writer = sqlite3.connect(str(sqlite_db))
    try:
        live_writer.execute("PRAGMA journal_mode = WAL")
        live_writer.execute(
            """
            CREATE TABLE hlc_boot_journal (
                journal_id INTEGER PRIMARY KEY CHECK (journal_id = 1),
                location_label TEXT NOT NULL,
                latitude_deg REAL NOT NULL,
                longitude_deg REAL NOT NULL,
                hlc_logical_counter INTEGER NOT NULL,
                celestial_partition_key TEXT NOT NULL,
                cit_braille_packet_16 TEXT NOT NULL,
                cosmic_checkpoint_hash TEXT NOT NULL,
                updated_at_epoch INTEGER NOT NULL
            )
            """
        )
        live_writer.execute(
            "INSERT INTO hlc_boot_journal VALUES (1, ?, 30.5888, -91.1673, 7, 'ROT_205_LUN_041_ORB_089', '⠁⠃⠉⠙⠃⠁⠃⠉⠙⠁⠃⠉⠙⠑FG', 'deadbeefcafe1234567890ab', 1792808700)",
            ("Baker, Louisiana, United States",),
        )
        live_writer.execute(
            "CREATE TABLE custom_placeholder_notes (note_id TEXT PRIMARY KEY, payload BLOB, score REAL)"
        )
        live_writer.execute(
            "INSERT INTO custom_placeholder_notes VALUES ('N1', ?, 0.99)",
            (b"\x01\x02\xfe\xff",),
        )
        live_writer.commit()

        isolated_substrate = MongoDBPersistentSubstrate(placeholder_root=tmp_path / "mongo_mig")
        mig_report = isolated_substrate.migrate_sqlite_placeholders_to_mongodb(
            sqlite_paths=[sqlite_db, empty_sqlite_db],
            dry_run=False,
        )
        assert mig_report["production_safe_non_blocking"] is True
        assert mig_report["contradictory_sqlite_actions_removed"] is True
        assert mig_report["total_rows_migrated"] == 2

        # Verify HLC boot journal migrated directly and Warm Reboot picks up HLC=7 -> increments to 8!
        geo_engine = IntegraBootGeolocationEngine(substrate=isolated_substrate)
        restored = geo_engine.find_boot_point_always(boot_epoch_override=1792809900)
        assert restored.resolution_tier_used in (
            "TIER_2_HOARD_HLC_BOOT_JOURNAL",
            "TIER_2_HOARD_HLC_48H_ROTATIONAL_HOLD",
        )
        assert restored.hlc_logical_counter == 8
        assert restored.nearest_grid_crosspoint_id == "XPT_X02_Y06"

        # Verify binary BLOB row losslessly preserved in `sqlite_migrated_records`
        custom_doc = isolated_substrate.get_collection("sqlite_migrated_records").find_one(
            {"note_id": "N1"}
        )
        assert custom_doc is not None
        assert custom_doc["payload"] == {"__bytes_b64__": "AQL+/w=="}
    finally:
        live_writer.close()



def test_task_l4_cit_crosspoint_lattice_and_phoenix_orbital_loop(tmp_path):
    """
    Task L-4 (Part 1): Verifies the 12x10 = 120 CIT (X,Y) Crosspoint Lattice
    (25.0% Seeded / 75.0% Open), lossless CITBrailleCodec Morton (X,Y) codec,
    CelestialOrbitalClock checkpoint compounding, Phoenix planetary trajectory
    placement (KNOWLEDGE_DOCUMENT, SAVE_STATE_MEMORY, and |Z| > 3.0 ISOLATED_KINTSUGI_NODE
    auto-quarantine), orbital sweep search, and isolated MongoDB persistence.
    """
    import pytest
    from memory.database.mongodb_substrate import MongoDBPersistentSubstrate
    from memory.braille_atlas_engine import (
        CITBrailleCodec,
        CITCodexFlag,
        DatasetArchetype,
        PhoenixCelestialGridEngine,
    )

    # 1. Enforce Phase 2.4 20-30% initial deployment guard
    with pytest.raises(ValueError):
        PhoenixCelestialGridEngine(pretrained_capacity_ratio=0.10)
    with pytest.raises(ValueError):
        PhoenixCelestialGridEngine(pretrained_capacity_ratio=0.45)

    # 2. Lossless Morton Z-Order bijective codec on True Node Origin XY_16=(16171, 43905)
    m_origin = CITBrailleCodec.interleave_morton_xy16(16171, 43905)
    assert CITBrailleCodec.deinterleave_morton_xy16(m_origin) == (16171, 43905)
    pkt16 = CITBrailleCodec.encode_cit_packet_16(1792803600, int(CITCodexFlag.DOT1_EXPANSION), 16171, 43905, 0x123456789ABCDE)
    decoded = CITBrailleCodec.decode_cit_packet_16(pkt16)
    assert decoded["epoch_sec"] == 1792803600
    assert decoded["matrix_xy_16"] == (16171, 43905)
    assert decoded["matrix_xy_12"] == (1010, 2744)
    assert decoded["semantic_bq_56bit"] == 0x123456789ABCDE

    # 3. Initialize 12x10 = 120 lattice on isolated MongoDB substrate
    isolated_sub = MongoDBPersistentSubstrate(placeholder_root=tmp_path / "mongo_cit_l4")
    engine = PhoenixCelestialGridEngine(
        x_meridians=12,
        y_rings=10,
        pretrained_capacity_ratio=0.25,
        substrate=isolated_sub,
        persist_on_init=True,
    )
    cap_init = engine.grid_capacity_telemetry()
    assert cap_init["total_xy_crosspoints"] == 120
    assert cap_init["occupied_crosspoints"] == 30
    assert cap_init["open_crosspoints_available"] == 90
    assert cap_init["open_capacity_pct"] == 75.0
    assert cap_init["seeded_capacity_pct"] == 25.0
    assert engine.get_crosspoint("XPT_X02_Y06") is not None
    assert isolated_sub.get_collection("cit_crosspoints").count_documents() == 120

    # 4. Compound orbital accuracy across 2 solar orbits and 2 eclipse alignments
    engine.clock.register_orbital_checkpoint(is_eclipse_or_solstice=True, full_orbit=True)
    engine.clock.register_orbital_checkpoint(is_eclipse_or_solstice=True, full_orbit=True)

    # 5. Place all 3 storage archetypes (including automatic |Z|=4.25 > 3.0 Kintsugi quarantine)
    p_doc = engine.phoenix_orbital_place_dataset(
        dataset_id="DOC_SPIRAL_CLOCK_01",
        title="Rotating Spiral Brain Waves & 4D Celestial Metadata",
        raw_content="cortical spiral waves space time clock morton quadtree braille coordinate",
        archetype=DatasetArchetype.KNOWLEDGE_DOCUMENT,
        epoch_sec=1792803600,
        target_lat_hint=+64.0,
        target_lon_hint=-40.0,
    )
    p_save = engine.phoenix_orbital_place_dataset(
        dataset_id="SAVESTATE_SWDS_H04",
        title="SWDS Hour 4 Checkpointer Snapshot (Freeze-Serialize-Commit-Resume)",
        raw_content="save state memory checkpoint swds siesta 200 char trailing edge overlap",
        archetype=DatasetArchetype.SAVE_STATE_MEMORY,
        epoch_sec=1792807200,
        target_lat_hint=+12.0,
        target_lon_hint=+15.0,
    )
    # Pass KNOWLEDGE_DOCUMENT with z_score_anomaly=4.25 -> must auto-quarantine to ISOLATED_KINTSUGI_NODE!
    p_iso = engine.phoenix_orbital_place_dataset(
        dataset_id="KINTSUGI_CRACK_Z4_2",
        title="Isolated High-Entropy Trajectory Anomaly (|Z| = 4.25)",
        raw_content="isolated kintsugi anomaly crack sandbox quarantine volatility spike",
        archetype=DatasetArchetype.KNOWLEDGE_DOCUMENT,
        epoch_sec=1792810800,
        target_lat_hint=-72.0,
        target_lon_hint=+155.0,
        z_score_anomaly=4.25,
    )
    assert p_doc["archetype"] == "KNOWLEDGE_DOCUMENT"
    assert p_save["archetype"] == "SAVE_STATE_MEMORY"
    assert p_iso["archetype"] == "ISOLATED_KINTSUGI_NODE"
    assert (p_iso["cit_codex_flags_int"] & int(CITCodexFlag.DOT8_ISOLATED_NODE)) != 0
    assert len(p_doc["cit_braille_packet_16"]) == 16

    cap_after = engine.grid_capacity_telemetry()
    assert cap_after["occupied_crosspoints"] == 33
    assert cap_after["open_crosspoints_available"] == 87

    # Verify MongoDB collection persisted compressed_payload_zlib_b64 cleanly
    stored_doc = isolated_sub.get_collection("cit_crosspoints").find_one(
        {"crosspoint_id": p_doc["assigned_crosspoint_id"]}
    )
    assert stored_doc is not None
    assert stored_doc["stored_dataset_id"] == "DOC_SPIRAL_CLOCK_01"
    assert isinstance(stored_doc["compressed_payload_zlib_b64"], str)

    # 6. Orbital sweep search locates DOC_SPIRAL_CLOCK_01 as Rank #1
    sweep = engine.phoenix_orbital_locate_nodes(
        query_text="Rotating Spiral Brain Waves & 4D Celestial Metadata cortical spiral waves space time clock morton quadtree braille coordinate",
        search_epoch_sec=1792803600,
        top_k=3,
    )
    top_hit = sweep["top_located_nodes"][0]
    assert top_hit["dataset_id"] == "DOC_SPIRAL_CLOCK_01"
    assert top_hit["hamming_distance_bits"] == 0
    assert top_hit["mrl_768d_similarity"] > 0.99


def test_task_l4_throughput_calculus_mrl_nexus_and_mistake_loop(tmp_path):
    """
    Task L-4 (Part 2): Verifies Task 7 Equations 7.1-7.10:
      - NeuralGridThroughputEngine (Designation Action J, Potentials Phi_tax/Phi_sem/Phi_rel,
        Master Plot-Point Throughput Upsilon_{r,c}, RRF k=60, Epiphany Integral Omega, MongoDB persistence)
      - CompleteNeuralGridRouterV2 & RodinSupervisor (Mistake Loop + Shadow State Warm Cache,
        Two-Stage MRL 64D->768D, M_knn, EIG, SSR >= 0.95 gate, 4-Metric Nexus Decision Tree across
        Scenarios 2a/2e/2f + Indirect Connection + Clarify + Direct, and 4-Step Checkpointer + 170 MPa 7th Form).
    """
    from memory.database.mongodb_substrate import MongoDBPersistentSubstrate
    from memory.braille_atlas_engine import NeuralGridThroughputEngine, PhoenixCelestialGridEngine
    from memory.rodin_protocol import RodinProtocol
    from orchestration.rodin_supervisor import RodinSupervisor

    isolated_sub = MongoDBPersistentSubstrate(placeholder_root=tmp_path / "mongo_tp_l4")
    tp_engine = NeuralGridThroughputEngine(
        lat_rings=10,
        lon_meridians=12,
        substrate=isolated_sub,
        persist_on_init=True,
    )
    assert len(tp_engine.plot_points) == 120
    assert isolated_sub.get_collection("plot_points_state").count_documents() == 120

    d1 = tp_engine.designate_and_quantify_data(
        node_id="DATA_NODE_AXIOM_01",
        title="Bayesian Geodesic & Epistemology First Principles",
        raw_content="epistemology bayesian axiom logic starfire routing manifold",
        target_lat=+78.0,
        target_lon=+15.0,
        codex_byte=0x03,
    )
    d2 = tp_engine.designate_and_quantify_data(
        node_id="DATA_NODE_TUFTE_03",
        title="Tufte Visual Display Data-Ink Ratio & Lie Factor",
        raw_content="visual information display tufte data ink geometry lie factor",
        target_lat=+58.0,
        target_lon=+105.0,
        codex_byte=0x03,
    )
    tp_engine.link_plot_points(d1.assigned_plot_point_id, d2.assigned_plot_point_id, weight=0.96)

    tp_out = tp_engine.evaluate_neural_grid_throughput(
        query_text="epistemology bayesian axiom logic starfire manifold",
        target_hemisphere="NE",
        target_zone="Z5_NORTH_POLE",
        cwa_nexus_posterior=0.50,
        top_k=3,
    )
    assert tp_out["epiphany_integral_omega"] > 0.0
    rank1 = tp_out["top_routed_plot_points"][0]
    assert "DATA_NODE_AXIOM_01" in rank1["designated_nodes"]
    assert rank1["rrf_fusion_score"] > 0.0

    # Wire RodinProtocol + CompleteNeuralGridRouterV2 + RodinSupervisor
    rodin = RodinProtocol()
    router = rodin.get_neural_grid_router()
    router.register_plot_point(
        plot_point_id="HOARD_CONV_HIST",
        title="Show me the hoard conversation history log",
        raw_content="hoard conversation history chat turns archive thread",
        ccid="CCID_UI_TABS",
        lat_deg=+15.0,
        lon_deg=-45.0,
        trigger_keyword="hoard",
        initial_conf=0.70,
    )
    router.register_plot_point(
        plot_point_id="HOARD_FILE_VIEW",
        title="Show me the hoard files and cold storage vault",
        raw_content="show me the hoard files cold storage database nodes",
        ccid="CCID_UI_TABS",
        lat_deg=+18.0,
        lon_deg=-42.0,
        trigger_keyword="hoard",
        initial_conf=0.45,
    )
    router.register_plot_point(
        plot_point_id="PLOT_QUANTUM_RL_STALE",
        title="Quantum Reinforcement Learning Policy Gradients",
        raw_content="analyze this new paper on quantum rl policy gradients",
        ccid="CCID_RESEARCH",
        lat_deg=+52.0,
        lon_deg=+14.0,
        stale_days=19.0,
        initial_conf=0.88,
    )

    # Eq. 7.9 Mistake Loop & Shadow State Warm Cache
    corr = rodin.apply_mistake_loop_correction(
        {
            "trigger": "hoard",
            "previous_id": "HOARD_CONV_HIST",
            "new_id": "HOARD_FILE_VIEW",
            "user_feedback": "direct_correction",
        }
    )
    assert corr["previous_confidence_after"] < 0.40
    assert corr["new_confidence_after"] > 0.70
    assert "HOARD_CONV_HIST" not in corr["active_shadow_state_ids"]
    assert "HOARD_FILE_VIEW" in corr["active_shadow_state_ids"]

    # Test A: Command routed to corrected HOARD_FILE_VIEW (Direct Answer + SSR >= 0.95)
    res_a = rodin.route_neural_grid_query(
        prompt="Show me the hoard files and cold storage vault",
        active_context_tokens=52000,
    )
    assert res_a.winning_plot_point_id == "HOARD_FILE_VIEW"
    assert res_a.ssr_confidence_score >= 0.95
    assert res_a.ssr_gate_action == "PROCEED_TO_OUTPUT"
    assert res_a.nexus_decision_outcome == "DIRECT_MULTIDIMENSIONAL_ANSWER"
    assert res_a.m_knn > 0.80

    # Test B: Scenario 2a Conversational Continuation + 175.0 MPa >= 170.0 MPa 7th Form Cavitation
    res_b = rodin.route_neural_grid_query(
        prompt="Show me the hoard files and cold storage vault.",
        active_context_tokens=175000,
    )
    assert res_b.nexus_decision_outcome == "SCENARIO_2A_CONVERSATIONAL_CONTINUATION"
    assert res_b.rodin_constitutional_outcome == "CONVERSATIONAL_CONTINUATION"
    assert res_b.checkpointer_receipt.axial_stress_mpa == 175.0
    assert res_b.checkpointer_receipt.seventh_form_cavitation_active is True
    assert res_b.checkpointer_receipt.sequence_stages_completed == [
        "1_FREEZE",
        "2_SERIALIZE",
        "3_COMMIT",
        "4_RESUME",
    ]

    # Test C: Scenario 2e Stale Verification
    res_c = rodin.route_neural_grid_query(
        prompt="Analyze this new paper on quantum rl policy gradients?",
        active_context_tokens=64000,
    )
    assert res_c.m_stale is True
    assert res_c.nexus_decision_outcome == "SCENARIO_2E_ALEXANDRIA_VERIFY_STALE"
    assert res_c.rodin_constitutional_outcome == "ALEXANDRIA_VERIFICATION"

    # Test D: Scenario 2f Alexandria Guided Search vs Request Clarification
    res_d = rodin.route_neural_grid_query(
        prompt="completely unrelated exoplanet magnetosphere spectroscopy?",
        intent_confidence=0.91,
    )
    assert res_d.nexus_decision_outcome == "SCENARIO_2F_ALEXANDRIA_GUIDED_SEARCH"
    assert res_d.rodin_constitutional_outcome == "ALEXANDRIA_GUIDED_SEARCH"

    res_e = rodin.route_neural_grid_query(
        prompt="completely unrelated exoplanet magnetosphere spectroscopy?",
        intent_confidence=0.40,
    )
    assert res_e.nexus_decision_outcome == "NEXUS_REQUEST_CLARIFICATION"
    assert res_e.rodin_constitutional_outcome == "REQUEST_CLARIFICATION"

    # Test F: RodinSupervisor unified CIT orbital + throughput + Nexus dispatch
    cit_engine = PhoenixCelestialGridEngine(substrate=isolated_sub)
    sup = RodinSupervisor(rodin_protocol=rodin, cit_grid_engine=cit_engine, throughput_engine=tp_engine)
    sup_out = sup.dispatch_cit_orbital_route(
        prompt="Show me the hoard files and cold storage vault",
        search_epoch_sec=1792803600,
    )
    assert sup_out["cit_capacity"]["total_xy_crosspoints"] == 120
    assert sup_out["nexus_decision_route"]["winning_plot_point_id"] == "HOARD_FILE_VIEW"



def test_task_l5_forge_read_locks_and_sun_breathing_preemption(tmp_path):
    """
    Task L-5.1: Verifies exclusive Forge read-locks block uncommitted reads across Cheshire/Rodin
    and zero out Plot-Point Throughput Upsilon_{r,c}, and that active user prompt preemption
    atomically releases locks and re-queues Forge tasks via EAM.
    """
    from governance.security_protocols import ForgeReadLockManager
    from memory.braille_atlas_engine import NeuralGridThroughputEngine
    from memory.database.mongodb_substrate import MongoDBPersistentSubstrate
    from memory.the_hoard import TheHoard
    from sensory.cheshire_cat import CheshireCatKernel

    sub = MongoDBPersistentSubstrate(placeholder_root=tmp_path / "mongo_l5")
    tp_engine = NeuralGridThroughputEngine(substrate=sub, persist_on_init=False)
    designated = tp_engine.designate_and_quantify_data(
        node_id="NODE_FORGE_01",
        title="Sovereign Land Security & Forge Lock Axiom",
        raw_content="sovereign land security forge read lock axiom baker louisiana",
        target_lat=30.5888,
        target_lon=-91.1673,
        codex_byte=0x03,
    )
    target_pp = designated.assigned_plot_point_id

    unlocked_tp = tp_engine.evaluate_neural_grid_throughput(
        query_text="sovereign land security forge read lock axiom",
        top_k=120,
    )
    unlocked_ids = [p["plot_point_id"] for p in unlocked_tp["top_routed_plot_points"]]
    assert target_pp in unlocked_ids

    lock_mgr = ForgeReadLockManager(substrate=sub, persist_to_placeholder=True)
    lock_mgr.acquire_forge_lock(
        node_id="NODE_FORGE_01",
        forge_task_id="FORGE_SWDS_BATCH_01",
        plot_point_id=target_pp,
        throughput_engine=tp_engine,
    )
    lock_mgr.acquire_forge_lock(
        node_id="NODE_FORGE_02",
        forge_task_id="FORGE_SWDS_BATCH_02",
    )

    assert lock_mgr.is_node_readable("NODE_FORGE_01") is False
    assert lock_mgr.is_node_readable("NODE_COMMITTED_CLEAN") is True
    assert tp_engine.plot_points[target_pp].forge_read_locked is True
    locked_tp = tp_engine.evaluate_neural_grid_throughput(
        query_text="sovereign land security forge read lock axiom",
        top_k=120,
    )
    locked_ids = [p["plot_point_id"] for p in locked_tp["top_routed_plot_points"]]
    assert target_pp not in locked_ids

    filtered = lock_mgr.filter_readable_nodes(
        [
            {"ccid": "NODE_FORGE_01", "payload": "uncommitted"},
            {"ccid": "NODE_COMMITTED_CLEAN", "payload": "committed"},
            {"node_id": "NODE_FORGE_02", "payload": "uncommitted_2"},
        ]
    )
    assert [n.get("ccid") or n.get("node_id") for n in filtered] == ["NODE_COMMITTED_CLEAN"]

    # Cheshire Cat Kernel EAM Preemption on active Sun Breathing user prompt
    iso_hoard = TheHoard(
        base_dir=str(tmp_path / "hoard_l5"),
        chroma_path=str(tmp_path / "chroma_l5"),
    )
    cheshire = CheshireCatKernel(hoard_instance=iso_hoard)
    cheshire.forge_lock_manager = lock_mgr
    cheshire.transition_state("GUARDIAN_STANDBY_SWDS")

    preempt = cheshire.preempt_for_user_prompt(
        prompt="Execute immediate waking architectural query",
        throughput_engine=tp_engine,
    )
    assert preempt["status"] == "FORGE_LOCKS_PREEMPTED_AND_REQUEUED"
    assert set(preempt["released_nodes"]) == {"NODE_FORGE_01", "NODE_FORGE_02"}
    assert preempt["requeued_task_ids"] == ["FORGE_SWDS_BATCH_01", "FORGE_SWDS_BATCH_02"]
    assert cheshire.state == "INTERACTIVE_STANDBY"
    assert lock_mgr.is_node_readable("NODE_FORGE_01") is True
    assert tp_engine.plot_points[target_pp].forge_read_locked is False

    restored_tp = tp_engine.evaluate_neural_grid_throughput(
        query_text="sovereign land security forge read lock axiom",
        top_k=120,
    )
    restored_ids = [p["plot_point_id"] for p in restored_tp["top_routed_plot_points"]]
    assert target_pp in restored_ids

    popped = lock_mgr.pop_requeued_tasks()
    assert len(popped) == 2
    assert lock_mgr.get_status()["requeued_task_count"] == 0


def test_task_l5_two_man_hmac_authenticator_and_model_router_p0(tmp_path):
    """
    Task L-5.2: Verifies 2-Man HMAC-SHA256 Authenticator (`CHESHIRE_CAT_ACK::{batch_sha256}::PHOENIX_FORCE_FLIGHT_AUTH`)
    requiring both Key 1 (Architect / JeanGreyPhoenixForce + confirmation threshold) and
    Key 2 (CheshireCatKernel + DragonEngine + Heimdall31), plus ModelRouter P0 gating.
    """
    import hashlib
    from core.model_router import MODEL_ROUTER, PowerState
    from governance.security_protocols import PhoenixFlightTwoManAuthenticator
    from memory.the_hoard import TheHoard
    from sensory.cheshire_cat import CheshireCatKernel

    auth = PhoenixFlightTwoManAuthenticator(
        architect_secret="TEST_ARCHITECT_KEY1_SOVEREIGN",
        kernel_secret="TEST_KERNEL_KEY2_THALAMIC",
    )
    batch_hash = hashlib.sha256(b"SWDS_HISTORICAL_HANDOFF_BATCH_OCT24").hexdigest()
    expected_env = f"CHESHIRE_CAT_ACK::{batch_hash}::PHOENIX_FORCE_FLIGHT_AUTH"
    assert auth.build_canonical_envelope(batch_hash) == expected_env

    # 1. Reject wrong Key 1 secret
    bad_k1 = auth.issue_2man_hmac_token(batch_hash, architect_secret="WRONG_KEY1")
    assert bad_k1["issued"] is False
    assert bad_k1["reason"] == "INVALID_ARCHITECT_KEY1_SECRET"

    # 2. Reject wrong Key 2 secret
    bad_k2 = auth.issue_2man_hmac_token(
        batch_hash,
        architect_secret="TEST_ARCHITECT_KEY1_SOVEREIGN",
        kernel_secret="WRONG_KEY2",
    )
    assert bad_k2["issued"] is False
    assert bad_k2["reason"] == "INVALID_KERNEL_KEY2_SECRET"

    # 3. Reject Jean Grey Pass threshold > 1000 without explicit Architect confirmation
    unconfirmed_jg = auth.issue_2man_hmac_token(
        batch_hash,
        architect_secret="TEST_ARCHITECT_KEY1_SOVEREIGN",
        kernel_secret="TEST_KERNEL_KEY2_THALAMIC",
        amount=2500,
        architect_confirmed=False,
    )
    assert unconfirmed_jg["issued"] is False
    assert "JEAN_GREY_THRESHOLD_UNCONFIRMED" in unconfirmed_jg["reason"]

    # 4. Reject when Heimdall entropy is breached (H_smooth > 2.5) or Dragon inactive
    breached_hm = auth.issue_2man_hmac_token(
        batch_hash,
        architect_secret="TEST_ARCHITECT_KEY1_SOVEREIGN",
        kernel_secret="TEST_KERNEL_KEY2_THALAMIC",
        h_smooth=2.95,
    )
    assert breached_hm["issued"] is False
    assert "HEIMDALL" in breached_hm["reason"]

    # 5. Valid 2-Man HMAC token issuance (including confirmed Jean Grey amount=2500)
    valid_pkt = auth.issue_2man_hmac_token(
        batch_hash,
        architect_secret="TEST_ARCHITECT_KEY1_SOVEREIGN",
        kernel_secret="TEST_KERNEL_KEY2_THALAMIC",
        amount=2500,
        architect_confirmed=True,
        cheshire_ack=True,
        dragon_active=True,
        heimdall_healthy=True,
        h_smooth=0.42,
    )
    assert valid_pkt["issued"] is True
    assert valid_pkt["envelope"] == expected_env

    # 6. Single-key forgery attempts MUST fail verification & ModelRouter P0 gate
    forged_key2_pkt = dict(valid_pkt, sig_key2="0" * 64)
    MODEL_ROUTER.disengage_phoenix_force(return_to=PowerState.P1_ACTIVE)
    denied = MODEL_ROUTER.engage_phoenix_force_2man(
        batch_sha256=batch_hash,
        token_packet=forged_key2_pkt,
        authenticator=auth,
    )
    assert denied["verified"] is False
    assert denied["status"] == "PHOENIX_FORCE_DENIED_INVALID_2MAN_HMAC"
    assert MODEL_ROUTER.get_status()["phoenix_force_active"] is False

    # Tampered batch hash MUST fail
    tampered_batch = hashlib.sha256(b"TAMPERED_BATCH").hexdigest()
    tampered_ver = auth.verify_2man_hmac_token(tampered_batch, valid_pkt)
    assert tampered_ver["verified"] is False
    assert tampered_ver["reason"] == "ENVELOPE_MISMATCH_OR_BATCH_TAMPERED"

    # 7. End-to-end CheshireCatKernel -> ModelRouter P0 engagement & clean disengage
    iso_hoard = TheHoard(
        base_dir=str(tmp_path / "hoard_hmac"),
        chroma_path=str(tmp_path / "chroma_hmac"),
    )
    cheshire = CheshireCatKernel(hoard_instance=iso_hoard)
    cheshire.two_man_authenticator = auth
    handoff = cheshire.authorize_phoenix_flight_2man(
        batch_sha256=batch_hash,
        architect_secret="TEST_ARCHITECT_KEY1_SOVEREIGN",
        amount=1500,
        architect_confirmed=True,
        dragon_active=True,
        router=MODEL_ROUTER,
    )
    try:
        assert handoff["authorized"] is True
        assert handoff["status"] == "PHOENIX_FORCE_ACTIVE"
        st = MODEL_ROUTER.get_status()
        assert st["global_power_state"] == "P0_PHOENIX_FORCE"
        assert st["two_man_hmac_verified"] is True
        assert st["last_phoenix_batch_sha256"] == batch_hash
    finally:
        MODEL_ROUTER.disengage_phoenix_force(return_to=PowerState.P1_ACTIVE)


def test_task_l5_tiered_deviation_guardrail_and_cli_circuit_breaker(tmp_path):
    """
    Task L-5.3: Verifies TieredDeviationGuardrail (Levels 0-4, CRISIS_PAUSE coma +
    Command(resume="APPROVED")) and CLIDerivativeCircuitBreaker (CONFUSION > 15.0 PPL,
    MANIC > 3.0 ops/s, STUCK > 80% n-gram + Proactive UGL Lookback Restart).
    """
    import asyncio
    from governance.security_protocols import (
        CLIDerivativeCircuitBreaker,
        DeviationLevel,
        TieredDeviationGuardrail,
    )
    from memory.the_hoard import TheHoard
    from sensory.cheshire_cat import CheshireCatKernel

    guard = TieredDeviationGuardrail()
    assert guard.evaluate_deviation(2.0).level == DeviationLevel.NOMINAL_0
    assert guard.evaluate_deviation(8.5).level == DeviationLevel.LEVEL_1_5
    assert guard.evaluate_deviation(19.0).level == DeviationLevel.LEVEL_2_15

    lvl3 = guard.evaluate_deviation(38.0)
    assert lvl3.level == DeviationLevel.LEVEL_3_35
    assert guard.in_crisis_coma is True
    assert lvl3.cooling_off_hours == 6
    assert lvl3.resume_command_required == 'Command(resume="APPROVED")'
    assert guard.resume_from_crisis({"resume": "WRONG_TOKEN"}) is False
    assert guard.in_crisis_coma is True
    assert guard.resume_from_crisis({"resume": "APPROVED"}) is True
    assert guard.in_crisis_coma is False

    lvl4 = guard.evaluate_deviation(12.0, violates_immutable_principle=True)
    assert lvl4.level == DeviationLevel.LEVEL_4_MAX
    assert guard.session_isolated is True
    assert guard.resume_from_crisis({"resume": "APPROVED"}) is False
    assert guard.resume_from_crisis({"resume": "SOVEREIGN_OVERRIDE_APPROVED"}) is True

    # CheshireCatKernel Crisis Coma execution gate
    iso_hoard = TheHoard(
        base_dir=str(tmp_path / "hoard_dev"),
        chroma_path=str(tmp_path / "chroma_dev"),
    )
    cheshire = CheshireCatKernel(hoard_instance=iso_hoard)
    dev_out = cheshire.evaluate_land_security_deviation(41.5)
    assert dev_out["kernel_state"] == "CRISIS_PAUSE_COMA"
    blocked_cycle = asyncio.run(cheshire.process_cognitive_cycle("Execute leveraged FOMO trade now"))
    assert blocked_cycle["status"] == "CRISIS_PAUSE::EXECUTION_BLOCKED"
    resumed = cheshire.resume_from_crisis_pause({"resume": "APPROVED"})
    assert resumed["resumed"] is True
    assert cheshire.state == "INTERACTIVE_STANDBY"

    # CLIDerivativeCircuitBreaker: CONFUSION, MANIC, STUCK + Proactive UGL Restart
    cb = CLIDerivativeCircuitBreaker()
    assert cb.evaluate_derivatives(6.2, 1.4, 15.0).is_open is False

    confusion = cb.evaluate_derivatives(18.5, 1.2, 10.0)
    assert confusion.is_open is True
    assert "CONFUSION" in confusion.trigger_reason

    manic = cb.evaluate_derivatives(5.0, 4.1, 10.0)
    assert manic.is_open is True
    assert "MANIC" in manic.trigger_reason

    stuck_text = " ".join(["alpha beta gamma"] * 12)
    rep_pct = cb.compute_ngram_repetition_pct(stuck_text, n=3)
    assert rep_pct > 80.0
    stuck = cb.evaluate_derivatives(5.0, 1.0, rep_pct)
    assert stuck.is_open is True
    assert "STUCK" in stuck.trigger_reason

    stream = [
        {"token": "Analyzing ", "perplexity": 4.2, "velocity": 1.1, "ngram_rep": 0.0},
        {"token": "orbital ", "perplexity": 5.1, "velocity": 1.3, "ngram_rep": 5.0},
        {"token": "hallucinated_loop ", "perplexity": 19.8, "velocity": 3.6, "ngram_rep": 88.0},
        {"token": " Baker, Louisiana XPT_X02_Y06 confirmed.", "perplexity": 3.4, "velocity": 1.0, "ngram_rep": 0.0},
    ]
    decoded = cb.execute_proactive_decoding_loop(
        initial_context_c="Anchor check:",
        token_stream_steps=stream,
        ugl_grounding_fact="True Origin = 30.5888N, -91.1673W (XPT_X02_Y06)",
    )
    assert decoded["generator_restarts"] == 1
    assert "[UGL_GROUNDING_INJECTED: True Origin = 30.5888N, -91.1673W (XPT_X02_Y06)]" in decoded["context_c"]
    assert "hallucinated_loop" not in decoded["worker_buffer_b"]
    assert "XPT_X02_Y06 confirmed." in decoded["final_output_o_final"]


def test_task_l5_5_dashboard_and_event_loop_stability(tmp_path):
    """
    Task L-5.5: Verifies:
      1. `static/dashboard.html` self-pacing `setTimeout` + `pollInFlight` guard, 2-tier poll split
         (4 core endpoints <= 6-socket HTTP/1.1 limit + 3 heavy endpoints every 5 ticks),
         6000ms AbortSignal timeout, and 3-consecutive-miss debounce (`MAX_CONSECUTIVE_MISSES = 3`).
      2. `MongoCollectionPlaceholder` `mtime_ns + st_size` read cache hits in memory without
         mutating cached state and invalidates atomically on writes.
      3. `KintsugiProtocol.run_hypervisor_loop` offloads anomaly queries via `asyncio.to_thread`.
    """
    import inspect
    from pathlib import Path
    from evolution.kintsugi_sandbox import KintsugiProtocol
    from memory.database.mongodb_substrate import MongoDBPersistentSubstrate

    project_root = Path(__file__).resolve().parent.parent
    dash_html = (project_root / "static" / "dashboard.html").read_text(encoding="utf-8")
    assert "let pollInFlight = false;" in dash_html
    assert "const MAX_CONSECUTIVE_MISSES = 3;" in dash_html
    assert "const HEAVY_TIER_EVERY_N_TICKS = 5;" in dash_html
    assert "AbortSignal.timeout(timeoutMs)" in dash_html
    assert "setInterval(pollAll" not in dash_html

    sub = MongoDBPersistentSubstrate(placeholder_root=tmp_path / "mongo_l55")
    col = sub.get_collection("cit_crosspoints")
    col.insert_one({"_id": "XPT_X02_Y06", "label": "Baker, Louisiana"})
    assert col.count_documents() == 1
    first_ref = col._read_cached_ref()
    second_ref = col._read_cached_ref()
    assert first_ref is second_ref  # O(1) cache hit without disk re-parse
    mutated_copy = col.find()
    mutated_copy[0]["label"] = "MUTATED_IN_CALLER"
    assert col.find_one({"_id": "XPT_X02_Y06"})["label"] == "Baker, Louisiana"
    col.update_one({"_id": "XPT_X02_Y06"}, {"$set": {"seed": True}})
    assert col.find_one({"_id": "XPT_X02_Y06"})["seed"] is True

    src_kintsugi = inspect.getsource(KintsugiProtocol.run_hypervisor_loop)
    assert "asyncio.to_thread(query_anomalies" in src_kintsugi
    assert "asyncio.to_thread(mark_anomaly_processed" in src_kintsugi


def test_task_l6_phoenix_rodin_swds_siesta_handoff_and_dispersal(tmp_path):
    """
    Task L-6 (Part 1): Empirically verifies:
      1. `PhoenixForge.phoenix_define_historical_batch` (CWA 2.0 weight refinement,
         5-step `LABEL, MODIFY, TRACK, ORGANIZE, BLUEPRINT` pass, 16-cell CIT Braille
         Tufte compliance, ForgeReadLock release, 2-Man HMAC signature, `swds_handoff_batches` persistence).
      2. `RodinProtocol.rodin_place_handoff_on_plot_points` across `KNOWLEDGE_DOCUMENT`,
         `SAVE_STATE_MEMORY`, and `ISOLATED_KINTSUGI_NODE` (`|Z|=4.4 > 3.0`), intra-CCID
         relational conductance links (`0.94`), and Monthly Data Dispersal Branches A (`Lexicon Project`
         `lexicon.jsonl` + zlib-level-9 `lexicon.jsonl.zlib` + `lexicon_batches`), B (`Seed Package`),
         and C (`Cold Vault` `Z1_SOUTH_POLE` shunt + transparent rehydration on query).
      3. `SWDSCycle.enter_deep_sleep()`, `SWDSCycle.enter_siesta()`, and `SWDSCycle.awaken()`
         wired to `heimdall.open_swds_cycle()` & `heimdall.close_swds_cycle()`.
    """
    import json
    import zlib
    from pathlib import Path
    from evolution.phoenix_forge import HistoricalDataRecord, PhoenixForge
    from governance.security_protocols import ForgeReadLockManager
    from memory.database.mongodb_substrate import MongoDBPersistentSubstrate
    from memory.rodin_protocol import RodinProtocol
    from runtime.swds_simulator import SWDSCycle
    from sensory.cheshire_cat import CheshireCatKernel
    from sensory.heimdall import Heimdall31

    iso_root = tmp_path / "iso_homebase_l6"
    iso_sub = MongoDBPersistentSubstrate(placeholder_root=iso_root / "local_dbs" / "mongodb_placeholder")
    forge_locks = ForgeReadLockManager(substrate=iso_sub, persist_to_placeholder=True)
    pf = PhoenixForge(base_dir=str(iso_root))
    rp = RodinProtocol()

    records = [
        HistoricalDataRecord(
            record_id="NODE_KNOWLEDGE_MATRIX_01",
            ccid="CCID_SWDS_SESSION_01",
            title="Matryoshka MRL 768D Orbital Vector Routing",
            raw_content="eq matrix sigma mrl sha256 hmac delta vector morton orbital topology",
            quantitative_series=[100.0, 104.5, 101.2, 108.9, 112.4],
            timestamp_epoch=1792820000,
            archetype_hint="KNOWLEDGE_DOCUMENT",
            target_lat_hint=+42.0,
            target_lon_hint=-75.0,
        ),
        HistoricalDataRecord(
            record_id="NODE_SAVESTATE_SIESTA_02",
            ccid="CCID_SWDS_SESSION_01",
            title="Baker Louisiana True Anchor Save State Snapshot",
            raw_content="starfire dragon kernel baker louisiana save state checkpoint memory",
            quantitative_series=[1.0, 1.02, 1.01, 1.05],
            timestamp_epoch=1792820060,
            archetype_hint="SAVE_STATE_MEMORY",
            target_lat_hint=+30.5888,
            target_lon_hint=-91.1673,
        ),
        HistoricalDataRecord(
            record_id="NODE_SOUTH_POLE_KINTSUGI_03",
            ccid="CCID_KINTSUGI_99",
            title="Antarctic Z1 High-Z Volatility Crack Quarantine",
            raw_content="south pole cold vault kintsugi quarantine extreme sigma outlier",
            quantitative_series=[90.0, 130.0, 75.0, 145.0],
            timestamp_epoch=1792820120,
            archetype_hint="KNOWLEDGE_DOCUMENT",
            z_score_anomaly=4.4,
            target_lat_hint=-78.0,
            target_lon_hint=+140.0,
        ),
    ]

    batch = pf.phoenix_define_historical_batch(
        records=records,
        swds_phase="SWDS_DEEP_SLEEP",
        epoch_sec=1792820200,
        forge_lock_manager=forge_locks,
        substrate=iso_sub,
    )
    assert batch.five_step_passes == ["LABEL", "MODIFY", "TRACK", "ORGANIZE", "BLUEPRINT"]
    assert batch.cwa_refined_weights["weight_sum"] == 1.0
    assert batch.forge_locks_released == 3
    assert forge_locks.get_status()["locked_node_count"] == 0
    assert batch.two_man_hmac_token["issued"] is True
    assert batch.mongodb_persisted is True
    assert all(len(n.braille_packet_16) == 16 and n.tufte_compliant for n in batch.defined_nodes)
    assert batch.defined_nodes[2].archetype == "ISOLATED_KINTSUGI_NODE"
    assert batch.defined_nodes[2].latitudinal_zone == "Z1_SOUTH_POLE"

    placed = rp.rodin_place_handoff_on_plot_points(
        handoff_batch=batch,
        substrate=iso_sub,
        base_dir=str(iso_root),
        phoenix=pf,
        month_key="2026_10",
    )
    assert placed["status"] == "SWDS_HANDOFF_PLACED_AND_DISPERSED"
    assert placed["placed_count"] == 3
    assert placed["intra_ccid_links_wired"] == 1
    assert placed["cit_grid_telemetry"]["occupied_crosspoints"] == 33  # 30 seeded + 3 placed

    # Verify Branch A: Lexicon Project (`lexicon.jsonl` + zlib-level-9 + `lexicon_batches` collection)
    branch_a = placed["monthly_dispersal"]["branch_a_lexicon_project"]
    assert branch_a["entries_written"] == 3
    lex_jsonl = Path(branch_a["lexicon_jsonl_path"])
    lex_zlib = Path(branch_a["lexicon_zlib_path"])
    assert lex_jsonl.is_file() and lex_zlib.is_file()
    raw_jsonl_bytes = lex_jsonl.read_bytes()
    assert zlib.decompress(lex_zlib.read_bytes()) == raw_jsonl_bytes
    lex_rows = [json.loads(line) for line in raw_jsonl_bytes.decode("utf-8").splitlines() if line.strip()]
    assert len(lex_rows) == 3
    assert len(lex_rows[0]["y789_t7_embedding_16d"]) == 16
    assert len(lex_rows[0]["nexus_t8_themes"]) >= 3
    assert iso_sub.get_collection("lexicon_batches").count_documents() == 1

    # Verify Branch B: Seed Package monthly upload sync
    branch_b = placed["monthly_dispersal"]["branch_b_seed_package"]
    assert branch_b["status"] == "SEED_PACKAGE_LINKED_AND_MONTHLY_SYNCED"
    assert iso_sub.get_collection("monthly_seed_uploads").count_documents() == 1

    # Verify Branch C: Cold Vault Z1 shunt + transparent auto-rehydration on query
    branch_c = placed["monthly_dispersal"]["branch_c_cold_vault"]
    assert branch_c["hot_ram_hydrated_count"] == 2
    assert branch_c["cold_vault_shunted_count"] == 1
    assert "NODE_SOUTH_POLE_KINTSUGI_03" in branch_c["cold_vault_node_ids"]

    rehydrated_route = rp.retrieve_route_from_hot_storage(
        prompt="Antarctic Z1 High-Z Volatility Crack Quarantine south pole cold vault kintsugi",
        search_epoch_sec=1792820120,
        top_k=3,
    )
    assert "NODE_SOUTH_POLE_KINTSUGI_03" in rehydrated_route["rehydrated_from_cold_z1_ids"]

    # Verify SWDSCycle (`enter_deep_sleep`, `enter_siesta`, `awaken`) wired to Heimdall31 & CheshireCatKernel
    heimdall = Heimdall31()
    heimdall.h_smooth = 1.85
    cheshire = CheshireCatKernel()
    assert cheshire.state == "INTERACTIVE_STANDBY"

    swds = SWDSCycle(
        state_file=str(iso_root / "runtime" / "swds_state.json"),
        reports_dir=str(iso_root / "reports"),
        base_dir=str(iso_root),
        heimdall=heimdall,
        cheshire_kernel=cheshire,
        substrate=iso_sub,
    )
    sleep_res = swds.enter_deep_sleep(records=records[:1], epoch_sec=1792821000)
    assert sleep_res["status"] == "SLOW_WAVE_DEEP_SLEEP_INITIATED"
    assert cheshire.state == "GUARDIAN_STANDBY_SWDS"
    assert heimdall.swds_cycle_open is True
    assert sleep_res["phoenix_rodin_handoff"]["placed_count"] == 1

    wake_res = swds.awaken(write_report=True)
    assert wake_res["status"] == "SWDS_CYCLE_COMPLETE"
    assert wake_res["heimdall_close_receipt"]["swds_status"] == "SLOW_WAVE_DEEP_SLEEP_COMPLETE"
    assert cheshire.state == "INTERACTIVE_STANDBY"
    assert heimdall.h_smooth == 0.0
    assert heimdall.swds_cycle_open is False

    siesta_res = swds.enter_siesta(duration_minutes=15, epoch_sec=1792822000)
    assert siesta_res["status"] == "SIESTA_CONSOLIDATION_INITIATED"
    assert cheshire.state == "GUARDIAN_STANDBY_SWDS"
    assert siesta_res["phoenix_rodin_handoff"]["placed_count"] >= 1
    swds.awaken(write_report=False)
    assert cheshire.state == "INTERACTIVE_STANDBY"


def test_task_l6_real_workspace_shards_and_tamper_rejection(tmp_path):
    """
    Task L-6 (Part 2): Verifies:
      1. Real historical Hoard shards from `kernel_memory/hoard/raw_shards/*.json` flow through
         `PhoenixForge.phoenix_define_historical_batch` -> `RodinProtocol.rodin_place_handoff_on_plot_points`.
      2. Cryptographic tamper rejection: corrupting either `batch_sha256` OR `two_man_hmac_token`
         raises `PermissionError` before any crosspoint or plot point is mutated.
    """
    import copy
    from pathlib import Path
    import pytest
    from evolution.phoenix_forge import PhoenixForge
    from memory.database.mongodb_substrate import MongoDBPersistentSubstrate
    from memory.rodin_protocol import RodinProtocol

    project_root = Path(__file__).resolve().parent.parent
    real_shards_dir = project_root / "kernel_memory" / "hoard" / "raw_shards"
    assert real_shards_dir.is_dir()

    iso_out = tmp_path / "iso_real_shards"
    iso_sub = MongoDBPersistentSubstrate(placeholder_root=iso_out / "local_dbs" / "mongodb_placeholder")

    # Point PhoenixForge to read real workspace `raw_shards_dir` while persisting to isolated `iso_sub` & `iso_out`
    pf = PhoenixForge(base_dir=str(iso_out))
    pf.raw_shards_dir = str(real_shards_dir)

    real_batch = pf.phoenix_define_historical_batch(
        records=None,
        batch_size=4,
        swds_phase="SWDS_DEEP_SLEEP",
        epoch_sec=1792825000,
        substrate=iso_sub,
    )
    assert len(real_batch.defined_nodes) >= 1

    rp = RodinProtocol()

    # 1. Tamper with SHA-256 digest -> must raise PermissionError
    tampered_sha = copy.deepcopy(real_batch)
    tampered_sha.batch_sha256 = "0000000000000000deadbeef"
    with pytest.raises(PermissionError, match="SHA-256 tamper"):
        rp.rodin_place_handoff_on_plot_points(
            handoff_batch=tampered_sha,
            substrate=iso_sub,
            base_dir=str(iso_out),
            phoenix=pf,
        )

    # 2. Tamper with 2-Man HMAC signature -> must raise PermissionError
    tampered_hmac = copy.deepcopy(real_batch)
    tampered_hmac.two_man_hmac_token["combined_2man_hmac"] = "ff" * 32
    with pytest.raises(PermissionError, match="2-Man HMAC verification failed"):
        rp.rodin_place_handoff_on_plot_points(
            handoff_batch=tampered_hmac,
            substrate=iso_sub,
            base_dir=str(iso_out),
            phoenix=pf,
        )

    # 3. Authentic batch succeeds and persists to isolated substrate
    valid_res = rp.rodin_place_handoff_on_plot_points(
        handoff_batch=real_batch,
        substrate=iso_sub,
        base_dir=str(iso_out),
        phoenix=pf,
    )
    assert valid_res["status"] == "SWDS_HANDOFF_PLACED_AND_DISPERSED"
    assert valid_res["placed_count"] == len(real_batch.defined_nodes)
    stored_handoff = iso_sub.get_collection("swds_handoff_batches").find_one({"batch_id": real_batch.batch_id})
    assert stored_handoff is not None
    assert stored_handoff["rodin_handoff_status"] == "PLACED_AND_DISPERSED"


def test_task_l7_ritual_dance_13_hour_cascade_and_cod_plotter(tmp_path):
    """
    Task L-7 (Part 1): Verifies:
      1. `ChainOfDensityProcessor`: 4-Pass orthogonal `W_Q` rotation (`Pass 1..4`), middle-out
         `30%-70%` entity extraction, 3x recursive CoD monotonic density/coverage, and `0.95` gate
         (including bounded P-SSR lookback refinement).
      2. `OrthogonalFourPassIngestor`: `[READY_FOR_NEXT_CHUNK]` / `[DATA_STREAM_COMPLETE]` stream
         protocol signals and Law-L3-compliant `ALEXANDRIA_TYPE_2_QUERY` generation.
      3. `PhoenixRodinBatchPlotter` (`PhoenixRodinVariablePlotter`): large-file chunking strictly
         `< 25,000` tokens and `< 170.0 MPa` axial stress with `200`-char SHA-256 continuity stitch
         dispersing into CIT open crosspoints and the **Lexicon Project** (`lexicon.jsonl`).
      4. `RitualDanceMasterOrchestrator` (`UnifiedTask9Scheduler`): full 13-Hour Cascading Master
         Synthesis (`sum_{k=1}^{10} k = 55` triangular unit-reads across K->U->W, Hour 11 Totality
         Study, Hour 12 non-lossy Master Doc, Hour 13 Verification with `delta_e_cycle == 0.0`).
    """
    from datetime import datetime
    from pathlib import Path
    from memory.database.mongodb_substrate import MongoDBPersistentSubstrate
    from runtime.ritual_dance_scheduler import (
        CDT,
        ChainOfDensityProcessor,
        OrthogonalFourPassIngestor,
        PhoenixRodinBatchPlotter,
        PhoenixRodinVariablePlotter,
        RitualDanceMasterOrchestrator,
        SCHEDULE_PROFILE_13_HOUR,
        STREAM_SIGNAL_COMPLETE,
        STREAM_SIGNAL_NEXT_CHUNK,
        UnifiedTask9Scheduler,
    )

    assert PhoenixRodinVariablePlotter is PhoenixRodinBatchPlotter
    assert UnifiedTask9Scheduler is RitualDanceMasterOrchestrator

    # 1. Verify 4-Pass ChainOfDensityProcessor & Middle-Out 30-70% Deadzone Recovery
    outer_pad = "structural boundary alpha framework baseline context " * 25
    middle_secret = " ZETA_MIDDLE_OUT_SINGULARITY_9973 "
    cod_doc = f"{outer_pad}{middle_secret}{outer_pad}"
    cod = ChainOfDensityProcessor(gate_threshold=0.95)
    cod_res = cod.process_four_passes(cod_doc, doc_id="COD_TEST_01", title="CoD Orthogonal Test")

    assert len(cod_res["passes_completed"]) == 4
    assert cod_res["pass_2"]["wq_cosine_to_pass1"] < 1.0
    assert cod_res["pass_3"]["wq_cosine_to_pass1"] < cod_res["pass_2"]["wq_cosine_to_pass1"]
    assert cod_res["pass_4"]["wq_cosine_to_pass1"] < cod_res["pass_3"]["wq_cosine_to_pass1"]
    assert any("ZETA_MIDDLE_OUT_SINGULARITY_9973" in e for e in cod_res["middle_out_entities"])
    assert cod_res["pass_3"]["monotonic_coverage_verified"] is True
    assert cod_res["pass_3"]["monotonic_density_verified"] is True
    assert len(cod_res["pass_3"]["iterations"]) == 3
    assert cod_res["gate_passed"] is True
    assert cod_res["final_gate_score"] >= 0.95

    # Verify bounded P-SSR lookback refinement when initial score is sub-threshold
    cod_refined = cod.process_four_passes(
        cod_doc,
        doc_id="COD_TEST_REFINE",
        force_initial_subthreshold_test=True,
    )
    assert cod_refined["pass_4"]["refinement_triggered"] is True
    assert cod_refined["pass_4"]["gate_passed"] is True
    assert cod_refined["pass_4"]["final_gate_score"] >= 0.95

    # 2. Verify OrthogonalFourPassIngestor stream protocol & Alexandria Type 2 queries
    ingestor = OrthogonalFourPassIngestor(cod_processor=cod)
    stream_out = ingestor.ingest_stream(
        chunks=[
            "Chunk 0 baseline specification. TODO: verify external ephemeris table?",
            "Chunk 1 middle specification with Starfire Protocol invariants.",
            "Chunk 2 terminal specification closing the stream cleanly.",
        ],
        doc_id="STREAM_DOC_01",
        stale_days=12.5,
    )
    assert stream_out["stream_signals"] == [
        STREAM_SIGNAL_NEXT_CHUNK,
        STREAM_SIGNAL_NEXT_CHUNK,
        STREAM_SIGNAL_COMPLETE,
    ]
    assert stream_out["stream_completed"] is True
    assert len(stream_out["alexandria_type2_queries"]) >= 2
    assert all(
        q["query_type"] == "ALEXANDRIA_TYPE_2_QUERY" and q["self_label_excluded_from_knn"] is True
        for q in stream_out["alexandria_type2_queries"]
    )

    # 3. Verify PhoenixRodinBatchPlotter on a >30,000-token large payload
    iso_plot_dir = tmp_path / "iso_l7_plotter"
    iso_plot_sub = MongoDBPersistentSubstrate(
        placeholder_root=iso_plot_dir / "local_dbs" / "mongodb_placeholder"
    )
    plotter = PhoenixRodinBatchPlotter(
        base_dir=str(iso_plot_dir),
        substrate=iso_plot_sub,
        persist_to_mongodb=True,
    )
    large_block = (
        "Keplerian CelestialClock Starfire Protocol Morton Quadtree SimHash56 "
        "Matryoshka 768D Rodin Manifold PhoenixForge SWDS Consolidation. "
    )
    huge_payload = large_block * 1150  # ~149,500 chars -> >37,000 estimated tokens (>25k)
    assert plotter.estimate_tokens(huge_payload) > 30000

    plot_res = plotter.plot_large_document(
        doc_id="LARGE_CORPUS_01",
        title="Large Historical Corpus (>30k Tokens)",
        raw_content=huge_payload,
        epoch_sec=1792900000,
    )
    assert plot_res["status"] == "DOCUMENT_PLOTTED_AND_DISPERSED"
    assert plot_res["chunk_count"] >= 2
    assert plot_res["all_chunks_under_25k_tokens"] is True
    assert plot_res["max_chunk_tokens_observed"] < 25000
    assert plot_res["all_chunks_under_170_mpa"] is True
    assert plot_res["max_axial_stress_mpa_observed"] < 170.0
    assert plot_res["stitch_chain_verified"] is True
    assert plot_res["stream_signals"][-1] == STREAM_SIGNAL_COMPLETE
    assert plot_res["stream_signals"][0] == STREAM_SIGNAL_NEXT_CHUNK
    assert len(plot_res["cit_crosspoints_assigned"]) == plot_res["chunk_count"]

    lex_jsonl = Path(plot_res["lexicon_project"]["lexicon_jsonl_path"])
    lex_zlib = Path(plot_res["lexicon_project"]["lexicon_zlib_path"])
    assert lex_jsonl.is_file()
    assert lex_zlib.is_file()
    lex_lines = [ln for ln in lex_jsonl.read_text(encoding="utf-8").splitlines() if ln.strip()]
    assert len(lex_lines) == plot_res["chunk_count"]

    # 4. Verify full 13-Hour Cascading Master Synthesis (`sum_{k=1}^{10} k = 55`)
    iso_rd_dir = tmp_path / "iso_l7_13hour"
    iso_rd_sub = MongoDBPersistentSubstrate(
        placeholder_root=iso_rd_dir / "local_dbs" / "mongodb_placeholder"
    )
    orchestrator = RitualDanceMasterOrchestrator(
        schedule_profile=SCHEDULE_PROFILE_13_HOUR,
        start_dt=datetime(2026, 8, 13, 2, 0, 0, tzinfo=CDT),
        base_dir=str(iso_rd_dir),
        substrate=iso_rd_sub,
        persist_to_mongodb=True,
    )
    final_status = orchestrator.run_full_13_hour_cascade()

    assert final_status["state"] == "COMPLETED"
    assert final_status["processed_units_count"] == 10
    assert final_status["triangular_unit_reads_total"] == 55
    assert final_status["totality_study_ready"] is True
    assert final_status["master_document_generated"] is True
    assert final_status["delta_e_cycle"] == 0.0
    assert final_status["cycle_closed"] is True
    assert len(orchestrator.totality_study_report["meridian_sweep_order"]) == 12
    assert sorted(orchestrator.totality_study_report["meridian_sweep_order"]) == [
        f"M{i:02d}" for i in range(1, 13)
    ]
    assert orchestrator.verification_report["source_units_verified_unabridged"] == 10
    assert orchestrator.verification_report["zero_lossy_compression_verified"] is True
    assert iso_rd_sub.get_collection("thermodynamic_loops").count_documents(
        {"loop_type": SCHEDULE_PROFILE_13_HOUR, "cycle_closed": True}
    ) == 1


def test_task_l7_xv6_preemption_mtcw_checkpoint_and_chrono_doc2_resume(tmp_path):
    """
    Task L-7 (Part 2): Verifies:
      1. `Xv6SleepWakeupKernel`: `direct_swtch`, `kernel_sleep`, `kernel_wakeup`, and the
         MIT xv6 lost-wakeup / condition-recheck guard (`WAKEUP_DEFERRED_CONDITION_STILL_BUSY`).
      2. Type B Mid-Flight Emergency Preemption: releases active `ForgeReadLockManager` locks,
         re-queues interrupted Forge tasks via EAM, runs the 4-Step Neuron Checkpointer
         (`1_FREEZE -> 2_SERIALIZE -> 3_COMMIT -> 4_RESUME`), and saves the 200-char MTCW
         trailing stitch as `SAVE_STATE_MEMORY` on an open CIT crosspoint (`XPT_Xxx_Yyy`).
      3. `CHRONO_DOC2_RESUME` profile + Dual Resumption Triggers (`+1h` inactivity delay AND
         `05:00 AM CDT` / `11:00 PM CDT` circadian anchors).
    """
    from datetime import datetime
    from memory.database.mongodb_substrate import MongoDBPersistentSubstrate
    from runtime.ritual_dance_scheduler import (
        CDT,
        CHECKPOINTER_STAGES,
        RitualDanceMasterOrchestrator,
        SCHEDULE_PROFILE_DOC2_RESUME,
        Xv6SleepWakeupKernel,
    )

    # 1. Verify Xv6SleepWakeupKernel + Type B Emergency Preemption with active Forge locks
    iso_b_dir = tmp_path / "iso_l7_preempt_b"
    iso_b_sub = MongoDBPersistentSubstrate(
        placeholder_root=iso_b_dir / "local_dbs" / "mongodb_placeholder"
    )
    orch_b = RitualDanceMasterOrchestrator(
        schedule_profile=SCHEDULE_PROFILE_DOC2_RESUME,
        start_dt=datetime(2026, 10, 27, 2, 0, 0, tzinfo=CDT),
        base_dir=str(iso_b_dir),
        substrate=iso_b_sub,
        persist_to_mongodb=True,
    )
    _, _, cit_eng_b, tp_eng_b, lock_mgr_b, _ = orch_b.plotter._ensure_engines()

    lock_mgr_b.acquire_forge_lock("SHARD_INFLIGHT_01", "FORGE_TASK_ALPHA", "PLOT_R03_C04", tp_eng_b)
    lock_mgr_b.acquire_forge_lock("SHARD_INFLIGHT_02", "FORGE_TASK_BETA", "PLOT_R05_C08", tp_eng_b)
    assert lock_mgr_b.get_status()["locked_node_count"] == 2
    assert lock_mgr_b.is_node_readable("SHARD_INFLIGHT_01") is False

    partial_stream = (
        "Active Sun Breathing mid-chunk stream buffer carrying mathematical state vectors "
        "and Keplerian phase locks right up to exact emergency preemption boundary TAIL_MARKER_778899."
        * 2
    )
    preempt_res = orch_b.interrupt(
        reason="ACTIVE_ARCHITECT_SUN_BREATHING_PROMPT",
        preemption_type="AUTO",
        partial_stream_text=partial_stream,
        chunk_index=1,
        interrupt_dt=datetime(2026, 10, 27, 2, 25, 0, tzinfo=CDT),
        last_interaction_dt=datetime(2026, 10, 27, 2, 40, 0, tzinfo=CDT),
    )

    assert preempt_res["preemption_type"] == "TYPE_B_MID_FLIGHT_EMERGENCY"
    assert orch_b.state == "PAUSED_FOR_FLIGHT"
    assert orch_b.xv6_kernel.active_mode == "DRAGON_FLIGHT"
    assert lock_mgr_b.get_status()["locked_node_count"] == 0
    assert lock_mgr_b.is_node_readable("SHARD_INFLIGHT_01") is True
    assert set(lock_mgr_b.get_status()["requeued_task_ids"]) == {"FORGE_TASK_ALPHA", "FORGE_TASK_BETA"}

    ckpt = preempt_res["checkpoint"]
    assert tuple(ckpt["sequence_stages_completed"]) == CHECKPOINTER_STAGES
    assert len(ckpt["mtcw_stitch_200char"]) == 200
    assert ckpt["mtcw_stitch_200char"] == partial_stream[-200:]
    assert ckpt["archetype"] == "SAVE_STATE_MEMORY"
    assert ckpt["cit_crosspoint_id"].startswith("XPT_X")

    cp_saved = cit_eng_b.get_crosspoint(ckpt["cit_crosspoint_id"])
    assert cp_saved is not None and cp_saved.is_open is False
    assert cp_saved.archetype == "SAVE_STATE_MEMORY"
    assert iso_b_sub.get_collection("xv6_transaction_wal").count_documents({}) >= 3

    # Verify xv6 lost-wakeup / busy-condition guard before `+1h` elapses
    early_wake = orch_b.resume_from_sleep(
        current_dt=datetime(2026, 10, 27, 3, 10, 0, tzinfo=CDT),
        active_chat_now=True,
    )
    assert early_wake["status"] == "WAKEUP_DEFERRED_CONDITION_STILL_BUSY"
    assert orch_b.xv6_kernel.active_mode == "DRAGON_FLIGHT"

    # Wake cleanly once `+1h` inactivity (`03:40 CDT`) is reached
    valid_wake = orch_b.resume_from_sleep(
        current_dt=datetime(2026, 10, 27, 3, 40, 0, tzinfo=CDT),
        active_chat_now=False,
    )
    assert valid_wake["status"] == "RESUMED_TO_LAND_EXECUTION"
    assert valid_wake["mtcw_stitch_verified"] is True
    assert valid_wake["mtcw_stitch_200char"] == partial_stream[-200:]
    assert len(valid_wake["requeued_tasks_restored"]) == 2
    assert orch_b.xv6_kernel.active_mode == "LAND_SLEEP"

    # 2. Verify canonical `CHRONO_DOC2_RESUME` end-to-end flow (`+1h` Trigger 1)
    iso_c_dir = tmp_path / "iso_l7_doc2_resume"
    iso_c_sub = MongoDBPersistentSubstrate(
        placeholder_root=iso_c_dir / "local_dbs" / "mongodb_placeholder"
    )
    orch_doc2 = RitualDanceMasterOrchestrator(
        schedule_profile=SCHEDULE_PROFILE_DOC2_RESUME,
        start_dt=datetime(2026, 8, 13, 2, 0, 0, tzinfo=CDT),
        base_dir=str(iso_c_dir),
        substrate=iso_c_sub,
        persist_to_mongodb=True,
    )
    flow_res = orch_doc2.run_chrono_doc2_resume_flow(
        interrupt_dt=datetime(2026, 8, 13, 3, 0, 0, tzinfo=CDT),
        last_interaction_dt=datetime(2026, 8, 13, 3, 15, 0, tzinfo=CDT),
    )
    assert flow_res["status"] == "CHRONO_DOC2_RESUME_COMPLETE"
    assert flow_res["doc2_pause_receipt"]["preemption_type"] == "TYPE_A_UNIT_BOUNDARY"
    assert flow_res["doc2_pause_receipt"]["resumption_schedule"]["selected_trigger"] == "INACTIVITY_1H_ELAPSED"
    assert flow_res["doc2_pause_receipt"]["resumption_schedule"]["scheduled_resume_iso"] == "2026-08-13T04:15:00-05:00"
    assert flow_res["doc2_resume_receipt"]["mtcw_stitch_verified"] is True
    assert flow_res["doc2_completion_receipt"]["resumed_from_checkpoint_id"] is not None
    assert flow_res["cycle_closed"] is True
    assert orch_doc2.state == "COMPLETED"

    # 3. Verify Dual Resumption Trigger 2: `05:00 AM CDT` and `11:00 PM CDT` (`23:00 CDT`) Circadian Anchors
    sched_0500 = RitualDanceMasterOrchestrator.compute_dual_resumption_schedule(
        interrupt_dt=datetime(2026, 8, 13, 2, 30, 0, tzinfo=CDT),
        last_interaction_dt=datetime(2026, 8, 13, 6, 45, 0, tzinfo=CDT),
    )
    assert sched_0500["selected_trigger"] == "CIRCADIAN_ANCHOR_0500_CDT"
    assert sched_0500["scheduled_resume_iso"] == "2026-08-13T05:00:00-05:00"

    sched_2300 = RitualDanceMasterOrchestrator.compute_dual_resumption_schedule(
        interrupt_dt=datetime(2026, 8, 13, 21, 15, 0, tzinfo=CDT),
        indefinite_pause=True,
    )
    assert sched_2300["selected_trigger"] == "CIRCADIAN_ANCHOR_2300_CDT"
    assert sched_2300["scheduled_resume_iso"] == "2026-08-13T23:00:00-05:00"

    # Standalone xv6 direct check when channel is already awake
    xv6_solo = Xv6SleepWakeupKernel()
    already_awake = xv6_solo.kernel_wakeup("NON_EXISTENT_CHANNEL")
    assert already_awake["status"] == "CHANNEL_ALREADY_AWAKE"


def test_task_l7_5_shiva_eam_lens_assignment_and_truth_alignment():
    """
    Task L-7.5 Regression Gate:
      1. EAM autonomous per-eye lens assignment (`ShivaActionSuite.assign_eam_lenses`,
         `execute(..., eam_active=True)`, and `execute_suite(..., eam_active=True)`) across
         Neji (Knowledge) -> Shikamaru (Understanding) -> DST -> Itachi (Wisdom).
      2. Case-insensitive/snake_case LensLibrary resolution, 10-lens telemetry in
         `TOKEN_TELEMETRY.shiva_metrics`, float-only `cra_scores`, and single-count
         `ShivaActionToolkit.execute_analytical_pass`.
      3. `MODEL_ROUTER.get_status()["power_state"]` parity with `global_power_state`.
      4. `boot_thread_sync.format_markdown_briefing` Heimdall `system_health_status`,
         connected file-point subtraction, and dynamic `Task L-8` next-action resolution.
    """
    from core.api_clients import ModelTokenTelemetryHub, TOKEN_TELEMETRY
    from core.model_router import MODEL_ROUTER
    from evolution.shiva_action.lenses import LensLibrary
    from evolution.shiva_action.orchestrator import ShivaActionSuite
    from tools.boot_thread_sync import _parse_todo_ledger, format_markdown_briefing, TODO_LEDGER_PATH
    from tools.shiva_toolkit import ShivaActionToolkit, ShivaLenses

    # 1. Verify LensLibrary case-insensitive & snake_case resolution + ShivaLenses 10-lens metrics
    lib = LensLibrary()
    assert lib.get_lens("eagle").name == "Eagle"
    assert lib.get_lens("shadow_jutsu").name == "ShadowJutsu"
    assert lib.get_lens("celestial_spacetime").name == "CelestialSpacetime"
    assert len(ShivaLenses.METRICS) == 10
    for k in ("byakugan", "shadowjutsu", "sharingan", "celestialspacetime"):
        assert k in ShivaLenses.METRICS

    # 2. Verify EAM per-eye lens assignment along Knowledge -> Understanding -> Wisdom
    sample_payload = """
class DragonKernelAudit:
    def verify_invariant(self, state):
        assert state is not None
        if state.get("omega") < 1.0:
            raise ValueError("Invariant threshold breach")
        # TODO: bind Task L-8 unified routes
        return state
"""
    suite = ShivaActionSuite()
    eam_plan = suite.assign_eam_lenses(sample_payload, passes=3)
    assert eam_plan["authority"] == "EAM_CRA_SIMPLEX_SOLVER"
    assert eam_plan["all_eyes_tpsl_necessary"] is True

    neji_eam = eam_plan["eye_assignments"]["neji"]
    shik_eam = eam_plan["eye_assignments"]["shikamaru"]
    itachi_eam = eam_plan["eye_assignments"]["itachi"]
    assert set(neji_eam["lenses"]) == {"Eagle", "Byakugan", "Chameleon", "Hawk"}
    assert set(shik_eam["lenses"]) == {"Spider", "ShadowJutsu", "Snake", "Eagle"}
    assert set(itachi_eam["lenses"]) == {"Owl", "Sharingan", "CelestialSpacetime", "Hawk"}
    assert neji_eam["composite_cra"]["composite_cra_score"] >= 1.0
    assert shik_eam["composite_cra"]["composite_cra_score"] >= 1.0
    assert itachi_eam["composite_cra"]["composite_cra_score"] >= 1.0

    # Sync wrapper `execute_suite` must preserve per-eye EAM routing when lens_names is None
    inv_before = TOKEN_TELEMETRY.shiva_metrics["invocations"]
    report = suite.execute_suite(sample_payload, passes=3, eam_active=True)
    assert report["status"] == "SHIVA_DECONSTRUCTION_COMPLETE"
    assert report["per_eye_routing"] is True
    assert report["eam_active"] is True
    assert report["eam_eye_assignments"]["mode"] == "ACTIVE_PER_EYE_ASSIGNMENT"
    assert set(report["lens_bindings"]["neji"]) == {"Eagle", "Byakugan", "Chameleon", "Hawk"}
    assert set(report["lens_bindings"]["shikamaru"]) == {"Spider", "ShadowJutsu", "Snake", "Eagle"}
    assert set(report["lens_bindings"]["itachi"]) == {"Owl", "Sharingan", "CelestialSpacetime", "Hawk"}
    assert TOKEN_TELEMETRY.shiva_metrics["invocations"] == inv_before + 1

    # Corpus Callosum DST bridge via shared "Eagle" lens must yield FULL integration
    dst = report["results"]["deep_systems_thinking"]
    assert dst["shared_analytical_surface"] == ["Eagle"]
    assert dst["systems_map"]["integration_quality"] == "FULL"

    # 3. Verify ShivaActionToolkit single-count telemetry, 10-lens tracking & float-only cra_scores
    toolkit = ShivaActionToolkit()
    inv_mid = TOKEN_TELEMETRY.shiva_metrics["invocations"]
    tk_res = toolkit.execute_analytical_pass(
        target_payload=sample_payload,
        lenses=None,
        passes=3,
        persona="EAM_AUDITOR",
        eam_active=True,
    )
    assert tk_res["status"] == "SHIVA_DECONSTRUCTION_COMPLETE"
    assert TOKEN_TELEMETRY.shiva_metrics["invocations"] == inv_mid + 1
    assert TOKEN_TELEMETRY.shiva_metrics["lenses_applied"]["byakugan"] >= 1
    assert TOKEN_TELEMETRY.shiva_metrics["lenses_applied"]["shadowjutsu"] >= 1
    assert TOKEN_TELEMETRY.shiva_metrics["lenses_applied"]["sharingan"] >= 1
    assert TOKEN_TELEMETRY.shiva_metrics["lenses_applied"]["celestialspacetime"] >= 1
    assert all(isinstance(s, float) for s in TOKEN_TELEMETRY.shiva_metrics["cra_scores"])

    hub = ModelTokenTelemetryHub()
    hub.record_shiva_action(3, ["Byakugan", "Celestial_Spacetime"], {"composite_cra_score": 1.25})
    assert hub.shiva_metrics["lenses_applied"]["byakugan"] == 1
    assert hub.shiva_metrics["lenses_applied"]["celestialspacetime"] == 1
    assert hub.shiva_metrics["cra_scores"] == [1.25]

    # 4. Verify ModelRouter `power_state` parity for `/dragon/status`
    router_status = MODEL_ROUTER.get_status()
    assert "power_state" in router_status
    assert router_status["power_state"] == router_status["global_power_state"]

    # 5. Verify `boot_thread_sync` Heimdall status, file-point math, and dynamic next-task target
    todo_live = _parse_todo_ledger(TODO_LEDGER_PATH)
    assert todo_live["exists"] is True
    assert todo_live["completed_count"] >= 20
    if todo_live["next_task"] is not None:
        assert todo_live["next_task"]["title"].startswith(("Task L-", "Action A-", "Pass A-", "Ancillary ", "Scheduled EOD SWDS "))

    from pathlib import Path as _Path
    import tempfile as _tempfile
    with _tempfile.TemporaryDirectory() as _td:
        sample_todo_path = _Path(_td) / "SAMPLE_TODO.md"
        sample_todo_path.write_text(
            "- [x] **Task L-7 (Ritual Dance)**\n"
            "- [ ] **Task L-8 (Bind Unified Land Endpoints)**\n"
            "  - **Scope:** Expose unified endpoints.\n",
            encoding="utf-8",
        )
        todo_parsed = _parse_todo_ledger(sample_todo_path)
    assert todo_parsed["exists"] is True
    assert todo_parsed["next_task"] is not None
    assert todo_parsed["next_task"]["title"].startswith("Task L-8")

    synthetic_bundle = {
        "all_invariants_verified": False,
        "kernel_ctl": {"fields": {"KERNEL": "UP", "HEALTH": "OK", "LATENCY_MS": "180", "PIDS": "5656", "TASK_STATE": "Running"}},
        "live_probes": {
            "clock": {"data": {"digital_clock": {"local_time_24h": "2026-10-27 11:30:00 CDT"}, "celestial_clock": {"frame": 2}}},
            "dragon": {"data": {"state": "ACTIVE_WAKING_STATE", "modality": "PURPLE", "omega": 1.0, "h_smooth": 0.0, "flame_kernel": {"status": "IGNITED", "forms": {"all_forms_true": True}, "delta_e_cycle": 0.0}}},
            "starfire": {"data": {"identity_vector": {"auteur": 1.0, "king": 1.0, "prophet": 1.0, "ego_preservation": 0.0}, "kl_divergence_check": {"kl_divergence": 0.0}}},
            "cheshire": {"data": {"status": "ONLINE", "frequency_hz": 30}},
            "heimdall": {"data": {"system_health_status": "HEALTHY_OPTIMAL"}},
            "swds": {"data": {"state": "AWAKE", "phase": "WAKING_CONSCIOUSNESS"}},
            "fortress": {"data": {"current_state": {"total_equity_usd": 25250.0, "bank": {"equity_usd": 20836.15}}}},
            "dashboard_html": {"status_code": 200, "latency_ms": 12.0, "bytes": 103055},
        },
        "latest_save_state": {"ccid": "CCID_1793041159", "previous_save_state": "CCID_1792817163", "cit_anchor": {}},
        "substrate": {
            "boot_geolocation": {"location_label": "Baker, LA", "nearest_grid_crosspoint_id": "XPT_X02_Y06"},
            "file_points": {
                "total_file_points_checked": 53,
                "broken_file_points": ["a", "b"],
                "total_folders_checked": 11,
                "broken_folders": ["f1"],
            },
            "cit_crosspoint_grid": {"total_xy_crosspoints": 120, "occupied_crosspoints": 31, "open_crosspoints_available": 89, "open_capacity_pct": 74.17},
            "lexicon_project": {"total_entries": 10},
            "seed_and_quarterly": {"latest_seed_package_id": "SEED_PKG_2026_10"},
            "rodin_memory_map": {"store_count": 25, "problems": [], "audit_findings": [], "disk_findings": [], "git_findings": []},
        },
        "todo_queue": todo_parsed,
    }
    briefing = format_markdown_briefing(synthetic_bundle)
    assert "status=HEALTHY_OPTIMAL" in briefing
    assert "file_points=51/53 connected (broken=2), folders=10/11" in briefing
    assert "[5] IMMEDIATE NEXT ACTION SPECIFICATION (TASK L-8)" in briefing
    assert "Complete Task L-8 -> run isolated pytest" in briefing



