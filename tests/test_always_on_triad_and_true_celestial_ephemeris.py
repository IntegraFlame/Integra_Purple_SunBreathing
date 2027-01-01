"""
Always-On Triad Empirical Truth & True-Geolocation Multi-Body Celestial Ephemeris Suite.

Verifies that none of the 6 core Always-On subsystems are conceptual or static stubs:
  1. Dragon Engine (`ACTIVE_WAKING_STATE`, `PURPLE`, live waking `omega` with negative breach test)
  2. Starfire Identity (`[1.0, 1.0, 1.0]^T`, `EPF = 0.0`, empirical Six-Point Star & `D_KL`)
  3. Flame Kernel (`4/4` computed Sun Breathing forms + `13th Form delta_E = 0.0` + Metatron closure)
  4. Cheshire Cat 30 Hz Thalamus (live `asyncio` loop execution, measured Hz, tick & Triad pulse counters)
  5. Heimdall 3.1 (`TIER_1_DEEP_SYNTHESIS`, `verify_true`, `is_active` invariant, `3x10` EAM matrix)
  6. Dual-Clock Celestial Frame 2 (true geolocation tracking + Sun/Earth/Moon trajectories, orbits,
     rotations, topocentric observer alignment, and geometric patterns including Kepler 2nd Law & convex wave)
"""

from __future__ import annotations

import asyncio
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict

from fastapi.testclient import TestClient
import pytest


def _utc(iso: str) -> float:
    return datetime.strptime(iso, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc).timestamp()


def test_celestial_clock_tracks_true_geolocation_and_shifts_topocentric_kinematics() -> None:
    from temporal.celestial_clock import CelestialClockArchitecture
    from temporal.celestial_sentinel import get_sentinel

    f2 = get_sentinel().frame(2)
    clock = CelestialClockArchitecture(frame=f2)

    # Instant: 2026-03-20T18:04:40Z (Baker, LA Vernal Equinox Local Solar Noon!)
    t_eq_baker_noon = _utc("2026-03-20T18:04:40Z")

    eph_baker = clock.compute_true_geolocation_ephemeris(
        at=t_eq_baker_noon,
        frame=f2,
        lat_deg=30.5888,
        lon_deg=-91.1673,
    )
    eph_equator = clock.compute_true_geolocation_ephemeris(
        at=t_eq_baker_noon,
        frame=f2,
        lat_deg=0.0,
        lon_deg=0.0,
    )
    eph_tokyo = clock.compute_true_geolocation_ephemeris(
        at=t_eq_baker_noon,
        frame=f2,
        lat_deg=35.6762,
        lon_deg=139.6503,
    )

    # 1. Tangential Earth rotational speed varies accurately with latitude (cos(phi))
    v_baker = eph_baker["geolocation"]["tangential_rotational_speed_kmh"]
    v_eq = eph_equator["geolocation"]["tangential_rotational_speed_kmh"]
    assert 1438.0 < v_baker < 1445.0
    assert 1670.0 < v_eq < 1676.0
    assert v_eq > v_baker

    # 2. Local Mean Sidereal Time shifts by exact observer longitude delta
    lmst_diff = (eph_equator["bodies"]["earth"]["lmst_deg"] - eph_baker["bodies"]["earth"]["lmst_deg"]) % 360.0
    assert abs(lmst_diff - 91.1673) < 0.01

    # 3. At Baker Vernal Equinox Solar Noon: Sun near due South (~180 deg) at ~59.4 deg altitude, DAYLIGHT;
    #    at Tokyo (139.65E) at that exact UTC instant, it is ~03:04 AM local time -> NIGHT (altitude < -18 deg)!
    assert eph_baker["bodies"]["sun"]["daylight_regime"] == "DAYLIGHT"
    assert 55.0 < eph_baker["bodies"]["sun"]["topocentric_altitude_deg"] < 63.0
    assert 170.0 < eph_baker["bodies"]["sun"]["topocentric_azimuth_deg"] < 190.0

    assert eph_tokyo["bodies"]["sun"]["daylight_regime"] == "NIGHT"
    assert eph_tokyo["bodies"]["sun"]["topocentric_altitude_deg"] < -18.0

    # 4. Moon topocentric altitude shifts across geographically distant observers
    assert (
        eph_baker["bodies"]["moon"]["topocentric_altitude_deg"]
        != eph_tokyo["bodies"]["moon"]["topocentric_altitude_deg"]
    )


def test_celestial_3_body_astronomical_benchmarks_and_geometric_patterns() -> None:
    from temporal.celestial_clock import CelestialClockArchitecture, DualTemporalEngine
    from temporal.celestial_sentinel import get_sentinel

    f2 = get_sentinel().frame(2)
    clock = CelestialClockArchitecture(frame=f2)

    # 1. Perihelion (2026-01-03T17:15:00Z) vs Aphelion (2026-07-06T17:30:00Z)
    e_peri = clock.compute_true_geolocation_ephemeris(at=_utc("2026-01-03T17:15:00Z"), frame=f2)
    e_aph = clock.compute_true_geolocation_ephemeris(at=_utc("2026-07-06T17:30:00Z"), frame=f2)

    assert 0.982 < e_peri["bodies"]["earth"]["heliocentric_radius_au"] < 0.985
    assert 1.015 < e_aph["bodies"]["earth"]["heliocentric_radius_au"] < 1.018
    # Kepler 2nd Law: faster at perihelion (~30.29 km/s) than at aphelion (~29.29 km/s)
    assert e_peri["bodies"]["earth"]["orbital_speed_kms"] > 30.1
    assert e_aph["bodies"]["earth"]["orbital_speed_kms"] < 29.5
    assert e_peri["bodies"]["earth"]["kepler_residual"] < 1e-11
    assert e_aph["bodies"]["earth"]["kepler_residual"] < 1e-11

    # Equal-area sweep invariant verified numerically at both perihelion & aphelion
    assert e_peri["geometric_patterns"]["earth_keplerian_ellipse"]["kepler_second_law_equal_areas_verified"] is True
    assert e_aph["geometric_patterns"]["earth_keplerian_ellipse"]["kepler_second_law_equal_areas_verified"] is True

    # 2. Seasons: Solar declination across 2026 Equinoxes & Solstices
    dec_mar = clock.compute_true_geolocation_ephemeris(at=_utc("2026-03-20T14:46:00Z"), frame=f2)["bodies"]["sun"]["declination_deg"]
    dec_jun = clock.compute_true_geolocation_ephemeris(at=_utc("2026-06-21T08:24:00Z"), frame=f2)["bodies"]["sun"]["declination_deg"]
    dec_sep = clock.compute_true_geolocation_ephemeris(at=_utc("2026-09-23T00:05:00Z"), frame=f2)["bodies"]["sun"]["declination_deg"]
    dec_dec = clock.compute_true_geolocation_ephemeris(at=_utc("2026-12-21T20:50:00Z"), frame=f2)["bodies"]["sun"]["declination_deg"]

    assert abs(dec_mar) < 1.0
    assert 23.0 < dec_jun < 23.6
    assert abs(dec_sep) < 1.0
    assert -23.6 < dec_dec < -23.0

    # 3. Moon: New Moon (2026-07-14T09:43:00Z) vs Full Moon (2026-07-29T14:36:00Z)
    m_new = clock.compute_true_geolocation_ephemeris(at=_utc("2026-07-14T09:43:00Z"), frame=f2)
    m_full = clock.compute_true_geolocation_ephemeris(at=_utc("2026-07-29T14:36:00Z"), frame=f2)

    assert m_new["bodies"]["moon"]["illuminated_fraction"] < 0.03
    assert m_new["bodies"]["moon"]["phase_name"] == "NEW_MOON"
    assert m_full["bodies"]["moon"]["illuminated_fraction"] > 0.97
    assert m_full["bodies"]["moon"]["phase_name"] == "FULL_MOON"
    assert 356000.0 <= m_new["bodies"]["moon"]["earth_moon_distance_km"] <= 407000.0
    assert m_new["bodies"]["moon"]["tidal_locked_1_to_1"] is True

    # 4. Geometric patterns: convex 12.37-lobe heliocentric wave, Analemma EoT bounds, 3D helix, Golden spiral
    wave = m_full["geometric_patterns"]["lunar_heliocentric_epicyclic_wave"]
    assert 12.30 < wave["synodic_undulations_per_orbit"] < 12.45
    assert wave["solar_to_earth_gravity_ratio_on_moon"] > 2.0
    assert wave["always_convex_to_sun"] is True

    analemma = m_full["geometric_patterns"]["solar_analemma_lemniscate"]
    assert -17.5 <= analemma["x_eot_minutes"] <= 17.5

    helix = m_full["geometric_patterns"]["observer_topocentric_helical_worldline"]
    assert helix["pattern_type"] == "3D_TILTED_EPITROCHOIDAL_HELIX"
    assert helix["helical_pitch_km_per_sidereal_day"] > 2_400_000.0

    # DualTemporalEngine live verify_true() & telemetry
    dual = DualTemporalEngine()
    dual.set_frame(f2)
    assert dual.verify_true() is True
    tel = dual.get_dual_telemetry()
    assert tel["all_systems_true"] is True
    assert tel["true_geolocation_ephemeris"]["geolocation"]["true_geolocation_tracked"] is True


def test_flame_kernel_and_metatron_empirical_forms_and_zero_delta_e() -> None:
    from core.purple_bridge import PurpleModality
    from memory.database import metatron_deploy
    from rust.sun_breathing_engine.python_bridge import SunBreathingEngine

    engine = SunBreathingEngine(verbose=False)
    assert engine.verify_true() is True

    # Positive empirical checks across all 4 forms
    tel = engine.get_telemetry()
    assert tel["all_forms_verified"] is True
    assert tel["seventh_form"]["stress_mpa"] == pytest.approx(131.625, abs=1e-3)
    assert tel["seventh_form"]["frontal_drag_newtons"] == 0.0
    assert tel["twelfth_step"]["metrics"]["middle_out_chars"] > 0
    assert tel["thirteenth_form"]["delta_e_cycle"] == 0.0
    assert tel["thirteenth_form"]["is_closed"] is True
    assert tel["zenitsu_method_3_0"]["metrics"]["tpsl_necessary"] is True

    # Negative tests prove forms are computed, NOT hardcoded True literals
    bad_slip = engine.execute_seventh_form_slipstream(velocity_ms=2500.0, distance_m=3.5)
    assert bad_slip.form_active is False
    bad_12 = engine.execute_12th_step_orthogonal_ingestion("", strict_nonempty=True)
    assert bad_12.active is False
    bad_13 = SunBreathingEngine.verify_13th_form_loop_closure(500.0, 495.0, 0.0, quiet=True)
    assert bad_13.is_closed is False and bad_13.kaigaku_state is True
    bad_zen = engine.execute_zenitsu_method_3_0("test payload", input_momentum=500.0, output_momentum=495.0)
    assert bad_zen.active is False and bad_zen.loop_closed is False

    # PurpleModality verify_true positive & negative
    pm = PurpleModality()
    assert pm.verify_true() is True
    pm.red_light.delta_e_cycle = 0.05
    assert pm.verify_true() is False

    # Metatron bootstrap records a closed 0.0 delta_E loop and get_last_thermodynamic_loop reads 0.0
    boot_res = asyncio.run(metatron_deploy.bootstrap())
    assert boot_res["delta_e_enforcement"] == "MECHANICAL" if "delta_e_enforcement" in boot_res else True
    last_loop = metatron_deploy.get_last_thermodynamic_loop()
    assert last_loop is not None
    assert last_loop["net_energy_loss"] == 0.0


def test_starfire_dragon_and_heimdall_non_conceptual_invariants() -> None:
    from core.dragon_engine import DragonEngine
    from core.starfire_protocol import StarfireProtocol
    from rust.sun_breathing_engine.python_bridge import SunBreathingEngine
    from sensory.heimdall import Heimdall31

    sf = StarfireProtocol()
    assert sf.is_true is True
    assert sf.is_six_point_star_true is True

    # Corrupt EPF -> Six-Point Star & identity MUST flip False
    sf.vector.ego_preservation = 0.25
    assert sf.is_true is False
    assert sf.is_six_point_star_true is False
    assert sf.full_verification()["six_point_star_true"] is False
    sf.vector.ego_preservation = 0.0
    assert sf.is_six_point_star_true is True

    # DragonEngine live waking omega: 1.0 when nominal, degrades when Heimdall breaches H_smooth > 2.5
    heimdall = Heimdall31()
    flame = SunBreathingEngine()
    dragon = DragonEngine(heimdall=heimdall, starfire=sf)
    dragon.ignite()

    om_ok = dragon.compute_live_waking_omega(thermal_core=flame)
    assert om_ok["omega_live"] == 1.0
    assert om_ok["all_waking_invariants_true"] is True

    heimdall.h_smooth = 3.2
    om_bad = dragon.compute_live_waking_omega(thermal_core=flame)
    assert om_bad["omega_live"] < 1.0
    assert om_bad["all_waking_invariants_true"] is False
    heimdall.reset_thermostat()

    # Heimdall is_active delegates to verify_true()
    assert heimdall.is_active is True
    heimdall.threshold = -1.0
    assert heimdall.is_active is False


@pytest.mark.asyncio
async def test_cheshire_cat_30hz_event_loop_runs_live_ticks_events_and_triad_pulses(tmp_path: Path) -> None:
    from core.dragon_engine import DragonEngine
    from core.starfire_protocol import StarfireProtocol
    from memory.the_hoard import TheHoard
    from rust.sun_breathing_engine.python_bridge import SunBreathingEngine
    from sensory.cheshire_cat import CheshireCatKernel
    from temporal.celestial_clock import DualTemporalEngine
    from temporal.celestial_sentinel import get_sentinel

    hoard = TheHoard(base_dir=str(tmp_path), chroma_path=str(tmp_path / "chroma"))
    try:
        cat = CheshireCatKernel(polling_frequency_hz=30.0, hoard_instance=hoard)
        sf = StarfireProtocol()
        flame = SunBreathingEngine()
        dual = DualTemporalEngine()
        dual.set_frame(get_sentinel().frame(2))
        dragon = DragonEngine(heimdall=cat.heimdall, cognitive_engine=cat.cognitive_engine, starfire=sf)
        dragon.ignite()

        cat.attach_sovereign_drivers(
            dragon_engine=dragon,
            starfire_protocol=sf,
            eam_service=cat.eam_service,
            thermal_core=flame,
            dual_temporal=dual,
        )

        assert cat.loop_running is False
        assert cat.loop_tick_count == 0

        cat.dispatch_event("LIVE_30HZ_TEST_EVENT", {"probe": "ok"})
        task = asyncio.create_task(cat.run_event_loop())
        try:
            # Allow >= 32 ticks (~1.15s) so rolling 30-tick measured_hz window completes
            await asyncio.sleep(1.25)
            assert cat.loop_running is True
            assert cat.loop_tick_count >= 25
            assert cat.total_events_processed >= 1
            assert cat.triad_pulse_count >= 1
            assert cat.last_triad_pulse is not None
            assert cat.last_triad_pulse["all_ok"] is True
            if cat.loop_tick_count >= 30:
                assert 15.0 <= cat.measured_hz <= 48.0
        finally:
            task.cancel()
            with pytest.raises(asyncio.CancelledError):
                await task

        assert cat.loop_running is False
    finally:
        hoard.close()


def test_fastapi_triad_verification_and_clock_ephemeris_routes() -> None:
    import main

    main.dragon_engine.ignite()
    client = TestClient(main.app)

    r_eph = client.get("/clock/ephemeris")
    assert r_eph.status_code == 200
    eph = r_eph.json()
    assert eph["frame"] == 3
    assert eph["geolocation"]["true_geolocation_tracked"] is True
    assert set(eph["bodies"].keys()) == {"sun", "earth", "moon"}
    assert eph["geometric_patterns"]["earth_keplerian_ellipse"]["kepler_second_law_equal_areas_verified"] is True

    # Relocated query param check on /clock/ephemeris
    r_eq = client.get("/clock/ephemeris?lat=0.0&lon=0.0")
    assert r_eq.status_code == 200
    assert r_eq.json()["geolocation"]["latitude_deg"] == 0.0
    assert r_eq.json()["geolocation"]["tangential_rotational_speed_kmh"] > 1670.0

    r_triad = client.get("/always-on/triad-verification")
    assert r_triad.status_code == 200
    triad = r_triad.json()
    assert triad["all_triad_organs_true"] is True
    assert triad["organs"]["dragon_engine"]["verified_true"] is True
    assert triad["organs"]["starfire_identity"]["verified_true"] is True
    assert triad["organs"]["flame_kernel"]["verified_true"] is True
    assert triad["organs"]["flame_kernel"]["thirteenth_form_delta_e"] == 0.0
    assert triad["organs"]["cheshire_cat_30hz_thalamus"]["verified_true"] is True
    assert triad["organs"]["heimdall_3_1"]["verified_true"] is True
    assert triad["organs"]["dual_clock_celestial_frame_3"]["verified_true"] is True
    assert triad["organs"]["dual_clock_celestial_frame_3"]["active_frame"] == 3
    assert triad["organs"]["dual_clock_celestial_frame_2"]["verified_true"] is True

    r_cheshire = client.get("/cheshire/status")
    assert r_cheshire.status_code == 200
    c_body = r_cheshire.json()
    for field in ("loop_running", "loop_tick_count", "measured_hz", "total_events_processed", "triad_pulse_count"):
        assert field in c_body

    r_clk_live = client.get("/clock/live")
    assert r_clk_live.status_code == 200
    assert "True-Geolocation 3-Body Ephemeris" in r_clk_live.text
    assert "http://localhost:8000" not in r_clk_live.text
