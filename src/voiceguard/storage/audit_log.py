"""Append-only in-memory audit event log."""

import threading
from datetime import datetime, timezone
from typing import Any, Dict, List


class AuditLog:
    """Thread-safe append-only log of audit lifecycle events."""

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._entries: List[Dict[str, Any]] = []

    def append(self, call_id: str, action: str, details: Dict[str, Any] | None = None) -> None:
        with self._lock:
            self._entries.append(
                {
                    "timestamp": datetime.now(timezone.utc).isoformat(),
                    "call_id": call_id,
                    "action": action,
                    "details": details or {},
                }
            )

    def entries(self) -> List[Dict[str, Any]]:
        with self._lock:
            return list(self._entries)
