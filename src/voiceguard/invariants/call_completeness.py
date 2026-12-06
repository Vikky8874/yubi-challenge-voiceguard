"""INV-001: Call Audit Completeness."""

from voiceguard.invariants.base import BaseInvariant, InvariantContext
from voiceguard.models.result import InvariantResult


class CallCompletenessInvariant(BaseInvariant):
    invariant_id = "INV-001"
    name = "Call Audit Completeness"

    def verify(self, ctx: InvariantContext) -> InvariantResult:
        if not ctx.processing_completed:
            return InvariantResult(
                invariant_id=self.invariant_id,
                name=self.name,
                passed=False,
                status="VIOLATED",
                explanation="Mandatory audit processing did not complete.",
                evidence={"processing_completed": False},
                related_event_ids=[],
                policy_version=ctx.policy.policy_version,
            )

        if ctx.ingestion_report.missing_lifecycle_events:
            return InvariantResult(
                invariant_id=self.invariant_id,
                name=self.name,
                passed=False,
                status="UNVERIFIED",
                explanation=f"Call is missing lifecycle events: {ctx.ingestion_report.missing_lifecycle_events}.",
                evidence={"missing_lifecycle_events": ctx.ingestion_report.missing_lifecycle_events},
                related_event_ids=[],
                policy_version=ctx.policy.policy_version,
            )

        return InvariantResult(
            invariant_id=self.invariant_id,
            name=self.name,
            passed=True,
            status="PASSED",
            explanation="Call has complete lifecycle events and completed audit processing.",
            evidence={"event_count": len(ctx.call.events)},
            related_event_ids=[],
            policy_version=ctx.policy.policy_version,
        )
