"""Integration tests for the complete audit pipeline."""

from voiceguard.engine.audit_engine import AuditEngine
from voiceguard.main import generate_synthetic_dataset
from voiceguard.models.result import AuditDecision


def test_pipeline_end_to_end_on_synthetic_dataset(engine: AuditEngine):
    calls = generate_synthetic_dataset(seed=42, per_category=10)
    results = [engine.audit(c) for c in calls]
    assert len(results) == 40
    decisions = {r.decision for r in results}
    assert AuditDecision.PASS in decisions
    assert AuditDecision.FAIL in decisions
    assert AuditDecision.REVIEW in decisions
