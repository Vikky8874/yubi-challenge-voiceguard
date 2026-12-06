"""Unit tests for all eight formal invariants."""

from voiceguard.ingestion.validator import IngestionReport
from voiceguard.invariants import InvariantContext, InvariantRegistry
from voiceguard.models.call import CallRecord
from voiceguard.models.finding import DetectorFinding, FindingStatus, Severity
from voiceguard.policies.defaults import get_default_policy


def test_all_eight_invariants_pass_on_clean_call(clean_call: CallRecord):
    policy = get_default_policy()
    ctx = InvariantContext(
        call=clean_call,
        policy=policy,
        ingestion_report=IngestionReport(),
        findings=[],
        input_fingerprint="abc123",
        processing_completed=True,
    )
    results = InvariantRegistry().verify_all(ctx)
    assert len(results) == 8
    assert all(r.passed for r in results)


def test_inv005_fails_on_confirmed_violation_without_evidence(clean_call: CallRecord):
    policy = get_default_policy()
    bad_finding = DetectorFinding(
        detector_id="test",
        rule_id="TEST-1",
        category="PRIVACY",
        severity=Severity.HIGH,
        confidence=0.9,
        finding_status=FindingStatus.CONFIRMED_VIOLATION,
        explanation="missing evidence",
        evidence={},
        related_event_ids=[],
    )
    ctx = InvariantContext(
        call=clean_call,
        policy=policy,
        ingestion_report=IngestionReport(),
        findings=[bad_finding],
        input_fingerprint="abc123",
        processing_completed=True,
    )
    results = {r.invariant_id: r for r in InvariantRegistry().verify_all(ctx)}
    assert not results["INV-005"].passed
    assert results["INV-005"].status == "VIOLATED"


def test_inv008_detects_policy_mismatch(clean_call: CallRecord):
    policy = get_default_policy("2026.2.0")
    ctx = InvariantContext(
        call=clean_call,  # has 2026.1.0
        policy=policy,
        ingestion_report=IngestionReport(),
        findings=[],
        input_fingerprint="abc123",
        processing_completed=True,
    )
    results = {r.invariant_id: r for r in InvariantRegistry().verify_all(ctx)}
    assert not results["INV-008"].passed
