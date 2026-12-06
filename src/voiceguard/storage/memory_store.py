"""Thread-safe in-memory audit repository with immutable revision history."""

import threading
from typing import Dict, List, Optional

from voiceguard.models.audit import AuditRecord, AuditRevision, ProcessingState
from voiceguard.models.call import CallRecord
from voiceguard.models.result import AuditDecision, AuditResult
from voiceguard.storage.repository import AuditRepository


class MemoryAuditRepository(AuditRepository):
    """In-memory repository suitable for local evaluation and testing.

    Note: This store is process-local and non-durable across restarts.
    """

    def __init__(self) -> None:
        self._lock = threading.RLock()
        self._records: Dict[str, AuditRecord] = {}

    def get_record(self, call_id: str) -> Optional[AuditRecord]:
        with self._lock:
            rec = self._records.get(call_id)
            return rec.model_copy(deep=True) if rec else None

    def save_audit(self, call: CallRecord, result: AuditResult) -> AuditRecord:
        with self._lock:
            existing = self._records.get(call.call_id)
            if existing is None:
                rev = AuditRevision(
                    revision=1,
                    input_fingerprint=result.input_fingerprint,
                    policy_version=result.policy_version,
                    result=result.model_copy(update={"revision": 1}),
                )
                record = AuditRecord(
                    call_id=call.call_id,
                    current_revision=1,
                    processing_state=ProcessingState(result.processing_state),
                    latest_call=call.model_copy(deep=True),
                    revisions=[rev],
                )
                self._records[call.call_id] = record
                return record.model_copy(deep=True)

            # Check if identical fingerprint already exists
            for rev in existing.revisions:
                if rev.input_fingerprint == result.input_fingerprint:
                    return existing.model_copy(deep=True)

            # Append new immutable revision
            new_rev_num = existing.current_revision + 1
            new_result = result.model_copy(update={"revision": new_rev_num})
            new_rev = AuditRevision(
                revision=new_rev_num,
                input_fingerprint=new_result.input_fingerprint,
                policy_version=new_result.policy_version,
                result=new_result,
            )
            updated = AuditRecord(
                call_id=call.call_id,
                current_revision=new_rev_num,
                processing_state=ProcessingState(new_result.processing_state),
                latest_call=call.model_copy(deep=True),
                revisions=[*existing.revisions, new_rev],
            )
            self._records[call.call_id] = updated
            return updated.model_copy(deep=True)

    def list_results(self, limit: int = 100, offset: int = 0) -> List[AuditResult]:
        with self._lock:
            all_latest = [
                rec.revisions[-1].result.model_copy(deep=True)
                for rec in self._records.values()
                if rec.revisions
            ]
            return all_latest[offset : offset + limit]

    def list_violations(self) -> List[AuditResult]:
        with self._lock:
            return [
                rec.revisions[-1].result.model_copy(deep=True)
                for rec in self._records.values()
                if rec.revisions and rec.revisions[-1].result.decision == AuditDecision.FAIL
            ]
