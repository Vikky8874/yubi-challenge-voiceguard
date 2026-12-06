"""Unit and property-based tests for idempotency and fingerprinting."""

from voiceguard.engine.audit_engine import AuditEngine
from voiceguard.models.call import CallRecord
from voiceguard.models.event import EventType, Speaker, VoiceEvent


def test_identical_resubmission_reuses_revision(engine: AuditEngine, clean_call: CallRecord):
    r1 = engine.audit(clean_call)
    r2 = engine.audit(clean_call)
    assert r1.input_fingerprint == r2.input_fingerprint
    assert r1.revision == 1
    assert r2.revision == 1
    assert r1.decision == r2.decision


def test_modified_resubmission_creates_new_revision(engine: AuditEngine, clean_call: CallRecord):
    r1 = engine.audit(clean_call)
    modified = clean_call.model_copy(
        update={
            "events": [
                *clean_call.events,
                VoiceEvent(
                    event_id="e5",
                    sequence_number=5,
                    timestamp=clean_call.events[-1].timestamp,
                    event_type=EventType.AGENT_MESSAGE,
                    speaker=Speaker.AGENT,
                    content="100% guaranteed returns!",
                ),
            ]
        }
    )
    r2 = engine.audit(modified)
    assert r2.revision == 2
    assert r1.input_fingerprint != r2.input_fingerprint
    rec = engine.orchestrator.repository.get_record(clean_call.call_id)
    assert rec is not None
    assert len(rec.revisions) == 2
