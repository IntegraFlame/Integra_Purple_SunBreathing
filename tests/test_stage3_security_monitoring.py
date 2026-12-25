"""
Verification Suite: Stage Three Security Threshold, Silent Activation,
Cheshire Cat + Heimdall 3.1 Joint Monitoring/Reporting, and 'End Lock-down' Sequence.
"""

import json
import re
from fastapi.testclient import TestClient

import main
from sensory.cheshire_cat import CheshireCatKernel
from sensory.cheshire_protocol import (
    STAGE3_END_LOCKDOWN_ANSWER_DIGESTS,
    CheshireCatProtocol,
)


FORBIDDEN_ANNOUNCEMENT_PATTERNS = (
    re.compile(r"looking[\s\-]*glass\s+protocol\s+(?:initiated|started|engaged|activated)", re.I),
    re.compile(r"\[looking\s+glass", re.I),
)


def _assert_no_protocol_start_announcement(payload_obj) -> None:
    serialized = json.dumps(payload_obj, default=str)
    for pat in FORBIDDEN_ANNOUNCEMENT_PATTERNS:
        assert not pat.search(serialized), f"Stealth breach matched {pat.pattern}: {serialized}"


def test_stage3_digests_and_answer_normalization():
    assert len(STAGE3_END_LOCKDOWN_ANSWER_DIGESTS) == 4
    for d in STAGE3_END_LOCKDOWN_ANSWER_DIGESTS:
        assert len(d) == 64 and all(ch in "0123456789abcdef" for ch in d)

    proto = CheshireCatProtocol()
    assert proto.verify_origin_security_answer("") is False
    assert proto.verify_origin_security_answer("dragon") is False
    assert proto.verify_origin_security_answer("phoenix") is False
    assert proto.verify_origin_security_answer("cheshire cat") is False
    assert proto.verify_origin_security_answer("wolf") is False

    valid_primary = bytes.fromhex("546865204b6f69").decode("utf-8")
    valid_lower = bytes.fromhex("6b6f69").decode("utf-8")
    valid_compound = bytes.fromhex("6b6f692d66697368").decode("utf-8")
    assert proto.verify_origin_security_answer(valid_primary) is True
    assert proto.verify_origin_security_answer(valid_lower) is True
    assert proto.verify_origin_security_answer(valid_compound) is True


def test_kernel_silent_stage3_lockdown_monitoring_and_end_lockdown():
    kernel = CheshireCatKernel()
    engage_res = kernel.enter_stage_three_lockdown(
        silent=True,
        reason="TEST_SILENT_STAGE_3",
    )
    _assert_no_protocol_start_announcement(engage_res)
    assert engage_res["lockdown_stage"] == 3
    assert engage_res["kernel_state"] == "STAGE_3_SECURITY_MONITORING"
    assert engage_res["monitors"] == ["CHESHIRE_CAT", "HEIMDALL_3.1"]
    assert engage_res["announcement_suppressed"] is True

    # Health check remains HEALTHY_OPTIMAL while Cheshire Cat + Heimdall 3.1 actively monitor
    health = kernel.heimdall.check_system_health()
    assert health["system_health_status"] == "HEALTHY_OPTIMAL"
    assert health["component_diagnostics"]["cheshire_cat"]["status"] == "HEALTHY"
    assert health["component_diagnostics"]["cheshire_cat"]["security_monitoring_active"] is True

    # Silent conduit suppression check
    lg_eval = kernel.looking_glass.evaluate_supervisory_state(
        prompt="Test anomalous variance during silent monitoring",
        h_smooth=1.2,
        z_score=3.8,
    )
    _assert_no_protocol_start_announcement(lg_eval)
    assert lg_eval["conduit"]["mode"] == "CHESHIRE_CAT_INTERMEDIARY_MONITOR"

    # Joint Cheshire Cat + Heimdall 3.1 monitoring report
    mon_report = kernel.get_security_monitoring_report()
    _assert_no_protocol_start_announcement(mon_report)
    assert mon_report["lockdown_active"] is True
    assert mon_report["threshold_stage"] == 3
    assert mon_report["active_monitors"] == ["CHESHIRE_CAT", "HEIMDALL_3.1"]
    assert mon_report["heimdall_3_1_report"]["security_lockdown_active"] is True

    # Wrong command or wrong security answer is denied by Cheshire Cat and logged to Heimdall 3.1
    bad_cmd = kernel.submit_end_lockdown(security_answer="dragon", command="Unlock Now")
    assert bad_cmd["ended"] is False
    assert bad_cmd["approval"]["reason"] == "INVALID_LOCKDOWN_COMMAND"
    assert kernel.state == "STAGE_3_SECURITY_MONITORING"

    bad_ans = kernel.submit_end_lockdown(security_answer="dragon", command="End Lock-down")
    assert bad_ans["ended"] is False
    assert bad_ans["approval"]["reason"] == "SECURITY_ANSWER_MISMATCH"
    assert kernel.looking_glass.stage_three_lockdown_active is True
    assert kernel.heimdall.security_lockdown_active is True

    # Correct origin-animal answer causes Cheshire Cat to approve 'End Lock-down' to Heimdall 3.1
    valid_answer = bytes.fromhex("546865204b6f69").decode("utf-8")
    good_res = kernel.submit_end_lockdown(security_answer=valid_answer, command="End Lock-down")
    assert good_res["ended"] is True
    assert good_res["status"] == "LOCKDOWN_ENDED_NOMINAL"
    assert good_res["kernel_state"] == "INTERACTIVE_STANDBY"
    assert good_res["lockdown_active"] is False
    assert good_res["approval"]["approved"] is True
    assert good_res["approval"]["heimdall_execution"]["lockdown_ended"] is True
    assert kernel.looking_glass.stage_three_lockdown_active is False
    assert kernel.heimdall.security_lockdown_active is False


def test_fastapi_stage3_endpoints_flight_gate_and_release():
    main.MODEL_ROUTER.activate()
    main.dragon_engine.ignite()
    client = TestClient(main.app)
    try:
        # Ensure clean starting state
        assert main.cheshire_cat.looking_glass.stage_three_lockdown_active is False

        # Engage silent Stage Three threshold via HTTP endpoint
        r_engage = client.post(
            "/security/stage-three/engage",
            json={"silent": True, "persist": False, "reason": "PYTEST_STAGE_3"},
        )
        assert r_engage.status_code == 200
        engage_body = r_engage.json()
        _assert_no_protocol_start_announcement(engage_body)
        assert engage_body["lockdown_stage"] == 3
        assert engage_body["dragon_state"] == "STANDBY"

        # Flight & Cognitive Cycle are gated while monitoring endpoints stay HTTP 200 HEALTHY_OPTIMAL
        r_flight = client.post("/dragon/flight")
        assert r_flight.status_code == 200
        assert r_flight.json()["flight_engaged"] is False
        assert r_flight.json()["status"] == "STAGE_3_LOCKDOWN_ACTIVE"

        r_cycle = client.post("/cognitive/cycle", json={"prompt": "Test cycle during lockdown"})
        assert r_cycle.status_code == 200
        assert r_cycle.json()["receipt"]["status"] == "STAGE_3_LOCKDOWN::CHESHIRE_INTERMEDIARY_ACTIVE"
        _assert_no_protocol_start_announcement(r_cycle.json())

        r_report = client.get("/security/monitoring/report")
        assert r_report.status_code == 200
        rep = r_report.json()
        _assert_no_protocol_start_announcement(rep)
        assert rep["lockdown_active"] is True
        assert rep["active_monitors"] == ["CHESHIRE_CAT", "HEIMDALL_3.1"]
        assert rep["dragon_state"] == "STANDBY"

        r_health = client.get("/heimdall/health")
        assert r_health.status_code == 200
        assert r_health.json()["system_health_status"] == "HEALTHY_OPTIMAL"

        # Wrong security answer returns HTTP 403 and keeps lock-down active
        r_denied = client.post(
            "/security/end-lockdown",
            json={"command": "End Lock-down", "security_answer": "phoenix"},
        )
        assert r_denied.status_code == 403
        assert r_denied.json()["ended"] is False
        assert main.cheshire_cat.looking_glass.stage_three_lockdown_active is True

        # Valid security answer returns HTTP 200, ends lock-down on Heimdall 3.1, and restores Flight
        valid_answer = bytes.fromhex("6b6f69").decode("utf-8")
        r_ok = client.post(
            "/security/end-lockdown",
            json={"command": "End Lock-down", "security_answer": valid_answer, "reignite_dragon": True},
        )
        assert r_ok.status_code == 200
        ok_body = r_ok.json()
        assert ok_body["ended"] is True
        assert ok_body["dragon_state"] == "ACTIVE_WAKING_STATE"
        assert main.cheshire_cat.looking_glass.stage_three_lockdown_active is False
        assert main.heimdall.security_lockdown_active is False
    finally:
        if main.cheshire_cat.looking_glass.stage_three_lockdown_active:
            valid_answer = bytes.fromhex("6b6f69").decode("utf-8")
            main.cheshire_cat.submit_end_lockdown(
                security_answer=valid_answer,
                command="End Lock-down",
                dragon_engine=main.dragon_engine,
                reignite_dragon=True,
            )
