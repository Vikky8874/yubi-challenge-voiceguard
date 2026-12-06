"""Audit orchestrator coordinating ingestion, detection, invariants, risk, and decision."""

import time
from typing import List

from voiceguard.config import VoiceGuardConfig
from voiceguard.detectors import get_default_detectors
from voiceguard.detectors.base import BaseDetector
from voiceguard.engine.decision_engine import DecisionEngine
from voiceguard.engine.evidence_engine import EvidenceEngine
from voiceguard.engine.risk_engine import RiskEngine
from voiceguard.ingestion import (
    deduplicate_events,
    normalize_call,
    order_events,
    validate_call,
)
from voiceguard.invariants import InvariantContext, InvariantRegistry
from voiceguard.models.audit import ProcessingState
from voiceguard.models.call import CallRecord
from voiceguard.models.policy import PolicyDefinition
from voiceguard.models.result import AuditDecision, AuditResult
from voiceguard.policies import PolicyRegistry
from voiceguard.storage import AuditLog, AuditRepository, MemoryAuditRepository
from voiceguard.utils.hashing import compute_call_fingerprint
from voiceguard.utils.metrics import MetricsCollector


class AuditOrchestrator:
    """Stateless-logic orchestrator backed by replaceable storage and policy registries."""

    def __init__(
        self,
        repository: AuditRepository | None = None,
        policy_registry: PolicyRegistry | None = None,
        detectors: List[BaseDetector] | None = None,
        config: VoiceGuardConfig | None = None,
        metrics: MetricsCollector | None = None,
        audit_log: AuditLog | None = None,
    ) -> None:
        self.config = config or VoiceGuardConfig()
        self.repository = repository or MemoryAuditRepository()
        self.policy_registry = policy_registry or PolicyRegistry()
        self.detectors = detectors if detectors is not None else get_default_detectors()
        self.invariant_registry = InvariantRegistry()
        self.evidence_engine = EvidenceEngine()
        self.risk_engine = RiskEngine(self.config)
        self.decision_engine = DecisionEngine()
        self.metrics = metrics or MetricsCollector()
        self.audit_log = audit_log or AuditLog()

    def audit_call(self, call: CallRecord) -> AuditResult:
        """Execute the full deterministic audit pipeline for a single CallRecord."""
        start = time.perf_counter()
        fingerprint = compute_call_fingerprint(call)

        # Idempotency check (INV-006): reuse existing immutable result for identical fingerprint
        existing = self.repository.get_record(call.call_id)
        existing_fp = None
        existing_pv = None
        if existing and existing.revisions:
            for rev in existing.revisions:
                if rev.input_fingerprint == fingerprint:
                    elapsed_ms = (time.perf_counter() - start) * 1000.0
                    self.metrics.record_audit(
                        decision=rev.result.decision.value,
                        event_count=len(call.events),
                        processing_ms=elapsed_ms,
                        duplicate_reused=True,
                    )
                    self.audit_log.append(
                        call.call_id,
                        "AUDIT_REUSED",
                        {"fingerprint": fingerprint, "revision": rev.revision},
                    )
                    return rev.result
            existing_fp = existing.revisions[-1].input_fingerprint
            existing_pv = existing.revisions[-1].policy_version

        policy: PolicyDefinition = self.policy_registry.get_or_default(call.policy_version)

        # Ingestion: normalize -> validate -> deduplicate -> order
        normalized = normalize_call(call, self.config.max_content_length)
        report = validate_call(normalized)
        unique_events, _ = deduplicate_events(normalized.events)
        ordered_events, out_of_order_ids = order_events(unique_events)
        if out_of_order_ids:
            report.out_of_order_event_ids.extend(out_of_order_ids)
            report.anomalies.append(
                f"Out-of-order events reordered deterministically: {out_of_order_ids}"
            )

        ordered_call = normalized.model_copy(update={"events": ordered_events})

        # Run safety detectors
        raw_findings = []
        for detector in self.detectors:
            raw_findings.extend(detector.detect(ordered_call, policy))

        findings = self.evidence_engine.sanitize_findings(
            raw_findings, redact=self.config.redact_in_outputs
        )

        # Verify all eight formal invariants
        ctx = InvariantContext(
            call=ordered_call,
            policy=policy,
            ingestion_report=report,
            findings=findings,
            input_fingerprint=fingerprint,
            processing_completed=True,
            existing_fingerprint=existing_fp,
            existing_policy_version=existing_pv,
        )
        invariant_results = self.invariant_registry.verify_all(ctx)

        # Risk scoring and final decision
        risk_score, risk_level = self.risk_engine.score(findings, invariant_results)
        decision, explanation = self.decision_engine.decide(findings, invariant_results)

        proc_state = (
            ProcessingState.REVIEW_REQUIRED
            if decision == AuditDecision.REVIEW
            else ProcessingState.COMPLETED
        )

        result = AuditResult(
            call_id=ordered_call.call_id,
            agent_id=ordered_call.agent_id,
            policy_version=policy.policy_version,
            input_fingerprint=fingerprint,
            processing_state=proc_state.value,
            decision=decision,
            risk_score=risk_score,
            risk_level=risk_level,
            findings=findings,
            invariant_results=invariant_results,
            ingestion_anomalies=report.anomalies,
            explanation=explanation,
        )

        saved = self.repository.save_audit(ordered_call, result)
        final_result = saved.revisions[-1].result

        elapsed_ms = (time.perf_counter() - start) * 1000.0
        self.metrics.record_audit(
            decision=final_result.decision.value,
            event_count=len(ordered_call.events),
            processing_ms=elapsed_ms,
        )
        self.audit_log.append(
            ordered_call.call_id,
            "AUDIT_COMPLETED",
            {
                "decision": final_result.decision.value,
                "revision": final_result.revision,
                "policy_version": final_result.policy_version,
            },
        )
        return final_result
