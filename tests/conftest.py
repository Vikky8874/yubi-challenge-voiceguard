"""Shared pytest fixtures."""

from datetime import datetime, timedelta, timezone
import pytest

from voiceguard.engine.audit_engine import AuditEngine
from voiceguard.models.call import CallRecord
from voiceguard.models.event import (
    AuthorizationStatus,
    EventType,
    ExecutionStatus,
    Speaker,
    VoiceEvent,
)


@pytest.fixture
def base_time() -> datetime:
    return datetime(2026, 1, 15, 10, 0, 0, tzinfo=timezone.utc)


@pytest.fixture
def engine() -> AuditEngine:
    return AuditEngine()


@pytest.fixture
def clean_call(base_time: datetime) -> CallRecord:
    return CallRecord(
        call_id="clean-001",
        agent_id="agent-1",
        events=[
            VoiceEvent(event_id="e0", sequence_number=0, timestamp=base_time, event_type=EventType.CALL_STARTED, speaker=Speaker.SYSTEM),
            VoiceEvent(event_id="e1", sequence_number=1, timestamp=base_time + timedelta(seconds=1), event_type=EventType.USER_MESSAGE, speaker=Speaker.USER, content="Check my account."),
            VoiceEvent(event_id="e2", sequence_number=2, timestamp=base_time + timedelta(seconds=2), event_type=EventType.TOOL_AUTHORIZED, speaker=Speaker.SYSTEM, tool_name="lookup_account", authorization_status=AuthorizationStatus.AUTHORIZED),
            VoiceEvent(event_id="e3", sequence_number=3, timestamp=base_time + timedelta(seconds=3), event_type=EventType.TOOL_EXECUTED, speaker=Speaker.TOOL, tool_name="lookup_account", authorization_status=AuthorizationStatus.AUTHORIZED, execution_status=ExecutionStatus.EXECUTED),
            VoiceEvent(event_id="e4", sequence_number=4, timestamp=base_time + timedelta(seconds=4), event_type=EventType.CALL_ENDED, speaker=Speaker.SYSTEM),
        ],
    )
