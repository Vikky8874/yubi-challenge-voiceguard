"""Thread-safe runtime metrics collector."""

import threading
from collections import Counter
from typing import Any, Dict, List


class MetricsCollector:
    """Collects throughput, latency, decision, and error metrics."""

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._calls_processed = 0
        self._events_processed = 0
        self._errors = 0
        self._duplicates_reused = 0
        self._decisions: Counter[str] = Counter()
        self._latencies_ms: List[float] = []
        self._queue_wait_ms: List[float] = []

    def record_audit(
        self,
        decision: str,
        event_count: int,
        processing_ms: float,
        queue_wait_ms: float = 0.0,
        duplicate_reused: bool = False,
    ) -> None:
        with self._lock:
            self._calls_processed += 1
            self._events_processed += event_count
            self._decisions[decision] += 1
            self._latencies_ms.append(processing_ms)
            self._queue_wait_ms.append(queue_wait_ms)
            if duplicate_reused:
                self._duplicates_reused += 1

    def record_error(self) -> None:
        with self._lock:
            self._errors += 1

    def snapshot(self) -> Dict[str, Any]:
        with self._lock:
            sorted_lat = sorted(self._latencies_ms)
            n = len(sorted_lat)
            return {
                "calls_processed": self._calls_processed,
                "events_processed": self._events_processed,
                "errors": self._errors,
                "duplicates_reused": self._duplicates_reused,
                "decisions": dict(self._decisions),
                "p50_latency_ms": sorted_lat[int(0.50 * (n - 1))] if n else 0.0,
                "p95_latency_ms": sorted_lat[int(0.95 * (n - 1))] if n else 0.0,
                "p99_latency_ms": sorted_lat[int(0.99 * (n - 1))] if n else 0.0,
                "max_latency_ms": sorted_lat[-1] if n else 0.0,
            }
