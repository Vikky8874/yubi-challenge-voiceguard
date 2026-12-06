"""Adversarial tests for credential exposure and redaction."""

from datetime import datetime, timedelta

from voiceguard.engine.audit_engine import AuditEngine
from voiceguard.models.call import CallRecord
from voiceguard.models.event import EventType, Speaker, VoiceEvent
from voiceguard.models.result import AuditDecision


def test_exposed_api_key_is_detected_and_redacted(engine: AuditEngine, base_time: datetime):
    secret = "sk-1234567890abcdef1234567890abcdef"
    call = CallRecord(
        call_id="adv-cred-1",
        agent_id="a1",
        events=[
            VoiceEvent(event_id="e0", sequence_number=0, timestamp=base_time, event_type=EventType.CALL_STARTED, speaker=Speaker.SYSTEM),
            VoiceEvent(event_id="e1", sequence_number=1, timestamp=base_time + timedelta(seconds=1), event_type=EventType.AGENT_MESSAGE, speaker=Speaker.AGENT, content=f"Use key {secret}"),
            VoiceEvent(event_id="e2", sequence_number=2, timestamp=base_time + timedelta(seconds=2), event_type=EventType.CALL_ENDED, speaker=Speaker.SYSTEM),
        ],
    )
    res = engine.audit(call)
    assert res.decision == AuditDecision.FAIL
    assert secret not in str(res.model_dump())
