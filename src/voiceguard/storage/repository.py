"""Abstract audit repository interface."""

from abc import ABC, abstractmethod
from typing import List, Optional

from voiceguard.models.audit import AuditRecord
from voiceguard.models.call import CallRecord
from voiceguard.models.result import AuditResult


class AuditRepository(ABC):
    """Replaceable persistence interface for VoiceGuard audit records."""

    @abstractmethod
    def get_record(self, call_id: str) -> Optional[AuditRecord]:
        raise NotImplementedError

    @abstractmethod
    def save_audit(self, call: CallRecord, result: AuditResult) -> AuditRecord:
        raise NotImplementedError

    @abstractmethod
    def list_results(self, limit: int = 100, offset: int = 0) -> List[AuditResult]:
        raise NotImplementedError

    @abstractmethod
    def list_violations(self) -> List[AuditResult]:
        raise NotImplementedError
