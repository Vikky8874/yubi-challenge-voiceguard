"""High-level AuditEngine facade."""

from voiceguard.engine.orchestrator import AuditOrchestrator
from voiceguard.models.call import CallRecord
from voiceguard.models.result import AuditResult


class AuditEngine:
    """Facade wrapping AuditOrchestrator for CLI, API, and batch processors."""

    def __init__(self, orchestrator: AuditOrchestrator | None = None) -> None:
        self.orchestrator = orchestrator or AuditOrchestrator()

    def audit(self, call: CallRecord) -> AuditResult:
        return self.orchestrator.audit_call(call)
