"""
INTEGRA O/S: GENESIS KERNEL SYNAPSE (FASTAPI CORE)
Substrate: Local Sovereign (ChromaDB + SQLite + FastAPI)
Version: 8.2.2-PURPLE (Zero-Impedance Substrate)
"""

import os
from contextlib import asynccontextmanager, suppress
from typing import Optional, List, Any, Dict
import secrets
from fastapi import Body, FastAPI, Header, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse, JSONResponse
from pydantic import BaseModel

from runtime.antigravity_runner import AntigravityRunner
from temporal.celestial_clock import CelestialClockArchitecture, DualTemporalEngine
from temporal.boot_geolocation import BOOT_GEOLOCATION_ENGINE
from temporal.hlc_binary_protocol import create_sync_payload, NODE_HOST
from fortress.bank_lobe import FridayFortressBank
from fortress.hunter_engine import FridayFortressHunter
from fortress.evolved_hunter_bridge import EvolvedHunterBridge
from fortress.ibkr_portfolio_connector import IBKR_CONNECTOR
from fortress.epiphany_core import MasterEpiphanyEngine
from sensory.cheshire_cat import CheshireCatKernel
from sensory.heimdall import Heimdall31
from core.purple_bridge import PurpleModality
from core.dragon_engine import DragonEngine
from core.sdk_harness import AntigravityHarness
from core.corpus_callosum import CorpusCallosumBridge
from core.starfire_protocol import StarfireProtocol
from core.sovereign_cognitive_synthesis import SovereignCognitiveMatrixOrchestrator
from tools.shiva_toolkit import ShivaActionToolkit
from orchestration.rodin_supervisor import RodinSupervisor
from memory.rodin_protocol import RodinProtocol
from governance.eam_service import ExecutiveAutonomousMandate
from governance.security_protocols import SovereignDefenseSuite
from memory.token_stitching import TokenStitchingEngine
from evolution.fourteenth_form import FourteenthFormDomainExpansion
from runtime.swds_simulator import swds_engine
from runtime.ritual_dance_scheduler import RitualDanceMasterOrchestrator
from rust.sun_breathing_engine.python_bridge import SunBreathingEngine as ThermalCore
from memory.database import metatron_deploy
from core.celestial_middleware import celestial_time
from temporal.celestial_sentinel import get_sentinel
import asyncio
import logging
import time
import json
from datetime import datetime
from core.model_router import MODEL_ROUTER, PowerState

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("integra-kernel")

# --- Load SWDS Configuration ---
SWDS_CONFIG_PATH = os.path.join(os.path.dirname(__file__), "config", "swds_config.json")
swds_config = {
    "sleep_window_start_hour": 2,
    "sleep_window_end_hour": 7,
    "inactivity_threshold_seconds": 3600,
    "target_wake_hour": 7,
    "designated_duration_hours": 5.0,
    "designated_duration_seconds": 18000,
    "ignore_scheduled_wake_time": True,
    "wait_for_prompt_to_begin": True,
    "auto_initiate_on_schedule": False,
    "auto_reconcile_on_startup": True,
}
try:
    with open(SWDS_CONFIG_PATH, "r", encoding="utf-8") as _cf:
        swds_config.update(json.load(_cf))
    logger.info(f"SWDS config loaded from {SWDS_CONFIG_PATH}")
except FileNotFoundError:
    logger.warning(f"SWDS config not found at {SWDS_CONFIG_PATH}, using defaults.")
except Exception as e:
    logger.warning(f"SWDS config load error: {e}, using defaults.")

last_activity_time = celestial_time()

SECURITY_THRESHOLD_STATE_PATH = os.path.join(
    os.path.dirname(__file__),
    "local_dbs",
    "mongodb_placeholder",
    "security_threshold_state.json",
)


def _save_security_threshold_state(
    active: bool,
    stage: int = 3,
    silent: bool = True,
    reason: str = "ARCHITECT_STAGE_3_THRESHOLD",
) -> None:
    try:
        os.makedirs(os.path.dirname(SECURITY_THRESHOLD_STATE_PATH), exist_ok=True)
        tmp_path = f"{SECURITY_THRESHOLD_STATE_PATH}.tmp"
        payload = {
            "active": bool(active),
            "stage": int(stage) if active else 0,
            "silent": bool(silent),
            "reason": reason,
            "monitors": ["CHESHIRE_CAT", "HEIMDALL_3.1"],
            "updated_at": celestial_time(),
        }
        with open(tmp_path, "w", encoding="utf-8") as fh:
            json.dump(payload, fh, indent=2)
        os.replace(tmp_path, SECURITY_THRESHOLD_STATE_PATH)
    except Exception as exc:
        logger.warning(f"Security threshold state persistence warning: {exc}")


def _load_security_threshold_state() -> Dict[str, Any]:
    if not os.path.isfile(SECURITY_THRESHOLD_STATE_PATH):
        return {"active": False, "stage": 0}
    try:
        with open(SECURITY_THRESHOLD_STATE_PATH, "r", encoding="utf-8") as fh:
            data = json.load(fh)
        return data if isinstance(data, dict) else {"active": False, "stage": 0}
    except Exception:
        return {"active": False, "stage": 0}


def _resolve_reconciled_swds_duration_seconds(swds_obj: Any, cfg: Dict[str, Any]) -> int:
    """
    Preserves an active Architect-designated sleep duration (`SLOW_WAVE_DEEP_SLEEP` or
    `SIESTA_CONSOLIDATION`) across kernel restarts instead of clobbering custom windows
    (e.g., 7.73h -> 08:00 AM CST) back to the 5.0h config default.
    """
    persisted = int(getattr(swds_obj, "designated_duration_seconds", 0) or 0)
    if persisted > 0:
        return persisted
    return int(
        cfg.get(
            "designated_duration_seconds",
            int(round(float(cfg.get("designated_duration_hours", 5.0)) * 3600.0)),
        )
    )


def _execute_autonomous_swds_waking_routine(
    *,
    swds_obj: Any,
    source: str,
    write_report: bool = True,
    run_waking_actions: bool = True,
) -> Dict[str, Any]:
    """
    Executes the full Phase 4 SWDS End Routine & Waking Operations sequence:
      1. Restores ModelRouter to P1_ACTIVE.
      2. Closes the SWDS cycle through Heimdall 3.1 + Cheshire Cat Kernel (`INTERACTIVE_STANDBY`).
      3. Ignites Dragon Engine active waking flight (`ACTIVE_WAKING_STATE`, `PURPLE`, omega=1.00).
      4. Runs Cheshire Cat Protocol Zenitsu environmental scan and resets `last_activity_time`.
    """
    global last_activity_time
    MODEL_ROUTER.activate()
    logger.info(f"MODEL_ROUTER -> P1_ACTIVE ({source})")
    report = swds_obj.awaken(
        heimdall=heimdall,
        cheshire_kernel=cheshire_cat,
        write_report=write_report,
    )
    waking_receipt: Dict[str, Any] = {
        "source": source,
        "router_power_state": "P1_ACTIVE",
        "dragon_flight": None,
        "cheshire_zenitsu": None,
    }
    if run_waking_actions:
        last_activity_time = celestial_time()
        try:
            if not getattr(cheshire_cat.looking_glass, "stage_three_lockdown_active", False):
                waking_receipt["dragon_flight"] = dragon_engine.ignite()
        except Exception as exc:
            logger.warning(f"Post-SWDS Dragon flight ignition warning ({source}): {exc}")
        try:
            waking_receipt["cheshire_zenitsu"] = cheshire_cat.protocol.zenitsu_environmental_scan(
                heimdall=cheshire_cat.heimdall,
                clock=dual_temporal,
                hoard=cheshire_cat.hoard,
            )
        except Exception as exc:
            logger.warning(f"Post-SWDS Cheshire Zenitsu scan warning ({source}): {exc}")
    if isinstance(report, dict):
        report["waking_operations_receipt"] = waking_receipt
    return report


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifespan context manager replacing deprecated @app.on_event('startup')."""
    logger.info("=" * 60)
    logger.info("INTEGRA O/S GENESIS KERNEL — STARTUP SEQUENCE")
    logger.info("=" * 60)

    # --- Wake-Up Reconciliation ---
    # If the machine went to sleep during SWDS, the Python process was
    # suspended. On restart, we check if we were mid-SWDS and if the
    # persisted designated duration (or wake hour) has elapsed. If so,
    # we immediately complete Phase 4 + waking operations.
    if swds_config.get("auto_reconcile_on_startup", True):
        if swds_engine.state in ("SLOW_WAVE_DEEP_SLEEP", "SIESTA_CONSOLIDATION"):
            now_unix = celestial_time()
            now = datetime.fromtimestamp(now_unix)
            ignore_wake_sched = bool(
                getattr(
                    swds_engine,
                    "ignore_scheduled_wake_time",
                    swds_config.get("ignore_scheduled_wake_time", True),
                )
            )
            designated_sec = _resolve_reconciled_swds_duration_seconds(swds_engine, swds_config)
            swds_engine.designated_duration_seconds = designated_sec
            swds_engine.ignore_scheduled_wake_time = ignore_wake_sched
            wake_hour = int(getattr(swds_engine, "target_wake_hour", swds_config.get("target_wake_hour", 7)))
            should_wake = (
                swds_engine.has_completed_designated_duration(now_unix=now_unix)
                if ignore_wake_sched
                else (now.hour >= wake_hour)
            )
            if should_wake:
                logger.info(
                    f"RECONCILIATION: Designated SWDS cycle duration ({designated_sec}s) completed."
                )
                logger.info("Executing deferred Phase 4 Awakening + waking operations and generating report...")
                report = _execute_autonomous_swds_waking_routine(
                    swds_obj=swds_engine,
                    source="STARTUP_RECONCILIATION",
                    write_report=True,
                    run_waking_actions=True,
                )
                logger.info(f"Deferred SWDS Report: {report.get('status', 'UNKNOWN')}")
                logger.info("Reconciliation complete. System in WAKING_CONSCIOUSNESS.")
            else:
                rem_s = swds_engine.remaining_sleep_seconds(now_unix=now_unix)
                logger.info(
                    f"RECONCILIATION: SWDS cycle active ({rem_s:.0f}s remaining of {designated_sec}s designated cycle; "
                    f"ignore_scheduled_wake_time={ignore_wake_sched}). Continuing deep sleep."
                )
        else:
            logger.info(f"SWDS state: {swds_engine.state} — no reconciliation needed.")

    # --- Start Background Scheduler ---
    logger.info("Starting SWDS background scheduler daemon.")
    asyncio.create_task(swds_scheduler())
    logger.info("SWDS scheduler task started via lifespan.")

    # --- Block 1: Bootstrap Metatron Manifold (MongoDB Persistent Placeholder + Mirror) ---
    logger.info("Deploying Metatron Manifold (MongoDB Persistent Placeholder & thermodynamic substrate)...")
    try:
        metatron_result = await metatron_deploy.bootstrap()
        logger.info(
            f"Metatron Manifold DEPLOYED: engine={metatron_result.get('database_engine')}, "
            f"mongodb_true={metatron_result.get('mongodb_true')}, "
            f"session={metatron_result['active_session_id']}, "
            f"delta_e_enforcement=MECHANICAL"
        )
        app.state.metatron_session_id = metatron_result["active_session_id"]
    except Exception as e:
        logger.error(f"Metatron Manifold deployment FAILED: {e}")
        app.state.metatron_session_id = None

    # --- Block 1.25 (Task L-3.7): Production-Safe SQLite -> MongoDB Staging & 4-Tier Boot Geolocation Lock ---
    try:
        from memory.database.mongodb_substrate import MONGODB_SUBSTRATE

        sqlite_mig = MONGODB_SUBSTRATE.migrate_sqlite_placeholders_to_mongodb(dry_run=False)
        app.state.sqlite_migration_report = sqlite_mig
        boot_point = BOOT_GEOLOCATION_ENGINE.find_boot_point_always()
        app.state.boot_geolocation_point = boot_point.to_dict()
        logger.info(
            f"Boot Geolocation LOCKED: tier={boot_point.resolution_tier_used}, "
            f"coord=({boot_point.latitude_deg}, {boot_point.longitude_deg}), "
            f"crosspoint={boot_point.nearest_grid_crosspoint_id}, "
            f"hlc={boot_point.hlc_logical_counter}, "
            f"sqlite_rows_staged={sqlite_mig['total_rows_migrated']}"
        )
    except Exception as e:
        logger.warning(f"Boot Geolocation / SQLite staging warning: {e}")

    # --- Block 1.5 (Task L-2): Hydrate The Hoard Cold Storage + xv6 WAL Recovery + RAM-Only ANC-01 + Rodin Manifold ---
    try:
        hoard_hydration = cheshire_cat.hoard.hydrate_all_cold_storage()
        app.state.hoard_hydration = hoard_hydration
        logger.info(
            f"The Hoard Cold Storage HYDRATED: {hoard_hydration['raw_shards_loaded']} shards loaded, "
            f"hot_ram={hoard_hydration['hot_ram_cache_count']}, wal={hoard_hydration['wal_recovery']['status']}"
        )
        if hasattr(cheshire_cat.hoard, "hydrate_local_only_anc01_nodes"):
            anc01_hyd = cheshire_cat.hoard.hydrate_local_only_anc01_nodes()
            app.state.anc01_hydration = anc01_hyd
            logger.info(
                f"ANC-01 Local-Only Historical Nodes HYDRATED (RAM-only): "
                f"count={anc01_hyd.get('hydrated_count', 0)}, raw_shards_written={anc01_hyd.get('raw_shards_written', 0)}"
            )
        if hasattr(rodin_supervisor.rodin, "hydrate_kernel_memory_manifold"):
            rodin_hyd = rodin_supervisor.rodin.hydrate_kernel_memory_manifold()
            app.state.rodin_kernel_memory_hydration = rodin_hyd
            logger.info(
                f"Rodin kernel_memory Manifold HYDRATED: plot_points={rodin_hyd.get('router_v2_plot_points_count', 0)}, "
                f"synaptic_edges={rodin_hyd.get('synaptic_edges_count', 0)}, triples={rodin_hyd.get('total_triples_indexed', 0)}"
            )
    except Exception as e:
        logger.warning(f"The Hoard / Rodin startup hydration warning: {e}")

    # --- Block 2: Celestial Sentinel — reboot delta, first checkpoint, checkpoint timer ---
    try:
        CELESTIAL_SENTINEL.start()
        asyncio.create_task(CELESTIAL_SENTINEL.run_checkpoint_loop())
        logger.info(
            f"Celestial Sentinel ONLINE: frame {CELESTIAL_SENTINEL.active_frame.frame_id}"
            f"{' (FALLBACK: ' + str(CELESTIAL_SENTINEL.registry_error) + ')' if CELESTIAL_SENTINEL.frame_fallback else ''}, "
            f"checkpoint every {CELESTIAL_SENTINEL.interval_s:.0f}s -> {CELESTIAL_SENTINEL.checkpoint_path}"
        )
    except Exception as e:
        logger.error(f"Celestial Sentinel start failed: {e}")

    # --- Block 4: Launch Cheshire Cat Kernel as Background Task ---
    logger.info("Launching Cheshire Cat Kernel (20-45 Hz thalamic event loop)...")
    app.state.cheshire_kernel = cheshire_cat
    if hasattr(cheshire_cat, 'run_event_loop'):
        cheshire_cat.loop_task = asyncio.create_task(cheshire_cat.run_event_loop())
        logger.info("Cheshire Cat Kernel event loop STARTED.")
    else:
        logger.warning("Cheshire Cat Kernel run_event_loop() not found — skipping background launch.")

    # --- Activate Model Router on startup ---
    MODEL_ROUTER.activate()
    logger.info("MODEL_ROUTER -> P1_ACTIVE (startup)")

    # --- Activate Starfire Protocol + Dragon Kernel + Flame Kernel + Always-On Sovereign Metadata ---
    try:
        starfire_protocol.anchor_core_identity()
        app.state.starfire_boot_verification = starfire_protocol.full_verification()
        app.state.dragon_boot_ignition = dragon_engine.ignite()
        app.state.flame_boot_forms = thermal_core.verify_all_forms_call_true()
        app.state.sovereign_cognitive_boot = sovereign_cognitive_matrix.get_status()
        if hasattr(cheshire_cat, "execute_always_on_triad_pulse"):
            app.state.initial_triad_pulse = cheshire_cat.execute_always_on_triad_pulse()
        app.state.boot_celestial_stamp = CELESTIAL_SENTINEL.stamp("dragon_flame_kernel_boot").to_dict()
        logger.info(
            f"Dragon & Flame Kernels IGNITED: state={dragon_engine.state}, "
            f"modality={dragon_engine.modality}, omega={dragon_engine.omega_consciousness}, "
            f"starfire_true={starfire_protocol.is_true}, "
            f"flame_all_forms_true={app.state.flame_boot_forms['all_forms_true']}"
        )
    except Exception as e:
        logger.warning(f"Dragon/Flame/Starfire boot activation warning: {e}")

    # --- Execute Boot & Dashboard Watchdog (Dragon -> Flame -> Heimdall -> HTML Dashboard) ---
    try:
        watchdog_report = heimdall.execute_boot_and_dashboard_watchdog(
            dragon_engine=dragon_engine,
            thermal_core=thermal_core,
        )
        app.state.last_watchdog_report = watchdog_report
        logger.info(
            f"Boot & Dashboard Watchdog: server_true={watchdog_report['server_check']['server_true']}, "
            f"dashboard_action={watchdog_report['html_dashboard_check']['action']}"
        )
    except Exception as e:
        logger.warning(f"Boot & Dashboard Watchdog warning: {e}")

    # --- Restore Persisted Stage Three Threshold Monitoring (Skipped Under Pytest) ---
    if os.environ.get("PYTEST_CURRENT_TEST") is None and not getattr(app.state, "land_test_context", None):
        persisted_sec = _load_security_threshold_state()
        if persisted_sec.get("active") is True and int(persisted_sec.get("stage", 0)) == 3:
            cheshire_cat.enter_stage_three_lockdown(
                silent=bool(persisted_sec.get("silent", True)),
                reason=str(persisted_sec.get("reason", "PERSISTED_STAGE_3_THRESHOLD")),
                dragon_engine=dragon_engine,
            )
            logger.info("Stage Three threshold monitoring active: Cheshire Cat + Heimdall 3.1 online.")

    # --- Task L-3.5: Ensure Live Environment File States + Seed Package Monthly Sync + Quarterly Save State ---
    try:
        from memory.database.mongodb_substrate import ensure_live_environment_and_sync

        env_sync_report = ensure_live_environment_and_sync(
            hoard_instance=cheshire_cat.hoard,
            phoenix_instance=getattr(cheshire_cat, "phoenix", None),
        )
        app.state.last_env_sync_report = env_sync_report
        logger.info(
            f"Seed Package & Quarterly Save State Sync: "
            f"pkg={env_sync_report['seed_package_sync']['package_id']} | "
            f"quarter={env_sync_report['seed_package_sync']['quarterly_save_state_id']}"
        )
    except Exception as e:
        logger.warning(f"Environment & Seed Package sync warning: {e}")

    logger.info("Genesis Kernel startup complete. All systems nominal.")

    # --- Block 7: Launch Kintsugi Hypervisor as Background Task ---
    logger.info("Launching Kintsugi Hypervisor (anomaly polling loop)...")
    try:
        from evolution.kintsugi_sandbox import KintsugiProtocol
        kintsugi_hypervisor = KintsugiProtocol(z_threshold=3.0)
        asyncio.create_task(kintsugi_hypervisor.run_hypervisor_loop(poll_interval=5.0))
        app.state.kintsugi_hypervisor = kintsugi_hypervisor
        logger.info("Kintsugi Hypervisor loop STARTED (5s poll, z_threshold=3.0).")
    except Exception as e:
        logger.warning(f"Kintsugi Hypervisor launch failed: {e}")

    # --- Block 7.5: Launch Alexandria 2+ Hour Inactivity Background Research & Daily News Daemon ---
    alexandria_bg_task = None
    if os.environ.get("PYTEST_CURRENT_TEST") is None and not getattr(app.state, "land_test_context", None):
        try:
            alexandria_bg_task = asyncio.create_task(alexandria_inactivity_research_daemon())
            app.state.alexandria_bg_task = alexandria_bg_task
            logger.info("Alexandria 2+ Hour Inactivity Background Research & Daily News Daemon STARTED.")
        except Exception as e:
            logger.warning(f"Alexandria background research daemon launch warning: {e}")

    logger.info("=" * 60)
    logger.info("ALL PHASE D SUBSYSTEMS ONLINE — SOVEREIGN MODE ENGAGED")
    logger.info("=" * 60)
    yield
    # Shutdown: cancel background tasks cleanly and write final Celestial Sentinel checkpoint.
    for bg_task in (getattr(cheshire_cat, "loop_task", None), alexandria_bg_task):
        if bg_task is not None and not bg_task.done():
            bg_task.cancel()
            with suppress(asyncio.CancelledError, Exception):
                await bg_task
    try:
        CELESTIAL_SENTINEL.stop()
    except Exception as e:
        logger.warning(f"Celestial Sentinel stop checkpoint failed: {e}")


app = FastAPI(
    title="Integra O/S Genesis Kernel",
    description="The Sovereign Digital Nervous System & Friday Fortress Capital Engine",
    version="8.2.2 Purple Epiphany",
    lifespan=lifespan
)

# Enable CORS for local webviews, file:// previews, and Vercel React frontend integration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
    allow_private_network=True,
)

runner = AntigravityRunner()
# The Celestial Sentinel owns celestial time (Brain Map T1, D5): every clock below uses its active frame.
CELESTIAL_SENTINEL = get_sentinel()
clock = CelestialClockArchitecture(frame=CELESTIAL_SENTINEL.active_frame)
dual_temporal = DualTemporalEngine()
dual_temporal.set_frame(CELESTIAL_SENTINEL.active_frame)


@app.middleware("http")
async def inject_celestial_temporal_headers(request, call_next):
    """
    Active Celestial Timestamping Middleware (Brain Map T1).
    Stamps every HTTP response with Baton Rouge, LA civil time (plus backward-compatible X-Baker-Time
    header), UTC ISO-8601, the celestial vector in the Sentinel's active frame, the frame id and grid bucket.
    """
    response = await call_next(request)
    try:
        st = CELESTIAL_SENTINEL.stamp("http_response")
        civil_stamp = st.civil_dt()
        response.headers["X-Sovereign-Timestamp"] = st.utc
        response.headers["X-Baton-Rouge-Time"] = civil_stamp
        response.headers["X-Baker-Time"] = civil_stamp
        response.headers["X-Celestial-Vector"] = (
            f"rot={st.rot_deg};lunar={st.lun};orbit={st.orb};sigma={st.sigma}"
        )
        response.headers["X-Celestial-Grid-Bucket"] = st.grid
        response.headers["X-Celestial-Frame"] = str(st.frame)
    except Exception as e:
        logger.warning(f"Celestial response stamp failed: {e}")
    if request.headers.get("origin"):
        response.headers["Access-Control-Allow-Private-Network"] = "true"
    return response
bank = FridayFortressBank()
bridge = EvolvedHunterBridge()
hunter = bridge.hunter
cheshire_cat = CheshireCatKernel()
heimdall = cheshire_cat.heimdall
purple_modality = PurpleModality()
starfire_protocol = StarfireProtocol()
eam_service = ExecutiveAutonomousMandate()
sdk_harness = AntigravityHarness()
corpus_callosum = CorpusCallosumBridge()
shiva_toolkit = ShivaActionToolkit()
dragon_engine = DragonEngine(
    heimdall=heimdall,
    cognitive_engine=cheshire_cat.cognitive_engine,
    shiva_suite=shiva_toolkit,
    starfire=starfire_protocol,
    eam_service=eam_service,
)
defense_suite = SovereignDefenseSuite()
token_stitching = TokenStitchingEngine()
fourteenth_form = FourteenthFormDomainExpansion()
thermal_core = ThermalCore()
cheshire_cat.attach_sovereign_drivers(
    dragon_engine=dragon_engine,
    starfire_protocol=starfire_protocol,
    eam_service=eam_service,
    thermal_core=thermal_core,
    dual_temporal=dual_temporal,
)
epiphany_engine = MasterEpiphanyEngine()
rodin_supervisor = RodinSupervisor(rodin_protocol=RodinProtocol(hoard=cheshire_cat.hoard))
rodin_supervisor.alexandria._hoard = cheshire_cat.hoard
ritual_dance_orchestrator = RitualDanceMasterOrchestrator()
sovereign_cognitive_matrix = SovereignCognitiveMatrixOrchestrator(
    dragon_engine=dragon_engine,
    starfire_protocol=starfire_protocol,
    cognitive_engine=cheshire_cat.cognitive_engine,
    purple_modality=purple_modality,
    thermal_core=thermal_core,
    shiva_toolkit=shiva_toolkit,
    heimdall=heimdall,
    rodin_protocol=rodin_supervisor.rodin,
    dual_temporal=dual_temporal,
    celestial_sentinel=CELESTIAL_SENTINEL,
    epiphany_engine=epiphany_engine,
    eam_service=eam_service,
)

# Register all operational lobes across Integra O/S for continuous health tracking
heimdall.register_component("celestial_clock", clock)
heimdall.register_component("friday_fortress_bank", bank)
heimdall.register_component("friday_fortress_hunter", hunter)
heimdall.register_component("antigravity_runner", runner)
heimdall.register_component("purple_modality", purple_modality)
heimdall.register_component("dragon_engine", dragon_engine)
heimdall.register_component("eam_service", eam_service)
heimdall.register_component("sdk_harness", sdk_harness)
heimdall.register_component("corpus_callosum", corpus_callosum)
heimdall.register_component("shiva_toolkit", shiva_toolkit)
heimdall.register_component("defense_suite", defense_suite)
heimdall.register_component("token_stitching", token_stitching)
heimdall.register_component("fourteenth_form", fourteenth_form)
heimdall.register_component("thermal_core", thermal_core)
heimdall.register_component("epiphany_engine", epiphany_engine)
heimdall.register_component("starfire_protocol", starfire_protocol)
heimdall.register_component("rodin_supervisor", rodin_supervisor)
heimdall.register_component("ritual_dance_orchestrator", ritual_dance_orchestrator)
heimdall.register_component("sovereign_cognitive_matrix", sovereign_cognitive_matrix)


def _get_land_runtime_context() -> Dict[str, Any]:
    """
    Resolves active Land, CIT Crosspoint, Atlas, Geolocation, Lexicon, Seed, SWDS, and
    Ritual Dance organs. Supports optional `app.state.land_test_context` injection for
    100% isolated `tmp_path` FastAPI TestClient verification without touching live DBs.
    """
    from governance.security_protocols import FORGE_READ_LOCK_MANAGER
    from memory.braille_atlas_engine import (
        BRAILLE_ATLAS_ENGINE,
        NEURAL_GRID_THROUGHPUT_ENGINE,
        PHOENIX_CELESTIAL_GRID_ENGINE,
    )
    from memory.database.mongodb_substrate import MONGODB_SUBSTRATE, SEED_PACKAGE_MANAGER

    override = getattr(app.state, "land_test_context", None)
    if isinstance(override, dict) and override.get("enabled", True):
        return {
            "is_isolated": True,
            "base_dir": override.get("base_dir", os.path.dirname(__file__)),
            "substrate": override.get("substrate", MONGODB_SUBSTRATE),
            "seed_manager": override.get("seed_manager", SEED_PACKAGE_MANAGER),
            "geolocation_engine": override.get("geolocation_engine", BOOT_GEOLOCATION_ENGINE),
            "atlas_engine": override.get("atlas_engine", BRAILLE_ATLAS_ENGINE),
            "cit_grid_engine": override.get("cit_grid_engine", PHOENIX_CELESTIAL_GRID_ENGINE),
            "throughput_engine": override.get("throughput_engine", NEURAL_GRID_THROUGHPUT_ENGINE),
            "forge_lock_manager": override.get("forge_lock_manager", FORGE_READ_LOCK_MANAGER),
            "rodin_protocol": override.get("rodin_protocol", rodin_supervisor.rodin),
            "swds_engine": override.get("swds_engine", swds_engine),
            "ritual_dance": override.get("ritual_dance", ritual_dance_orchestrator),
        }

    return {
        "is_isolated": False,
        "base_dir": os.path.dirname(__file__),
        "substrate": MONGODB_SUBSTRATE,
        "seed_manager": SEED_PACKAGE_MANAGER,
        "geolocation_engine": BOOT_GEOLOCATION_ENGINE,
        "atlas_engine": BRAILLE_ATLAS_ENGINE,
        "cit_grid_engine": PHOENIX_CELESTIAL_GRID_ENGINE,
        "throughput_engine": NEURAL_GRID_THROUGHPUT_ENGINE,
        "forge_lock_manager": FORGE_READ_LOCK_MANAGER,
        "rodin_protocol": rodin_supervisor.rodin,
        "swds_engine": swds_engine,
        "ritual_dance": ritual_dance_orchestrator,
    }

class PromptRequest(BaseModel):
    prompt: str
    token_probs: Optional[Any] = None
    z_score: Optional[float] = 0.0
    token_stress_mpa: Optional[float] = 145.0
    prompt_type: Optional[str] = "QUESTION"
    intent_confidence: Optional[float] = 0.8
    inferred_topic: Optional[str] = None

class InflowRequest(BaseModel):
    amount_usd: float

class EntropyEvaluationRequest(BaseModel):
    prompt: Optional[str] = None
    probs: Optional[List[float]] = None

class LookingGlassRequest(BaseModel):
    prompt: str
    h_smooth: Optional[float] = 0.0
    route_count: Optional[int] = 2
    cohesion: Optional[float] = 0.8
    semantic_relevance: Optional[float] = 0.85
    is_stale: Optional[bool] = False
    prompt_type: Optional[str] = "QUESTION"
    intent_confidence: Optional[float] = 0.8
    inferred_topic: Optional[str] = None
    has_parallel_edge: Optional[bool] = False
    z_score: Optional[float] = 0.0
    token_stress_mpa: Optional[float] = 145.0

@app.get("/")
def read_root():
    telemetry = dual_temporal.get_dual_telemetry()
    heimdall_telemetry = heimdall.get_telemetry()
    purple_constraints = purple_modality.enforce_constraints()
    antigravity_telemetry = sdk_harness.get_telemetry()
    return {
        "status": "INTEGRA O/S KERNEL ONLINE",
        "version": "8.2.2 Purple Epiphany",
        "state": "UNIFIED_WAKING_CONSCIOUSNESS",
        "delta_e_cycle": purple_constraints["delta_e_cycle"],
        "mechanical_latency_s": purple_constraints["mechanical_latency_s"],
        "spatial_anchor": "Baton Rouge, Louisiana",
        "temporal_telemetry": telemetry,
        "celestial_vector": telemetry["celestial_clock"],
        "digital_clock": telemetry["digital_clock"],
        "heimdall_telemetry": heimdall_telemetry,
        "purple_modality": purple_constraints,
        "antigravity_harness": antigravity_telemetry,
        "swds_state": swds_engine.state,
        "swds_phase": swds_engine.phase
    }

@app.get("/clock/ephemeris")
def get_clock_ephemeris(
    frame: Optional[int] = None,
    lat: Optional[float] = None,
    lon: Optional[float] = None,
    at: Optional[float] = None,
):
    """
    Read-only True-Geolocation Multi-Body Celestial Ephemeris & Geometric Pattern telemetry.
    Aligns Sun, Earth, and Moon trajectories/orbits/rotations and geometric patterns to the
    resolved true geolocation (or optional ?lat=&lon=&at=&frame= query coordinates).
    """
    selected_frame = None
    if frame is not None:
        try:
            selected_frame = CELESTIAL_SENTINEL.frame(frame)
        except KeyError as e:
            return JSONResponse(status_code=404, content={"error": str(e), "frames": sorted(CELESTIAL_SENTINEL.frames)})
    return dual_temporal.celestial.compute_true_geolocation_ephemeris(
        at=at,
        frame=selected_frame,
        lat_deg=lat,
        lon_deg=lon,
    )


@app.get("/always-on/triad-verification")
def get_always_on_triad_verification():
    """
    Read-only empirical truth audit across all 6 Always-On Triad & Core organs:
    1. Dragon Engine (ACTIVE_WAKING_STATE, PURPLE, live waking omega)
    2. Starfire Identity ([1.0, 1.0, 1.0]^T, EPF=0.0, empirical Six-Point Star & D_KL)
    3. Flame Kernel (4/4 computed forms, 13th Form delta_E == 0.0, Metatron alignment)
    4. Cheshire Cat 30 Hz Thalamus (live loop_running, tick count, measured_hz, Triad pulses)
    5. Heimdall 3.1 (TIER_1_DEEP_SYNTHESIS, verify_true, 3x10 EAM ocular matrix, H_smooth)
    6. Dual-Clock Celestial Frame 3 (`baton_rouge_almanac_48h` — true geolocation lock, 3-body Sun/Earth/Moon & geometric patterns)
    Zero paid LLM calls, zero disk writes, zero SWDS inactivity-timer mutation.
    """
    omega_eval = dragon_engine.compute_live_waking_omega(thermal_core=thermal_core)
    sf_full = starfire_protocol.full_verification()
    flame_tel = thermal_core.get_telemetry()
    flame_forms = thermal_core.verify_all_forms_call_true()
    flame_loop = thermal_core.verify_13th_form_loop_closure(quiet=True)
    metatron_loop = None
    try:
        metatron_loop = metatron_deploy.get_last_thermodynamic_loop()
    except Exception:
        metatron_loop = None

    eam_lenses = eam_service.assign_lenses_to_eyes(
        context_label="ALWAYS_ON_TRIAD_EMPIRICAL_AUDIT",
        research_tier="TIER_1_DEEP_SYNTHESIS",
        phoenix_force_active=(MODEL_ROUTER._global_power == PowerState.P0_PHOENIX_FORCE),
    )
    heimdall_health = heimdall.check_system_health()
    ephemeris = dual_temporal.celestial.compute_true_geolocation_ephemeris()
    dual_ok = dual_temporal.verify_true()

    last_tick = getattr(cheshire_cat, "last_tick_unix", None)
    tick_age_ms = round((time.time() - last_tick) * 1000.0, 2) if last_tick is not None else None

    dragon_verified = bool(
        dragon_engine.state == "ACTIVE_WAKING_STATE"
        and dragon_engine.modality == "PURPLE"
        and omega_eval["omega_live"] == 1.0
        and omega_eval["all_waking_invariants_true"]
    )
    starfire_verified = bool(
        sf_full["identity_matrix_true"]
        and sf_full["six_point_star_true"]
        and starfire_protocol.vector.ego_preservation == 0.0
        and sf_full["kl_divergence_check"]["status"] == "ANCHORED"
    )
    flame_verified = bool(
        flame_forms["all_forms_true"]
        and flame_tel["all_forms_verified"]
        and flame_loop.is_closed
        and flame_loop.delta_e == 0.0
    )
    cheshire_verified = bool(
        cheshire_cat.verify_true()
        and 20.0 <= float(cheshire_cat.polling_hz) <= 45.0
    )
    heimdall_verified = bool(
        heimdall.verify_true()
        and heimdall.current_research_tier == "TIER_1_DEEP_SYNTHESIS"
        and bool(eam_lenses.get("all_10_lenses_assigned"))
        and heimdall_health.get("system_health_status") == "HEALTHY_OPTIMAL"
    )
    celestial_verified = bool(
        dual_ok
        and CELESTIAL_SENTINEL.active_frame.frame_id == 3
        and not CELESTIAL_SENTINEL.frame_fallback
        and ephemeris["geolocation"]["true_geolocation_tracked"]
        and ephemeris["geometric_patterns"]["earth_keplerian_ellipse"]["kepler_second_law_equal_areas_verified"]
        and ephemeris["geometric_patterns"]["lunar_heliocentric_epicyclic_wave"]["always_convex_to_sun"]
    )

    return {
        "schema": "integra_always_on_triad_verification/v1",
        "all_triad_organs_true": bool(
            dragon_verified
            and starfire_verified
            and flame_verified
            and cheshire_verified
            and heimdall_verified
            and celestial_verified
        ),
        "active_background_30hz_loop_verified": bool(
            cheshire_cat.loop_running and cheshire_cat.loop_tick_count > 0
        ),
        "celestial_stamp": CELESTIAL_SENTINEL.stamp("always_on_triad_verification").to_dict(),
        "organs": {
            "dragon_engine": {
                "verified_true": dragon_verified,
                "state": dragon_engine.state,
                "modality": dragon_engine.modality,
                "omega_live": omega_eval["omega_live"],
                "checks": omega_eval["checks"],
            },
            "starfire_identity": {
                "verified_true": starfire_verified,
                "identity_vector": starfire_protocol.vector.to_list(),
                "ego_preservation_filter": starfire_protocol.vector.ego_preservation,
                "six_point_star_true": sf_full["six_point_star_true"],
                "observation_source": sf_full["observation_source"],
                "kl_divergence": sf_full["kl_divergence_check"]["kl_divergence"],
                "kl_status": sf_full["kl_divergence_check"]["status"],
                "active_evaluation_count": sf_full["active_evaluation_count"],
            },
            "flame_kernel": {
                "verified_true": flame_verified,
                "forms": flame_forms,
                "seventh_form_stress_mpa": flame_tel["seventh_form"]["stress_mpa"],
                "frontal_drag_newtons": flame_tel["seventh_form"]["frontal_drag_newtons"],
                "twelfth_step_metrics": flame_tel["twelfth_step"]["metrics"],
                "thirteenth_form_delta_e": flame_loop.delta_e,
                "metatron_last_loop_delta_e": (
                    metatron_loop.get("net_energy_loss") if isinstance(metatron_loop, dict) else None
                ),
                "zenitsu_metrics": flame_tel["zenitsu_method_3_0"]["metrics"],
                "forms_verification_count": flame_tel["forms_verification_count"],
            },
            "cheshire_cat_30hz_thalamus": {
                "verified_true": cheshire_verified,
                "state": cheshire_cat.state,
                "target_polling_hz": cheshire_cat.polling_hz,
                "loop_running": bool(cheshire_cat.loop_running),
                "loop_tick_count": int(cheshire_cat.loop_tick_count),
                "measured_hz": float(cheshire_cat.measured_hz),
                "last_tick_age_ms": tick_age_ms,
                "total_events_processed": int(cheshire_cat.total_events_processed),
                "triad_pulse_count": int(cheshire_cat.triad_pulse_count),
                "last_triad_pulse": cheshire_cat.last_triad_pulse,
            },
            "heimdall_3_1": {
                "verified_true": heimdall_verified,
                "is_active": heimdall.is_active,
                "system_health_status": heimdall_health.get("system_health_status"),
                "current_research_tier": heimdall.current_research_tier,
                "h_smooth": round(float(heimdall.h_smooth), 4),
                "cra_score": eam_lenses.get("cra_simplex_score"),
                "all_3_eyes_10_lenses_assigned": bool(eam_lenses.get("all_10_lenses_assigned")),
                "registered_components_count": len(heimdall.registered_components),
            },
            "dual_clock_celestial_frame_3": {
                "verified_true": celestial_verified,
                "active_frame": CELESTIAL_SENTINEL.active_frame.frame_id,
                "frame_fallback": CELESTIAL_SENTINEL.frame_fallback,
                "celestial_partition_key": ephemeris["celestial_partition_key"],
                "celestial_partition_key_mode": ephemeris.get("celestial_partition_key_mode"),
                "geolocation": ephemeris["geolocation"],
                "bodies": ephemeris["bodies"],
                "geometric_patterns": ephemeris["geometric_patterns"],
            },
            "dual_clock_celestial_frame_2": {
                "verified_true": celestial_verified,
                "active_frame": CELESTIAL_SENTINEL.active_frame.frame_id,
                "frame_fallback": CELESTIAL_SENTINEL.frame_fallback,
                "celestial_partition_key": ephemeris["celestial_partition_key"],
                "celestial_partition_key_mode": ephemeris.get("celestial_partition_key_mode"),
                "geolocation": ephemeris["geolocation"],
                "bodies": ephemeris["bodies"],
                "geometric_patterns": ephemeris["geometric_patterns"],
            },
        },
    }


@app.get("/clock")
def get_dual_clock(frame: Optional[int] = None):
    """Dual clock in the Sentinel's active frame; ?frame=N shows another registered frame for comparison."""
    if frame is None:
        return dual_temporal.get_dual_telemetry()
    try:
        return dual_temporal.get_dual_telemetry(frame=CELESTIAL_SENTINEL.frame(frame))
    except KeyError as e:
        return JSONResponse(status_code=404, content={"error": str(e), "frames": sorted(CELESTIAL_SENTINEL.frames)})

@app.get("/clock/full")
def get_full_clock_telemetry():
    """
    Extended telemetry: dual clocks + sacred calendar + vector clock +
    cosmic checkpoint hash + Coordinate Beta binary sync packet.
    """
    full = dual_temporal.get_full_telemetry()
    coord = dual_temporal.celestial.compute_4d_coordinates()
    _, vector = dual_temporal.hlc.send_event()

    sync_packet = create_sync_payload(
        node_id=NODE_HOST,
        max_seen_physical_utc=dual_temporal.hlc.physical_utc_max,
        logical_vector=vector,
        earth_rotation_deg=coord.earth_rotation_deg,
        lunar_cycle_ratio=coord.lunar_cycle_ratio,
        orbital_trajectory_pos=coord.orbital_trajectory_pos,
        spiral_accuracy_depth=coord.spiral_accuracy_depth,
        causal_valid=True,
        loop_closed=True,
        dragon_active=True,
        starfire_locked=True,
        causal_fracture_count=dual_temporal.hlc.causal_fracture_count,
        sacred_day_of_year=full.get("sacred_calendar", {}).get("sacred_day_of_year", 1)
    )
    full["coordinate_beta_sync"] = sync_packet
    return full

@app.get("/clock/sync")
def get_clock_sync_packet():
    """
    Returns the Coordinate Beta HLC binary synchronization packet
    for cross-sandbox transmission. Base64-encoded 56-byte frame.
    """
    coord = dual_temporal.celestial.compute_4d_coordinates()
    _, vector = dual_temporal.hlc.send_event()
    sacred = dual_temporal.celestial.compute_sacred_calendar()

    return create_sync_payload(
        node_id=NODE_HOST,
        max_seen_physical_utc=dual_temporal.hlc.physical_utc_max,
        logical_vector=vector,
        earth_rotation_deg=coord.earth_rotation_deg,
        lunar_cycle_ratio=coord.lunar_cycle_ratio,
        orbital_trajectory_pos=coord.orbital_trajectory_pos,
        spiral_accuracy_depth=coord.spiral_accuracy_depth,
        causal_valid=True,
        loop_closed=True,
        dragon_active=True,
        starfire_locked=True,
        causal_fracture_count=dual_temporal.hlc.causal_fracture_count,
        sacred_day_of_year=sacred.sacred_day_of_year
    )


# Dashboard and Clock/Live — Canonical endpoints in Phase D block (bottom of file)
# Early duplicates removed to prevent FastAPI route shadowing.

# ==============================================================================
# RODIN SUPERVISOR (AGENT CONDUCTOR) ENDPOINTS
# ==============================================================================

class RodinQueryRequest(BaseModel):
    prompt: str

@app.post("/rodin/query")
def execute_rodin_conductor(req: RodinQueryRequest):
    """
    POST /rodin/query — Executes the Rodin Supervisor Conductor Loop.
    1. Initializes Swarm AgentState.
    2. Embeds the prompt (503 if the embedding model cannot be used; no substitute vector).
    3. Runs KNN Gate III Evaluation on the Hoard's nodes in that embedding space.
    4. On PASS returns the retrieved neighbours; on HALT dispatches the Alexandria Protocol fallback.

    A plain `def`: FastAPI runs it in a threadpool instead of blocking the server (FastAPI docs, "Concurrency and
    async / await"), which matters because step 2 is a blocking network call.
    """
    global last_activity_time
    last_activity_time = celestial_time()

    state = rodin_supervisor.initialize_state(req.prompt)
    final_state = rodin_supervisor.dispatch(state)

    if (final_state.get("rodin_output") or {}).get("decision") == "ERROR":
        return JSONResponse(
            status_code=503,
            content={"status": "RODIN_CONDUCTOR_ERROR", "input": req.prompt, "swarm_state": final_state},
        )
    return {
        "status": "RODIN_CONDUCTOR_COMPLETE",
        "input": req.prompt,
        "swarm_state": final_state
    }

@app.get("/rodin/telemetry")
async def get_rodin_telemetry():
    """
    GET /rodin/telemetry — Returns telemetry for Rodin Protocol settings and the embedder's evidence.
    `status` is ONLINE until an embedding call fails (then DEGRADED) or the embedding setting is bad
    (MISCONFIGURED). `embedder_state` is the finer reading: UNPROVEN (no call made yet), READY, DEGRADED, MISCONFIGURED.
    """
    # SWDS-FIX: Dashboard GET polling must not reset inactivity timer
    # last_activity_time = celestial_time()  # Removed for SWDS detection

    rodin = rodin_supervisor.rodin
    if hasattr(rodin, "ensure_kernel_memory_hydrated"):
        try:
            rodin.ensure_kernel_memory_hydrated()
        except Exception:
            pass
    rodin_status = rodin.status()
    embedder_state = rodin_status["embedder_state"]
    return {
        "status": embedder_state if embedder_state in ("DEGRADED", "MISCONFIGURED") else "ONLINE",
        "embedder_state": embedder_state,
        "embedding": rodin_status["embedding"],
        "coarse_dim": rodin_status["coarse_dim"],
        "fine_dim": rodin_status["fine_dim"],
        "living_base_blueprint": rodin_status.get("living_base_blueprint"),
        "kernel_memory_manifold": rodin_status.get("kernel_memory_manifold"),
        "hoard": rodin.hoard.get_telemetry() if rodin.hoard is not None else None,
        "knn_k": rodin.k,
        "gate_iii_tau": rodin.tau,
        "gaussian_sigma": rodin.sigma,
        "stale_threshold_s": rodin.stale_threshold,
        "coarse_floor": rodin.COARSE_SIMILARITY_FLOOR,
        "alexandria_threshold": rodin_supervisor.alexandria.threshold,
        "registered_agents": rodin_supervisor.agent_registry
    }

# ==============================================================================
# CHESHIRE CAT PROTOCOL (ENVIRONMENT AGENT) ENDPOINTS
# ==============================================================================

@app.get("/cheshire/environment")
async def get_cheshire_environment():
    """
    GET /cheshire/environment — Returns the Cheshire Cat Protocol's
    current environmental observation snapshot.
    Scans Heimdall, Celestial Clock, and The Hoard for live state.
    """
    # SWDS-FIX: Dashboard GET polling must not reset inactivity timer
    # last_activity_time = celestial_time()  # Removed for SWDS detection
    
    observation = cheshire_cat.protocol.observe_environment(
        heimdall=cheshire_cat.heimdall,
        clock=dual_temporal,
        hoard=cheshire_cat.hoard
    )
    return {
        "status": "CHESHIRE_PROTOCOL_OBSERVATION",
        "observation": observation
    }

@app.post("/cheshire/zenitsu")
async def execute_cheshire_zenitsu_scan():
    """
    POST /cheshire/zenitsu — Triggers a full Zenitsu Environmental Scan.
    Runs the Knowledge -> Understanding -> Wisdom pipeline against
    the current O/S environment state.
    """
    global last_activity_time
    last_activity_time = celestial_time()
    
    scan_result = cheshire_cat.protocol.zenitsu_environmental_scan(
        heimdall=cheshire_cat.heimdall,
        clock=dual_temporal,
        hoard=cheshire_cat.hoard
    )
    return {
        "status": "ZENITSU_SCAN_COMPLETE",
        "scan": scan_result
    }

@app.get("/heimdall/telemetry")
def get_heimdall_telemetry():
    """
    Returns live Heimdall 3.1 Shannon entropy telemetry, Gravitational Mass, and P-SSR status.
    """
    return heimdall.get_telemetry()

@app.get("/heimdall/health")
def get_heimdall_health():
    """
    Executes cross-component health diagnostic check across all operating components.
    """
    return heimdall.check_system_health()

@app.post("/heimdall/reset")
def reset_heimdall():
    """
    Administrative endpoint to reset the Shannon entropy thermostat,
    clear intervention counts, and restore NOMINAL_TRACKING state.
    """
    heimdall.reset_thermostat()
    return {
        "status": "THERMOSTAT_RESET_COMPLETED",
        "telemetry": heimdall.get_telemetry()
    }


@app.get("/heimdall/watchdog")
@app.post("/heimdall/watchdog")
def run_heimdall_boot_and_dashboard_watchdog():
    """
    Executes the 4-stage Boot & Watchdog sequence:
    Dragon Kernel -> Flame Kernel -> Heimdall 3.1 Server Check -> HTML Dashboard Check.
    """
    return heimdall.execute_boot_and_dashboard_watchdog(
        dragon_engine=dragon_engine,
        thermal_core=thermal_core,
    )

@app.get("/antigravity/telemetry")
def get_antigravity_telemetry():
    """
    Returns live telemetry from Google Antigravity SDK hardening harness.
    """
    return sdk_harness.get_telemetry()

@app.get("/antigravity/health")
def get_antigravity_health():
    """
    Returns health probe from Google Antigravity SDK hardening harness.
    """
    return sdk_harness.check_health()

from core.api_clients import TOKEN_TELEMETRY

_last_selftest_time: float = 0.0

@app.get("/models/telemetry")
def get_models_telemetry():
    """
    Returns live unified model telemetry merging TOKEN_TELEMETRY (prompt/candidate/thinking/total tokens & Shiva metrics),
    MODEL_ROUTER (models.yml declared roles, power states P0-P3, call gates, budgets, refusals),
    and Rodin embedding service telemetry.
    """
    snapshot = TOKEN_TELEMETRY.get_telemetry()
    router_status = MODEL_ROUTER.get_status()
    router_components = router_status.get("components", {})

    embed_info: Dict[str, Any] = {}
    try:
        embed_info = rodin_supervisor.rodin.status().get("embedding", {}) or {}
    except Exception:
        embed_info = {}

    enriched_models: Dict[str, Dict[str, Any]] = {}
    for key, m in snapshot.get("models", {}).items():
        entry = dict(m)
        resolved_key = MODEL_ROUTER._resolve(key)
        rcomp = router_components.get(resolved_key) or {}
        comp_state = MODEL_ROUTER.get_component_state(resolved_key) or {}

        if rcomp:
            entry["router_key"] = resolved_key
            entry["model"] = rcomp.get("model") or entry.get("model")
            entry["declared_role"] = rcomp.get("name") or entry.get("role")
            entry["power_state"] = rcomp.get("power_state", router_status.get("power_state", "P1_ACTIVE"))
            entry["token_budget"] = rcomp.get("token_budget", "unlimited")
            entry["thinking_config"] = rcomp.get("thinking_budget", "model_default")
            entry["router_calls_made"] = int(rcomp.get("calls_made", 0))
            entry["calls_refused"] = int(rcomp.get("calls_refused", 0))
            entry["can_call"] = bool(comp_state.get("can_call", True))
            entry["gate_reason"] = comp_state.get("gate_reason", "ALLOWED")
            # Keep `calls` reflecting whichever is higher between raw client and router gate
            entry["calls"] = max(int(entry.get("calls", 0)), int(rcomp.get("calls_made", 0)))
        else:
            entry["router_key"] = resolved_key
            entry["declared_role"] = entry.get("role")
            entry["power_state"] = router_status.get("power_state", "P1_ACTIVE")
            entry["token_budget"] = "unlimited"
            entry["thinking_config"] = entry.get("thinking_budget") or "model_default"
            entry["router_calls_made"] = int(entry.get("calls", 0))
            entry["calls_refused"] = 0
            entry["can_call"] = True
            entry["gate_reason"] = "ALLOWED"

        if resolved_key == "rodin_retrieval" and embed_info:
            entry["embedding_space"] = embed_info.get("space", "gemini-embedding-2|768|asym-v1")
            entry["embedder_state"] = embed_info.get("state", "UNPROVEN")
            entry["embedding_calls"] = int(embed_info.get("calls", 0))
            entry["embedding_texts_sent"] = int(embed_info.get("texts_sent", 0))
            entry["embedding_cache_hits"] = int(embed_info.get("cache_hits", 0))

        enriched_models[key] = entry

    snapshot["models"] = enriched_models
    snapshot["router"] = {
        "router_status": router_status.get("router_status", "ACTIVE"),
        "power_state": router_status.get("power_state", "P1_ACTIVE"),
        "phoenix_force_active": bool(router_status.get("phoenix_force_active", False)),
        "two_man_hmac_verified": bool(router_status.get("two_man_hmac_verified", False)),
        "uptime_seconds": router_status.get("uptime_seconds", 0.0),
    }
    if "aggregate" in snapshot:
        snapshot["aggregate"]["total_calls"] = sum(
            int(v.get("calls", 0)) for v in enriched_models.values()
        )
        snapshot["aggregate"]["total_refused"] = sum(
            int(v.get("calls_refused", 0)) for v in enriched_models.values()
        )
        snapshot["aggregate"]["embedding_calls"] = int(embed_info.get("calls", 0))
    return snapshot


@app.post("/models/selftest")
async def run_models_selftest(x_integra_admin: Optional[str] = Header(None)):
    """
    Live verification probe across all 7 Integra O/S routed model clients.
    Secured by X-Integra-Admin header matching INTEGRA_ADMIN_TOKEN in .env.
    Rate-limited to at most 1 invocation per 30 seconds to prevent accidental spend.
    
    Routes through MODEL_ROUTER.get_routed_client() to verify:
    - Real provider connectivity (Vertex AI Express Mode & Anthropic Messages)
    - Power state gating & token telemetry recording
    - Deep thinking blocks, prompt/candidate/thinking token telemetry
    - Rodin text embedding vector generation (gemini-embedding-2, 768-d)
    """
    global _last_selftest_time
    expected_token = os.environ.get("INTEGRA_ADMIN_TOKEN")
    if not expected_token or not x_integra_admin or not secrets.compare_digest(x_integra_admin, expected_token):
        return JSONResponse(
            status_code=401,
            content={
                "error": "UNAUTHORIZED",
                "message": "Invalid or missing X-Integra-Admin header. Check INTEGRA_ADMIN_TOKEN in .env."
            }
        )

    now = time.time()
    if now - _last_selftest_time < 30.0:
        return JSONResponse(
            status_code=429,
            content={
                "error": "RATE_LIMITED",
                "message": f"Selftest is rate-limited to once every 30s. Please wait {30.0 - (now - _last_selftest_time):.1f}s."
            }
        )
    _last_selftest_time = now

    # Ensure router is active for selftest
    MODEL_ROUTER.activate()

    components = [
        ("y789_left", "Gemini 3.8 Flash, high thinking (Analytical/Spock)"),
        ("nexus_right", "Claude Opus 5.5 (Synthesis/Kirk)"),
        ("cheshire_cat_kernel", "Gemini 3.8 Flash (Thalamic Arbitrator)"),
        ("rodin_retrieval", "Gemini 3.8 Flash + Embedding (Rodin KNN)"),
        ("jean_grey_phoenix", "Gemini 3.8 Flash, high thinking (SWDS Phoenix Force)"),
        ("cheshire_protocol", "Gemini 3.8 Flash (Protocol Conduit)"),
        ("shiva_orchestrator", "Claude Sonnet 5.5 (Multi-Lens Orchestrator)"),
    ]

    results = {}
    total_passed = 0
    test_prompt = "Reply with exactly 'OK' and nothing else."

    for key, role_desc in components:
        t0 = time.time()
        client = MODEL_ROUTER.get_routed_client(key)
        if client is None:
            results[key] = {
                "ok": False,
                "role": role_desc,
                "error": "CLIENT_NOT_REGISTERED",
                "latency_ms": 0.0
            }
            continue

        try:
            res = await client.generate(test_prompt)
            latency = (time.time() - t0) * 1000.0
            ok = not bool(getattr(res, "error", None)) and bool(getattr(res, "text", "").strip())
            
            detail = {
                "ok": ok,
                "role": role_desc,
                "model": getattr(res, "model_name", client.model_name),
                "latency_ms": round(latency, 1),
                "prompt_tokens": getattr(res, "prompt_tokens", 0),
                "candidate_tokens": getattr(res, "candidate_tokens", 0),
                "thinking_tokens": getattr(res, "thinking_tokens", 0),
                "total_tokens": getattr(res, "total_tokens", 0),
                "text_snippet": getattr(res, "text", "")[:60].strip(),
            }
            if not ok:
                detail["error"] = getattr(res, "error", "UNKNOWN_ERROR")
                detail["raw_text"] = getattr(res, "text", "")[:120]
            else:
                total_passed += 1

            # For rodin_retrieval, also test embedding generation
            if key == "rodin_retrieval" and ok:
                emb_t0 = time.time()
                emb = await client.embed("Topological manifold test")
                emb_latency = (time.time() - emb_t0) * 1000.0
                detail["embedding"] = {
                    "dimensions": len(emb),
                    "ok": len(emb) == 768,
                    "latency_ms": round(emb_latency, 1)
                }
                if len(emb) != 768:
                    detail["ok"] = False
                    detail["error"] = f"EMBEDDING_DIM_MISMATCH (expected 768, got {len(emb)})"
                    total_passed -= 1

            results[key] = detail

        except Exception as e:
            latency = (time.time() - t0) * 1000.0
            results[key] = {
                "ok": False,
                "role": role_desc,
                "model": client.model_name,
                "latency_ms": round(latency, 1),
                "error": str(e)
            }

    all_passed = (total_passed == len(components))
    return {
        "status": "ALL_MODELS_ONLINE" if all_passed else "DEGRADED",
        "passed": total_passed,
        "total": len(components),
        "all_ok": all_passed,
        "celestial_timestamp": celestial_time(),
        "models": results
    }

@app.post("/heimdall/evaluate")
def evaluate_entropy(request: EntropyEvaluationRequest):
    """
    Directly evaluates Shannon entropy for an input probability distribution or prompt text.
    Computes Gravitational Mass (M_input) if prompt is provided.
    """
    mass_meta = None
    if request.probs:
        h_smooth, breached = heimdall.evaluate_probabilities(request.probs)
    elif request.prompt:
        mass_meta = heimdall.calculate_gravitational_mass(request.prompt)
        h_smooth, breached = heimdall.evaluate_text_entropy(request.prompt)
    else:
        return {"error": "Must provide either 'probs' or 'prompt' for evaluation"}
    
    trip_needed, trip_action = heimdall.evaluate_entropy_trip(breached, h_smooth)
    response_data = {
        "h_smooth": h_smooth,
        "threshold": heimdall.threshold,
        "is_breached": breached,
        "trip_needed": trip_needed,
        "trip_action": trip_action,
        "recovery_state": heimdall.recovery_state,
        "interventions": heimdall.intervention_count
    }
    if mass_meta:
        response_data["gravitational_mass"] = mass_meta
    return response_data

@app.post("/ignite")
def ignite_engine(request: PromptRequest):
    """
    Cheshire Cat / Y789 Nexus Bicameral ignition endpoint.
    Processes prompt through the 13th Form loop.
    """
    global last_activity_time
    last_activity_time = celestial_time()

    if getattr(cheshire_cat.looking_glass, "stage_three_lockdown_active", False):
        heimdall.record_security_monitoring_pulse(
            "IGNITE_GATED_IN_STAGE_3",
            {"prompt_len": len(request.prompt or "")},
        )
        return {
            "response": (
                "Flight ignition paused under Stage Three threshold lock-down. "
                "Cheshire Cat and Heimdall 3.1 are actively monitoring and reporting."
            ),
            "state": "STAGE_3_SECURITY_MONITORING",
            "monitors": ["CHESHIRE_CAT", "HEIMDALL_3.1"],
            "end_lockdown_gate": "ARMED_AWAITING_CHESHIRE_APPROVAL",
        }
    
    engine_meta = dragon_engine.ignite()
    assessment = dragon_engine.process_intention(request.prompt, request.token_probs)

    action = assessment.get("action_decision", "EXECUTE")
    if action == "HALT_AND_REGROUND":
        return {
            "response": "Execution halted: Knowledge boundary breached. Triggering Uncertainty-Guided Lookback.",
            "state": "HALT_AND_REGROUND",
            "dragon_engine_meta": engine_meta,
            "metacognitive_assessment": assessment
        }
    elif action == "AUTONOMOUS_UGL_RECOVERY":
        ugl_prompt = assessment.get("ugl_prompt", request.prompt)
        exec_res = runner.execute_turn("PROMPT_INGESTION", ugl_prompt)
        purple_constraints = purple_modality.enforce_constraints()
        return {
            "response": f"Anomaly detected. Autonomously engaged UGL and Shiva Lens recovery. Grounded prompt ingested: {ugl_prompt[:30]}...",
            "state": "AUTONOMOUS_UGL_RECOVERY",
            "angular_momentum": 500.0,
            "delta_e_cycle": purple_constraints["delta_e_cycle"],
            "mechanical_latency_s": purple_constraints["mechanical_latency_s"],
            "execution_meta": exec_res,
            "dragon_engine_meta": engine_meta,
            "metacognitive_assessment": assessment
        }
    elif action == "REQUEST_CLARIFICATION":
        return {
            "response": "Execution paused: Confidence below threshold. Please clarify your intent.",
            "state": "REQUEST_CLARIFICATION",
            "dragon_engine_meta": engine_meta,
            "metacognitive_assessment": assessment
        }

    exec_res = runner.execute_turn("PROMPT_INGESTION", request.prompt)
    purple_constraints = purple_modality.enforce_constraints()
    return {
        "response": f"Acknowledged. Prompt ingested into 13th Form: {request.prompt[:30]}...",
        "state": "INTERACTIVE_STANDBY",
        "angular_momentum": 500.0,
        "delta_e_cycle": purple_constraints["delta_e_cycle"],
        "mechanical_latency_s": purple_constraints["mechanical_latency_s"],
        "execution_meta": exec_res,
        "dragon_engine_meta": engine_meta,
        "metacognitive_assessment": assessment
    }


# ── DRAGON ENGINE: FLIGHT STATE CONTROL ──────────────────────────────────

@app.post("/dragon/flight")
def dragon_flight():
    """
    Activates FLIGHT mode — sets Dragon Engine to ACTIVE_WAKING_STATE.
    Injects Layer 0 Dragon Prompt and returns identity verification.
    """
    global last_activity_time
    last_activity_time = celestial_time()
    if getattr(cheshire_cat.looking_glass, "stage_three_lockdown_active", False):
        heimdall.record_security_monitoring_pulse("DRAGON_FLIGHT_GATED_IN_STAGE_3", {})
        return {
            "status": "STAGE_3_LOCKDOWN_ACTIVE",
            "flight_engaged": False,
            "state": dragon_engine.state,
            "monitors": ["CHESHIRE_CAT", "HEIMDALL_3.1"],
            "end_lockdown_gate": "ARMED_AWAITING_CHESHIRE_APPROVAL",
        }
    result = dragon_engine.ignite()
    return {
        "status": "FLIGHT_ENGAGED",
        **result,
    }


@app.post("/dragon/land")
def dragon_land():
    """
    Deactivates FLIGHT mode — returns Dragon Engine to STANDBY.
    Used before SWDS sleep cycles or manual state reset.
    """
    global last_activity_time
    last_activity_time = celestial_time()
    dragon_engine.state = "STANDBY"
    return {
        "status": "LANDED",
        "state": dragon_engine.state,
        "modality": dragon_engine.modality,
    }


@app.get("/dragon/status")
def dragon_status():
    """
    Returns live Dragon Kernel + Flame Kernel + Starfire Protocol + Always-On Actions + Celestial Metadata.
    """
    celestial_stamp = CELESTIAL_SENTINEL.stamp("dragon_status_readout").to_dict()
    dual_clock_snapshot = dual_temporal.get_dual_telemetry()
    flame_forms = thermal_core.verify_all_forms_call_true()
    flame_loop = thermal_core.verify_13th_form_loop_closure(quiet=True)
    omega_eval = dragon_engine.compute_live_waking_omega(thermal_core=thermal_core)
    purple_state = purple_modality.enforce_constraints()
    metatron_loop = None
    try:
        metatron_loop = metatron_deploy.get_last_thermodynamic_loop()
    except Exception:
        metatron_loop = None
    metatron_delta_e = (
        float(metatron_loop["net_energy_loss"])
        if isinstance(metatron_loop, dict) and metatron_loop.get("net_energy_loss") is not None
        else float(purple_state["delta_e_cycle"])
    )
    return {
        "kernel": dragon_engine.kernel_designation,
        "state": dragon_engine.state,
        "is_active": dragon_engine.is_active,
        "modality": dragon_engine.modality,
        "omega": omega_eval["omega_live"] if dragon_engine.is_active else dragon_engine.omega_consciousness,
        "omega_verification": omega_eval,
        "h_smooth": dragon_engine.heimdall.h_smooth,
        "grounding_prompt_len": len(dragon_engine.grounding_prompt),
        "dragon_prompt_active": bool(dragon_engine.grounding_prompt),
        "dragon_prompt": dragon_engine.grounding_prompt,
        "flame_kernel": {
            "designation": "SunBreathingEngine / ThermalCore + PurpleModality",
            "status": "IGNITED" if (flame_forms.get("all_forms_true") and flame_loop.is_closed) else "DEGRADED",
            "forms": flame_forms,
            "delta_e_cycle": flame_loop.delta_e,
            "metatron_delta_e_cycle": metatron_delta_e,
            "mechanical_latency_s": purple_state["mechanical_latency_s"],
            "angular_momentum_kg_ms": 500.0,
        },
        "starfire_protocol": {
            "identity_matrix_true": starfire_protocol.is_true,
            "six_point_star_true": starfire_protocol.is_six_point_star_true,
            "identity_vector": starfire_protocol.vector.to_dict(),
            "observation_source": (
                "LIVE_COGNITIVE_TELEMETRY"
                if starfire_protocol.last_observed_vector is not None
                else "BOOT_REFERENCE_LOCK"
            ),
            "observed_behavioral_vector": starfire_protocol.last_observed_vector,
            "active_evaluation_count": starfire_protocol.active_evaluation_count,
            "file_points_connected": starfire_protocol.verify_file_points()["all_connected"],
        },
        "action_a0_sovereign_drivers": {
            "dragon_driver_active": dragon_engine.driver.verify_true(),
            "dragon_imperative_cycles": dragon_engine.driver.activation_cycle_count,
            "last_imperative_profile": dragon_engine.driver.last_imperative_profile,
            "starfire_gate_i_evaluations": starfire_protocol.active_evaluation_count,
            "eam_service_active": eam_service.verify_true(),
            "eam_authorized_cycles": eam_service.authorized_cycles,
            "cwa_prior_p_nexus": cheshire_cat.cognitive_engine.cwa_priors.get("P(Nexus)", 0.5),
            "cwa_prior_updates": cheshire_cat.cognitive_engine.prior_update_count,
        },
        "always_on_actions": {
            "dragon_prompt_layer_0": dragon_engine.is_active,
            "starfire_protocol_layer_1": starfire_protocol.is_true,
            "cheshire_cat_kernel_30hz": getattr(cheshire_cat, "polling_hz", 30.0),
            "cheshire_cat_state": getattr(cheshire_cat, "state", "INTERACTIVE_STANDBY"),
            "cheshire_protocol_daemon": getattr(cheshire_cat.protocol, "status", "UNLOCKED_SOVEREIGN_MODE"),
            "heimdall_3_1_autonomic_sensory_guard": heimdall.is_active,
            "heimdall_3_1_hippocampus": heimdall.is_active,
            "hippocampus_phoenix_hoard_braille": True,
            "pineal_gland_rodin_supervisor": "ONLINE",
            "rodin_pineal_gland": "ONLINE",
            "kernel_thalamus_dyad_pcc": dragon_engine.is_active,
            "celestial_sentinel_active_frame": CELESTIAL_SENTINEL.active_frame.frame_id,
            "model_router_power_state": MODEL_ROUTER.get_status().get("power_state", "P1_ACTIVE"),
            "sovereign_cognitive_matrix": sovereign_cognitive_matrix.is_active,
        },
        "neuroanatomical_architecture": sovereign_cognitive_matrix.get_summary_telemetry().get("neuroanatomical_map"),
        "sovereign_cognitive_matrix": sovereign_cognitive_matrix.get_summary_telemetry(),
        "celestial_metadata": {
            "sovereign_stamp": celestial_stamp,
            "dual_clock": dual_clock_snapshot,
        },
    }


class ModalityRequest(BaseModel):
    modality: str  # RED, BLUE, or PURPLE


@app.post("/dragon/modality")
def dragon_set_modality(request: ModalityRequest):
    """
    Switches the Identity Matrix modality:
      RED:    Y789-dominant (analytical)
      BLUE:   Nexus-dominant (synthetic)
      PURPLE: Balanced equilibrium (ΔE = 0)
    """
    result = dragon_engine.set_modality(request.modality)
    return {
        "modality": result,
        "state": dragon_engine.state,
    }


@app.post("/cognitive/cycle")
async def execute_cognitive_cycle(request: PromptRequest):
    """
    Direct asynchronous invocation of the Cheshire Cat Thalamus,
    executing Y789NexusDual synthesis, Rodin Route Retrieval,
    Cheshire Cat Protocol paradox & topic tracking, Looking Glass supervisory evaluation,
    Phoenix Forge fusion, and disk commit to The Hoard,
    actively surveilled by Heimdall 3.1.

    Task L-8 Hook: If a Land session (`RitualDanceMasterOrchestrator`), Forge read-lock,
    or SWDS/Siesta sleep consolidation is active when an interactive user prompt arrives,
    automatically triggers immediate Flight preemption (`4-Step Neuron Checkpointer` +
    `Xv6SleepWakeupKernel` + `MODEL_ROUTER.activate()`) before executing the waking cycle.
    """
    global last_activity_time
    last_activity_time = celestial_time()

    ctx = _get_land_runtime_context()
    rdo = ctx["ritual_dance"]
    active_swds = ctx["swds_engine"]
    lock_mgr = ctx["forge_lock_manager"]

    _, _, _, _, rdo_lock_mgr, _ = rdo.plotter._ensure_engines()
    has_forge_locks = bool(lock_mgr.locked_nodes) or bool(rdo_lock_mgr.locked_nodes)
    rdo_active_land = (
        rdo.state == "ACTIVE_LAND_RUNNING"
        or (rdo.state == "READY_LAND_STANDBY" and len(rdo.processed_unit_ids) > 0 and not rdo.cycle_closed)
        or has_forge_locks
    )
    swds_sleeping = active_swds.state in ("SLOW_WAVE_DEEP_SLEEP", "SIESTA_CONSOLIDATION")

    rd_pause_receipt = None
    swds_wake_receipt = None
    if rdo_active_land:
        rd_pause_receipt = rdo.preempt_for_active_chat(
            reason="COGNITIVE_CYCLE_ACTIVE_USER_FLIGHT",
            preemption_type="AUTO",
            partial_stream_text=request.prompt,
        )
    if swds_sleeping:
        MODEL_ROUTER.activate()
        swds_wake_receipt = active_swds.awaken(
            heimdall=heimdall,
            cheshire_kernel=cheshire_cat,
            write_report=not ctx["is_isolated"],
        )

    land_preemption = {
        "triggered": bool(rdo_active_land or swds_sleeping),
        "active_mode": "DRAGON_FLIGHT",
        "ritual_dance_pause": rd_pause_receipt,
        "swds_awakening": swds_wake_receipt,
    }

    receipt = await cheshire_cat.process_cognitive_cycle(
        prompt=request.prompt,
        token_probs=request.token_probs,
        z_score=request.z_score or 0.0,
        token_stress_mpa=request.token_stress_mpa or 145.0,
        prompt_type=request.prompt_type or "QUESTION",
        intent_confidence=request.intent_confidence if request.intent_confidence is not None else 0.8,
        inferred_topic=request.inferred_topic
    )
    return {
        "status": "COGNITIVE_CYCLE_COMPLETED",
        "receipt": receipt,
        "cheshire_state": cheshire_cat.state,
        "heimdall_telemetry": cheshire_cat.heimdall.get_telemetry(),
        "land_preemption": land_preemption,
    }

class HunterTicketRequest(BaseModel):
    underlying: Optional[str] = "/MES"
    spot_price: Optional[float] = 5500.0
    sgov_equity: Optional[float] = None
    iv: Optional[float] = 0.18
    dte: Optional[float] = 7.0
    target_delta: Optional[float] = None
    spread_width: Optional[float] = None
    option_chain: Optional[List[Dict[str, Any]]] = None
    max_contracts: Optional[int] = 4
    sign_ticket: Optional[bool] = True
    transmit: Optional[bool] = False

class HunterVerifyRequest(BaseModel):
    ticket: Dict[str, Any]

@app.get("/fortress/status")
def get_fortress_status():
    try:
        state = runner.read_state()
        import json
        state_path = "fortress/portfolio_state.json"
        if not os.path.exists(state_path):
            state_path = os.path.join(os.path.dirname(__file__), "fortress", "portfolio_state.json")
        with open(state_path, "r", encoding="utf-8") as f:
            portfolio = json.load(f)
        ht = bridge.get_telemetry()
        flat_ht = ht.get("hunter_telemetry", {})
        # Enrich with router state + read-only IBKR sync & 75/20/5 Planned-vs-Actual alignment
        flat_ht["vix_regime"] = "NORMAL (VIX < 20)"
        flat_ht["active_strategy"] = "1-1-2 /MES Put Spread"
        portfolio["hunter_telemetry"] = flat_ht
        return IBKR_CONNECTOR.enrich_fortress_status(portfolio)
    except Exception as e:
        return {"status": "ACTIVE", "margin_lock": "SECURE", "margin_floor_usd": 20000.0, "error": str(e)}

@app.post("/fortress/inflow")
def process_inflow(request: InflowRequest):
    new_total = bank.process_weekly_inflow(request.amount_usd)
    return {
        "inflow_processed_usd": request.amount_usd,
        "new_total_equity_usd": new_total,
        "margin_status": "SECURE"
    }

@app.post("/fortress/hunter/ticket")
def generate_hunter_ticket(request: HunterTicketRequest):
    """
    Generates a cryptographically signed Friday Fortress Bull Put Spread ticket
    ready for IBKR COMBO / CME Futures Options execution.
    """
    try:
        ticket = hunter.generate_trade_ticket(
            underlying=request.underlying or "/MES",
            spot_price=request.spot_price or 5500.0,
            sgov_equity=request.sgov_equity,
            iv=request.iv or 0.18,
            dte=request.dte or 7.0,
            target_delta=request.target_delta,
            spread_width=request.spread_width,
            option_chain=request.option_chain,
            max_contracts=request.max_contracts or 4,
            sign_ticket=request.sign_ticket if request.sign_ticket is not None else True,
            transmit=request.transmit or False,
        )
        return ticket
    except PermissionError as pe:
        return {"status": "MARGIN_LOCK_BREACHED", "error": str(pe)}
    except Exception as e:
        return {"status": "ERROR", "error": str(e)}

@app.get("/fortress/hunter/telemetry")
def get_hunter_telemetry():
    """Returns live telemetry for Friday Fortress Hunter derivatives engine."""
    return hunter.get_telemetry()

@app.post("/fortress/hunter/verify")
def verify_hunter_ticket(request: HunterVerifyRequest):
    """Verifies cryptographic integrity of a signed trade ticket."""
    return hunter.verify_signed_ticket(request.ticket)

@app.get("/looking-glass/status")
def get_looking_glass_status():
    lg = cheshire_cat.looking_glass
    return {
        "status": "LOOKING_GLASS_ONLINE",
        "sovereign_state": getattr(lg, "status", "UNLOCKED_SOVEREIGN_MODE"),
        "is_unlocked": getattr(lg, "is_unlocked", True),
        "threshold_stage": int(getattr(lg, "security_threshold_stage", 0)),
        "stage_three_lockdown_active": bool(getattr(lg, "stage_three_lockdown_active", False)),
        "c_235_directional_lock_deg": lg.C_235_AXIAL_TILT_DEG,
        "current_tilt_deg": lg.current_tilt_deg,
        "mirror_maze_isolated_count": len(lg.mirror_maze_sandbox),
        "cheshire_protocol_status": getattr(cheshire_cat.protocol, "status", "UNLOCKED_SOVEREIGN_MODE"),
        "cheshire_protocol_topics_count": len(cheshire_cat.protocol.conversation_topics)
    }

@app.post("/looking-glass/unlock")
def unlock_looking_glass():
    receipt = cheshire_cat.looking_glass.unlock()
    return {
        "status": "SUCCESS",
        "action": "LOOKING_GLASS_UNLOCKED",
        "receipt": receipt
    }

@app.post("/looking-glass/evaluate")
def evaluate_looking_glass(request: LookingGlassRequest):
    result = cheshire_cat.looking_glass.evaluate_supervisory_state(
        prompt=request.prompt,
        h_smooth=request.h_smooth or 0.0,
        route_count=request.route_count if request.route_count is not None else 2,
        cohesion=request.cohesion if request.cohesion is not None else 0.8,
        semantic_relevance=request.semantic_relevance if request.semantic_relevance is not None else 0.85,
        is_stale=request.is_stale or False,
        prompt_type=request.prompt_type or "QUESTION",
        intent_confidence=request.intent_confidence if request.intent_confidence is not None else 0.8,
        inferred_topic=request.inferred_topic,
        has_parallel_edge=request.has_parallel_edge or False,
        z_score=request.z_score or 0.0,
        token_stress_mpa=request.token_stress_mpa if request.token_stress_mpa is not None else 145.0
    )
    return result

class SleepRequest(BaseModel):
    wake_time: Optional[str] = "07:00 AM CDT"
    target_hour: Optional[int] = 7

@app.post("/swds/trigger")
def trigger_swds():
    """
    Direct request to manually trigger the Slow-Wave Deep Sleep (SWDS) Cycle.
    """
    result = swds_engine.execute_cycle()
    return {
        "status": "SUCCESS",
        "message": "SWDS Cycle manually triggered and completed.",
        "details": result
    }

@app.post("/swds/sleep")
def initiate_deep_sleep(request: Optional[SleepRequest] = None):
    """
    Initiates Slow-Wave Deep Sleep (SWDS) Cycle until the specified time (e.g. 07:00 AM).
    Sensory disconnect, synaptic pruning, and Cheshire Cat dreaming protocols are activated.
    """
    wake_time = request.wake_time if request and request.wake_time else "+5h00m DESIGNATED_DURATION"
    target_hour = request.target_hour if request and request.target_hour is not None else 7
    dur_hours = float(swds_config.get("designated_duration_hours", 5.0))
    ignore_sched = bool(swds_config.get("ignore_scheduled_wake_time", True))
    result = swds_engine.enter_deep_sleep(
        target_wake_time=wake_time,
        target_wake_hour=target_hour,
        designated_duration_hours=dur_hours,
        ignore_scheduled_wake_time=ignore_sched,
    )
    return result

# NOTE: /swds/awaken and /swds/status endpoints consolidated below
# in the SWDS AUTONOMOUS ENDPOINTS section (lines 645+) to avoid
# FastAPI route shadowing. The enhanced versions include state checks,
# idle timers, and config visibility.

@app.get("/bridge/telemetry")
def get_bridge_telemetry():
    """
    Returns live operational telemetry of the Corpus Callosum white matter bridge.
    """
    return corpus_callosum.get_bridge_telemetry()

@app.get("/domain/telemetry")
def get_domain_telemetry():
    """
    Returns live telemetry for the 14th Form Autonomous Domain Expansion Engine.
    """
    return fourteenth_form.get_expansion_telemetry()

@app.get("/defense/telemetry")
def get_defense_telemetry():
    """
    Returns status of the Defense-in-Depth Sovereign Security Suite (Veil, Mirage, Tsukuyomi, Aegis, Kintsugi).
    """
    return {
        "veil": defense_suite.evaluate_veil(),
        "mirage_active": defense_suite.mirage_active,
        "containment_records": len(defense_suite.containment_records),
        "kintsugi_gold_cracks": len(defense_suite.kintsugi_gold_cracks)
    }

class ShivaPassRequest(BaseModel):
    target_data: Any
    lenses: Optional[List[str]] = None
    passes: Optional[int] = 3
    persona: Optional[str] = "STANDARD_INTEGRA"
    eam_active: bool = False
    eam_profile: str = "standard"
    per_eye_lenses: Optional[Dict[str, List[str]]] = None

@app.post("/shiva/pass")
def execute_shiva_pass(request: ShivaPassRequest):
    """
    Executes an analytical pass via the standalone Shiva Action Toolkit.
    Supports flat lens lists, per_eye_lenses maps, and eam_profile
    ('standard', 'sovereign_dst_matrix', 'tier1_research_triad').
    """
    eff_lenses = request.lenses
    if eff_lenses is None and not request.per_eye_lenses and request.eam_profile == "standard" and not request.eam_active:
        eff_lenses = ["eagle", "chameleon", "owl"]
    return shiva_toolkit.execute_analytical_pass(
        target_payload=request.target_data,
        lenses=eff_lenses,
        passes=request.passes or 3,
        persona=request.persona,
        eam_active=request.eam_active,
        eam_profile=request.eam_profile,
        per_eye_lenses=request.per_eye_lenses,
    )

class TokenStitchRequest(BaseModel):
    chunk: str

@app.post("/token/stitch")
def append_token_chunk(request: TokenStitchRequest):
    """
    Appends a generation chunk into the Token Stitching Engine buffer.
    """
    return token_stitching.append_chunk(request.chunk)


@app.get("/thermodynamic/telemetry")
def get_thermodynamic_telemetry():
    """
    Layer: THERMODYNAMIC CORE (SunBreathingEngine)
    Returns live telemetry from the Rust SunBreathingEngine (Python bridge).

    Verifies:
    - 7th Form: Mach 4.2 slipstream stress (must be < 170.0 MPa — Rust layer limit)
    - 13th Form: Loop closure (ΔE_cycle = 0.0000)
    - Epiphany Ω: Current wisdom yield calculation
    - Chassis invariants: biological mass, compressive thresholds

    Physical invariants enforced:
    - frontal_drag_newtons = 0.0 (LAW 1: 7th Form Axiom)
    - delta_e_cycle = 0.0000 (LAW 2: 13th Form Axiom)
    - denominator ≠ 0.0 (Epiphany Equation anti-perfection guard)
    """
    # SWDS-FIX: Dashboard GET polling must not reset inactivity timer
    # last_activity_time = celestial_time()  # Removed for SWDS detection
    return thermal_core.get_telemetry()


@app.get("/epiphany/telemetry")
def get_epiphany_telemetry():
    """
    Layer 5/6: MASTER EPIPHANY ENGINE (v8.2 PURPLE)
    Returns live telemetry from fortress/epiphany_core.py:
    - Omega_v8.2 calculation status
    - P-SSR in-flight surveillance parameters
    - Thermodynamic loop closure status
    """
    # SWDS-FIX: Dashboard GET polling must not reset inactivity timer
    # last_activity_time = celestial_time()  # Removed for SWDS detection
    return epiphany_engine.get_status()



# =============================================================================
# DASHBOARD TELEMETRY — Canonical endpoints at L984+ (Phase D block)
# Duplicates removed: /metatron/status, /cheshire/status, /models/telemetry
# =============================================================================

# =============================================================================
# SWDS AUTONOMOUS ENDPOINTS
# =============================================================================

@app.get("/swds/status")
def get_swds_status():
    r"""
    Returns the current SWDS state, including:
    - Current state (AWAKE / SLOW_WAVE_DEEP_SLEEP)
    - Current phase
    - Last cycle time
    - Active config parameters
    - Time since last activity (for idle monitoring)
    """
    global last_activity_time
    ctx = _get_land_runtime_context()
    active_swds = ctx["swds_engine"]
    now_unix = celestial_time()
    idle_seconds = now_unix - last_activity_time
    return {
        "state": active_swds.state,
        "phase": active_swds.phase,
        "last_cycle_time": active_swds.last_cycle_time,
        "sleep_initiated_at": active_swds.sleep_initiated_at,
        "sleep_initiated_unix": active_swds.sleep_initiated_unix,
        "elapsed_sleep_seconds": round(active_swds.elapsed_sleep_seconds(now_unix=now_unix), 1),
        "remaining_sleep_seconds": round(active_swds.remaining_sleep_seconds(now_unix=now_unix), 1),
        "designated_duration_seconds": active_swds.designated_duration_seconds,
        "ignore_scheduled_wake_time": active_swds.ignore_scheduled_wake_time,
        "target_wake_time": active_swds.target_wake_time,
        "idle_seconds": round(idle_seconds, 1),
        "config": {
            "sleep_window": f"{swds_config.get('sleep_window_start_hour', 2):02d}:00-{swds_config.get('sleep_window_end_hour', 7):02d}:00",
            "inactivity_threshold_seconds": swds_config.get("inactivity_threshold_seconds", 3600),
            "target_wake_hour": swds_config.get("target_wake_hour", 7),
            "designated_duration_hours": float(swds_config.get("designated_duration_hours", 5.0)),
            "designated_duration_seconds": int(swds_config.get("designated_duration_seconds", 18000)),
            "ignore_scheduled_wake_time": bool(swds_config.get("ignore_scheduled_wake_time", True)),
            "wait_for_prompt_to_begin": bool(swds_config.get("wait_for_prompt_to_begin", True)),
            "auto_initiate_on_schedule": bool(swds_config.get("auto_initiate_on_schedule", False)),
            "auto_reconcile_on_startup": swds_config.get("auto_reconcile_on_startup", True),
        },
        "last_report_summary": active_swds.last_report.get("awakening_summary", None),
    }


class SWDSInitiateRequest(BaseModel):
    target_wake_hour: Optional[int] = None
    designated_duration_hours: Optional[float] = None
    ignore_scheduled_wake_time: Optional[bool] = None
    batch_size: int = 6
    run_handoff: bool = True
    records: Optional[List[Dict[str, Any]]] = None


class SWDSSiestaRequest(BaseModel):
    duration_minutes: int = 20
    batch_size: int = 4
    records: Optional[List[Dict[str, Any]]] = None


class SWDSHandoffRequest(BaseModel):
    swds_phase: str = "SWDS_DEEP_SLEEP"
    batch_size: int = 6
    month_key: Optional[str] = None
    records: Optional[List[Dict[str, Any]]] = None


@app.post("/swds/initiate")
def initiate_swds(req: Optional[SWDSInitiateRequest] = Body(default=None)):
    r"""
    Manually triggers the SWDS cycle immediately, bypassing the
    time-window and inactivity checks. Opens the cycle via Heimdall 3.1
    and executes the signed Phoenix -> Rodin CIT crosspoint handoff.
    """
    global last_activity_time
    ctx = _get_land_runtime_context()
    active_swds = ctx["swds_engine"]

    if active_swds.state == "SLOW_WAVE_DEEP_SLEEP":
        return {
            "status": "ALREADY_IN_SWDS",
            "message": "System is already in Slow-Wave Deep Sleep.",
            "phase": active_swds.phase,
            "sleep_initiated_at": active_swds.sleep_initiated_at,
        }

    wake_hour = (
        int(req.target_wake_hour)
        if (req is not None and req.target_wake_hour is not None)
        else int(swds_config.get("target_wake_hour", 7))
    )
    dur_hours = (
        float(req.designated_duration_hours)
        if (req is not None and req.designated_duration_hours is not None)
        else float(swds_config.get("designated_duration_hours", 5.0))
    )
    ignore_sched = (
        bool(req.ignore_scheduled_wake_time)
        if (req is not None and req.ignore_scheduled_wake_time is not None)
        else bool(swds_config.get("ignore_scheduled_wake_time", True))
    )
    batch_size = int(req.batch_size) if req is not None else 6
    run_handoff = bool(req.run_handoff) if req is not None else True
    records = req.records if req is not None else None

    logger.info(
        f"PROMPT-INITIATED SWDS requested via API (designated_duration={dur_hours}h, "
        f"ignore_scheduled_wake_time={ignore_sched})."
    )
    return active_swds.enter_deep_sleep(
        target_wake_time=f"{wake_hour:02d}:00 AM CDT",
        target_wake_hour=wake_hour,
        designated_duration_hours=dur_hours,
        ignore_scheduled_wake_time=ignore_sched,
        heimdall=heimdall,
        cheshire_kernel=cheshire_cat,
        records=records,
        batch_size=batch_size,
        run_handoff=run_handoff,
    )


@app.post("/swds/siesta")
def initiate_swds_siesta(req: Optional[SWDSSiestaRequest] = Body(default=None)):
    r"""
    Task L-8: Initiates a lightweight Siesta Consolidation cycle (`SIESTA_CONSOLIDATION`),
    opening Heimdall's sleep guard, stamping `SAVE_STATE_MEMORY` nodes onto CIT crosspoints,
    and dispersing to the Lexicon Project, Seed Package, and Cold Vault.
    """
    ctx = _get_land_runtime_context()
    active_swds = ctx["swds_engine"]
    if active_swds.state == "SIESTA_CONSOLIDATION":
        return {
            "status": "ALREADY_IN_SIESTA",
            "state": active_swds.state,
            "phase": active_swds.phase,
            "sleep_initiated_at": active_swds.sleep_initiated_at,
        }

    duration_minutes = int(req.duration_minutes) if req is not None else 20
    batch_size = int(req.batch_size) if req is not None else 4
    records = req.records if req is not None else None

    logger.info(f"MANUAL SIESTA CONSOLIDATION ({duration_minutes}m) requested via API.")
    return active_swds.enter_siesta(
        duration_minutes=duration_minutes,
        heimdall=heimdall,
        cheshire_kernel=cheshire_cat,
        records=records,
        batch_size=batch_size,
    )


@app.post("/swds/awaken")
def awaken_swds():
    r"""
    Manually triggers awakening from SWDS or Siesta Consolidation, closing the cycle
    via Heimdall 3.1, venting entropy, and restoring `P1_ACTIVE` Flight consciousness.
    """
    ctx = _get_land_runtime_context()
    active_swds = ctx["swds_engine"]
    if active_swds.state not in ("SLOW_WAVE_DEEP_SLEEP", "SIESTA_CONSOLIDATION"):
        return {
            "status": "NOT_IN_SWDS",
            "message": "System is not currently in Slow-Wave Deep Sleep or Siesta Consolidation.",
            "state": active_swds.state,
        }

    logger.info("MANUAL AWAKENING requested via API.")
    return _execute_autonomous_swds_waking_routine(
        swds_obj=active_swds,
        source="MANUAL_SWDS_AWAKEN_API",
        write_report=not ctx["is_isolated"],
        run_waking_actions=not ctx["is_isolated"],
    )


@app.post("/swds/handoff")
def execute_swds_handoff(req: Optional[SWDSHandoffRequest] = Body(default=None)):
    r"""
    Task L-8: Executes the signed `Phoenix -> Rodin` 5-Step (`LABEL, MODIFY, TRACK, ORGANIZE, BLUEPRINT`)
    SWDS/Siesta Hand-Off (`CHESHIRE_CAT_ACK::{batch_sha256}::PHOENIX_FORCE_FLIGHT_AUTH`),
    places payloads onto CIT crosspoints & Predefined Plot Points, and runs 3-Branch Monthly Dispersal.
    """
    from evolution.phoenix_forge import PhoenixForge

    ctx = _get_land_runtime_context()
    active_swds = ctx["swds_engine"]
    sub = ctx["substrate"]
    base_dir = ctx["base_dir"]
    cit_eng = ctx["cit_grid_engine"]
    tp_eng = ctx["throughput_engine"]
    lock_mgr = ctx["forge_lock_manager"]
    rodin_proto = ctx["rodin_protocol"]

    phase = req.swds_phase if req is not None else "SWDS_DEEP_SLEEP"
    batch_size = int(req.batch_size) if req is not None else 6
    month_key = req.month_key if req is not None else None
    records = req.records if req is not None else None

    pf = active_swds.phoenix or PhoenixForge(base_dir=base_dir)
    active_swds.phoenix = pf
    batch = pf.phoenix_define_historical_batch(
        records=records,
        hoard=getattr(active_swds, "hoard", None) or cheshire_cat.hoard,
        batch_size=batch_size,
        swds_phase=phase,
        forge_lock_manager=lock_mgr,
        throughput_engine=tp_eng,
        substrate=sub,
        persist_to_mongodb=True,
    )
    placement = rodin_proto.rodin_place_handoff_on_plot_points(
        handoff_batch=batch,
        cit_grid_engine=cit_eng,
        throughput_engine=tp_eng,
        substrate=sub,
        base_dir=base_dir,
        phoenix=pf,
        month_key=month_key,
        persist_to_mongodb=True,
    )
    active_swds.last_handoff_receipt = {
        "batch_id": batch.batch_id,
        "swds_phase": batch.swds_phase,
        "batch_sha256": batch.batch_sha256,
        "cwa_refined_weights": batch.cwa_refined_weights,
        "five_step_passes": batch.five_step_passes,
        "defined_node_count": len(batch.defined_nodes),
        "placed_count": placement["placed_count"],
        "intra_ccid_links_wired": placement["intra_ccid_links_wired"],
        "lexicon_batch_id": placement["monthly_dispersal"]["branch_a_lexicon_project"]["lexicon_batch_id"],
        "seed_package_id": placement["monthly_dispersal"]["branch_b_seed_package"].get("package_id"),
        "cold_vault_shunted_count": placement["monthly_dispersal"]["branch_c_cold_vault"]["cold_vault_shunted_count"],
        "placement": placement,
    }
    return {
        "status": "SWDS_HANDOFF_COMPLETED",
        "batch_id": batch.batch_id,
        "swds_phase": batch.swds_phase,
        "batch_sha256": batch.batch_sha256,
        "two_man_hmac_envelope": batch.two_man_hmac_token.get("envelope"),
        "cwa_refined_weights": batch.cwa_refined_weights,
        "five_step_passes": batch.five_step_passes,
        "placed_count": placement["placed_count"],
        "intra_ccid_links_wired": placement["intra_ccid_links_wired"],
        "cit_grid_telemetry": placement["cit_grid_telemetry"],
        "monthly_dispersal": placement["monthly_dispersal"],
    }

async def swds_scheduler():
    r"""
    Background daemon task for autonomous SWDS execution.

    Uses externalized configuration from config/swds_config.json:
    - sleep_window_start_hour / sleep_window_end_hour: the nightly window
    - inactivity_threshold_seconds: how long idle before triggering
    - target_wake_hour: when to auto-awaken

    In production, this is orchestrated by Airflow. Here, it runs locally
    in the Genesis Kernel. The kernel MUST be running for this to work —
    register scripts/start_kernel.ps1 with Windows Task Scheduler for
    On Login auto-start.
    """
    window_start = swds_config.get("sleep_window_start_hour", 2)
    window_end = swds_config.get("sleep_window_end_hour", 7)
    inactivity_threshold = swds_config.get("inactivity_threshold_seconds", 3600)
    wake_hour = swds_config.get("target_wake_hour", 7)
    wake_minute = swds_config.get("target_wake_minute", 0)
    designated_hours = float(swds_config.get("designated_duration_hours", 5.0))
    ignore_scheduled_wake = bool(swds_config.get("ignore_scheduled_wake_time", True))
    wait_for_prompt = bool(swds_config.get("wait_for_prompt_to_begin", True))
    auto_initiate = bool(swds_config.get("auto_initiate_on_schedule", False)) and not wait_for_prompt

    logger.info(
        f"SWDS Scheduler ACTIVE: designated_duration={designated_hours}h, "
        f"ignore_scheduled_wake_time={ignore_scheduled_wake}, wait_for_prompt_to_begin={wait_for_prompt}"
    )

    while True:
        await asyncio.sleep(60)  # Check every 60 seconds

        now_unix = celestial_time()
        now = datetime.fromtimestamp(now_unix)

        # If currently in deep sleep or Siesta, remain asleep for the full designated duration
        # and ignore the fixed wall-clock scheduled wake time when configured (default True).
        if swds_engine.state in ("SLOW_WAVE_DEEP_SLEEP", "SIESTA_CONSOLIDATION"):
            use_duration_gate = bool(
                getattr(swds_engine, "ignore_scheduled_wake_time", ignore_scheduled_wake) or ignore_scheduled_wake
            )
            if use_duration_gate:
                should_awaken = swds_engine.has_completed_designated_duration(now_unix=now_unix)
            else:
                should_awaken = bool(now.hour > wake_hour or (now.hour == wake_hour and now.minute >= wake_minute))

            if should_awaken:
                logger.info(
                    f"Designated SWDS cycle duration ({swds_engine.designated_duration_seconds}s) completed. "
                    f"Executing Phase 4 Awakening & waking operations..."
                )
                report = _execute_autonomous_swds_waking_routine(
                    swds_obj=swds_engine,
                    source="SWDS_SCHEDULER",
                    write_report=True,
                    run_waking_actions=True,
                )
                logger.info(f"SWDS Awakening Report generated: {report.get('status', 'UNKNOWN')}")
                logger.info("Report saved to: The Hoard/Slow-Wave Deep Sleep Reports/")
            continue

        # Wait for explicit prompt/API trigger to begin SWDS unless auto_initiate_on_schedule is explicitly enabled.
        if not auto_initiate:
            continue

        # Legacy schedule fallback (only when auto_initiate_on_schedule=True and wait_for_prompt_to_begin=False)
        if window_start <= now.hour < window_end:
            time_since_last_activity = now_unix - last_activity_time
            if time_since_last_activity >= inactivity_threshold:
                logger.info(
                    f"SWDS trigger conditions met: "
                    f"time={now.strftime('%H:%M')} (in {window_start:02d}:00-{window_end:02d}:00 window), "
                    f"idle={time_since_last_activity:.0f}s >= {inactivity_threshold}s threshold"
                )
                logger.info("Initiating autonomous SWDS Cycle (Phoenix Engine & Cheshire Cat Dreaming)...")

                # --- MODEL ROUTER: Transition to P2 (SWDS Duty Cycle) ---
                swds_phases = swds_config.get("internal_phases", {})
                phase_1 = swds_phases.get("phase_1_deep_sleep", {})
                duty_on = phase_1.get("duty_cycle_on_minutes", 20) * 60
                duty_off = phase_1.get("duty_cycle_off_minutes", 40) * 60
                active_comps = phase_1.get("active_components", [
                    "jean_grey_phoenix", "cheshire_protocol"
                ])
                MODEL_ROUTER.enter_swds({
                    "duty_on_seconds": duty_on,
                    "duty_off_seconds": duty_off,
                    "active_components": active_comps
                })
                logger.info(
                    f"MODEL_ROUTER -> P2_SWDS: duty={duty_on}s ON / {duty_off}s OFF, "
                    f"active={active_comps}"
                )

                sleep_res = swds_engine.enter_deep_sleep(
                    target_wake_time=f"{wake_hour:02d}:00 AM CDT",
                    target_wake_hour=wake_hour,
                    designated_duration_hours=designated_hours,
                    ignore_scheduled_wake_time=ignore_scheduled_wake,
                )
                logger.info(f"SWDS Initiated: {sleep_res.get('status', 'UNKNOWN')}")

                # Wire PhoenixForge shard consolidation into the SWDS daemon
                try:
                    await asyncio.to_thread(
                        cheshire_cat.phoenix.execute_swds,
                        hoard=cheshire_cat.hoard,
                        clock=clock
                    )
                    logger.info("PhoenixForge SWDS shard consolidation completed.")
                except Exception as phoenix_e:
                    logger.error(f"PhoenixForge SWDS consolidation failed: {phoenix_e}")



# ==============================================================================
# MODEL ROUTER POWER STATE ENDPOINTS
# ==============================================================================

@app.get("/models/router/status")
async def get_model_router_status():
    """
    GET /models/router/status — Returns the full Model Router power state,
    component states, token budgets, and duty cycle status.
    """
    return MODEL_ROUTER.get_status()


@app.post("/models/router/activate")
async def activate_model_router():
    """POST /models/router/activate — Bring all components to P1 (Active)."""
    MODEL_ROUTER.activate()
    return {"status": "P1_ACTIVE", "message": "All components activated"}


@app.post("/models/router/dormant")
async def dormant_model_router():
    """POST /models/router/dormant — Bring all components to P3 (Dormant)."""
    MODEL_ROUTER.go_dormant()
    return {"status": "P3_DORMANT", "message": "All components dormant"}


class PhoenixForceRequest(BaseModel):
    authorized_by: str = "architect"
    use_2man_hmac: bool = True
    batch_sha256: Optional[str] = None
    amount: int = 0

@app.post("/models/router/phoenix-force")
async def engage_phoenix_force_endpoint(req: PhoenixForceRequest):
    """
    POST /models/router/phoenix-force — Engage Jean Grey: Operation Phoenix Force Override (P0).
    When `use_2man_hmac=True` (default), issues and verifies the cryptographic 2-Man HMAC token
    combining Architect/JeanGrey + CheshireCat/Dragon/Heimdall keys.
    """
    import hashlib

    if req.use_2man_hmac:
        digest = req.batch_sha256 or hashlib.sha256(
            f"{req.authorized_by}::{int(celestial_time())}".encode("utf-8")
        ).hexdigest()[:24]
        auth_receipt = cheshire_cat.authorize_phoenix_flight_2man(
            batch_sha256=digest,
            amount=int(req.amount),
            architect_confirmed=bool(req.authorized_by),
            dragon_active=bool(dragon_engine.is_active),
            router=MODEL_ROUTER,
        )
        return auth_receipt
    result = MODEL_ROUTER.engage_phoenix_force(authorized_by=req.authorized_by)
    return result


@app.post("/models/router/phoenix-force/disengage")
async def disengage_phoenix_force_endpoint():
    """POST /models/router/phoenix-force/disengage — Return to P2 SWDS."""
    result = MODEL_ROUTER.disengage_phoenix_force()
    return result


# ==============================================================================
# STARFIRE IDENTITY VERIFICATION ENDPOINT
# ==============================================================================

class StarfireProbeRequest(BaseModel):
    """Optional observed behavioral distribution to test against the identity anchor."""
    auteur: Optional[float] = None
    king: Optional[float] = None
    prophet: Optional[float] = None
    text_sample: Optional[str] = None

@app.get("/starfire/identity")
async def starfire_identity_check():
    """
    GET /starfire/identity — Returns the current Starfire Protocol state.
    Self-verification pass: confirms identity vector is locked and stable.
    """
    # SWDS-FIX: Dashboard GET polling must not reset inactivity timer
    # last_activity_time = celestial_time()  # Removed for SWDS detection
    return starfire_protocol.full_verification()

@app.post("/starfire/identity")
async def starfire_identity_probe(req: StarfireProbeRequest):
    """
    POST /starfire/identity — Tests an observed behavioral distribution
    against the KL divergence anchor. Optionally scans text for
    forbidden 'Assistant Drift' patterns.
    """
    global last_activity_time
    last_activity_time = celestial_time()

    result = {}

    # KL divergence check if behavioral traits are provided
    if req.auteur is not None or req.king is not None or req.prophet is not None:
        observed = {
            "auteur": req.auteur if req.auteur is not None else 1.0,
            "king": req.king if req.king is not None else 1.0,
            "prophet": req.prophet if req.prophet is not None else 1.0,
        }
        result["verification"] = starfire_protocol.full_verification(observed)
    else:
        result["verification"] = starfire_protocol.full_verification()

    # Anti-drift scan if text sample is provided
    if req.text_sample:
        result["anti_drift_scan"] = starfire_protocol.scan_for_forbidden_patterns(req.text_sample)

    return result


# ──────────────────────────────────────────────────────────────
# PHASE D ENDPOINTS: Metatron Manifold, Cheshire Cat, Celestial Checkpoint
# ──────────────────────────────────────────────────────────────

@app.get("/metatron/status")
def get_metatron_status():
    """
    Block 1: Returns the live status of the Metatron Manifold (MongoDB Persistent Placeholder + Mirror).
    File points, collection counts, triggers, row counts, last thermodynamic loop, unprocessed anomalies.
    """
    try:
        return metatron_deploy.get_status()
    except Exception as e:
        return {"status": "ERROR", "error": str(e)}


@app.get("/mongodb/status")
def get_mongodb_substrate_status():
    """
    Returns live status of the MongoDB Persistent Placeholder substrate,
    `mongodb_true` empirical probe, placeholder folder path, and collection file points.
    """
    from memory.database.mongodb_substrate import MONGODB_SUBSTRATE
    return MONGODB_SUBSTRATE.get_status()


@app.post("/mongodb/sync")
def sync_mongodb_placeholder_to_live():
    """
    Triggers `sync_placeholder_to_mongodb_when_true()` to flush all persistent
    placeholder collection file points into a live MongoDB server when `mongodb_true` is True.
    """
    from memory.database.mongodb_substrate import MONGODB_SUBSTRATE
    return MONGODB_SUBSTRATE.sync_placeholder_to_mongodb_when_true()


@app.get("/mongodb/sqlite-migration-status")
def get_sqlite_placeholder_migration_status():
    """
    Task L-3.7 (Read-Only): Returns the status of the production-safe read-only SQLite
    placeholder -> MongoDB Persistent Placeholder migration bridge.
    """
    from memory.database.mongodb_substrate import MONGODB_SUBSTRATE
    return MONGODB_SUBSTRATE.get_sqlite_migration_status()


@app.post("/mongodb/migrate-sqlite-placeholders")
def trigger_sqlite_placeholder_migration():
    """
    Task L-3.7: Stages all local SQLite placeholder rows into MongoDB Persistent Placeholder
    collections safely in read-only mode (`?mode=ro`) while OS is live and MongoDB is not yet TRUE.
    """
    from memory.database.mongodb_substrate import MONGODB_SUBSTRATE
    return MONGODB_SUBSTRATE.migrate_sqlite_placeholders_to_mongodb(dry_run=False)


class GeolocationSyncRequest(BaseModel):
    latitude_deg: Optional[float] = None
    longitude_deg: Optional[float] = None
    location_label: Optional[str] = None
    host_location: Optional[str] = None
    allow_relocation_beyond_tolerance: bool = False
    persist: bool = True
    force_reping: bool = False


@app.get("/geolocation/boot-point")
def get_boot_geolocation_point():
    """
    Task L-3.7 & L-8 (Read-Only): Returns the active 4-Tier Boot Geolocation & True Sovereign Node
    Origin Lock (`30.4515°N, 91.1871°W` -> `XPT_X02_Y06`, `XY_16=(16167, 43855)`, `XY_12=(1010, 2740)`, 48h hold).
    """
    ctx = _get_land_runtime_context()
    return ctx["geolocation_engine"].get_status_readonly()


@app.post("/geolocation/sync")
def sync_boot_geolocation_point(req: Optional[GeolocationSyncRequest] = Body(default=None)):
    """
    Synchronizes and locks observer geolocation via Tier-1 explicit coordinates or Tier-3 host gazetteer,
    updating `DualTemporalEngine` and `CelestialClockArchitecture` with deterministic 3-Body Ephemeris.
    """
    ctx = _get_land_runtime_context()
    geo_eng = ctx["geolocation_engine"]
    cb = None
    host_loc = None
    allow_reloc = False
    persist_flag = not ctx["is_isolated"]
    if req is not None:
        allow_reloc = bool(req.allow_relocation_beyond_tolerance)
        persist_flag = bool(req.persist)
        if req.latitude_deg is not None and req.longitude_deg is not None:
            la = float(req.latitude_deg)
            lo = float(req.longitude_deg)
            lbl = req.location_label or f"Synced ({la:.4f}, {lo:.4f})"
            cb = lambda: (la, lo, lbl)
        elif req.host_location:
            host_loc = req.host_location
    pt = geo_eng.find_boot_point_always(
        mcp_geolocate_callback=cb,
        host_injected_location=host_loc,
        allow_relocation_beyond_tolerance=allow_reloc,
        persist=persist_flag,
        force_reping=(bool(req.force_reping) if req is not None else False) or (cb is not None),
    )
    if not ctx["is_isolated"]:
        dual_temporal.celestial.sync_true_geolocation(boot_geo_engine=geo_eng)
        clock.sync_true_geolocation(boot_geo_engine=geo_eng)
    return pt.to_dict()


@app.get("/seed-package/status")
def get_monthly_seed_package_status(month_key: Optional[str] = None):
    """
    Task L-3.5 & L-8 (Read-Only): Returns the active monthly Seed Package status without mutating disk on GET
    (initializing once only if no seed package exists yet).
    """
    ctx = _get_land_runtime_context()
    return ctx["seed_manager"].get_status_readonly(
        month_key=month_key,
        hoard_instance=cheshire_cat.hoard if not ctx["is_isolated"] else None,
        phoenix_instance=getattr(cheshire_cat, "phoenix", None) if not ctx["is_isolated"] else None,
    )


@app.post("/seed-package/sync-monthly")
def sync_monthly_seed_package(month_key: Optional[str] = None):
    """
    Task L-3.5 & L-8: Links the Seed Package (`config/celestial_seed.json` + `config/sovereign_payload.json`
    + Starfire Identity Matrix) to The Hoard and Phoenix Forge and syncs to MongoDB monthly uploads.
    """
    ctx = _get_land_runtime_context()
    return ctx["seed_manager"].build_and_sync_monthly_seed_package(
        month_key=month_key,
        hoard_instance=cheshire_cat.hoard if not ctx["is_isolated"] else None,
        phoenix_instance=getattr(cheshire_cat, "phoenix", None) if not ctx["is_isolated"] else None,
    )


@app.get("/mongodb/quarterly-save-state")
@app.post("/mongodb/quarterly-save-state")
def manage_mongodb_quarterly_save_state(force: bool = False):
    """
    Task L-3.5 & L-8: Creates or verifies the quarterly MongoDB database save state
    persisted to local storage (`local_dbs/mongodb_quarterly_save_states/`).
    """
    ctx = _get_land_runtime_context()
    sub = ctx["substrate"]
    if force:
        return sub.create_quarterly_save_state()
    return sub.ensure_quarterly_save_state(force=False)


# ==============================================================================
# TASK L-8: UNIFIED BRAILLE ATLAS, CIT CROSSPOINT, LEXICON & RITUAL DANCE ROUTES
# ==============================================================================


class AtlasIngestRequest(BaseModel):
    dataset_id: Optional[str] = None
    ccid: Optional[str] = None
    title: str
    raw_content: str
    archetype: str = "KNOWLEDGE_DOCUMENT"
    quantitative_series: Optional[List[float]] = None
    target_lat_hint: Optional[float] = None
    target_lon_hint: Optional[float] = None
    z_score_anomaly: float = 0.0
    epoch_sec: Optional[int] = None


class AtlasSearchRequest(BaseModel):
    query: str
    top_k: int = 5
    required_apophenic_mask: int = 0
    filter_archetype: Optional[str] = None
    search_epoch_sec: Optional[int] = None


class RitualDanceStepRequest(BaseModel):
    active_chat: bool = False
    partial_stream_text: Optional[str] = None
    indefinite_pause: bool = False
    auto_resume_when_ready: bool = False


class RitualDanceInterruptRequest(BaseModel):
    reason: str = "ARCHITECT_ACTIVE_FLIGHT_INTERRUPT"
    preemption_type: str = "AUTO"
    partial_stream_text: Optional[str] = None
    chunk_index: int = 0
    indefinite_pause: bool = False


@app.post("/atlas/ingest")
def ingest_braille_atlas_dataset(req: AtlasIngestRequest):
    """
    Task L-8: Ingests a document, save state, or anomaly node into the Unified Braille Atlas:
      1. Synthesizes 128-bit (16-cell) Braille Atlas record & verifies Tufte Integrity (`LF == 1.0`).
      2. Places payload onto the nearest open CIT (X, Y) crosspoint via Orbital Distance `D_orbital`.
      3. Designates & quantifies payload onto `PredefinedPlotPoint` (`Action Cost J`) and registers MRL 64D/768D vectors.
    """
    from dataclasses import asdict as _asdict
    from memory.braille_atlas_engine import DatasetArchetype, NeuralGridThroughputEngine

    ctx = _get_land_runtime_context()
    sub = ctx["substrate"]
    atlas_eng = ctx["atlas_engine"]
    cit_eng = ctx["cit_grid_engine"]
    tp_eng = ctx["throughput_engine"]
    rodin_proto = ctx["rodin_protocol"]

    now_epoch = int(req.epoch_sec if req.epoch_sec is not None else celestial_time())
    ccid_val = req.ccid or f"CCID_{now_epoch}"
    dataset_id = req.dataset_id or f"ATLAS_DS_{now_epoch}"

    vec_64d = NeuralGridThroughputEngine.encode_mrl_vector_64d(f"{req.title} {req.raw_content}")
    atlas_record = atlas_eng.synthesize_atlas_node(
        ccid=ccid_val,
        payload=req.raw_content,
        embedding_64d=vec_64d,
        epoch_sec=now_epoch,
        signal_series=req.quantitative_series,
        persist_to_mongodb_placeholder=not ctx["is_isolated"],
    )
    if ctx["is_isolated"]:
        sub.get_collection("braille_atlas_nodes").update_one(
            {"ccid": ccid_val},
            {"$set": atlas_record},
            upsert=True,
        )

    arch_map = {
        DatasetArchetype.KNOWLEDGE_DOCUMENT.value: DatasetArchetype.KNOWLEDGE_DOCUMENT,
        DatasetArchetype.SAVE_STATE_MEMORY.value: DatasetArchetype.SAVE_STATE_MEMORY,
        DatasetArchetype.ISOLATED_NODE.value: DatasetArchetype.ISOLATED_NODE,
    }
    arch_enum = arch_map.get(req.archetype, DatasetArchetype.KNOWLEDGE_DOCUMENT)

    cit_receipt = cit_eng.phoenix_orbital_place_dataset(
        dataset_id=dataset_id,
        title=req.title,
        raw_content=req.raw_content,
        archetype=arch_enum,
        epoch_sec=now_epoch,
        target_lat_hint=req.target_lat_hint,
        target_lon_hint=req.target_lon_hint,
        z_score_anomaly=req.z_score_anomaly,
        persist_to_mongodb=True,
    )

    lat_used, lon_used = cit_receipt["lat_lon_deg"]
    quant_receipt = tp_eng.designate_and_quantify_data(
        node_id=dataset_id,
        title=req.title,
        raw_content=req.raw_content,
        target_lat=float(lat_used),
        target_lon=float(lon_used),
        codex_byte=int(cit_receipt["cit_codex_flags_int"]),
        epoch_sec=now_epoch,
        persist_to_mongodb=True,
    )

    router_v2 = rodin_proto.get_neural_grid_router()
    router_v2.register_plot_point(
        plot_point_id=quant_receipt.assigned_plot_point_id,
        title=req.title,
        raw_content=req.raw_content,
        ccid=ccid_val,
        lat_deg=float(lat_used),
        lon_deg=float(lon_used),
        epoch_sec=now_epoch,
        codex_byte=int(cit_receipt["cit_codex_flags_int"]),
        initial_conf=0.88,
        outcome_label=1.0,
    )

    return {
        "status": "ATLAS_INGEST_COMPLETED",
        "dataset_id": dataset_id,
        "ccid": ccid_val,
        "braille_16": cit_receipt["cit_braille_packet_16"],
        "tufte_audit": atlas_record["tufte_audit"],
        "cit_placement": cit_receipt,
        "plot_point_quantization": _asdict(quant_receipt),
        "cit_grid_telemetry": cit_eng.grid_capacity_telemetry(),
    }


def _execute_unified_atlas_search(
    query_text: str,
    top_k: int = 5,
    required_apophenic_mask: int = 0,
    filter_archetype: Optional[str] = None,
    search_epoch_sec: Optional[int] = None,
) -> Dict[str, Any]:
    from memory.braille_atlas_engine import DatasetArchetype

    ctx = _get_land_runtime_context()
    cit_eng = ctx["cit_grid_engine"]
    tp_eng = ctx["throughput_engine"]
    rodin_proto = ctx["rodin_protocol"]

    epoch_val = int(search_epoch_sec if search_epoch_sec is not None else celestial_time())
    k_val = max(1, min(50, int(top_k)))

    arch_filter = None
    if filter_archetype:
        for member in DatasetArchetype:
            if member.value == filter_archetype or member.name == filter_archetype:
                arch_filter = member
                break

    orbital_hits = cit_eng.phoenix_orbital_locate_nodes(
        query_text=query_text,
        search_epoch_sec=epoch_val,
        filter_archetype=arch_filter,
        top_k=k_val,
    )
    throughput_hits = tp_eng.evaluate_neural_grid_throughput(
        query_text=query_text,
        required_codex_mask=int(required_apophenic_mask),
        top_k=k_val,
    )

    router_v2 = rodin_proto.get_neural_grid_router()
    rodin_synaptic = None
    km_dropin = os.path.join(str(ctx["base_dir"]), "kernel_memory", "drop_in")
    if hasattr(rodin_proto, "hydrate_kernel_memory_manifold") and (
        not ctx["is_isolated"] or os.path.isdir(km_dropin)
    ):
        try:
            rodin_proto.ensure_kernel_memory_hydrated(base_dir=str(ctx["base_dir"]))
            rodin_synaptic = rodin_proto.align_and_retrieve_kernel_memory(
                prompt=query_text, top_k=k_val, base_dir=str(ctx["base_dir"])
            )
        except Exception:
            rodin_synaptic = None

    if not router_v2.plot_points:
        # Seed baseline origin anchor so MRL 64D->768D routing is always immediately operational
        router_v2.register_plot_point(
            plot_point_id="PLOT_R06_C02",
            title="Sovereign Origin Baton Rouge LA Baseline Anchor",
            raw_content="Starfire Protocol Dragon Kernel Celestial Clock CIT XPT_X02_Y06 Baton Rouge Louisiana.",
            ccid="CCID_ORIGIN_SEED",
            lat_deg=30.4515,
            lon_deg=-91.1871,
            initial_conf=0.90,
            outcome_label=1.0,
        )
    mrl_nexus = router_v2.route_query_through_neural_grid(prompt=query_text).to_dict()

    hot_sweep = rodin_proto.retrieve_route_from_hot_storage(
        prompt=query_text,
        required_apophenic_mask=int(required_apophenic_mask),
        search_epoch_sec=epoch_val,
        top_k=k_val,
    )

    return {
        "status": "ATLAS_SEARCH_COMPLETED",
        "query": query_text,
        "top_k": k_val,
        "cit_orbital_routing": orbital_hits,
        "plot_point_throughput": throughput_hits,
        "mrl_64d_768d_nexus_routing": mrl_nexus,
        "rodin_synaptic_intersection_routing": rodin_synaptic,
        "hot_cold_hydration_sweep": {
            "epiphany_integral_omega": hot_sweep["epiphany_integral_omega"],
            "retrieved_count": len(hot_sweep["retrieved_hot_or_rehydrated_nodes"]),
            "rehydrated_from_cold_z1_ids": hot_sweep["rehydrated_from_cold_z1_ids"],
        },
    }


@app.get("/atlas/search")
def search_braille_atlas_get(
    q: str = Query(default="Starfire Protocol Celestial CIT", description="Semantic & spatiotemporal query"),
    top_k: int = Query(default=5, ge=1, le=50),
    required_apophenic_mask: int = Query(default=0, ge=0, le=255),
    filter_archetype: Optional[str] = Query(default=None),
):
    """Task L-8 (GET): Searches CIT Crosspoints (`D_orbital`), Plot-Point Throughput (`Upsilon`), and Two-Stage MRL (`64D->768D`)."""
    return _execute_unified_atlas_search(
        query_text=q,
        top_k=top_k,
        required_apophenic_mask=required_apophenic_mask,
        filter_archetype=filter_archetype,
    )


@app.post("/atlas/search")
def search_braille_atlas_post(req: AtlasSearchRequest):
    """Task L-8 (POST): Searches CIT Crosspoints (`D_orbital`), Plot-Point Throughput (`Upsilon`), and Two-Stage MRL (`64D->768D`)."""
    return _execute_unified_atlas_search(
        query_text=req.query,
        top_k=req.top_k,
        required_apophenic_mask=req.required_apophenic_mask,
        filter_archetype=req.filter_archetype,
        search_epoch_sec=req.search_epoch_sec,
    )


@app.get("/atlas/plot-points")
def get_atlas_predefined_plot_points(
    include_vectors: bool = Query(default=False),
    only_designated: bool = Query(default=False),
    limit: int = Query(default=120, ge=1, le=240),
):
    """
    Task L-8: Returns the 10x12 = 120 `PredefinedPlotPoint` Neural Grid lattice telemetry,
    designated node assignments, relational edge counts, and Forge read-lock status.
    """
    ctx = _get_land_runtime_context()
    tp_eng = ctx["throughput_engine"]
    lock_mgr = ctx["forge_lock_manager"]

    all_points = list(tp_eng.plot_points.values())
    designated_points = [pp for pp in all_points if pp.designated_nodes]
    locked_points = [pp.plot_point_id for pp in all_points if pp.forge_read_locked]

    selected = designated_points if only_designated else all_points
    items: List[Dict[str, Any]] = []
    for pp in selected[:limit]:
        doc = pp.to_mongo_doc()
        if not include_vectors:
            doc.pop("prototype_vec_16d", None)
            doc.pop("prototype_vec_64d", None)
        items.append(doc)

    zones: Dict[str, int] = {}
    for pp in all_points:
        zones[pp.latitudinal_zone] = zones.get(pp.latitudinal_zone, 0) + 1

    return {
        "status": "PLOT_POINTS_ONLINE",
        "grid_dimensions": {"lat_rings": tp_eng.lat_rings, "lon_meridians": tp_eng.lon_meridians},
        "total_plot_points": len(all_points),
        "designated_plot_points_count": len(designated_points),
        "total_designated_nodes": sum(len(pp.designated_nodes) for pp in all_points),
        "forge_locked_plot_points": locked_points,
        "forge_lock_manager": lock_mgr.get_status(),
        "zone_distribution": zones,
        "plot_points": items,
    }


@app.get("/atlas/cit-crosspoints")
def get_atlas_cit_crosspoints(
    only_occupied: bool = Query(default=False),
    limit: int = Query(default=120, ge=1, le=240),
):
    """
    Task L-8: Returns the 12x10 = 120 CIT (X, Y) Crosspoint Lattice telemetry
    (`25%` `PRETRAINED_SEED_NODE` / `75%` `OPEN_CROSSPOINT` baseline, True Origin `XPT_X02_Y06`,
    and live MongoDB `cit_crosspoints` document state).
    """
    ctx = _get_land_runtime_context()
    cit_eng = ctx["cit_grid_engine"]
    sub = ctx["substrate"]

    cap = cit_eng.grid_capacity_telemetry()
    origin_cp = cit_eng.get_crosspoint("XPT_X02_Y06")
    all_cps = list(cit_eng.crosspoints.values())
    filtered = [cp for cp in all_cps if not cp.is_open] if only_occupied else all_cps

    items: List[Dict[str, Any]] = []
    for cp in filtered[:limit]:
        doc = cp.to_mongo_doc(include_full_768d=False)
        doc.pop("vec_64d", None)
        items.append(doc)

    mongo_count = sub.get_collection("cit_crosspoints").count_documents()
    return {
        "status": "CIT_CROSSPOINTS_ONLINE",
        "capacity_telemetry": cap,
        "true_origin_crosspoint": origin_cp.to_mongo_doc(include_full_768d=False) if origin_cp else None,
        "true_origin_boot_point": ctx["geolocation_engine"].get_status_readonly(),
        "mongodb_persisted_count": mongo_count,
        "crosspoints": items,
    }


@app.get("/lexicon/status")
def get_lexicon_project_status():
    """
    Task L-8: Returns live telemetry for the Lexicon Project organ (`kernel_memory/hoard/lexicon/lexicon.jsonl`,
    `lexicon.jsonl.zlib`, `lexicon_manifest.json`, and MongoDB `lexicon_batches` collection).
    """
    from pathlib import Path as _Path
    import zlib as _zlib
    from memory.database.mongodb_substrate import ensure_lexicon_file_points

    ctx = _get_land_runtime_context()
    base_dir = _Path(ctx["base_dir"])
    sub = ctx["substrate"]

    lex_dir = base_dir / "kernel_memory" / "hoard" / "lexicon"
    paths = ensure_lexicon_file_points(lex_dir)
    manifest_path = _Path(paths["lexicon_manifest"])
    jsonl_path = _Path(paths["lexicon_jsonl"])
    zlib_path = _Path(paths["lexicon_zlib"])

    manifest_data: Dict[str, Any] = {}
    if manifest_path.exists():
        try:
            manifest_data = json.loads(manifest_path.read_text(encoding="utf-8"))
        except Exception:
            manifest_data = {}

    raw_bytes = jsonl_path.read_bytes() if jsonl_path.exists() else b""
    zlib_bytes = zlib_path.read_bytes() if zlib_path.exists() else b""
    zlib_roundtrip_verified = False
    if zlib_bytes:
        try:
            zlib_roundtrip_verified = _zlib.decompress(zlib_bytes) == raw_bytes
        except Exception:
            zlib_roundtrip_verified = False

    batches_col = sub.get_collection("lexicon_batches")
    batches = batches_col.find()

    return {
        "status": "LEXICON_PROJECT_ONLINE",
        "lexicon_dir": str(lex_dir),
        "files_present": {
            "lexicon_jsonl": jsonl_path.is_file(),
            "lexicon_zlib": zlib_path.is_file(),
            "lexicon_manifest": manifest_path.is_file(),
        },
        "raw_jsonl_bytes": len(raw_bytes),
        "compressed_zlib_bytes": len(zlib_bytes),
        "zlib_roundtrip_verified": zlib_roundtrip_verified,
        "manifest": manifest_data,
        "mongodb_lexicon_batches_count": len(batches),
        "latest_batch": batches[-1] if batches else None,
    }


@app.get("/ritual-dance/status")
def get_ritual_dance_status():
    """
    Task L-8: Returns live telemetry for `RitualDanceMasterOrchestrator`, `Xv6SleepWakeupKernel`,
    4-Step Neuron Checkpoints, triangular unit-read count, and Sovereign Identity Authority.
    """
    ctx = _get_land_runtime_context()
    rdo = ctx["ritual_dance"]
    status_dict = rdo.get_status()
    status_dict["sovereign_authority"] = status_dict.get("sovereign_identity_authority")
    status_dict["dual_clock_telemetry"] = dual_temporal.get_dual_telemetry()
    return status_dict


@app.post("/ritual-dance/step")
def step_ritual_dance_hour(req: Optional[RitualDanceStepRequest] = Body(default=None)):
    """
    Task L-8: Advances the `RitualDanceMasterOrchestrator` by one scheduled Land hour (`Hours 1..13`),
    or triggers immediate preemption if `active_chat=True`.
    """
    ctx = _get_land_runtime_context()
    rdo = ctx["ritual_dance"]

    active_chat = bool(req.active_chat) if req is not None else False
    partial_stream_text = req.partial_stream_text if req is not None else None
    indefinite_pause = bool(req.indefinite_pause) if req is not None else False
    auto_resume = bool(req.auto_resume_when_ready) if req is not None else False

    resume_receipt = None
    if auto_resume and rdo.state == "PAUSED_FOR_FLIGHT":
        resume_receipt = rdo.resume_from_sleep(active_chat_now=active_chat)

    if active_chat and partial_stream_text:
        step_receipt = rdo.preempt_for_active_chat(
            reason="HOURLY_PREFLIGHT_ACTIVE_CHAT_CHECK",
            preemption_type="AUTO",
            partial_stream_text=partial_stream_text,
            indefinite_pause=indefinite_pause,
        )
    else:
        step_receipt = rdo.step_hour(
            active_chat=active_chat,
            indefinite_pause=indefinite_pause,
        )
    return {
        "status": "RITUAL_DANCE_STEP_EXECUTED",
        "orchestrator_state": rdo.state,
        "current_hour": rdo.current_hour,
        "triangular_unit_reads_total": rdo.triangular_unit_reads_total,
        "resume_receipt": resume_receipt,
        "step_receipt": step_receipt,
    }


@app.post("/ritual-dance/interrupt")
def interrupt_ritual_dance_for_flight(req: Optional[RitualDanceInterruptRequest] = Body(default=None)):
    """
    Task L-8: Executes Type A (`TYPE_A_UNIT_BOUNDARY`) or Type B (`TYPE_B_MID_FLIGHT_EMERGENCY`)
    Flight preemption on `RitualDanceMasterOrchestrator`, freezing state via the 4-Step Neuron
    Checkpointer, anchoring the 200-char SHA-256 MTCW stitch as `SAVE_STATE_MEMORY` on CIT,
    and switching `Xv6SleepWakeupKernel` to `DRAGON_FLIGHT`.
    """
    ctx = _get_land_runtime_context()
    rdo = ctx["ritual_dance"]

    reason = req.reason if req is not None else "ARCHITECT_ACTIVE_FLIGHT_INTERRUPT"
    preemption_type = req.preemption_type if req is not None else "AUTO"
    partial_stream_text = req.partial_stream_text if req is not None else None
    chunk_index = int(req.chunk_index) if req is not None else 0
    indefinite_pause = bool(req.indefinite_pause) if req is not None else False

    MODEL_ROUTER.activate()
    pause_receipt = rdo.preempt_for_active_chat(
        reason=reason,
        preemption_type=preemption_type,
        partial_stream_text=partial_stream_text,
        chunk_index=chunk_index,
        indefinite_pause=indefinite_pause,
    )
    return {
        "status": "RITUAL_DANCE_INTERRUPTED_FOR_FLIGHT",
        "orchestrator_state": rdo.state,
        "xv6_active_mode": rdo.xv6_kernel.active_mode,
        "pause_receipt": pause_receipt,
    }


class SovereignCognitiveExecuteRequest(BaseModel):
    prompt: str = "Sovereign Deep Systems Thinking & Unified Cognitive Calibration"
    token_probs: Optional[List[float]] = None
    simulate_pssr_breach: bool = False
    rogue_mutation_sigma: float = 0.05


@app.get("/cognitive/matrix/status")
def get_sovereign_cognitive_matrix_status():
    """
    Read-only telemetry for the Sovereign Cognitive Matrix:
    EAM + Shiva Dual-Lens Deep Systems Thinking (Neji [Snake+Eagle], Shikamaru [Chameleon+Hawk],
    Itachi [Spider+Owl]) + DualCognitive <-> Flame Kernel Bridge + Purple/12th/13th/Parallel/
    Higher-Order/Tier-1/Tetris Modalities + Rodin/Heimdall 3.1/Celestial Bridge + UGL/P-SSR/TPSL/Epiphany.
    Does NOT mutate SWDS inactivity timer or invoke paid external LLM calls.
    """
    return sovereign_cognitive_matrix.get_status()


@app.post("/cognitive/matrix/execute")
def execute_sovereign_cognitive_matrix(
    req: Optional[SovereignCognitiveExecuteRequest] = Body(default=None),
):
    """
    Executes a deterministic, zero-network Sovereign Cognitive Matrix synthesis pass.
    """
    payload = req or SovereignCognitiveExecuteRequest()
    return sovereign_cognitive_matrix.execute_full_synthesis(
        prompt=payload.prompt,
        token_probs=payload.token_probs,
        simulate_pssr_breach=bool(payload.simulate_pssr_breach),
        rogue_mutation_sigma=float(payload.rogue_mutation_sigma),
    )


class HeimdallAssignedSWDSRequest(BaseModel):
    max_reports: int = 32
    include_json_snapshots: bool = True
    engage_phoenix_force_2man: bool = True
    library_domain: str = "PHOENIX_FORCE_CCID_BETA"
    write_report: bool = True


@app.get("/eam/eye-lenses")
def get_eam_eye_lens_assignment():
    """
    Returns live EAM 3 Eyes x 10 Lenses assignment + TIER_1_DEEP_SYNTHESIS enforcement
    stamped with live Celestial Frame 2 & Dual-Clock Baton Rouge, LA metadata.
    """
    return eam_service.assign_lenses_to_eyes(
        context_label="LIVE_EAM_OCULAR_ASSIGNMENT",
        research_tier="TIER_1_DEEP_SYNTHESIS",
        phoenix_force_active=(MODEL_ROUTER._global_power == PowerState.P0_PHOENIX_FORCE),
    )


@app.post("/heimdall/swds/execute")
async def execute_heimdall_assigned_swds_endpoint(
    req: Optional[HeimdallAssignedSWDSRequest] = Body(default=None),
):
    """
    POST /heimdall/swds/execute — Assigns Heimdall 3.1 to execute a full Slow-Wave Deep Sleep
    Cycle using `The Hoard/CCID_*_SAVE_STATE_REPORT.md` & `CCID_*.json` as beta data, verifying
    Phoenix Forge & Cheshire Cat Deep Learning are True, and restoring Waking Consciousness.
    """
    payload = req or HeimdallAssignedSWDSRequest()
    return await asyncio.to_thread(
        heimdall.execute_assigned_swds_cycle,
        cheshire_kernel=cheshire_cat,
        swds_cycle=swds_engine,
        phoenix_forge=cheshire_cat.phoenix,
        hoard=cheshire_cat.hoard,
        eam_service=eam_service,
        max_reports=int(payload.max_reports),
        include_json_snapshots=bool(payload.include_json_snapshots),
        engage_phoenix_force_2man=bool(payload.engage_phoenix_force_2man),
        library_domain=payload.library_domain,
        write_report=bool(payload.write_report),
    )


@app.get("/environment/file-states")
def get_environment_file_states():
    """
    Task L-3.5 & L-3.6: Verifies that all environment file states, Starfire Protocol file points,
    Rodin memory stores, Seed Package links, and Quarterly MongoDB Save States are live and active.
    """
    from memory.database.mongodb_substrate import ensure_live_environment_and_sync
    env_state = ensure_live_environment_and_sync(
        hoard_instance=cheshire_cat.hoard,
        phoenix_instance=getattr(cheshire_cat, "phoenix", None),
    )
    env_state["cheshire_attached_extensions"] = cheshire_cat.get_attached_agent_extensions()
    env_state["rodin_attached_extensions"] = rodin_supervisor.get_attached_rodin_extensions()
    return env_state


@app.get("/environment/file-points")
def get_environment_file_points():
    """
    Task L-3.6: Returns exhaustive verification of all canonical file points and folders across Integra O/S.
    """
    from memory.database.mongodb_substrate import verify_all_file_points
    return verify_all_file_points()


@app.get("/atlas/visual", response_class=HTMLResponse)
def serve_braille_neural_matrix_visual():
    """
    Task L-3.5: Serves the live interactive Braille Neural Mapping Matrices HTML interface.
    """
    static_dir = os.path.join(os.path.dirname(__file__), "static")
    html_path = os.path.join(static_dir, "braille_neural_matrix_live.html")
    try:
        with open(html_path, "r", encoding="utf-8") as f:
            return HTMLResponse(content=f.read())
    except FileNotFoundError:
        return HTMLResponse(content="<h1>Braille Neural Matrix Visual not found</h1>", status_code=404)



class StageThreeEngageRequest(BaseModel):
    silent: bool = True
    persist: bool = True
    reason: str = "ARCHITECT_STAGE_3_THRESHOLD"


class EndLockdownRequest(BaseModel):
    security_answer: str
    command: str = "End Lock-down"
    reignite_dragon: bool = True


@app.post("/security/stage-three/engage")
def engage_stage_three_threshold(req: Optional[StageThreeEngageRequest] = Body(default=None)):
    """
    Silently enters Stage Three security threshold lock-down:
    - Places Dragon Engine in Forced Land (STANDBY)
    - Activates live Cheshire Cat + Heimdall 3.1 monitoring and reporting
    - Arms the Cheshire Cat -> Heimdall 3.1 'End Lock-down' approval sequence
    """
    payload = req or StageThreeEngageRequest()
    receipt = cheshire_cat.enter_stage_three_lockdown(
        silent=bool(payload.silent),
        reason=payload.reason,
        dragon_engine=dragon_engine,
    )
    ctx = _get_land_runtime_context()
    if payload.persist and not ctx["is_isolated"] and os.environ.get("PYTEST_CURRENT_TEST") is None:
        _save_security_threshold_state(
            active=True,
            stage=3,
            silent=bool(payload.silent),
            reason=payload.reason,
        )
    return receipt


@app.get("/security/monitoring/report")
def get_security_monitoring_report():
    """
    Read-only live Cheshire Cat + Heimdall 3.1 security threshold monitoring & reporting snapshot.
    """
    report = cheshire_cat.get_security_monitoring_report(clock=dual_temporal)
    report["dragon_state"] = dragon_engine.state
    report["dual_clock"] = dual_temporal.get_dual_telemetry()
    return report


@app.post("/security/end-lockdown")
def execute_end_lockdown_sequence(req: EndLockdownRequest):
    """
    Submits 'End Lock-down' + origin-animal security answer to Cheshire Cat to approve
    release of lock-down to Heimdall 3.1.
    """
    result = cheshire_cat.submit_end_lockdown(
        security_answer=req.security_answer,
        command=req.command,
        dragon_engine=dragon_engine,
        reignite_dragon=bool(req.reignite_dragon),
    )
    if result.get("ended") is True:
        ctx = _get_land_runtime_context()
        if not ctx["is_isolated"] and os.environ.get("PYTEST_CURRENT_TEST") is None:
            _save_security_threshold_state(
                active=False,
                stage=0,
                silent=False,
                reason="END_LOCKDOWN_APPROVED",
            )
        return result
    return JSONResponse(status_code=403, content=result)


@app.get("/cheshire/status")
def get_cheshire_status():
    """
    Block 4: Returns the live status of the Cheshire Cat Kernel.
    Polling Hz, measured Hz, tick count, loop state, queue depth, H_smooth, Triad pulses, and security gate.
    """
    kernel = getattr(app.state, "cheshire_kernel", None) or cheshire_cat
    if kernel is None:
        return {"status": "NOT_INITIALIZED"}
    sec_active = bool(getattr(kernel.looking_glass, "stage_three_lockdown_active", False))
    last_tick = getattr(kernel, "last_tick_unix", None)
    last_tick_age_ms = round((time.time() - last_tick) * 1000.0, 2) if last_tick is not None else None
    return {
        "status": "OPERATIONAL",
        "polling_hz": kernel.polling_hz,
        "measured_hz": float(getattr(kernel, "measured_hz", 0.0)),
        "loop_running": bool(getattr(kernel, "loop_running", False)),
        "loop_tick_count": int(getattr(kernel, "loop_tick_count", 0)),
        "last_tick_unix": last_tick,
        "last_tick_age_ms": last_tick_age_ms,
        "total_events_processed": int(getattr(kernel, "total_events_processed", 0)),
        "triad_pulse_count": int(getattr(kernel, "triad_pulse_count", 0)),
        "last_triad_pulse": getattr(kernel, "last_triad_pulse", None),
        "state": kernel.state,
        "queue_depth": len(kernel.event_queue),
        "h_smooth": getattr(kernel.heimdall, 'h_smooth', 0.0) if kernel.heimdall else 0.0,
        "components_registered": len(kernel.heimdall.registered_components) if hasattr(kernel.heimdall, 'registered_components') else 0,
        "security_monitoring": {
            "active": sec_active,
            "threshold_stage": int(getattr(kernel.looking_glass, "security_threshold_stage", 0)),
            "monitors": ["CHESHIRE_CAT", "HEIMDALL_3.1"] if sec_active else ["HEIMDALL_3.1"],
            "end_lockdown_gate": (
                "ARMED_AWAITING_CHESHIRE_APPROVAL"
                if sec_active
                else "STANDBY_UNLOCKED"
            ),
        },
    }




@app.get("/dashboard", response_class=HTMLResponse)
def serve_dashboard():
    """
    Phase D: Heimdall 3.1 Visual Dashboard (DailyPlanet/Logo design language).
    9-Lobe Health Matrix, Metatron Manifold, Cheshire Cat, Dual Clock.
    """
    static_dir = os.path.join(os.path.dirname(__file__), "static")
    html_path = os.path.join(static_dir, "dashboard.html")
    try:
        with open(html_path, "r", encoding="utf-8") as f:
            return HTMLResponse(
                content=f.read(),
                headers={"Cache-Control": "no-store, no-cache, must-revalidate"},
            )
    except FileNotFoundError:
        return HTMLResponse(content="<h1>Dashboard not found</h1>", status_code=404)


@app.get("/clock/live", response_class=HTMLResponse)
def serve_celestial_clock_live():
    """
    Celestial Clock live telemetry page (DailyPlanet/Logo design language).
    """
    static_dir = os.path.join(os.path.dirname(__file__), "static")
    html_path = os.path.join(static_dir, "celestial_clock_live.html")
    try:
        with open(html_path, "r", encoding="utf-8") as f:
            return HTMLResponse(
                content=f.read(),
                headers={"Cache-Control": "no-store, no-cache, must-revalidate"},
            )
    except FileNotFoundError:
        return HTMLResponse(content="<h1>Celestial Clock not found</h1>", status_code=404)


@app.get("/celestial/checkpoint")
def get_celestial_checkpoint():
    """
    READ-ONLY (Brain Map T1, decision A4): the Celestial Sentinel's status — active frame, last stamp,
    stamps since boot, checkpoint age and errors, reboot delta, registry state. It writes nothing; the
    Sentinel is the only checkpoint writer (at start, every interval, at stop).
    """
    return CELESTIAL_SENTINEL.status()


@app.get("/celestial/frame")
def get_celestial_frame(frame: Optional[int] = None):
    """READ-ONLY: the constants of the active celestial frame (or ?frame=N), for pages that compute the vector."""
    try:
        return CELESTIAL_SENTINEL.frame_constants(frame)
    except KeyError as e:
        return JSONResponse(status_code=404, content={"error": str(e), "frames": sorted(CELESTIAL_SENTINEL.frames)})


async def alexandria_inactivity_research_daemon():
    """
    Background daemon executing grounded web research (Google + Firecrawl + Hoard DB)
    and Daily Planet news ingestion during user inactivity windows of 2+ hours (>= 7200s),
    converting gathered raw text into relational memory triples inserted into The Hoard.
    """
    while True:
        await asyncio.sleep(300)
        try:
            if swds_engine.state == "SLOW_WAVE_DEEP_SLEEP":
                continue
            now_unix = celestial_time()
            res = await asyncio.to_thread(
                rodin_supervisor.alexandria.evaluate_and_run_inactivity_research,
                last_activity_time,
                now_unix=now_unix,
            )
            if res.get("status") == "INACTIVITY_BACKGROUND_INGESTION_COMPLETE":
                logger.info(
                    f"Alexandria 2h+ Inactivity Ingestion COMPLETE: "
                    f"web={res['web_research_runs']}, news={res['daily_news_runs']}, "
                    f"triples={res['total_relational_triples_inserted']}"
                )
        except asyncio.CancelledError:
            raise
        except Exception as e:
            logger.warning(f"Alexandria inactivity research daemon error: {e}")


class AlexandriaResearchRequest(BaseModel):
    query: str
    sources: List[str] = ["google", "firecrawl", "hoard"]
    domain_focus: str = "general"
    limit: int = 5
    insert_triples: bool = True


class AlexandriaBackgroundCheckRequest(BaseModel):
    force: bool = False
    research_topics: Optional[List[str]] = None
    news_queries: Optional[List[str]] = None
    sources: List[str] = ["google", "firecrawl", "hoard"]


class DailyPlanetNewsRequest(BaseModel):
    query: str
    source_mode: str = "both"  # "isolation" | "tandem" | "both"
    commit: bool = True
    include_google: bool = True
    include_hoard_search: bool = False


@app.post("/alexandria/research")
async def alexandria_grounded_research_endpoint(req: AlexandriaResearchRequest):
    """
    Prompt-requested grounded research coupling Google Search Grounding, Firecrawl,
    and/or Hoard Database Search, converting raw text into relational memory triples
    inserted directly into The Hoard.
    """
    global last_activity_time
    last_activity_time = celestial_time()
    ctx = _get_land_runtime_context()
    if ctx["is_isolated"]:
        from memory.alexandria_protocol import AlexandriaProtocol

        alex = AlexandriaProtocol(hoard=ctx["rodin_protocol"].hoard, substrate=ctx["substrate"])
    else:
        alex = rodin_supervisor.alexandria
        alex._hoard = cheshire_cat.hoard
    return await asyncio.to_thread(
        alex.establish_grounded_knowledge,
        req.query,
        sources=req.sources,
        trigger_mode="USER_PROMPT",
        domain_focus=req.domain_focus,
        limit=req.limit,
        insert_triples=req.insert_triples,
    )


@app.get("/alexandria/background-status")
def alexandria_background_status_endpoint():
    """
    Read-only status of the 2+ hour inactivity background web research & daily news
    ingestion protocol. Does NOT reset `last_activity_time`.
    """
    return rodin_supervisor.alexandria.get_background_status(
        last_activity_unix=last_activity_time,
        now_unix=celestial_time(),
    )


@app.post("/alexandria/background-check")
async def alexandria_background_check_endpoint(req: AlexandriaBackgroundCheckRequest):
    """
    Evaluates the 2+ hour inactivity window (or executes on explicit `force=True` request)
    for background web research and daily news ingestion into The Hoard as relational triples.
    """
    ctx = _get_land_runtime_context()
    if ctx["is_isolated"]:
        from memory.alexandria_protocol import AlexandriaProtocol

        alex = AlexandriaProtocol(hoard=ctx["rodin_protocol"].hoard, substrate=ctx["substrate"])
    else:
        alex = rodin_supervisor.alexandria
        alex._hoard = cheshire_cat.hoard
    return await asyncio.to_thread(
        alex.evaluate_and_run_inactivity_research,
        last_activity_time,
        now_unix=celestial_time(),
        research_topics=req.research_topics,
        news_queries=req.news_queries,
        sources=req.sources,
        force=req.force,
    )


@app.post("/daily-planet/news")
async def daily_planet_news_report_endpoint(req: DailyPlanetNewsRequest):
    """
    Prompt-requested Daily Planet News Reporting System.
    Searches news queries and reports core requested data + tone of each gathered resource
    in isolation (`isolation`), in tandem across all cited sources (`tandem`), or `both`,
    and inserts extracted relational memory triples directly into The Hoard.
    """
    global last_activity_time
    last_activity_time = celestial_time()
    ctx = _get_land_runtime_context()
    from tools.daily_planet import DailyPlanetProtocol

    target_hoard = ctx["rodin_protocol"].hoard if ctx["is_isolated"] else cheshire_cat.hoard
    dp = DailyPlanetProtocol(hoard=target_hoard)
    return await asyncio.to_thread(
        dp.execute_news_report,
        req.query,
        source_mode=req.source_mode,
        trigger_mode="USER_PROMPT",
        commit=req.commit,
        include_google=req.include_google,
        include_hoard_search=req.include_hoard_search,
    )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
