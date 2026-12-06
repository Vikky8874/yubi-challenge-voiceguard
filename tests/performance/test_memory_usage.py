"""Memory usage benchmark using tracemalloc."""

import tracemalloc

from voiceguard.engine.audit_engine import AuditEngine
from voiceguard.main import generate_synthetic_dataset


def test_memory_usage_under_400_calls():
    calls = generate_synthetic_dataset(seed=303, per_category=100)
    engine = AuditEngine()

    tracemalloc.start()
    for c in calls:
        engine.audit(c)
    current_bytes, peak_bytes = tracemalloc.get_traced_memory()
    tracemalloc.stop()

    peak_mb = peak_bytes / (1024 * 1024)
    print(f"\n[BENCHMARK memory] calls=400 current_mb={current_bytes / (1024 * 1024):.2f} peak_mb={peak_mb:.2f}")
    assert peak_mb < 256.0
