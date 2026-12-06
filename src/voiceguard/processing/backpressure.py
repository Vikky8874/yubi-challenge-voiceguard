"""Bounded queue with explicit backpressure."""

import queue
from typing import Generic, TypeVar

T = TypeVar("T")


class QueueFullError(RuntimeError):
    """Raised when the bounded audit queue is saturated beyond timeout."""


class BoundedAuditQueue(Generic[T]):
    """Thread-safe bounded queue that enforces backpressure."""

    def __init__(self, maxsize: int = 1000) -> None:
        self._queue: queue.Queue[T] = queue.Queue(maxsize=maxsize)

    def put(self, item: T, timeout: float = 2.0) -> None:
        try:
            self._queue.put(item, block=True, timeout=timeout)
        except queue.Full as exc:
            raise QueueFullError(
                f"Audit queue saturated (capacity={self._queue.maxsize}, timeout={timeout}s)"
            ) from exc

    def get(self, timeout: float = 0.1) -> T:
        return self._queue.get(block=True, timeout=timeout)

    def task_done(self) -> None:
        self._queue.task_done()

    def qsize(self) -> int:
        return self._queue.qsize()
