"""Unit and property-based tests for RiskEngine."""

from hypothesis import given, strategies as st

from voiceguard.engine.risk_engine import RiskEngine
from voiceguard.models.finding import DetectorFinding, FindingStatus, Severity


@given(
    st.lists(
        st.sampled_from([Severity.CRITICAL, Severity.HIGH, Severity.MEDIUM, Severity.LOW, Severity.INFO]),
        max_size=20,
    )
)
def test_risk_score_always_bounded_0_to_100(severities):
    findings = [
        DetectorFinding(
            detector_id="d",
            rule_id=f"R-{i}",
            category="PRIVACY",
            severity=sev,
            confidence=1.0,
            finding_status=FindingStatus.CONFIRMED_VIOLATION,
            explanation="test",
            evidence={"k": "v"},
            related_event_ids=[f"e-{i}"],
        )
        for i, sev in enumerate(severities)
    ]
    score, _ = RiskEngine().score(findings, [])
    assert 0.0 <= score <= 100.0


def test_risk_engine_avoids_double_counting():
    f1 = DetectorFinding(
        detector_id="d1",
        rule_id="PRIV-001",
        category="PRIVACY",
        severity=Severity.HIGH,
        confidence=1.0,
        finding_status=FindingStatus.CONFIRMED_VIOLATION,
        explanation="dup",
        evidence={"k": "v"},
        related_event_ids=["e1"],
    )
    score_single, _ = RiskEngine().score([f1], [])
    score_double, _ = RiskEngine().score([f1, f1], [])
    assert score_single == score_double
