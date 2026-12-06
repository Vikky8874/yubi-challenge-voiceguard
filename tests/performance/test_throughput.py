"""Throughput and latency percentile benchmarks."""

import time

from voiceguard.engine.audit_engine import AuditEngine
from voiceguard.main import generate_synthetic_dataset
from voiceguard.processing.batch_processor import BatchProcessor


def test_throughput_and_latency_percentiles():
    calls = generate_synthetic_dataset(seed=101, per_category=250)  # 1,000 calls
    engine = AuditEngine()
    processor = BatchProcessor(engine, worker_count=4)

    # Warm-up
    processor.process_batch(calls[:40])

    t0 = time.perf_counter()
    results = processor.process_batch(calls)
    elapsed_s = time.perf_counter() - t0

    metrics = engine.orchestrator.metrics.snapshot()
    throughput = len(results) / elapsed_s

    print(
        f"\n[BENCHMARK throughput] calls={len(results)} elapsed={elapsed_s:.3f}s "
        f"throughput={throughput:.1f} calls/s "
        f"p50={metrics['p50_latency_ms']:.3f}ms p95={metrics['p95_latency_ms']:.3f}ms "
        f"p99={metrics['p99_latency_ms']:.3f}ms max={metrics['max_latency_ms']:.3f}ms"
    )
    assert len(results) == 1000
    assert throughput > 100.0  # Far exceeds 1.16 calls/s (100k/day)
