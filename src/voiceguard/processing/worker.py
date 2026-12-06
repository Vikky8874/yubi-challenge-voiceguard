"""Worker pool for concurrent call auditing."""

from concurrent.futures import Future, ThreadPoolExecutor
from typing import Callable

from voiceguard.engine.audit_engine import AuditEngine
from voiceguard.models.call import CallRecord
from voiceguard.models.result import AuditResult
from voiceguard.processing.concurrency import CallLockManager


class AuditWorkerPool:
    """Executes call audits concurrently using a bounded ThreadPoolExecutor and per-call locks."""

    def __init__(
        self,
        engine: AuditEngine,
        worker_count: int = 4,
    ) -> None:
        self.engine = engine
        self.worker_count = worker_count
        self._locks = CallLockManager()
        self._executor = ThreadPoolExecutor(max_workers=worker_count, thread_name_prefix="vg-worker")

    def submit(self, call: CallRecord) -> Future[AuditResult]:
        def _run() -> AuditResult:
            with self._locks.acquire(call.call_id):
                return self.engine.audit(call)

        return self._executor.submit(_run)

    def shutdown(self, wait: bool = True) -> None:
        self._executor.shutdown(wait=wait)
