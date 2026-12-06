"""Per-call concurrency coordination."""

import threading
from contextlib import contextmanager
from typing import Dict, Iterator


class CallLockManager:
    """Provides per-call_id reentrant locks so independent calls run concurrently
    while same-call_id submissions are serialized safely."""

    def __init__(self) -> None:
        self._guard = threading.Lock()
        self._locks: Dict[str, threading.RLock] = {}

    @contextmanager
    def acquire(self, call_id: str) -> Iterator[None]:
        with self._guard:
            lock = self._locks.get(call_id)
            if lock is None:
                lock = threading.RLock()
                self._locks[call_id] = lock
        lock.acquire()
        try:
            yield
        finally:
            lock.release()
