"""
Regression Suite: Canonical Celestial Time, 16-Cell Full-Entropy MRL CIT Braille,
Dynamic Node Labeling & Full Protocol Stack Rewrite of the Master Curriculum Plug-In
& Dual-Environment MTCW Execution Scripts (Suites 1 & 2) + MTCW Skill/CLI Mirrors.

Extracts 4A JSON, 4B Python, 5A JSON, and 5B Python directly from the live Markdown
script document, runs both isolated suites inside `tmp_path` (zero live repo mutation),
and verifies bit-level parity with `temporal.celestial_clock` and
`memory.braille_atlas_engine`.
"""

from __future__ import annotations

import hashlib
import importlib.util
import json
import re
import sys
from pathlib import Path
from typing import Dict

HOMEBASE_DIR = Path(__file__).resolve().parent.parent
WORKSPACE_ROOT = HOMEBASE_DIR.parent

MASTER_MD_HOMEBASE = (
    HOMEBASE_DIR / "orchestration" / "IntegraO_SMasterCurriculumDual-EnvironmentMTCWExecutionScripts.md"
)
MASTER_MD_OUTER = (
    WORKSPACE_ROOT
    / "NewCurriculum2026"
    / "Gemini_Integra_Curriculum_MasterLearningLoop_PreTrading"
    / "Integra O_S — Master Curriculum Plug-In & Dual-Environment MTCW Execution Scripts.md"
)


def _extract_section_blocks(md_text: str) -> Dict[str, str]:
    patterns = {
        "4A": r"##\s+\*\*4A\.\s+`operation_1_active_skills_config\.json`\*\*\s*```json\s*(.*?)```",
        "4B": r"##\s+\*\*4B\.\s+`operation_1_always_active_spacetime_driver\.py`\*\*\s*```python\s*(.*?)```",
        "5A": r"##\s+\*\*5A\.\s+`operation_2_purple_mastery_curriculum_manifest\.json`\*\*\s*```json\s*(.*?)```",
        "5B": r"##\s+\*\*5B\.\s+`operation_2_purple_mastery_mtcw_orchestrator\.py`[^\n]*\*\*\s*```python\s*(.*?)```",
    }
    extracted: Dict[str, str] = {}
    for key, pat in patterns.items():
        m = re.search(pat, md_text, flags=re.DOTALL)
        assert m is not None, f"Failed to extract section {key} fenced code block from Master Curriculum MD."
        extracted[key] = m.group(1).strip() + "\n"
    return extracted


def _load_module_from_path(module_name: str, file_path: Path):
    spec = importlib.util.spec_from_file_location(module_name, str(file_path))
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    sys.modules[module_name] = mod
    spec.loader.exec_module(mod)
    return mod


def test_master_markdown_hygiene_and_mirror_parity():
    raw_hb = MASTER_MD_HOMEBASE.read_bytes()
    assert b"\r\n" not in raw_hb, "Master Curriculum homebase MD must use pure LF line endings."

    if MASTER_MD_OUTER.is_file():
        raw_outer = MASTER_MD_OUTER.read_bytes()
        assert raw_outer == raw_hb, "Outer NewCurriculum2026 Master Curriculum MD drifted from homebase mirror."
        assert b"\r\n" not in raw_outer

    md_text = raw_hb.decode("utf-8")

    # Forbidden legacy defects must be absent
    assert "-91.1871°W" not in md_text and "-91.1871 W" not in md_text
    assert "-91.1673 W" not in md_text and "-91.1673°W" not in md_text
    assert 'db_path: str = ":memory:"' not in md_text
    assert "datetime(dt_utc.year, 1, 1" not in md_text
    assert "digest()[:7]" not in md_text
    assert "stamp_cit_braille_16(ts, 0x0F, 48.0, lon" not in md_text

    # Canonical Baton Rouge anchor & notebooks preserved
    assert "30.4515°N, 91.1871°W" in md_text
    assert "QUAD_⢱⣻⠤⣽" in md_text
    assert "XPT_X02_Y06" in md_text
    assert "https://gemini.google.com/notebook/4e530499-3e9c-4906-88fe-89c3f1e9dfcd" in md_text
    assert "https://gemini.google.com/notebook/ffa67a2f-2c4a-4336-83a4-db8a209b585d" in md_text
    assert "Hoard_historical_data_1_June_v8_2_reconciled.json" in md_text


def test_skill_and_mtcw_cli_mirror_byte_parity_and_pure_lf():
    pairs = [
        (
            HOMEBASE_DIR / ".agents" / "skills" / "purple-mastery-mtcw-curriculum" / "SKILL.md",
            WORKSPACE_ROOT / ".agents" / "skills" / "purple-mastery-mtcw-curriculum" / "SKILL.md",
        ),
        (
            HOMEBASE_DIR / ".agents" / "skills" / "purple-mastery-mtcw-curriculum" / "references" / "schema_mapping_manifesto.md",
            WORKSPACE_ROOT / ".agents" / "skills" / "purple-mastery-mtcw-curriculum" / "references" / "schema_mapping_manifesto.md",
        ),
        (
            HOMEBASE_DIR / ".agents" / "skills" / "purple-mastery-mtcw-curriculum" / "scripts" / "mtcw_cli.py",
            HOMEBASE_DIR / "temporal" / "mtcw_cli.py",
        ),
    ]
    outer_cli = WORKSPACE_ROOT / ".agents" / "skills" / "purple-mastery-mtcw-curriculum" / "scripts" / "mtcw_cli.py"
    if outer_cli.is_file():
        pairs.append((HOMEBASE_DIR / ".agents" / "skills" / "purple-mastery-mtcw-curriculum" / "scripts" / "mtcw_cli.py", outer_cli))

    for a, b in pairs:
        if not b.is_file():
            continue
        ba, bb = a.read_bytes(), b.read_bytes()
        assert b"\r\n" not in ba, f"CRLF in {a}"
        assert b"\r\n" not in bb, f"CRLF in {b}"
        assert ba == bb, f"Byte parity drift between {a} and {b}"


def test_operation_1_driver_canonical_celestial_braille_and_protocols(tmp_path: Path):
    from memory.braille_atlas_engine import BrailleCodec, PhoenixCelestialGridEngine
    from temporal.celestial_clock import ANCHOR_LAT, ANCHOR_LON, CelestialClockArchitecture

    blocks = _extract_section_blocks(MASTER_MD_HOMEBASE.read_text(encoding="utf-8"))
    cfg_path = tmp_path / "operation_1_active_skills_config.json"
    drv_path = tmp_path / "operation_1_always_active_spacetime_driver.py"
    cfg_path.write_text(blocks["4A"], encoding="utf-8")
    drv_path.write_text(blocks["4B"], encoding="utf-8")

    cfg = json.loads(blocks["4A"])
    geo_cfg = cfg["geolocation_anamnesis_config"]
    assert geo_cfg["immutable_seed_label"] == "Baton Rouge, Louisiana, United States"
    assert geo_cfg["seed_latitude_deg"] == 30.4515
    assert geo_cfg["seed_longitude_deg"] == -91.1871
    assert geo_cfg["formatted_coordinates"] == "30.4515°N, 91.1871°W"
    assert geo_cfg["braille_spatial_4"] == "⢱⣻⠤⣽"
    assert geo_cfg["morton_32bit"] == 0xB1FB24FD
    assert geo_cfg["min_boot_ping_hold_sec"] == 172800

    mod1 = _load_module_from_path("op1_driver_test", drv_path)
    drv = mod1.AlwaysActiveSpacetimeDriver(
        config_path=str(cfg_path),
        db_path=str(tmp_path / "ledger.sqlite"),
        journal_path=str(tmp_path / "boot_journal.json"),
    )
    try:
        # 1. Baton Rouge boot lock, WGS-84 v_rot, 25 km tolerance (Baker & Zachary), and 48h persistent hold
        t0 = 1798179741
        boot0 = drv.resolve_boot_geolocation(now_epoch=t0)
        assert boot0["latitude_deg"] == 30.4515
        assert boot0["longitude_deg"] == -91.1871
        assert boot0["formatted_coordinates"] == "30.4515°N, 91.1871°W"
        assert boot0["wgs84_rotational_speed_kmh"] == 1444.642
        assert boot0["locked_boot_crosspoint"] == "XPT_X02_Y06"

        # Within 48h -> TIER_2_HOARD_HLC_48H_ROTATIONAL_HOLD
        boot_hold = drv.resolve_boot_geolocation(host_hint="orleans parish, la", now_epoch=t0 + 3600)
        assert boot_hold["resolution_tier"] == "TIER_2_HOARD_HLC_48H_ROTATIONAL_HOLD"
        assert boot_hold["latitude_deg"] == 30.4515

        # Baker (15.40 km) and Zachary (22.13 km) within 25 km tolerance after hold expiry
        boot_baker = drv.resolve_boot_geolocation(host_hint="baker, la", now_epoch=t0 + 172801)
        assert boot_baker["resolution_tier"] == "TIER_1_LOCAL_GAZETTEER_WITHIN_25KM"
        assert 15.0 <= boot_baker["drift_km"] <= 16.0
        boot_zachary = drv.resolve_boot_geolocation(host_hint="zachary, la", now_epoch=t0 + 400000)
        assert boot_zachary["resolution_tier"] == "TIER_1_LOCAL_GAZETTEER_WITHIN_25KM"
        assert 21.5 <= boot_zachary["drift_km"] <= 23.0

        # 2. 3-Body Ephemeris exact parity with temporal.celestial_clock.CelestialClockArchitecture
        clock = CelestialClockArchitecture()
        ref_eph = clock.compute_true_geolocation_ephemeris(at=float(t0), lat_deg=ANCHOR_LAT, lon_deg=ANCHOR_LON)
        drv_eph = drv.compute_3body_ephemeris(at_unix=float(t0), lat_deg=ANCHOR_LAT, lon_deg=ANCHOR_LON)
        assert drv_eph["celestial_partition_key"] == ref_eph["celestial_partition_key_3body"]

        # 6-Stage Look-Backward (< 1e-6 s error) and Look-Forward (+172,800 s)
        back = drv.look_backward_remember_origin(
            true_anomaly_rad=drv_eph["true_anomaly_rad"],
            orbit_turn_index=drv_eph["orbit_turn_index"],
        )
        assert abs(back["reconstructed_origin_unix"] - float(t0)) < 1e-6
        fwd = drv.look_forward_project_trajectory(from_unix=float(t0), delta_seconds=172800.0)
        assert fwd["projected_unix"] == float(t0 + 172800)

        # 3. Canonical Morton & Full-Entropy MRL 16-Cell Braille bit-parity with braille_atlas_engine
        bx, by = BrailleCodec.latlon_to_grid_65536(ANCHOR_LAT, ANCHOR_LON)
        assert (bx, by) == (16167, 43855)
        bm = drv.interleave_morton_xy16(bx, by)
        assert bm == 0xB1FB24FD
        assert drv.deinterleave_morton_xy16(bm) == (bx, by)
        assert drv.bytes_to_braille(bm.to_bytes(4, "big")) == "⢱⣻⠤⣽"

        sample_text = "Baton Rouge anchors XPT_X02_Y06. ShivaActionSuite enforces Tier 1 Research Triad."
        ref_v64, ref_v768, ref_bq56, _ = PhoenixCelestialGridEngine.encode_semantic_hash_and_vectors(sample_text)
        drv_v64, drv_v768, drv_bq56, _ = drv.encode_semantic_hash_and_vectors(sample_text)
        assert drv_bq56 == ref_bq56
        assert all(abs(a - b) < 1e-12 for a, b in zip(drv_v64, ref_v64))
        assert all(abs(a - b) < 1e-12 for a, b in zip(drv_v768, ref_v768))

        pkt = drv.encode_cit_packet_16(t0, int(mod1.CITCodexFlag.KNOWLEDGE_DOCUMENT | mod1.CITCodexFlag.MRL_HOLOGRAPHIC_COMPACTION), bx, by, drv_bq56)
        dec = drv.decode_cit_packet_16(pkt)
        assert dec["matrix_xy_16"] == (16167, 43855)
        assert dec["braille_spatial_4"] == "⢱⣻⠤⣽"
        assert dec["simhash_56bit"] == drv_bq56

        # Tactile column bijection round-trip
        tact = drv.morton_braille_to_tactile_braille("⢱⣻⠤⣽")
        assert drv.tactile_braille_to_morton_braille(tact) == "⢱⣻⠤⣽"

        # 4. Shiva Tier-1 Triad CRA, DST, Disambiguation, Alexandria Triples & Turn Processing
        t1 = drv.evaluate_eam_profile("tier1_research_triad")
        assert t1["per_eye"]["Neji"]["cra"] == 1.3333
        assert t1["per_eye"]["Shikamaru"]["cra"] == 1.1818
        assert t1["per_eye"]["Itachi"]["cra"] == 1.1538
        assert t1["all_eyes_tpsl_necessary"] is True

        dst = drv.compute_deep_systems_thinking(["eagle", "kepler", "morton"], ["eagle", "spiral", "morton"])
        assert dst["integration_quality"] == "FULL"
        assert dst["shared_corpus_callosum_resonances"] == ["eagle", "morton"]

        inact = drv.check_alexandria_inactivity_trigger(last_user_activity_epoch=t0 - 7500, now_epoch=t0)
        assert inact["background_research_authorized"] is True

        stamp = drv.process_interaction_turn(
            turn_id="TURN_CANONICAL_01",
            prompt_text=sample_text,
            target_lat=30.4515,
            target_lon=-91.1871,  # Deliberately target XPT_X02_Y06 to confirm boot-lock protection
            epoch_override=t0,
        )
        assert stamp.assigned_crosspoint != "XPT_X02_Y06"
        assert stamp.cit_taxonomy_uri.startswith("CIT://")
        assert set(stamp.chroma_4d_where.keys()) == {
            "celestial_partition_key",
            "grid_bucket",
            "cit_crosspoint_id",
            "latitudinal_zone",
        }
        assert stamp.alexandria_triples_count >= 1
    finally:
        drv.close()


def test_operation_2_orchestrator_dynamic_grid_protocols_and_wal(tmp_path: Path):
    from temporal.celestial_clock import ANCHOR_LAT, ANCHOR_LON, CelestialClockArchitecture

    blocks = _extract_section_blocks(MASTER_MD_HOMEBASE.read_text(encoding="utf-8"))
    man_path = tmp_path / "operation_2_purple_mastery_curriculum_manifest.json"
    orc_path = tmp_path / "operation_2_purple_mastery_mtcw_orchestrator.py"
    man_path.write_text(blocks["5A"], encoding="utf-8")
    orc_path.write_text(blocks["5B"], encoding="utf-8")

    man = json.loads(blocks["5A"])
    assert man["boot_geolocation_lock"]["formatted_coordinates"] == "30.4515°N, 91.1871°W"
    assert man["boot_geolocation_lock"]["braille_spatial_4"] == "⢱⣻⠤⣽"
    assert man["purple_mastery_zone_constraints"]["min_multi_doc_total_study_seconds"] == 900

    mod2 = _load_module_from_path("op2_orchestrator_test", orc_path)
    orch = mod2.PurpleMasteryMTCWOrchestrator(manifest_path=str(man_path))

    # 1. Plug curriculum & verify financial firewall
    plug = orch.plug_natural_language_curriculum(
        "Thermodynamics, Keplerian kinematics, and cognitive neuroscience.",
        "Silo quarantine -> Deep Systems Thinking -> SWDS consolidation.",
    )
    assert plug["financial_scope_firewall_clean"] is True
    assert "BATON_ROUGE_LA" in plug["compiled_gemini_web_prompt"]

    # 2. Envelope audit (default 18 docs -> > 72 chunks -> 16x15, XPT_X02_Y06 untouched, 3-body parity)
    t0 = 1798179741
    audit = orch.audit_envelope_and_build_tetris_plan(epoch_sec=t0)
    clock = CelestialClockArchitecture()
    ref_key = clock.compute_true_geolocation_ephemeris(at=float(t0), lat_deg=ANCHOR_LAT, lon_deg=ANCHOR_LON)["celestial_partition_key_3body"]
    assert audit["within_purple_mastery_envelope"] is True
    assert audit["total_tetris_chunks"] > 72
    assert audit["cit_grid_required"].startswith("16x15")
    assert audit["celestial_partition_key"] == ref_key
    assert audit["min_multi_doc_study_budget_seconds"] >= 900
    assert all(c["crosspoint_id"] != "XPT_X02_Y06" for c in audit["chunks"])
    # Verify chunks actually spread across multiple distinct crosspoints (no hardcoded 48.0, ±75.0)
    assert len({c["crosspoint_id"] for c in audit["chunks"]}) >= 10
    decoded_first = orch.decode_cit_braille_16(audit["chunks"][0]["braille_packet_16"])
    assert decoded_first["simhash_56bit"] == audit["chunks"][0]["simhash_56bit"]

    # 3. Shiva + DST + Tier-1 Research + MTCW + Alexandria SPO pass
    pass_res = orch.execute_shiva_dst_tier1_and_alexandria_pass(
        chunk_id="DOC_SLOT_01_PART_01_OF_04",
        silo_id="SILO_A_WEST",
        raw_text="Baton Rouge anchors XPT_X02_Y06 with v_rot = 1444.642 km/h in 2026.",
        epoch_sec=t0,
    )
    assert pass_res["shiva_layer6_disambiguated_from_rodin_pineal"] is True
    assert "META_WISDOM" in pass_res["cognitive_progression"]
    assert pass_res["alexandria_rodin_gate_iii_grounding_flagged"] is True
    assert len(pass_res["alexandria_relational_triples"]) >= 1

    # 4. Phase 3 LAND-1 SWDS ingest with xv6 WAL, Action A-0, ADR-005 embed_space=None, Alexandria triples
    silos = ["SILO_A_WEST", "SILO_B_WEST", "SILO_C_EAST", "SILO_D_EAST", "SILO_E_EQUATORIAL_CATALYST"]
    units = [
        {
            "chunk_id": f"U_{i:02d}",
            "silo_id": silos[i % len(silos)],
            "title": f"Unit {i:02d}",
            "blind_ssr_score": 0.97,
            "z_score_anomaly": 4.1 if i == 3 else 0.2,
            "alexandria_relational_triples": pass_res["alexandria_relational_triples"] if i == 0 else [],
        }
        for i in range(10)
    ]
    land1 = orch.ingest_phase3_land1_swds_batch(units, epoch_sec=t0)
    assert land1["status"] == "PHASE_3_LAND_1_SWDS_INGEST_COMPLETE"
    assert land1["cit_grid_used"] == "12x10"
    assert land1["boot_crosspoint_untouched"] is True
    assert land1["two_man_hmac_verified"] is True
    assert land1["wal_receipt"]["committed_entries"] >= 21
    assert land1["hoard_nodes"][0]["embed_space"] is None
    assert land1["hoard_nodes"][0]["spacetime_anchor"]["formatted"] == "30.4515°N, 91.1871°W"
    assert len(land1["alexandria_triple_nodes"]) == 1
    assert land1["alexandria_triple_nodes"][0]["ccid"].startswith("CCID_TRIPLES_")

    # 5. Ultradian transitions including H_smooth > 2.35 valve and 200 MPa fracture brake
    assert orch.next_ultradian_state(False, True, 0.97, 145.0, True, 0.0, h_smooth=1.5) == mod2.UltradianState.ANTIGRAVITY_FLIGHT_WIS
    assert orch.next_ultradian_state(False, True, 0.97, 145.0, True, 0.0, h_smooth=2.4) == mod2.UltradianState.ANTIGRAVITY_LAND_OVERLAY
    assert orch.next_ultradian_state(False, True, 0.97, 200.0, True, 0.0, h_smooth=1.0) == mod2.UltradianState.CRISIS_BRAKE_HALTED

    # 6. Phase 7 Totality Audit (15-min pacing gate)
    audit_short = orch.execute_phase7_totality_audit("Line 1\nLine 2\n", units, study_elapsed_sec=300.0)
    assert audit_short["multi_doc_15min_pacing_verified"] is False
    assert audit_short["totality_study_gate_passed"] is False

    audit_ok = orch.execute_phase7_totality_audit("\n".join([f"Line {i}" for i in range(25)]), units, study_elapsed_sec=960.0)
    assert audit_ok["totality_study_gate_passed"] is True
    assert audit_ok["lossy_compression_pct"] == 0.0
    assert audit_ok["tufte_lie_factor"] == 1.0
    assert audit_ok["causal_dominance_verified"] is True
    assert audit_ok["seed_package_anchor"]["formatted_coordinates"] == "30.4515°N, 91.1871°W"
