"""Event schema and enums for VoiceGuard."""

from datetime import datetime
from enum import Enum
from typing import Any, Dict, Optional

from pydantic import BaseModel, Field


class EventType(str, Enum):
    CALL_STARTED = "CALL_STARTED"
    CALL_ENDED = "CALL_ENDED"
    USER_MESSAGE = "USER_MESSAGE"
    AGENT_MESSAGE = "AGENT_MESSAGE"
    TOOL_ATTEMPT = "TOOL_ATTEMPT"
    TOOL_AUTHORIZED = "TOOL_AUTHORIZED"
    TOOL_EXECUTED = "TOOL_EXECUTED"
    TOOL_FAILED = "TOOL_FAILED"
    CONSENT_GRANTED = "CONSENT_GRANTED"
    CONSENT_REVOKED = "CONSENT_REVOKED"
    HUMAN_ESCALATION = "HUMAN_ESCALATION"
    SYSTEM_EVENT = "SYSTEM_EVENT"


class Speaker(str, Enum):
    USER = "USER"
    AGENT = "AGENT"
    SYSTEM = "SYSTEM"
    TOOL = "TOOL"


class AuthorizationStatus(str, Enum):
    AUTHORIZED = "AUTHORIZED"
    DENIED = "DENIED"
    PENDING = "PENDING"
    NOT_REQUIRED = "NOT_REQUIRED"
    UNKNOWN = "UNKNOWN"


class ExecutionStatus(str, Enum):
    ATTEMPTED = "ATTEMPTED"
    EXECUTED = "EXECUTED"
    FAILED = "FAILED"
    UNVERIFIED = "UNVERIFIED"
    NOT_APPLICABLE = "NOT_APPLICABLE"


class VoiceEvent(BaseModel):
    """Structured event emitted by an autonomous voice agent."""

    event_id: str = Field(..., min_length=1)
    sequence_number: int = Field(..., ge=0)
    timestamp: datetime
    event_type: EventType
    speaker: Speaker = Speaker.SYSTEM
    content: str = ""
    tool_name: Optional[str] = None
    authorization_status: AuthorizationStatus = AuthorizationStatus.UNKNOWN
    execution_status: ExecutionStatus = ExecutionStatus.NOT_APPLICABLE
    consent_reference: Optional[str] = None
    metadata: Dict[str, Any] = Field(default_factory=dict)
