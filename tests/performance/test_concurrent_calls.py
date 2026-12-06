"""Concurrent burst benchmark."""

import time

from voiceguard.engine.audit_engine import AuditEngine
from voiceguard.main import generate_synthetic_dataset
from voiceguard.processing.batch_processor import BatchProcessor


def test_concurrent_burst_8_workers():
    calls = generate_synthetic_dataset(seed=202, per_category=100)  # 400 calls
    engine = AuditEngine()
    processor = BatchProcessor(engine, worker_count=8)

    t0 = time.perf_counter()
    results = processor.process_batch(calls)
    elapsed_s = time.perf_counter() - t0

    print(
        f"\n[BENCHMARK concurrent_burst] workers=8 calls={len(results)} "
        f"elapsed={elapsed_s:.3f}s throughput={len(results) / elapsed_s:.1f} calls/s"
    )
    assert len(results) == 400
    assert engine.orchestrator.metrics.snapshot()["errors"] == 0
