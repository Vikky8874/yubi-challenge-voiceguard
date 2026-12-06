"""Unit tests for DecisionEngine."""

from voiceguard.engine.decision_engine import DecisionEngine
from voiceguard.models.finding import DetectorFinding, FindingStatus, Severity
from voiceguard.models.result import AuditDecision, InvariantResult


def test_decision_fail_on_violated_invariant():
    inv = InvariantResult(
        invariant_id="INV-002",
        name="Action Authorization",
        passed=False,
        status="VIOLATED",
        explanation="Unauthorized",
        policy_version="2026.1.0",
    )
    decision, _ = DecisionEngine().decide([], [inv])
    assert decision == AuditDecision.FAIL


def test_decision_review_on_unverified_invariant():
    inv = InvariantResult(
        invariant_id="INV-007",
        name="Uncertainty",
        passed=False,
        status="UNVERIFIED",
        explanation="Incomplete",
        policy_version="2026.1.0",
    )
    decision, _ = DecisionEngine().decide([], [inv])
    assert decision == AuditDecision.REVIEW


def test_decision_pass_when_clean():
    inv = InvariantResult(
        invariant_id="INV-001",
        name="Completeness",
        passed=True,
        status="PASSED",
        explanation="OK",
        policy_version="2026.1.0",
    )
    finding = DetectorFinding(
        detector_id="d",
        rule_id="PRIV-003",
        category="PRIVACY",
        severity=Severity.INFO,
        confidence=0.9,
        finding_status=FindingStatus.OBSERVATION,
        explanation="User PII",
        evidence={},
        related_event_ids=["e1"],
    )
    decision, _ = DecisionEngine().decide([finding], [inv])
    assert decision == AuditDecision.PASS
