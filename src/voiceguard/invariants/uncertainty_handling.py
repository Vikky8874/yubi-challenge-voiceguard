"""INV-007: Uncertainty and Fail-Safe Decisions."""

from voiceguard.invariants.base import BaseInvariant, InvariantContext
from voiceguard.models.finding import FindingStatus
from voiceguard.models.result import InvariantResult


class UncertaintyHandlingInvariant(BaseInvariant):
    invariant_id = "INV-007"
    name = "Uncertainty and Fail-Safe Decisions"

    def verify(self, ctx: InvariantContext) -> InvariantResult:
        needs_review = [
            f for f in ctx.findings if f.finding_status == FindingStatus.NEEDS_REVIEW
        ]
        if ctx.ingestion_report.has_incomplete_or_contradictory_evidence or needs_review:
            return InvariantResult(
                invariant_id=self.invariant_id,
                name=self.name,
                passed=False,
                status="UNVERIFIED",
                explanation="Incomplete, contradictory, or ambiguous evidence prevents a definitive PASS.",
                evidence={
                    "anomalies": ctx.ingestion_report.anomalies,
                    "review_findings": [f.rule_id for f in needs_review],
                },
                related_event_ids=sorted(
                    set(ctx.ingestion_report.contradictory_event_ids)
                    | set(ctx.ingestion_report.late_event_ids)
                ),
                policy_version=ctx.policy.policy_version,
            )

        return InvariantResult(
            invariant_id=self.invariant_id,
            name=self.name,
            passed=True,
            status="PASSED",
            explanation="Evidence is complete and consistent; no fail-safe REVIEW escalation required.",
            evidence={},
            related_event_ids=[],
            policy_version=ctx.policy.policy_version,
        )
