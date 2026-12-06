"""Integration tests for concurrent batch processing."""

from voiceguard.engine.audit_engine import AuditEngine
from voiceguard.models.call import CallRecord
from voiceguard.processing.batch_processor import BatchProcessor


def test_concurrent_same_call_submissions_preserve_idempotency(
    engine: AuditEngine, clean_call: CallRecord
):
    duplicates = [clean_call.model_copy(deep=True) for _ in range(20)]
    processor = BatchProcessor(engine, worker_count=4)
    results = processor.process_batch(duplicates)
    assert len(results) == 20
    assert all(r.revision == 1 for r in results)
    assert len({r.input_fingerprint for r in results}) == 1
