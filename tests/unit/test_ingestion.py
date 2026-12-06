"""Unit tests for ingestion: validation, normalization, ordering, deduplication."""

from datetime import datetime, timedelta, timezone

from voiceguard.ingestion import deduplicate_events, normalize_call, order_events, validate_call
from voiceguard.models.call import CallRecord
from voiceguard.models.event import AuthorizationStatus, EventType, ExecutionStatus, Speaker, VoiceEvent


def test_validate_detects_missing_lifecycle_and_contradictions(base_time: datetime):
    call = CallRecord(
        call_id="c-bad",
        agent_id="a1",
        events=[
            VoiceEvent(
                event_id="e1",
                sequence_number=1,
                timestamp=base_time,
                event_type=EventType.TOOL_EXECUTED,
                speaker=Speaker.TOOL,
                tool_name="lookup_account",
                authorization_status=AuthorizationStatus.DENIED,
                execution_status=ExecutionStatus.FAILED,
            )
        ],
    )
    report = validate_call(call)
    assert "CALL_STARTED" in report.missing_lifecycle_events
    assert "CALL_ENDED" in report.missing_lifecycle_events
    assert "e1" in report.contradictory_event_ids
    assert report.has_incomplete_or_contradictory_evidence


def test_deduplication_and_ordering(base_time: datetime):
    e2 = VoiceEvent(event_id="e2", sequence_number=2, timestamp=base_time + timedelta(seconds=2), event_type=EventType.CALL_ENDED, speaker=Speaker.SYSTEM)
    e1 = VoiceEvent(event_id="e1", sequence_number=1, timestamp=base_time + timedelta(seconds=1), event_type=EventType.USER_MESSAGE, speaker=Speaker.USER, content="hi")
    e1_dup = e1.model_copy()

    unique, dups = deduplicate_events([e2, e1, e1_dup])
    assert dups == ["e1"]
    assert len(unique) == 2

    ordered, out_of_order = order_events(unique)
    assert [e.event_id for e in ordered] == ["e1", "e2"]
    assert out_of_order == ["e1"]


def test_normalizer_utc_and_unicode(base_time: datetime):
    naive = datetime(2026, 1, 15, 10, 0, 0)
    call = CallRecord(
        call_id="c-norm",
        agent_id="a1",
        events=[
            VoiceEvent(event_id="e0", sequence_number=0, timestamp=naive, event_type=EventType.USER_MESSAGE, speaker=Speaker.USER, content="ｈｅｌｌｏ")
        ],
    )
    norm = normalize_call(call)
    assert norm.events[0].content == "hello"
    assert norm.events[0].timestamp.tzinfo == timezone.utc
