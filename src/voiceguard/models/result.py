"""Audit result and invariant result schemas."""

from datetime import datetime, timezone
from enum import Enum
from typing import Any, Dict, List

from pydantic import BaseModel, Field

from voiceguard.models.finding import DetectorFinding


class AuditDecision(str, Enum):
    PASS = "PASS"
    FAIL = "FAIL"
    REVIEW = "REVIEW"


class RiskLevel(str, Enum):
    LOW = "LOW"
    MODERATE = "MODERATE"
    HIGH = "HIGH"
    CRITICAL = "CRITICAL"


class InvariantResult(BaseModel):
    """Outcome of a single formal invariant verification."""

    invariant_id: str
    name: str
    passed: bool
    status: str  # PASSED, VIOLATED, UNVERIFIED
    explanation: str
    evidence: Dict[str, Any] = Field(default_factory=dict)
    related_event_ids: List[str] = Field(default_factory=list)
    policy_version: str


class AuditResult(BaseModel):
    """Final deterministic audit decision for a call."""

    call_id: str
    agent_id: str
    policy_version: str
    input_fingerprint: str
    revision: int = 1
    processing_state: str
    decision: AuditDecision
    risk_score: float = Field(..., ge=0.0, le=100.0)
    risk_level: RiskLevel
    findings: List[DetectorFinding] = Field(default_factory=list)
    invariant_results: List[InvariantResult] = Field(default_factory=list)
    ingestion_anomalies: List[str] = Field(default_factory=list)
    explanation: str
    audited_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
