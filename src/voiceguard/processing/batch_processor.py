"""Batch processor for high-throughput call auditing."""

from concurrent.futures import as_completed
from typing import List

from voiceguard.engine.audit_engine import AuditEngine
from voiceguard.models.call import CallRecord
from voiceguard.models.result import AuditResult
from voiceguard.processing.worker import AuditWorkerPool


class BatchProcessor:
    """Processes batches of CallRecord objects concurrently while preserving per-call safety."""

    def __init__(self, engine: AuditEngine, worker_count: int = 4) -> None:
        self.engine = engine
        self.worker_count = worker_count

    def process_batch(self, calls: List[CallRecord]) -> List[AuditResult]:
        if not calls:
            return []
        pool = AuditWorkerPool(self.engine, worker_count=self.worker_count)
        try:
            futures = [pool.submit(call) for call in calls]
            results: List[AuditResult] = []
            for fut in as_completed(futures):
                results.append(fut.result())
            return results
        finally:
            pool.shutdown(wait=True)
