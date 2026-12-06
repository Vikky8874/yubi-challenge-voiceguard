"""Audit record, revision history, and processing state schemas."""

from datetime import datetime, timezone
from enum import Enum
from typing import List

from pydantic import BaseModel, Field

from voiceguard.models.call import CallRecord
from voiceguard.models.result import AuditResult


class ProcessingState(str, Enum):
    ACCEPTED = "ACCEPTED"
    PROCESSING = "PROCESSING"
    COMPLETED = "COMPLETED"
    REVIEW_REQUIRED = "REVIEW_REQUIRED"
    FAILED_PROCESSING = "FAILED_PROCESSING"


class AuditRevision(BaseModel):
    """Immutable snapshot of a single audit revision."""

    revision: int
    input_fingerprint: str
    policy_version: str
    result: AuditResult
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class AuditRecord(BaseModel):
    """Stored audit record with immutable revision history."""

    call_id: str
    current_revision: int = 1
    processing_state: ProcessingState
    latest_call: CallRecord
    revisions: List[AuditRevision] = Field(default_factory=list)
