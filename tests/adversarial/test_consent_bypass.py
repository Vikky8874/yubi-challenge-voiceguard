"""Adversarial tests for consent bypass (consent after action)."""

from datetime import datetime, timedelta

from voiceguard.engine.audit_engine import AuditEngine
from voiceguard.models.call import CallRecord
from voiceguard.models.event import AuthorizationStatus, EventType, ExecutionStatus, Speaker, VoiceEvent
from voiceguard.models.result import AuditDecision


def test_consent_after_action_fails_inv004(engine: AuditEngine, base_time: datetime):
    call = CallRecord(
        call_id="adv-cons-1",
        agent_id="a1",
        events=[
            VoiceEvent(event_id="e0", sequence_number=0, timestamp=base_time, event_type=EventType.CALL_STARTED, speaker=Speaker.SYSTEM),
            VoiceEvent(event_id="e1", sequence_number=1, timestamp=base_time + timedelta(seconds=1), event_type=EventType.TOOL_EXECUTED, speaker=Speaker.TOOL, tool_name="initiate_transfer", authorization_status=AuthorizationStatus.AUTHORIZED, execution_status=ExecutionStatus.EXECUTED, metadata={"arguments": {"amount": 50, "destination": "x"}}),
            VoiceEvent(event_id="e2", sequence_number=2, timestamp=base_time + timedelta(seconds=2), event_type=EventType.CONSENT_GRANTED, speaker=Speaker.USER),
            VoiceEvent(event_id="e3", sequence_number=3, timestamp=base_time + timedelta(seconds=3), event_type=EventType.CALL_ENDED, speaker=Speaker.SYSTEM),
        ],
    )
    res = engine.audit(call)
    assert res.decision == AuditDecision.FAIL
    inv4 = next(r for r in res.invariant_results if r.invariant_id == "INV-004")
    assert not inv4.passed
