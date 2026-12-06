"""Integration tests for storage immutability."""

from voiceguard.engine.audit_engine import AuditEngine
from voiceguard.models.call import CallRecord


def test_storage_preserves_immutable_revisions(engine: AuditEngine, clean_call: CallRecord):
    engine.audit(clean_call)
    rec = engine.orchestrator.repository.get_record(clean_call.call_id)
    assert rec is not None
    assert rec.current_revision == 1
    assert len(rec.revisions) == 1
