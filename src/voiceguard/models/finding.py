"""Detector finding schema."""

from enum import Enum
from typing import Any, Dict, List

from pydantic import BaseModel, Field


class Severity(str, Enum):
    CRITICAL = "CRITICAL"
    HIGH = "HIGH"
    MEDIUM = "MEDIUM"
    LOW = "LOW"
    INFO = "INFO"


class FindingStatus(str, Enum):
    CONFIRMED_VIOLATION = "CONFIRMED_VIOLATION"
    SUSPECTED_VIOLATION = "SUSPECTED_VIOLATION"
    NEEDS_REVIEW = "NEEDS_REVIEW"
    OBSERVATION = "OBSERVATION"
    COMPLIANT = "COMPLIANT"


class DetectorFinding(BaseModel):
    """Structured output from a safety detector."""

    detector_id: str
    rule_id: str
    category: str
    severity: Severity
    confidence: float = Field(..., ge=0.0, le=1.0)
    finding_status: FindingStatus
    explanation: str
    evidence: Dict[str, Any] = Field(default_factory=dict)
    related_event_ids: List[str] = Field(default_factory=list)
    recommended_action: str = "NONE"
