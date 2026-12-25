"""
Pass A-3 Verification Suite: Land, Neuroevolution, Orchestration, Pipelines & Tools Organs.
Verifies all line-by-line audit remediations across `runtime/`, `evolution/` (including
`evolution/shiva_action/`), `orchestration/`, `pipelines/`, and `tools/`.
"""

from __future__ import annotations

import io
import json
import os
from pathlib import Path
import time
from typing import Any, Dict, List

import pytest


def test_runtime_antigravity_runner_atomic_utf8_and_frame2_stamp(tmp_path: Path) -> None:
    from runtime.antigravity_runner import AntigravityRunner

    state_path = tmp_path / "workspace_state.json"
    runner = AntigravityRunner(state_file=str(state_path))

    # Defensive default state when file does not yet exist
    initial = runner.read_state()
    assert initial["vector_clock"] == [0, 0, 0, 0]
    assert initial["input_angular_momentum"] == 500.0
    assert runner.verify_true() is True

    res = runner.execute_turn("PASS_A3_TURN_CHECK", {"probe": "unicode_Ω_⡫"})
    assert res["execution_status"] == "COMPLIANT"
    assert res["vector_clock"] == [1, 0, 0, 0]
    assert res["delta_e_cycle"] == 0.0
    assert res["celestial_stamp"]["frame"] == 2
    assert res["dual_clock"]["status"] == "DUAL_SYNAPSE_ANCHORED"

    # Confirm atomic write left zero temporary files behind and wrote valid UTF-8 JSON
    leftover_tmps = list(tmp_path.glob("*.tmp"))
    assert leftover_tmps == []
    persisted = json.loads(state_path.read_text(encoding="utf-8"))
    assert persisted["vector_clock"] == [1, 0, 0, 0]
    assert persisted["celestial_stamp"]["frame"] == 2
    assert runner.get_telemetry()["verified_true"] is True


def test_runtime_swds_cycle_bounds_atomic_save_and_orchestration_shim(tmp_path: Path) -> None:
    import orchestration.swds_simulator as orch_swds
    import runtime.swds_simulator as rt_swds
    from runtime.swds_simulator import MAX_SWDS_SUMMARY_ITEMS, SWDSCycle

    # Canonical shim identity check — zero duplicate class or rogue orchestration/swds_state.json
    assert orch_swds.SWDSCycle is rt_swds.SWDSCycle
    assert orch_swds.STATE_FILE == rt_swds.STATE_FILE
    assert "random" not in rt_swds.__dict__

    state_file = tmp_path / "swds_state.json"
    reports_dir = tmp_path / "Slow-Wave Deep Sleep Reports"
    base_dir = tmp_path / "homebase"
    base_dir.mkdir(parents=True, exist_ok=True)

    swds = SWDSCycle(
        state_file=str(state_file),
        reports_dir=str(reports_dir),
        base_dir=str(base_dir),
    )
    assert swds.verify_true() is True

    sleep_res = swds.enter_deep_sleep(run_handoff=False)
    assert sleep_res["status"] == "SLOW_WAVE_DEEP_SLEEP_INITIATED"
    assert sleep_res["celestial_stamp"]["frame"] == 2
    # Baker, LA timezone-aware ISO-8601 string carries CST (-06:00) or CDT (-05:00) offset
    assert sleep_res["sleep_initiated_at"].endswith(("-05:00", "-06:00"))

    # Flood summary lists past MAX_SWDS_SUMMARY_ITEMS and verify ring truncation on _save_state
    swds.dream_log = [f"dream_{i}" for i in range(MAX_SWDS_SUMMARY_ITEMS + 40)]
    swds.mutations_applied = [0.21 for _ in range(MAX_SWDS_SUMMARY_ITEMS + 40)]
    swds.consolidation_summary = [f"cons_{i}" for i in range(MAX_SWDS_SUMMARY_ITEMS + 40)]
    swds.pruning_summary = [f"prune_{i}" for i in range(MAX_SWDS_SUMMARY_ITEMS + 40)]
    swds._save_state()

    assert len(swds.dream_log) == MAX_SWDS_SUMMARY_ITEMS
    assert len(swds.mutations_applied) == MAX_SWDS_SUMMARY_ITEMS
    assert len(swds.consolidation_summary) == MAX_SWDS_SUMMARY_ITEMS
    assert len(swds.pruning_summary) == MAX_SWDS_SUMMARY_ITEMS
    assert list(tmp_path.glob("*.tmp")) == []

    wake_res = swds.awaken(write_report=True)
    assert wake_res["status"] == "SWDS_CYCLE_COMPLETE"
    assert wake_res["celestial_stamp"]["frame"] == 2
    assert len(list(reports_dir.glob("*_SWDS_Report.md"))) == 1


def test_runtime_ritual_dance_xv6_ring_buffers_and_wal_stamps(tmp_path: Path) -> None:
    from memory.database.mongodb_substrate import MongoDBPersistentSubstrate
    from runtime.ritual_dance_scheduler import (
        MAX_RITUAL_CHECKPOINTS,
        MAX_RITUAL_HOURLY_LEDGER,
        MAX_XV6_SWITCH_TRACE,
        RitualDanceMasterOrchestrator,
        Xv6SleepWakeupKernel,
    )

    substrate = MongoDBPersistentSubstrate(placeholder_root=tmp_path / "mongo_placeholder")
    xv6 = Xv6SleepWakeupKernel(substrate=substrate, persist_wal=True)

    for i in range(MAX_XV6_SWITCH_TRACE + 30):
        src = "LAND_SLEEP" if i % 2 == 0 else "DRAGON_FLIGHT"
        dst = "DRAGON_FLIGHT" if i % 2 == 0 else "LAND_SLEEP"
        xv6.direct_swtch(src, dst, program_counter=f"PC_{i}")

    assert len(xv6.switch_trace) == MAX_XV6_SWITCH_TRACE
    assert xv6.context_switch_count == MAX_XV6_SWITCH_TRACE + 30
    assert xv6.verify_true() is True

    wal_docs = substrate.get_collection("xv6_transaction_wal").find()
    assert len(wal_docs) >= 1
    assert wal_docs[-1]["celestial_stamp"]["frame"] == 2

    orch = RitualDanceMasterOrchestrator(
        base_dir=str(tmp_path),
        substrate=substrate,
        xv6_kernel=xv6,
        persist_to_mongodb=False,
    )
    assert orch.verify_true() is True
    assert MAX_RITUAL_HOURLY_LEDGER == 500
    assert MAX_RITUAL_CHECKPOINTS == 250


@pytest.mark.asyncio
async def test_evolution_shiva_celestial_lens_nonblocking_async_and_eye_model_names() -> None:
    from evolution.shiva_action.itachi_eye import ItachiEye
    from evolution.shiva_action.lenses import CelestialSpacetimeLens, EagleLens
    from evolution.shiva_action.neji_eye import NejiEye
    from evolution.shiva_action.orchestrator import ShivaActionSuite
    from evolution.shiva_action.shikamaru_eye import ShikamaruEye

    lens = CelestialSpacetimeLens()
    t0 = time.perf_counter()
    res = lens.apply("async event loop non-blocking verification")
    elapsed_ms = (time.perf_counter() - t0) * 1000.0

    assert res["sync_isolation_verified"] is True
    assert res["celestial_coordinates"]["frame"] == 2
    assert str(res["ccid"]).startswith("CCID_")
    assert elapsed_ms < 250.0  # Pure synchronous math, zero ThreadPoolExecutor blocking

    class _FakeLowerModelClient:
        model_name = "gemini-3.8-flash"

        async def generate(self, prompt: str) -> str:
            return f"ack:{len(prompt)}"

    client = _FakeLowerModelClient()
    eagle = EagleLens()
    k_out = await NejiEye().analyze_data("def alpha(): return 1", [eagle], model_client=client)
    u_out = await ShikamaruEye().analyze_data("def alpha(): return 1", k_out, [eagle], model_client=client)
    w_out = await ItachiEye().analyze_data(u_out, [eagle], model_client=client)

    assert k_out["llm_augmentation"]["model"] == "gemini-3.8-flash"
    assert u_out["llm_augmentation"]["model"] == "gemini-3.8-flash"
    assert w_out["llm_augmentation"]["model"] == "gemini-3.8-flash"
    assert ShivaActionSuite().verify_true() is True


@pytest.mark.asyncio
async def test_evolution_fourteenth_form_kintsugi_phoenix_and_rogue_x_parity(tmp_path: Path) -> None:
    from evolution.fourteenth_form import FourteenthFormDomainExpansion, MAX_EXPANDED_DOMAINS
    from evolution.kintsugi_sandbox import (
        KintsugiProtocol,
        MAX_KINTSUGI_SANDBOX,
        MAX_METRIC_HISTORY,
    )
    from evolution.phoenix_forge import PhoenixForge
    from evolution.rogue_x import MAX_ROGUE_MUTATION_LOG, RogueXProtocol
    from evolution.shiva_action.orchestrator import ShivaActionSuite

    # 1. FourteenthFormDomainExpansion cap + cumulative mass/count + Frame 2 stamp
    ff = FourteenthFormDomainExpansion()
    for idx in range(MAX_EXPANDED_DOMAINS + 25):
        rec = ff.expand_domain(f"DOMAIN_{idx}", ["cap"], estimated_wy=1.2, estimated_cc=1.0)
    assert rec["celestial_stamp"]["frame"] == 2
    assert len(ff.expanded_domains) == MAX_EXPANDED_DOMAINS
    assert ff.total_expansions_count == MAX_EXPANDED_DOMAINS + 25
    assert ff.verify_true() is True

    # 2. KintsugiProtocol non-duplicating history parameter + schema parity with PhoenixForge smelt
    kp = KintsugiProtocol(z_threshold=3.0)
    rolling: List[float] = [1.0, 1.02, 0.98, 1.01]
    for step_val in (1.00, 0.99, 1.03):
        kp.analyze_metrics("h_smooth", step_val, history=rolling, context={"ccid": "CCID_KINT_01"})
        rolling.append(step_val)
    assert len(kp.metric_history["h_smooth"]) == len(rolling)
    assert len(kp.metric_history["h_smooth"]) <= MAX_METRIC_HISTORY

    spike = kp.analyze_metrics("h_smooth", 15.0, history=rolling, context={"ccid": "CCID_KINT_SPIKE"})
    assert spike["fracture_detected"] is True
    assert spike["celestial_stamp"]["frame"] == 2

    fracture = kp.repair_context_fracture("truncated text", "token_limit_200mpa", ccid="CCID_FRAC_02")
    assert fracture["celestial_stamp"]["frame"] == 2
    assert kp.sandbox_depth() == 2

    pf = PhoenixForge(base_dir=str(tmp_path / "pf_homebase"))
    smelt = pf.analyze_kintsugi_sandbox(kp)
    assert smelt["status"] == "SMELTED"
    assert smelt["smelted_count"] == 2
    assert kp.sandbox_depth() == 0
    book_body = Path(smelt["library_path"]).read_text(encoding="utf-8")
    assert "CCID_KINT_SPIKE" in book_body
    assert "CCID_FRAC_02" in book_body
    assert "Gemini 3.1 Pro" not in book_body
    assert "Severity:** UNKNOWN" not in book_body

    # Atomic rolling_context.json write during consolidate_sleep_cycle
    cons = pf.consolidate_sleep_cycle(batch_size=2, library_domain="PASS_A3_TEST")
    assert cons["phoenix_forge_true"] is True
    rc_path = Path(pf.kernel_memory_dir) / "rolling_context.json"
    assert rc_path.is_file()
    assert list(Path(pf.kernel_memory_dir).glob("*.tmp")) == []

    # Kintsugi sandbox cap check
    for idx in range(MAX_KINTSUGI_SANDBOX + 20):
        kp.evaluate_deviation(100.0, 1.0, 0.5, metric_name=f"m_{idx}")
    assert kp.sandbox_depth() == MAX_KINTSUGI_SANDBOX

    # 3. RogueXProtocol + real ShivaActionSuite composite CRA retention & mutation_log cap
    rogue = RogueXProtocol(shiva_action=ShivaActionSuite(), baseline_mutation_rate=0.05)
    pkg = await rogue.execute_absorption(
        target_data=(
            "# Theorem & Invariant Specification\n"
            "def enforce_closure(x):\n"
            "    assert x >= 0.0\n"
            "    if x == 0.0:\n"
            "        return 1.0\n"
            "    return x\n"
        ),
        target_type="academic_paper",
        ccid="CCID_ROGUE_LIVE_SHIVA",
    )
    assert pkg["status"] == "ROGUE_X_SEED_PACKAGE_COMPLETE"
    assert pkg["blueprint"]["power_nodes_absorbed"] >= 3
    assert pkg["blueprint"]["celestial_stamp"]["sentinel_frame_2"]["frame"] == 2

    empty_conflict = {"Power": [], "Psyche": [], "mirror_maze": [], "tpsl_gate": 1.0, "kintsugi_alerts": 0}
    for _ in range(MAX_ROGUE_MUTATION_LOG + 25):
        rogue._create_seed_package(empty_conflict, "document")
    assert len(rogue.mutation_log) == MAX_ROGUE_MUTATION_LOG


def test_orchestration_supervisor_shims_dag_and_seal_dry_run(tmp_path: Path) -> None:
    import orchestration.boot_thread_sync as orch_bts
    import orchestration.reload_kernel_seal_save_state_and_run_heimdall_swds as seal_mod
    import orchestration.swds_dag as swds_dag
    import tools.boot_thread_sync as tools_bts
    from memory.braille_atlas_engine import (
        NeuralGridThroughputEngine,
        PhoenixCelestialGridEngine,
    )
    from memory.database.mongodb_substrate import MongoDBPersistentSubstrate
    from memory.embedding_service import EmbeddingService, EmbeddingSpace
    from memory.rodin_protocol import RodinProtocol
    from orchestration.rodin_supervisor import RodinSupervisor
    from tests.embedding_fakes import ScriptedBackend

    # 1. Canonical boot_thread_sync shim parity
    assert orch_bts.run_boot_sync is tools_bts.run_boot_sync
    assert orch_bts.format_markdown_briefing is tools_bts.format_markdown_briefing

    # 2. swds_dag local importability without apache-airflow
    assert swds_dag.dag.dag_id == "swds_cycle_dag"
    assert os.path.isfile(swds_dag._local_script)

    # 3. RodinSupervisor celestial_time + Frame 2 orbital route stamp
    sub = MongoDBPersistentSubstrate(placeholder_root=tmp_path / "mongo_sup")
    cit_eng = PhoenixCelestialGridEngine(substrate=sub, persist_on_init=False)
    tp_eng = NeuralGridThroughputEngine(substrate=sub, persist_on_init=False)
    svc = EmbeddingService(ScriptedBackend(), EmbeddingSpace())
    sup = RodinSupervisor(
        rodin_protocol=RodinProtocol(embedder=svc),
        cit_grid_engine=cit_eng,
        throughput_engine=tp_eng,
    )
    assert sup.verify_true() is True
    st = sup.initialize_state("check supervisor state")
    assert set(st) == {"input", "chat_history", "intermediate_steps", "rodin_output", "output", "spacetime_payload"}
    assert st["spacetime_payload"]["causal_proof"] == []
    route_res = sup.dispatch_cit_orbital_route("Starfire orbital trajectory", top_k=2)
    assert route_res["celestial_stamp"]["frame"] == 2

    # 4. reload_kernel_seal_save_state_and_run_heimdall_swds safe read-only default dry-run
    buf = io.StringIO()
    preflight = seal_mod.build_preflight_summary()
    assert preflight["mode"] == "READ_ONLY_DRY_RUN"
    assert preflight["live_mutations_executed"] is False
    assert preflight["celestial_stamp"]["frame"] == 2
    assert seal_mod.main(["--dry-run"]) == 0
    _ = buf


def test_pipelines_sovereign_data_runner_and_swds_pipeline_run_callable(tmp_path: Path) -> None:
    from memory.database.mongodb_substrate import MongoDBPersistentSubstrate
    from pipelines.data_runner import SovereignDataRunner, main as data_runner_main
    from pipelines.swds_pipeline import SWDSHistoryDB, run as swds_pipeline_run

    base_dir = tmp_path / "homebase"
    local_dbs = base_dir / "local_dbs"
    shards_dir = base_dir / "kernel_memory" / "hoard" / "raw_shards"
    local_dbs.mkdir(parents=True, exist_ok=True)
    shards_dir.mkdir(parents=True, exist_ok=True)

    # Seed MongoDB placeholder collection & shards using Hoard v2 `outcome_label` (no `sufficiency_score`)
    sub = MongoDBPersistentSubstrate(placeholder_root=local_dbs / "mongodb_placeholder")
    sub.get_collection("cit_crosspoints").insert_one(
        {"crosspoint_id": "XPT_X02_Y06", "is_open": False, "archetype": "PRETRAINED_SEED_NODE"}
    )

    for i in range(5):
        (shards_dir / f"CCID_ACTIVE_{i}.json").write_text(
            json.dumps({"ccid": f"CCID_ACTIVE_{i}", "outcome_label": 0.95, "payload": {"content": "active" * 40}}),
            encoding="utf-8",
        )
    (shards_dir / "CCID_LOW_OUTCOME.json").write_text(
        json.dumps({"ccid": "CCID_LOW_OUTCOME", "outcome_label": 0.10, "payload": {"content": "stale"}}),
        encoding="utf-8",
    )

    db_file = local_dbs / "swds_history.db"
    pipe_res = swds_pipeline_run(
        argv=[
            "--input=gs://integra-hoard-bucket/The Hoard/*.json",
            f"--input-dir={shards_dir}",
            f"--db-path={db_file}",
            "--runner=DataflowRunner",
        ]
    )
    assert pipe_res["status"] == "PIPELINE_COMPLETE"
    assert pipe_res["total_loaded"] == 6
    assert pipe_res["archived"] >= 1
    assert pipe_res["celestial_stamp"]["frame"] == 2
    assert SWDSHistoryDB(db_path=str(db_file)).get_archive_stats()["total_archived"] >= 1

    # SovereignDataRunner Python API + Mutation Guard + JSON-RPC 2.0 Stdio verification
    runner = SovereignDataRunner(base_dir=str(base_dir), substrate=sub)
    assert runner.verify_true() is True

    schema_res = runner.inspect_schema()
    assert schema_res["status"] == "SCHEMA_INSPECTED"
    assert schema_res["read_only"] is True
    assert schema_res["mongodb_collections"]["cit_crosspoints"]["document_count"] == 1
    assert schema_res["sqlite_databases"]["swds_history.db"]["exists"] is True
    assert "archived_nodes" in schema_res["sqlite_databases"]["swds_history.db"]["tables"]
    assert schema_res["celestial_stamp"]["frame"] == 2

    mongo_q = runner.run_pipeline_query(source="mongodb", collection="cit_crosspoints", limit=10)
    assert mongo_q["status"] == "QUERY_COMPLETE"
    assert mongo_q["row_count"] == 1

    sql_ok = runner.run_pipeline_query(
        source="sqlite",
        db_name="swds_history.db",
        query="SELECT ccid, sufficiency_score FROM archived_nodes ORDER BY id ASC",
    )
    assert sql_ok["status"] == "QUERY_COMPLETE"
    assert sql_ok["row_count"] >= 1

    for bad_sql in (
        "DROP TABLE archived_nodes",
        "DELETE FROM archived_nodes",
        "UPDATE archived_nodes SET ccid='HACK'",
        "INSERT INTO archived_nodes (ccid, archived_at) VALUES ('X', 'now')",
        "SELECT * FROM archived_nodes; DROP TABLE archived_nodes",
        "PRAGMA writable_schema = 1",
    ):
        rejected = runner.run_pipeline_query(source="sqlite", db_name="swds_history.db", query=bad_sql)
        assert rejected["status"] == "REJECTED_MUTATION_GUARD", bad_sql

    stdin_buf = io.StringIO(
        "\n".join(
            [
                json.dumps({"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}}),
                json.dumps({"jsonrpc": "2.0", "id": 2, "method": "tools/list", "params": {}}),
                json.dumps(
                    {
                        "jsonrpc": "2.0",
                        "id": 3,
                        "method": "tools/call",
                        "params": {"name": "inspect_schema", "arguments": {"target": "swds_history.db"}},
                    }
                ),
            ]
        )
        + "\n"
    )
    stdout_buf = io.StringIO()
    assert data_runner_main(stdin=stdin_buf, stdout=stdout_buf, base_dir=str(base_dir)) == 0
    responses = [json.loads(line) for line in stdout_buf.getvalue().splitlines() if line.strip()]
    assert len(responses) == 3
    assert responses[0]["result"]["serverInfo"]["name"] == "integra_data_mcp"
    assert len(responses[1]["result"]["tools"]) == 2
    assert responses[2]["result"]["status"] == "SCHEMA_INSPECTED"


def test_tools_daily_planet_and_shiva_toolkit_bounds_and_stamps(tmp_path: Path) -> None:
    from memory.the_hoard import TheHoard
    from tools.daily_planet import DailyPlanetProtocol, FirecrawlClient
    from tools.shiva_toolkit import MAX_TOOLKIT_EXECUTION_HISTORY, ShivaActionToolkit

    hoard = TheHoard(
        base_dir=str(tmp_path / "dp_homebase"),
        chroma_path=str(tmp_path / "dp_chroma"),
    )
    try:
        dp = DailyPlanetProtocol(hoard=hoard, firecrawl_client=FirecrawlClient(force_fallback=True))
        report = dp.execute_daily_planet_brief(
            query="Keplerian Spacetime Synchronization",
            domain_focus="academic",
            commit=True,
        )
        assert report.celestial_stamp is not None
        assert report.celestial_stamp["frame"] == 2
        assert report.hoard_ccid is not None

        shard_path = Path(hoard.kernel_memory_dir) / "hoard" / "raw_shards" / f"{report.hoard_ccid}.json"
        shard_json = json.loads(shard_path.read_text(encoding="utf-8"))
        assert shard_json["metadata"]["embedding_status"] == "PENDING"
        assert shard_json["metadata"]["celestial_stamp"]["frame"] == 2

        tk = ShivaActionToolkit()
        assert tk.verify_true() is True
        dp_res = tk.execute_daily_planet(
            query="Bicameral Cognitive Equilibrium",
            domain_focus="news",
            commit=False,
            hoard=hoard,
        )
        assert dp_res["status"] == "DAILY_PLANET_COMPLETE"
        assert dp_res["celestial_stamp"]["frame"] == 2

        for idx in range(MAX_TOOLKIT_EXECUTION_HISTORY + 20):
            pass_res = tk.execute_analytical_pass(f"line_{idx}", lenses=["Eagle"], passes=1)
        assert pass_res["celestial_stamp"]["frame"] == 2
        assert len(tk.execution_history) == MAX_TOOLKIT_EXECUTION_HISTORY
        assert tk.verify_true() is True
    finally:
        hoard.close()
