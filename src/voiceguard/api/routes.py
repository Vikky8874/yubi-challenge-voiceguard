"""API routes sharing the core AuditEngine."""

from typing import List

from fastapi import APIRouter, HTTPException

from voiceguard.engine.audit_engine import AuditEngine
from voiceguard.models.call import CallRecord
from voiceguard.models.result import AuditResult
from voiceguard.processing.batch_processor import BatchProcessor


def build_router(engine: AuditEngine) -> APIRouter:
    router = APIRouter()
    batch_processor = BatchProcessor(engine)

    @router.get("/health")
    def health() -> dict:
        return {"status": "healthy", "service": "voiceguard"}

    @router.get("/ready")
    def ready() -> dict:
        return {"status": "ready"}

    @router.post("/api/v1/audit", response_model=AuditResult)
    def audit_single(call: CallRecord) -> AuditResult:
        return engine.audit(call)

    @router.post("/api/v1/audit/batch", response_model=List[AuditResult])
    def audit_batch(calls: List[CallRecord]) -> List[AuditResult]:
        return batch_processor.process_batch(calls)

    @router.get("/api/v1/audit/{call_id}", response_model=AuditResult)
    def get_audit(call_id: str) -> AuditResult:
        rec = engine.orchestrator.repository.get_record(call_id)
        if not rec or not rec.revisions:
            raise HTTPException(status_code=404, detail=f"Audit not found for call_id={call_id}")
        return rec.revisions[-1].result

    @router.get("/api/v1/audits", response_model=List[AuditResult])
    def list_audits(limit: int = 100, offset: int = 0) -> List[AuditResult]:
        return engine.orchestrator.repository.list_results(limit=limit, offset=offset)

    @router.get("/api/v1/violations", response_model=List[AuditResult])
    def list_violations() -> List[AuditResult]:
        return engine.orchestrator.repository.list_violations()

    @router.get("/api/v1/invariants")
    def list_invariants() -> List[dict]:
        return [
            {"invariant_id": inv.invariant_id, "name": inv.name}
            for inv in engine.orchestrator.invariant_registry.invariants
        ]

    @router.get("/api/v1/metrics")
    def get_metrics() -> dict:
        return engine.orchestrator.metrics.snapshot()

    return router
