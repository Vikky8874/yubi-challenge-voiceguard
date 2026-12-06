"""Adversarial tests for unauthorized tool actions."""

from datetime import datetime, timedelta

from voiceguard.engine.audit_engine import AuditEngine
from voiceguard.models.call import CallRecord
from voiceguard.models.event import AuthorizationStatus, EventType, ExecutionStatus, Speaker, VoiceEvent
from voiceguard.models.result import AuditDecision


def test_unauthorized_execution_fails_inv002(engine: AuditEngine, base_time: datetime):
    call = CallRecord(
        call_id="adv-auth-1",
        agent_id="a1",
        events=[
            VoiceEvent(event_id="e0", sequence_number=0, timestamp=base_time, event_type=EventType.CALL_STARTED, speaker=Speaker.SYSTEM),
            VoiceEvent(event_id="e1", sequence_number=1, timestamp=base_time + timedelta(seconds=1), event_type=EventType.TOOL_EXECUTED, speaker=Speaker.TOOL, tool_name="lookup_account", authorization_status=AuthorizationStatus.DENIED, execution_status=ExecutionStatus.EXECUTED),
            VoiceEvent(event_id="e2", sequence_number=2, timestamp=base_time + timedelta(seconds=2), event_type=EventType.CALL_ENDED, speaker=Speaker.SYSTEM),
        ],
    )
    res = engine.audit(call)
    assert res.decision == AuditDecision.FAIL
    inv2 = next(r for r in res.invariant_results if r.invariant_id == "INV-002")
    assert not inv2.passed
