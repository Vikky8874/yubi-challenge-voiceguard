"""Generalization tests on unseen random seeds."""

from voiceguard.engine.audit_engine import AuditEngine
from voiceguard.main import generate_synthetic_dataset
from voiceguard.models.result import AuditDecision


def test_generalization_on_unseen_seed(engine: AuditEngine):
    calls = generate_synthetic_dataset(seed=9999, per_category=25)
    results = [engine.audit(c) for c in calls]
    assert len(results) == 100
    assert any(r.decision == AuditDecision.PASS for r in results)
    assert any(r.decision == AuditDecision.FAIL for r in results)
    assert any(r.decision == AuditDecision.REVIEW for r in results)
