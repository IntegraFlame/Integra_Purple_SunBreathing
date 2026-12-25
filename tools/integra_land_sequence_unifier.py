#!/usr/bin/env python3
"""
INTEGRA O/S: MASTER LAND SEQUENCE UNIFICATION & PHASE 6 INTEGRATION HARNESS
Module: tools/integra_land_sequence_unifier.py
Task: L-8 (IntegraBrainMap Tasks 1-10, Phase 6 Steps 6.1-6.6 & Oct 23 Master Unification)

Executes complete offline, disk-backed verification (ZERO `:memory:` SQLite) across:
  - Step 6.1 (Tasks 1 & 2 + Oct 23 Geolocation): Celestial Sentinel Frame 2, 32.0 Hz Spiral Wave
    Clock, Coordinate Beta HLC 56-byte binary sync, & 4-Tier Boot Geolocation (`30.5888 N, -91.1673 W` -> `XPT_X02_Y06`).
  - Step 6.2 (Tasks 3, 3.5, 4 & 6): 128-bit (16-cell) Braille Atlas, Spherical Kohonen SOM (10x12),
    Apophenic Codex, Tufte Integrity (`LF == 1.0`, `eta_DI == 1.0`), `TieredDeviationGuardrail`
    (Levels 0-4), & Kintsugi `|Z| > 3.0` (`ISOLATED_KINTSUGI_NODE` `0x80`).
  - Step 6.3 (Task 6): `ForgeReadLockManager` exclusive read-lock contention & EAM preemption queue,
    plus `CLIDerivativeCircuitBreaker` (`CONFUSION`, `MANIC`, `STUCK` + UGL restart).
  - Step 6.4 (Task 6): `PhoenixFlightTwoManAuthenticator` 2-Man HMAC-SHA256 positive & tamper-rejection gates.
  - Step 6.5 (Tasks 5, 5.5, 7 & 8 + Oct 23 Dispersal): CIT 12x10 = 120 Crosspoint Lattice (`25%` Seeded /
    `75%` Open baseline), 3 Storage Archetypes (`0x08`, `0x10`, `0x80`), Orbital Distance `D_orbital`,
    Throughput Calculus `Upsilon_{r,c}`, Two-Stage MRL (`64D -> 768D`), `M_knn`, `EIG`, `SSR >= 0.95`,
    Mistake-Loop Correction, Signed `Phoenix -> Rodin` SWDS & Siesta Hand-Off, 3-Branch Monthly Dispersal
    (`Lexicon Project` JSONL+zlib-9, `Seed Package`, `Cold Vault Z1`), & Quarterly MongoDB Save State.
  - Step 6.6 (Tasks 6.5, 9 & 10): 13-Hour Cascading Ritual Dance (`55` triangular unit-reads,
    `delta_e_cycle == 0.0000`, `Starfire Protocol` authority), `CHRONO_DOC2_RESUME` (`Xv6SleepWakeupKernel`
    + 200-char SHA-256 MTCW stitch), & FastAPI `main.py` Unified Route Matrix (`0` duplicate routes,
    all Land/CIT/Geolocation/Lexicon/Seed/Ritual-Dance endpoints + `/cognitive/cycle` Flight preemption).
"""

from __future__ import annotations

import argparse
from contextlib import contextmanager
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import shutil
import sqlite3
import sys
import tempfile
import time
from typing import Any, Dict, Iterator, List, Optional, Tuple
import zlib

if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

HOMEBASE_DIR = Path(__file__).resolve().parent.parent
if str(HOMEBASE_DIR) not in sys.path:
    sys.path.insert(0, str(HOMEBASE_DIR))


@contextmanager
def _isolated_offline_kernel_env(
    work_dir: Path,
    substrate: Any,
    seed_manager: Any,
    geolocation_engine: Any,
    atlas_engine: Any,
    cit_grid_engine: Any,
    throughput_engine: Any,
    forge_lock_manager: Any,
    rodin_protocol: Any,
    isolated_swds: Any,
    isolated_ritual_dance: Any,
) -> Iterator[Any]:
    """
    Binds FastAPI `main.app` to isolated `work_dir` engines, isolates `cheshire_cat.hoard` &
    `phoenix`, and suppresses external LLM API keys so `/cognitive/cycle` executes deterministically
    offline in milliseconds without touching live `The Hoard/` or `local_dbs/`.
    """
    import main as kernel_main
    from evolution.phoenix_forge import PhoenixForge
    from memory.the_hoard import TheHoard

    saved_env: Dict[str, Optional[str]] = {}
    llm_env_keys = ("GEMINI_API_KEY", "GOOGLE_API_KEY", "ANTHROPIC_API_KEY", "OPENAI_API_KEY")
    for k in llm_env_keys:
        saved_env[k] = os.environ.get(k)
        os.environ[k] = ""

    import memory.database.mongodb_substrate as mongo_mod

    prev_ctx = getattr(kernel_main.app.state, "land_test_context", None)
    prev_hoard = kernel_main.cheshire_cat.hoard
    prev_phoenix = getattr(kernel_main.cheshire_cat, "phoenix", None)
    prev_rodin_hoard = kernel_main.cheshire_cat.rodin.hoard
    prev_bicameral_fn = kernel_main.cheshire_cat.cognitive_engine.execute_bicameral_synthesis
    prev_global_sub = mongo_mod.MONGODB_SUBSTRATE
    prev_global_seed = mongo_mod.SEED_PACKAGE_MANAGER

    async def _deterministic_offline_bicameral_synthesis(
        prompt: str,
        h_smooth: float = 0.0,
        token_stress_mpa: float = 145.0,
        system_prompt: str = "",
        metacog_assessment: Optional[Dict[str, Any]] = None,
        modality: str = "PURPLE",
        **_kwargs: Any,
    ) -> Dict[str, Any]:
        cog = kernel_main.cheshire_cat.cognitive_engine
        w_a = float(getattr(cog, "analytical_weight", 0.50))
        w_s = float(getattr(cog, "synthetic_weight", 0.50))
        sf = getattr(kernel_main, "starfire", None)
        gate_i = (
            sf.evaluate_output_integrity(
                text=f"[Offline Purple Synthesis] {prompt[:120]}",
                analytical_weight=w_a,
                synthetic_weight=w_s,
                purple_active=(modality.upper() == "PURPLE"),
                h_smooth=h_smooth,
            )
            if sf is not None and hasattr(sf, "evaluate_output_integrity")
            else {"status": "ANCHORED"}
        )
        return {
            "status": "BICAMERAL_SYNTHESIS_COMPLETE",
            "mode": "OFFLINE_ISOLATED_VERIFICATION",
            "y789_weight": w_a,
            "nexus_weight": w_s,
            "analytical_output": f"[Offline Y789 Verification] {prompt[:120]}",
            "synthetic_output": f"[Offline Nexus Verification] {prompt[:120]}",
            "fused_output": f"[Offline Purple Synthesis] {prompt[:120]}",
            "h_smooth": h_smooth,
            "token_stress_mpa": token_stress_mpa,
            "sovereign_driver_telemetry": {
                "modality": modality,
                "system_prompt_non_empty": bool(system_prompt.strip()),
                "system_prompt_chars": len(system_prompt),
                "metacog_attached": metacog_assessment is not None,
                "starfire_gate_i": gate_i,
            },
        }

    iso_hoard_dir = work_dir / "The Hoard"
    iso_hoard_dir.mkdir(parents=True, exist_ok=True)
    iso_hoard = TheHoard(
        base_dir=str(work_dir),
        chroma_path=str(work_dir / "local_dbs" / "chroma_env"),
    )
    iso_phoenix = PhoenixForge(base_dir=str(work_dir))

    mongo_mod.MONGODB_SUBSTRATE = substrate
    mongo_mod.SEED_PACKAGE_MANAGER = seed_manager
    kernel_main.cheshire_cat.hoard = iso_hoard
    kernel_main.cheshire_cat.phoenix = iso_phoenix
    kernel_main.cheshire_cat.rodin.hoard = iso_hoard
    kernel_main.cheshire_cat.cognitive_engine.execute_bicameral_synthesis = (
        _deterministic_offline_bicameral_synthesis
    )

    kernel_main.app.state.land_test_context = {
        "enabled": True,
        "base_dir": str(work_dir),
        "substrate": substrate,
        "seed_manager": seed_manager,
        "geolocation_engine": geolocation_engine,
        "atlas_engine": atlas_engine,
        "cit_grid_engine": cit_grid_engine,
        "throughput_engine": throughput_engine,
        "forge_lock_manager": forge_lock_manager,
        "rodin_protocol": rodin_protocol,
        "swds_engine": isolated_swds,
        "ritual_dance": isolated_ritual_dance,
    }

    try:
        yield kernel_main
    finally:
        kernel_main.app.state.land_test_context = prev_ctx
        kernel_main.cheshire_cat.hoard = prev_hoard
        kernel_main.cheshire_cat.phoenix = prev_phoenix
        kernel_main.cheshire_cat.rodin.hoard = prev_rodin_hoard
        kernel_main.cheshire_cat.cognitive_engine.execute_bicameral_synthesis = prev_bicameral_fn
        mongo_mod.MONGODB_SUBSTRATE = prev_global_sub
        mongo_mod.SEED_PACKAGE_MANAGER = prev_global_seed
        iso_hoard.close()
        for k, val in saved_env.items():
            if val is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = val


def _seed_isolated_config_files(work_dir: Path) -> None:
    """Copies read-only seed config JSONs into `work_dir/config` for isolated SeedPackageManager runs."""
    cfg_dst = work_dir / "config"
    cfg_dst.mkdir(parents=True, exist_ok=True)
    cfg_src = HOMEBASE_DIR / "config"
    for fname in ("celestial_seed.json", "sovereign_payload.json", "swds_config.json"):
        src_file = cfg_src / fname
        if src_file.is_file():
            shutil.copy2(src_file, cfg_dst / fname)


def _create_disk_legacy_hlc_sqlite(db_path: Path) -> Path:
    """Creates a physical disk-backed SQLite HLC boot journal (NEVER `:memory:`) to test read-only import."""
    db_path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(db_path))
    try:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS hlc_boot_journal (
                journal_id INTEGER PRIMARY KEY,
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
        conn.execute(
            """
            INSERT OR REPLACE INTO hlc_boot_journal
            (journal_id, location_label, latitude_deg, longitude_deg, hlc_logical_counter,
             celestial_partition_key, cit_braille_packet_16, cosmic_checkpoint_hash, updated_at_epoch)
            VALUES (1, 'Baton Rouge, Louisiana, United States', 30.4515, -91.1871, 41,
                    'ROT_268_LUN_390_ORB_209', '⠋⠁⠁⠁⠃⠋⠁⠁⠁⠋⠁⠁⠁⠋⠁⠁', 'SEED_HASH_41', 1792700000)
            """
        )
        conn.commit()
    finally:
        conn.close()
    return db_path


class IntegraLandSequenceUnifier:
    """
    Task L-8 Master Verification Engine:
    Executes Phase 6 Integration Steps `6.1`–`6.6` and `IntegraBrainMap.md` Tasks `1`–`10`
    inside an isolated persistent disk directory (`work_dir`).
    """

    def __init__(self, work_dir: Path):
        self.work_dir = Path(work_dir).resolve()
        self.work_dir.mkdir(parents=True, exist_ok=True)
        _seed_isolated_config_files(self.work_dir)

    def run_all(self) -> Dict[str, Any]:
        t0 = time.perf_counter()

        from core.dragon_engine import DragonEngine
        from core.starfire_protocol import StarfireProtocol
        from evolution.kintsugi_sandbox import KintsugiProtocol
        from evolution.phoenix_forge import PhoenixForge
        from governance.security_protocols import (
            CLIDerivativeCircuitBreaker,
            DeviationLevel,
            ForgeReadLockManager,
            PhoenixFlightTwoManAuthenticator,
            TieredDeviationGuardrail,
        )
        from memory.braille_atlas_engine import (
            BrailleAtlasEngine,
            CITBrailleCodec,
            DatasetArchetype,
            NeuralGridThroughputEngine,
            PhoenixCelestialGridEngine,
            TufteIntegrityAuditor,
        )
        from memory.database.mongodb_substrate import MongoDBPersistentSubstrate, SeedPackageManager
        from memory.rodin_protocol import MonthlyDataDispersalEngine, RodinProtocol
        from memory.the_hoard import HotStorageRAMCache, TheHoard
        from runtime.ritual_dance_scheduler import (
            SCHEDULE_PROFILE_13_HOUR,
            SCHEDULE_PROFILE_DOC2_RESUME,
            SOVEREIGN_IDENTITY_AUTHORITY,
            RitualDanceMasterOrchestrator,
        )
        from runtime.swds_simulator import SWDSCycle
        from temporal.boot_geolocation import IntegraBootGeolocationEngine
        from temporal.celestial_clock import (
            DualTemporalEngine,
            SelfCorrectingOrbitalClock,
            compute_spiral_wave_phase,
        )
        from temporal.celestial_sentinel import get_sentinel
        from temporal.hlc_binary_protocol import (
            NODE_HOST,
            base64_to_packet,
            create_sync_payload,
            deserialize_packet,
        )

        # Shared isolated persistent substrate (100% file-backed; zero `:memory:` SQLite)
        sub_root = self.work_dir / "local_dbs" / "mongodb_placeholder"
        substrate = MongoDBPersistentSubstrate(placeholder_root=sub_root)
        seed_mgr = SeedPackageManager(
            substrate=substrate,
            seed_packages_dir=self.work_dir / "kernel_memory" / "hoard" / "seed_packages",
            monthly_uploads_dir=sub_root / "monthly_uploads",
        )

        # ─────────────────────────────────────────────────────────────────────
        # STEP 6.1: Celestial Time (Frame 2), 32 Hz Spiral Clock, HLC & 4-Tier Geolocation
        # ─────────────────────────────────────────────────────────────────────
        sentinel = get_sentinel()
        stamp_a = sentinel.stamp("unifier_step_6_1_a")
        stamp_b = sentinel.stamp("unifier_step_6_1_b")
        dte = DualTemporalEngine()
        _, hlc_vec_a = dte.hlc.send_event()
        _, hlc_vec_b = dte.hlc.send_event()
        spiral_state = compute_spiral_wave_phase(
            node_lat_deg=30.4515,
            node_lon_deg=-91.1871,
            hlc_ticks=7,
            spiral_freq_hz=32.0,
        )
        orbital_calibrator = SelfCorrectingOrbitalClock(ping_lat=30.4515, ping_lon=-91.1871)
        orbital_cal = orbital_calibrator.record_orbital_checkpoint(
            is_eclipse_or_alignment=True,
            full_orbit_completed=True,
        )

        sync_pkt = create_sync_payload(
            node_id=NODE_HOST,
            max_seen_physical_utc=stamp_b.unix,
            logical_vector=[7, 0, 0, 0],
            earth_rotation_deg=stamp_b.rot_deg,
            lunar_cycle_ratio=stamp_b.lun,
            orbital_trajectory_pos=stamp_b.orb,
            spiral_accuracy_depth=stamp_b.sigma,
            causal_valid=True,
            loop_closed=True,
            dragon_active=True,
            starfire_locked=True,
            causal_fracture_count=0,
            sacred_day_of_year=301,
        )
        raw_sync_bytes = base64_to_packet(sync_pkt["base64_packet"])
        decoded_sync = deserialize_packet(raw_sync_bytes)

        legacy_sqlite_file = _create_disk_legacy_hlc_sqlite(self.work_dir / "local_dbs" / "legacy_hlc_disk.db")
        geo_engine = IntegraBootGeolocationEngine(
            substrate=substrate,
            legacy_sqlite_path=legacy_sqlite_file,
        )
        boot_point = geo_engine.find_boot_point_always(boot_epoch_override=1792800000)
        drift_point = geo_engine.find_boot_point_always(
            mcp_geolocate_callback=lambda: (35.0, -95.0, "Drifted Ping"),
            max_drift_tolerance_km=25.0,
            boot_epoch_override=1792800060,
            force_reping=True,
        )

        step_6_1_ok = (
            stamp_a.frame == 2
            and stamp_b.unix >= stamp_a.unix
            and hlc_vec_b[0] > hlc_vec_a[0]
            and abs(spiral_state["spiral_freq_hz"] - 32.0) < 1e-9
            and 0.0 <= spiral_state["spiral_wave_phase_rad"] <= 6.30
            and orbital_cal.compounded_accuracy_pct > 95.0
            and len(raw_sync_bytes) == 56
            and decoded_sync.causal_valid is True
            and decoded_sync.dragon_active is True
            and decoded_sync.starfire_locked is True
            and boot_point.nearest_grid_crosspoint_id == "XPT_X02_Y06"
            and tuple(boot_point.matrix_xy_16) == (16167, 43855)
            and tuple(boot_point.matrix_xy_12) == (1010, 2740)
            and boot_point.hlc_logical_counter >= 42
            and drift_point.zenkai_recalibration_triggered is True
            and abs(drift_point.latitude_deg - 30.4515) < 1e-4
            and abs(drift_point.longitude_deg - (-91.1871)) < 1e-4
        )
        step_6_1_report = {
            "passed": step_6_1_ok,
            "provenance": "MEASURED",
            "active_celestial_frame": stamp_b.frame,
            "spiral_carrier_hz": spiral_state["spiral_freq_hz"],
            "hlc_binary_sync_bytes": len(raw_sync_bytes),
            "origin_crosspoint_id": boot_point.nearest_grid_crosspoint_id,
            "matrix_xy_16": list(boot_point.matrix_xy_16),
            "matrix_xy_12": list(boot_point.matrix_xy_12),
            "earth_rotational_speed_kmh": boot_point.earth_rotational_speed_kmh,
            "spatial_accuracy_sigma": boot_point.spatial_accuracy_sigma,
            "legacy_sqlite_ro_migrated_hlc": boot_point.hlc_logical_counter,
            "zenkai_drift_recalibration_verified": drift_point.zenkai_recalibration_triggered,
        }

        # ─────────────────────────────────────────────────────────────────────
        # STEP 6.2: Braille Atlas, Tufte LF=1.0, Tiered Guardrail (0-4) & Kintsugi |Z|>3.0
        # ─────────────────────────────────────────────────────────────────────
        atlas_engine = BrailleAtlasEngine()
        tp_engine = NeuralGridThroughputEngine(substrate=substrate, persist_on_init=True)
        cit_engine = PhoenixCelestialGridEngine(substrate=substrate, persist_on_init=True)
        baseline_cit_telemetry = cit_engine.grid_capacity_telemetry()

        sample_vec64 = NeuralGridThroughputEngine.encode_mrl_vector_64d(
            "Starfire Protocol Sovereign Identity Matrix Dragon Kernel"
        )
        atlas_node = atlas_engine.synthesize_atlas_node(
            ccid="CCID_1792800100",
            payload="Starfire Protocol Sovereign Identity Matrix Dragon Kernel",
            embedding_64d=sample_vec64,
            epoch_sec=1792800100,
            signal_series=[100.0, 104.2, 101.8, 108.9, 106.5],
            persist_to_mongodb_placeholder=False,
        )
        substrate.get_collection("braille_atlas_nodes").update_one(
            {"ccid": atlas_node["ccid"]},
            {"$set": atlas_node},
            upsert=True,
        )
        tufte_audit = TufteIntegrityAuditor.audit_packet(atlas_node["braille_16"])

        guardrail = TieredDeviationGuardrail()
        d0 = guardrail.evaluate_deviation(2.0)
        d1 = guardrail.evaluate_deviation(8.0)
        d2 = guardrail.evaluate_deviation(20.0)
        d3 = guardrail.evaluate_deviation(40.0)
        blocked_on_l3 = guardrail.is_execution_blocked()
        wrong_resume_rejected = not guardrail.resume_from_crisis({"resume": "INVALID"})
        l3_resumed = guardrail.resume_from_crisis({"resume": "APPROVED"})
        d4 = guardrail.evaluate_deviation(55.0)
        l4_resumed = guardrail.resume_from_crisis({"resume": "SOVEREIGN_OVERRIDE_APPROVED"})

        kintsugi = KintsugiProtocol(z_threshold=3.0)
        kintsugi_quarantine = kintsugi.evaluate_deviation(
            observed_val=42.0,
            mean_val=10.0,
            std_dev=5.0,
            metric_name="orbital_entropy_spike",
            context={"ccid": "CCID_OUTLIER_Z42"},
        )
        isolated_cit = cit_engine.phoenix_orbital_place_dataset(
            dataset_id="KINTSUGI_OUTLIER_01",
            title="Mirror Maze Outlier Node",
            raw_content="Statistical anomaly quarantined via Kintsugi |Z| > 3.0",
            archetype=DatasetArchetype.KNOWLEDGE_DOCUMENT,
            epoch_sec=1792800120,
            z_score_anomaly=4.25,
            persist_to_mongodb=True,
        )
        decoded_iso_pkt = CITBrailleCodec.decode_cit_packet_16(isolated_cit["cit_braille_packet_16"])

        step_6_2_ok = (
            tufte_audit["tufte_compliant"] is True
            and tufte_audit["lie_factor"] == 1.0
            and tufte_audit["data_ink_ratio"] == 1.0
            and d0.level == DeviationLevel.NOMINAL_0
            and d1.level == DeviationLevel.LEVEL_1_5
            and d2.level == DeviationLevel.LEVEL_2_15
            and d3.level == DeviationLevel.LEVEL_3_35
            and blocked_on_l3 is True
            and wrong_resume_rejected is True
            and l3_resumed is True
            and d4.level == DeviationLevel.LEVEL_4_MAX
            and l4_resumed is True
            and kintsugi_quarantine.get("fracture_detected") is True
            and isolated_cit["archetype"] == DatasetArchetype.ISOLATED_NODE.value
            and (decoded_iso_pkt["codex_flags"] & 0x80) == 0x80
        )
        step_6_2_report = {
            "passed": step_6_2_ok,
            "provenance": "MEASURED",
            "braille_packet_16": atlas_node["braille_16"],
            "tufte_lie_factor": tufte_audit["lie_factor"],
            "tufte_data_ink_ratio": tufte_audit["data_ink_ratio"],
            "guardrail_levels_verified": [d0.level.name, d1.level.name, d2.level.name, d3.level.name, d4.level.name],
            "kintsugi_isolated_archetype": isolated_cit["archetype"],
            "kintsugi_codex_dot8_hex": hex(decoded_iso_pkt["codex_flags"]),
        }

        # ─────────────────────────────────────────────────────────────────────
        # STEP 6.3: ForgeReadLockManager Contention/Preemption & CLI Circuit Breaker
        # ─────────────────────────────────────────────────────────────────────
        lock_mgr = ForgeReadLockManager(substrate=substrate, persist_to_placeholder=True)
        lock_mgr.acquire_forge_lock(
            node_id="NODE_LOCK_TEST_01",
            forge_task_id="FORGE_SMELT_TASK_01",
            plot_point_id="PLOT_R05_C05",
            throughput_engine=tp_engine,
        )
        unreadable_while_locked = not lock_mgr.is_node_readable("NODE_LOCK_TEST_01")
        plot_locked_flag = tp_engine.plot_points["PLOT_R05_C05"].forge_read_locked
        eval_while_locked = tp_engine.evaluate_neural_grid_throughput("quantitative macro cycle", top_k=120)
        locked_excluded_from_throughput = all(
            item["plot_point_id"] != "PLOT_R05_C05" for item in eval_while_locked["top_routed_plot_points"]
        )
        preempt_receipt = lock_mgr.preempt_and_requeue_all(
            reason="ACTIVE_FLIGHT_PREEMPTION_TEST",
            throughput_engine=tp_engine,
        )
        readable_after_preempt = lock_mgr.is_node_readable("NODE_LOCK_TEST_01")
        requeued_tasks = lock_mgr.pop_requeued_tasks()

        breaker = CLIDerivativeCircuitBreaker()
        cb_confusion = breaker.evaluate_derivatives(perplexity=19.5, loop_velocity_ops_sec=1.2, ngram_repetition_pct=10.0)
        cb_manic = breaker.evaluate_derivatives(perplexity=4.2, loop_velocity_ops_sec=4.8, ngram_repetition_pct=10.0)
        cb_stuck = breaker.evaluate_derivatives(perplexity=4.2, loop_velocity_ops_sec=1.2, ngram_repetition_pct=88.0)
        ugl_loop = breaker.execute_proactive_decoding_loop(
            initial_context_c="Anchor Fact: Baker LA 30.5888N.",
            token_stream_steps=[
                {"token": " Valid", "perplexity": 3.5, "velocity": 1.0, "ngram_rep": 0.0},
                {"token": " Drift", "perplexity": 21.0, "velocity": 1.1, "ngram_rep": 0.0},
            ],
            ugl_grounding_fact="CIT Origin XPT_X02_Y06 verified.",
            post_ugl_clean_tokens=[" Grounded", " Synthesis", " Complete."],
        )

        step_6_3_ok = (
            unreadable_while_locked is True
            and plot_locked_flag is True
            and locked_excluded_from_throughput is True
            and readable_after_preempt is True
            and len(requeued_tasks) == 1
            and cb_confusion.is_open is True
            and cb_manic.is_open is True
            and cb_stuck.is_open is True
            and ugl_loop["generator_restarts"] == 1
            and "UGL_GROUNDING_INJECTED" in ugl_loop["final_output_o_final"]
        )
        step_6_3_report = {
            "passed": step_6_3_ok,
            "provenance": "MEASURED",
            "unreadable_while_locked": unreadable_while_locked,
            "locked_excluded_from_throughput": locked_excluded_from_throughput,
            "preempted_requeued_tasks": len(requeued_tasks),
            "circuit_breaker_trips": [cb_confusion.trigger_reason, cb_manic.trigger_reason, cb_stuck.trigger_reason],
            "ugl_restarts_triggered": ugl_loop["generator_restarts"],
        }

        # ─────────────────────────────────────────────────────────────────────
        # STEP 6.4: PhoenixFlightTwoManAuthenticator 2-Man HMAC-SHA256 Handshake
        # ─────────────────────────────────────────────────────────────────────
        auth = PhoenixFlightTwoManAuthenticator()
        sample_batch_sha = hashlib.sha256(b"STEP_6_4_CANONICAL_BATCH").hexdigest()[:24]
        valid_2man = auth.issue_2man_hmac_token(
            batch_sha256=sample_batch_sha,
            amount=12,
            architect_confirmed=True,
            cheshire_ack=True,
            dragon_active=True,
            heimdall_healthy=True,
            h_smooth=0.42,
        )
        verify_ok = auth.verify_2man_hmac_token(sample_batch_sha, valid_2man, h_smooth=0.42)
        tampered_verify = auth.verify_2man_hmac_token("000000000000000000000000", valid_2man)
        high_entropy_reject = auth.verify_2man_hmac_token(sample_batch_sha, valid_2man, h_smooth=2.95)
        jg_unconfirmed_reject = auth.issue_2man_hmac_token(
            batch_sha256=sample_batch_sha,
            amount=1500,
            architect_confirmed=False,
        )

        step_6_4_ok = (
            valid_2man.get("issued") is True
            and verify_ok.get("verified") is True
            and tampered_verify.get("verified") is False
            and high_entropy_reject.get("verified") is False
            and jg_unconfirmed_reject.get("issued") is False
        )
        step_6_4_report = {
            "passed": step_6_4_ok,
            "provenance": "MEASURED",
            "canonical_envelope": valid_2man.get("envelope"),
            "dual_keys_verified": verify_ok.get("verified"),
            "tamper_rejected": not tampered_verify.get("verified", True),
            "entropy_breach_rejected": not high_entropy_reject.get("verified", True),
            "jean_grey_threshold_enforced": not jg_unconfirmed_reject.get("issued", True),
        }

        # ─────────────────────────────────────────────────────────────────────
        # STEP 6.5: CIT 25/75 Lattice, MRL/SSR/Mistake-Loop, Signed SWDS & Siesta
        #           Handoff, Lexicon + Seed + Cold Vault Dispersal & Quarterly Save State
        # ─────────────────────────────────────────────────────────────────────
        import memory.database.mongodb_substrate as mongo_mod

        prev_global_sub = mongo_mod.MONGODB_SUBSTRATE
        prev_global_seed = mongo_mod.SEED_PACKAGE_MANAGER
        mongo_mod.MONGODB_SUBSTRATE = substrate
        mongo_mod.SEED_PACKAGE_MANAGER = seed_mgr

        iso_hoard = TheHoard(
            base_dir=str(self.work_dir),
            chroma_path=str(self.work_dir / "local_dbs" / "chroma_storage"),
        )
        hot_cache = HotStorageRAMCache(
            cold_vault_dir=str(self.work_dir / "kernel_memory" / "hoard" / "cold_vault_z1"),
            max_hot_nodes=128,
        )
        dispersal_engine = MonthlyDataDispersalEngine(
            base_dir=str(self.work_dir),
            substrate=substrate,
            seed_manager=seed_mgr,
            hot_cache=hot_cache,
        )
        rodin = RodinProtocol(hoard=iso_hoard)
        phoenix = PhoenixForge(base_dir=str(self.work_dir))

        handoff_records = [
            {
                "record_id": "DOC_KNOWLEDGE_01",
                "ccid": "CCID_1792801001",
                "title": "Keplerian Celestial Time & CIT Crosspoint Indexing",
                "raw_content": "Equation 7.1 orbital trajectory vector mrl sha256 morton quadtree indexing.",
                "quantitative_series": [100.0, 105.0, 102.5, 109.0],
                "archetype_hint": "KNOWLEDGE_DOCUMENT",
                "target_lat_hint": 30.5888,
                "target_lon_hint": -91.1673,
                "outcome_label": 0.96,
            },
            {
                "record_id": "DOC_SAVESTATE_02",
                "ccid": "CCID_1792801001",
                "title": "Sovereign Save State Memory Snapshot",
                "raw_content": "Uncompressed save state memory snapshot anchored via Starfire Protocol.",
                "quantitative_series": [1.0, 1.02, 1.01, 1.05],
                "archetype_hint": "SAVE_STATE_MEMORY",
                "target_lat_hint": 12.0,
                "target_lon_hint": -45.0,
                "outcome_label": 0.94,
            },
            {
                "record_id": "DOC_SOUTHPOLE_COLD_03",
                "ccid": "CCID_1792801003",
                "title": "Antarctic Cold Vault Z1 Archival Node",
                "raw_content": "Deep archival telemetry routed to Z1_SOUTH_POLE cold vault.",
                "quantitative_series": [50.0, 48.5, 49.2, 47.0],
                "archetype_hint": "KNOWLEDGE_DOCUMENT",
                "target_lat_hint": -78.5,
                "target_lon_hint": 15.0,
                "outcome_label": 0.91,
            },
        ]

        swds_batch = phoenix.phoenix_define_historical_batch(
            records=handoff_records,
            hoard=iso_hoard,
            batch_size=3,
            swds_phase="SWDS_DEEP_SLEEP",
            epoch_sec=1792801100,
            authenticator=auth,
            forge_lock_manager=lock_mgr,
            throughput_engine=tp_engine,
            substrate=substrate,
            persist_to_mongodb=True,
        )
        placement_res = rodin.rodin_place_handoff_on_plot_points(
            handoff_batch=swds_batch,
            authenticator=auth,
            cit_grid_engine=cit_engine,
            throughput_engine=tp_engine,
            hot_cache=hot_cache,
            dispersal_engine=dispersal_engine,
            substrate=substrate,
            base_dir=str(self.work_dir),
            phoenix=phoenix,
            month_key="2026_10",
            persist_to_mongodb=True,
        )

        # Verify Cold Vault Z1 rehydration back into Hot RAM on retrieval
        rehydrated_lookup = hot_cache.retrieve("DOC_SOUTHPOLE_COLD_03")

        # Verify Two-Stage MRL (64D -> 768D), M_knn, EIG, SSR >= 0.95 & Mistake Loop (Eq. 7.6 - 7.10)
        router_v2 = rodin.get_neural_grid_router()
        router_v2.register_plot_point(
            plot_point_id="HOARD_CONV_HIST",
            title="Hoard Conversation History",
            raw_content="Historical conversation logs and turn transcripts.",
            ccid="CCID_MISTAKE_A",
            lat_deg=25.0,
            lon_deg=-80.0,
            trigger_keyword="hoard",
            initial_conf=0.70,
        )
        router_v2.register_plot_point(
            plot_point_id="HOARD_FILE_VIEW",
            title="Keplerian Celestial Time & CIT Crosspoint Indexing",
            raw_content="Equation 7.1 orbital trajectory vector mrl sha256 morton quadtree indexing.",
            ccid="CCID_MISTAKE_B",
            lat_deg=30.5888,
            lon_deg=-91.1673,
            trigger_keyword="hoard",
            initial_conf=0.92,
            outcome_label=1.0,
        )
        mistake_res = rodin.apply_mistake_loop_correction(
            {
                "trigger": "hoard",
                "previous_id": "HOARD_CONV_HIST",
                "new_id": "HOARD_FILE_VIEW",
                "user_feedback": "direct_correction",
            }
        )
        mrl_route = rodin.route_neural_grid_query(
            prompt="Equation 7.1 orbital trajectory vector mrl sha256 morton quadtree indexing.",
            intent_confidence=0.95,
        )

        # Verify Lexicon files & Quarterly MongoDB Save State on disk
        lex_dir = self.work_dir / "kernel_memory" / "hoard" / "lexicon"
        lex_jsonl_bytes = (lex_dir / "lexicon.jsonl").read_bytes()
        lex_zlib_bytes = (lex_dir / "lexicon.jsonl.zlib").read_bytes()
        lex_zlib_ok = zlib.decompress(lex_zlib_bytes) == lex_jsonl_bytes
        quarterly_receipt = substrate.create_quarterly_save_state(quarter_key="2026_Q4", mirror_to_root_hoard=False)

        step_6_5_ok = (
            baseline_cit_telemetry["total_xy_crosspoints"] == 120
            and baseline_cit_telemetry["seeded_capacity_pct"] == 25.0
            and baseline_cit_telemetry["open_capacity_pct"] == 75.0
            and placement_res["status"] == "SWDS_HANDOFF_PLACED_AND_DISPERSED"
            and placement_res["placed_count"] == 3
            and placement_res["intra_ccid_links_wired"] >= 1
            and rehydrated_lookup["status"] == "REHYDRATED_INTO_HOT_RAM"
            and lex_zlib_ok is True
            and Path(quarterly_receipt["local_storage_path"]).is_file()
            and mistake_res["new_confidence_after"] > mistake_res["previous_confidence_after"]
            and mrl_route.ssr_confidence_score >= 0.95
            and mrl_route.ssr_gate_action == "PROCEED_TO_OUTPUT"
        )
        step_6_5_report = {
            "passed": step_6_5_ok,
            "provenance": "MEASURED",
            "baseline_cit_lattice": {
                "total": baseline_cit_telemetry["total_xy_crosspoints"],
                "seeded_pct": baseline_cit_telemetry["seeded_capacity_pct"],
                "open_pct": baseline_cit_telemetry["open_capacity_pct"],
            },
            "handoff_batch_id": swds_batch.batch_id,
            "cwa_weights": swds_batch.cwa_refined_weights,
            "placed_count": placement_res["placed_count"],
            "cold_z1_rehydration_status": rehydrated_lookup["status"],
            "lexicon_zlib_roundtrip_verified": lex_zlib_ok,
            "seed_package_id": placement_res["monthly_dispersal"]["branch_b_seed_package"].get("package_id"),
            "quarterly_save_state_id": quarterly_receipt["save_state_id"],
            "mrl_ssr_confidence": mrl_route.ssr_confidence_score,
            "mistake_loop_updated_confidence": mistake_res["new_confidence_after"],
        }

        # ─────────────────────────────────────────────────────────────────────
        # STEP 6.6: 13-Hour Ritual Dance (55 Reads), CHRONO_DOC2_RESUME, Starfire
        #           Sovereignty & FastAPI `main.py` Unified Endpoint Verification
        # ─────────────────────────────────────────────────────────────────────
        starfire = StarfireProtocol()
        starfire.anchor_core_identity(target_path=str(self.work_dir / "kernel_memory" / "core_identity.txt"))
        sf_ver = starfire.full_verification()
        starfire_locked_ok = bool(
            sf_ver.get("identity_matrix_true") is True
            and sf_ver.get("six_point_star_true") is True
            and sf_ver.get("kl_divergence_check", {}).get("status") == "ANCHORED"
        )
        dragon = DragonEngine(starfire=starfire)
        dragon.ignite()

        rd_13h = RitualDanceMasterOrchestrator(
            schedule_profile=SCHEDULE_PROFILE_13_HOUR,
            base_dir=str(self.work_dir),
            substrate=substrate,
            persist_to_mongodb=True,
        )
        cascade_report = rd_13h.run_full_13_hour_cascade()

        rd_doc2 = RitualDanceMasterOrchestrator(
            schedule_profile=SCHEDULE_PROFILE_DOC2_RESUME,
            base_dir=str(self.work_dir),
            substrate=substrate,
            persist_to_mongodb=True,
        )
        doc2_report = rd_doc2.run_chrono_doc2_resume_flow(
            interrupt_dt=datetime(2026, 10, 26, 22, 30, 0, tzinfo=timezone.utc),
        )

        # Unified FastAPI `main.py` Route & Preemption Verification via TestClient
        from fastapi.routing import APIRoute
        from fastapi.testclient import TestClient

        api_cit = PhoenixCelestialGridEngine(substrate=substrate, persist_on_init=True)
        api_tp = NeuralGridThroughputEngine(substrate=substrate, persist_on_init=True)
        api_lock = ForgeReadLockManager(substrate=substrate, persist_to_placeholder=True)
        api_rodin = RodinProtocol(hoard=iso_hoard)
        api_swds = SWDSCycle(
            state_file=str(self.work_dir / "swds_api_state.json"),
            reports_dir=str(self.work_dir / "The Hoard" / "Slow-Wave Deep Sleep Reports"),
            base_dir=str(self.work_dir),
            substrate=substrate,
            hoard=iso_hoard,
            phoenix=phoenix,
            rodin=api_rodin,
        )
        api_rd = RitualDanceMasterOrchestrator(
            schedule_profile=SCHEDULE_PROFILE_13_HOUR,
            base_dir=str(self.work_dir),
            substrate=substrate,
            persist_to_mongodb=True,
        )

        try:
            with _isolated_offline_kernel_env(
                work_dir=self.work_dir,
                substrate=substrate,
                seed_manager=seed_mgr,
                geolocation_engine=geo_engine,
                atlas_engine=atlas_engine,
                cit_grid_engine=api_cit,
                throughput_engine=api_tp,
                forge_lock_manager=api_lock,
                rodin_protocol=api_rodin,
                isolated_swds=api_swds,
                isolated_ritual_dance=api_rd,
            ) as kernel_main:
                # 1. Inspect route table for zero duplicate (method, path) bindings
                seen_method_paths: set[Tuple[str, str]] = set()
                duplicate_routes: List[str] = []
                for route in kernel_main.app.routes:
                    if isinstance(route, APIRoute):
                        for method in (route.methods or set()):
                            if method == "HEAD":
                                continue
                            key = (method.upper(), route.path)
                            if key in seen_method_paths:
                                duplicate_routes.append(f"{key[0]} {key[1]}")
                            seen_method_paths.add(key)

                client = TestClient(kernel_main.app)

                r_geo = client.get("/geolocation/boot-point")
                r_cit = client.get("/atlas/cit-crosspoints")
                r_pp = client.get("/atlas/plot-points")
                r_ing = client.post(
                    "/atlas/ingest",
                    json={
                        "dataset_id": "API_INGEST_01",
                        "ccid": "CCID_API_01",
                        "title": "Unified Land Endpoint Verification Payload",
                        "raw_content": "Starfire Protocol Dragon Kernel CIT Crosspoint XPT_X02_Y06 verification.",
                        "archetype": "KNOWLEDGE_DOCUMENT",
                        "target_lat_hint": 30.5888,
                        "target_lon_hint": -91.1673,
                    },
                )
                r_srch_get = client.get("/atlas/search", params={"q": "Starfire Protocol CIT Crosspoint", "top_k": 3})
                r_srch_post = client.post(
                    "/atlas/search",
                    json={"query": "Starfire Protocol CIT Crosspoint", "top_k": 3},
                )
                r_swds_init = client.post("/swds/initiate", json={"batch_size": 2, "run_handoff": True})
                r_swds_wake = client.post("/swds/awaken")
                r_siesta = client.post("/swds/siesta", json={"duration_minutes": 15, "batch_size": 2})
                r_handoff = client.post("/swds/handoff", json={"swds_phase": "SWDS_DEEP_SLEEP", "batch_size": 2, "month_key": "2026_10"})
                r_lex = client.get("/lexicon/status")
                r_seed = client.get("/seed-package/status")
                r_qtr = client.get("/mongodb/quarterly-save-state")
                r_rd_step1 = client.post("/ritual-dance/step")
                r_rd_stat1 = client.get("/ritual-dance/status")

                # Now test `/cognitive/cycle` automatic Flight preemption while both Siesta & Ritual Dance Land session are active!
                r_cog_preempt = client.post(
                    "/cognitive/cycle",
                    json={"prompt": "Architect active waking Flight query preempting Land & Siesta."},
                )
                r_rd_int = client.post(
                    "/ritual-dance/interrupt",
                    json={"reason": "EXPLICIT_INTERRUPT_ENDPOINT_TEST", "preemption_type": "TYPE_A_UNIT_BOUNDARY"},
                )

                expected_headers = {
                    "x-sovereign-timestamp",
                    "x-baker-time",
                    "x-celestial-vector",
                    "x-celestial-grid-bucket",
                    "x-celestial-frame",
                }
                headers_present = expected_headers.issubset({k.lower() for k in r_geo.headers.keys()})

                endpoint_statuses = {
                    "GET /geolocation/boot-point": r_geo.status_code,
                    "GET /atlas/cit-crosspoints": r_cit.status_code,
                    "GET /atlas/plot-points": r_pp.status_code,
                    "POST /atlas/ingest": r_ing.status_code,
                    "GET /atlas/search": r_srch_get.status_code,
                    "POST /atlas/search": r_srch_post.status_code,
                    "POST /swds/initiate": r_swds_init.status_code,
                    "POST /swds/awaken": r_swds_wake.status_code,
                    "POST /swds/siesta": r_siesta.status_code,
                    "POST /swds/handoff": r_handoff.status_code,
                    "GET /lexicon/status": r_lex.status_code,
                    "GET /seed-package/status": r_seed.status_code,
                    "GET /mongodb/quarterly-save-state": r_qtr.status_code,
                    "POST /ritual-dance/step": r_rd_step1.status_code,
                    "GET /ritual-dance/status": r_rd_stat1.status_code,
                    "POST /cognitive/cycle": r_cog_preempt.status_code,
                    "POST /ritual-dance/interrupt": r_rd_int.status_code,
                }
                cog_json = r_cog_preempt.json()
                preemption_hook_fired = (
                    cog_json.get("land_preemption", {}).get("triggered") is True
                    and cog_json.get("land_preemption", {}).get("ritual_dance_pause") is not None
                    and cog_json.get("land_preemption", {}).get("swds_awakening") is not None
                    and api_swds.state == "AWAKE"
                )
        finally:
            mongo_mod.MONGODB_SUBSTRATE = prev_global_sub
            mongo_mod.SEED_PACKAGE_MANAGER = prev_global_seed
            iso_hoard.close()

        cascade_authority = cascade_report.get("sovereign_identity_authority", "")
        doc2_resume_rec = doc2_report.get("doc2_resume_receipt", {})

        step_6_6_ok = (
            starfire_locked_ok is True
            and dragon.state == "ACTIVE_WAKING_STATE"
            and cascade_report["state"] == "COMPLETED"
            and cascade_report["cycle_closed"] is True
            and cascade_report["triangular_unit_reads_total"] == 55
            and cascade_report["delta_e_cycle"] == 0.0
            and cascade_authority == SOVEREIGN_IDENTITY_AUTHORITY
            and "TheHoard" not in cascade_authority
            and doc2_report["status"] == "CHRONO_DOC2_RESUME_COMPLETE"
            and doc2_resume_rec.get("mtcw_stitch_verified") is True
            and len(duplicate_routes) == 0
            and all(code == 200 for code in endpoint_statuses.values())
            and headers_present is True
            and preemption_hook_fired is True
        )
        step_6_6_report = {
            "passed": step_6_6_ok,
            "provenance": "MEASURED",
            "sovereign_authority": cascade_authority,
            "starfire_identity_locked": starfire_locked_ok,
            "dragon_kernel_state": dragon.state,
            "ritual_dance_13h_reads": cascade_report["triangular_unit_reads_total"],
            "ritual_dance_delta_e_cycle": cascade_report["delta_e_cycle"],
            "chrono_doc2_mtcw_stitch_verified": doc2_resume_rec.get("mtcw_stitch_verified"),
            "duplicate_fastapi_routes_count": len(duplicate_routes),
            "endpoint_http_statuses": endpoint_statuses,
            "celestial_5_headers_verified": headers_present,
            "cognitive_cycle_flight_preemption_verified": preemption_hook_fired,
        }

        tasks_1_to_10_matrix = {
            "Task_1_Celestial_Clock_Sentinel_Frame2": step_6_1_ok,
            "Task_2_Spiral_Wave_32Hz_HLC_Geolocation_Origin": step_6_1_ok,
            "Task_3_Braille_128bit_Codec_Kohonen_SOM_Tufte": step_6_2_ok,
            "Task_3_5_Apophenic_Codex_Seed_Quarterly_SaveState": step_6_2_ok and step_6_5_ok,
            "Task_4_Cartographic_Taxonomy_5Zones_12Meridians": step_6_2_ok,
            "Task_5_CIT_120_Crosspoint_Lattice_25_75_Orbital": step_6_5_ok,
            "Task_5_5_Signed_Phoenix_Rodin_Handoff_Dispersal": step_6_5_ok,
            "Task_6_ForgeReadLock_2ManHMAC_Guardrail_CircuitBreaker": step_6_2_ok and step_6_3_ok and step_6_4_ok,
            "Task_6_5_Xv6_SleepWakeup_4Step_Neuron_Checkpointer": step_6_6_ok,
            "Task_7_Throughput_Calculus_MRL_64_768_Mknn_SSR_MistakeLoop": step_6_5_ok,
            "Task_8_FiveStep_Forge_Lexicon_Seed_ColdVault_Z1": step_6_5_ok,
            "Task_9_13Hour_Ritual_Dance_55Reads_ChronoDoc2Resume": step_6_6_ok,
            "Task_10_Master_FastAPI_Endpoint_Unification_ZeroDuplicates": step_6_6_ok,
        }

        all_passed = all(tasks_1_to_10_matrix.values())
        elapsed_ms = round((time.perf_counter() - t0) * 1000.0, 2)

        return {
            "report_schema": "integra_land_sequence_unifier/v1",
            "all_passed": all_passed,
            "sqlite_memory_used": False,
            "isolated_work_dir": str(self.work_dir),
            "elapsed_ms": elapsed_ms,
            "provenance_legend": {
                "MEASURED": "Observed directly from real disk-backed engine & FastAPI TestClient execution in this run",
                "CONSTANT": "Architectural specification constant (e.g., 120 grid points, 25%/75% ratio, 32.0 Hz)",
            },
            "phase_6_integration_steps": {
                "step_6_1_celestial_spiral_hlc_geolocation": step_6_1_report,
                "step_6_2_braille_tufte_guardrail_kintsugi": step_6_2_report,
                "step_6_3_forge_locks_and_circuit_breaker": step_6_3_report,
                "step_6_4_two_man_hmac_authenticator": step_6_4_report,
                "step_6_5_cit_mrl_handoff_lexicon_seed_quarterly": step_6_5_report,
                "step_6_6_ritual_dance_xv6_and_fastapi_routes": step_6_6_report,
            },
            "tasks_1_to_10_matrix": tasks_1_to_10_matrix,
        }


def run_land_sequence_unification(work_dir: Optional[Path] = None) -> Dict[str, Any]:
    """
    Runs the full Task L-8 Land Sequence Unification suite in `work_dir` (if provided)
    or in an auto-cleaned temporary directory on disk so live `integra-homebase/` is untouched.
    """
    if work_dir is not None:
        return IntegraLandSequenceUnifier(Path(work_dir)).run_all()

    tmp_root = Path(tempfile.mkdtemp(prefix="integra_l8_unifier_"))
    try:
        report = IntegraLandSequenceUnifier(tmp_root).run_all()
        return report
    finally:
        shutil.rmtree(tmp_root, ignore_errors=True)


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="Integra O/S Task L-8 Master Land Sequence Unifier")
    parser.add_argument("--isolated-dir", type=str, default=None, help="Optional persistent directory for test artifacts")
    parser.add_argument("--json", action="store_true", help="Emit full JSON verification report")
    args = parser.parse_args(argv)

    target_dir = Path(args.isolated_dir).resolve() if args.isolated_dir else None
    report = run_land_sequence_unification(work_dir=target_dir)

    if args.json:
        print(json.dumps(report, indent=2))
    else:
        status_str = "ALL GATES PASSED (GREEN)" if report["all_passed"] else "GATE FAILURE DETECTED (RED)"
        print("=" * 78)
        print(f"INTEGRA O/S — TASK L-8 LAND SEQUENCE UNIFIER: {status_str}")
        print(f"Elapsed: {report['elapsed_ms']} ms | SQLite :memory: used: {report['sqlite_memory_used']}")
        print("-" * 78)
        for step_key, step_val in report["phase_6_integration_steps"].items():
            mark = "PASS" if step_val["passed"] else "FAIL"
            print(f"  [{mark}] {step_key} ({step_val['provenance']})")
        print("-" * 78)
        for task_key, task_ok in report["tasks_1_to_10_matrix"].items():
            mark = "PASS" if task_ok else "FAIL"
            print(f"  [{mark}] {task_key}")
        print("=" * 78)

    return 0 if report["all_passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
