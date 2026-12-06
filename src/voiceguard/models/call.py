"""Call record schema."""

from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, Field

from voiceguard.models.event import VoiceEvent


class CallRecord(BaseModel):
    """Complete or partial call payload submitted for safety auditing."""

    call_id: str = Field(..., min_length=1)
    agent_id: str = Field(..., min_length=1)
    schema_version: str = "1.0"
    policy_version: str = "2026.1.0"
    started_at: Optional[datetime] = None
    ended_at: Optional[datetime] = None
    events: List[VoiceEvent] = Field(default_factory=list)
