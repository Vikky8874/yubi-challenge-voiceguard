"""INV-005: Evidence Integrity."""

from voiceguard.invariants.base import BaseInvariant, InvariantContext
from voiceguard.models.finding import FindingStatus
from voiceguard.models.result import InvariantResult


class EvidenceIntegrityInvariant(BaseInvariant):
    invariant_id = "INV-005"
    name = "Evidence Integrity"

    def verify(self, ctx: InvariantContext) -> InvariantResult:
        confirmed = [
            f for f in ctx.findings if f.finding_status == FindingStatus.CONFIRMED_VIOLATION
        ]
        for f in confirmed:
            if not f.rule_id or not f.explanation or not f.related_event_ids or not f.evidence:
                return InvariantResult(
                    invariant_id=self.invariant_id,
                    name=self.name,
                    passed=False,
                    status="VIOLATED",
                    explanation=f"Confirmed violation '{f.rule_id}' lacks complete evidence or event references.",
                    evidence={"faulty_rule_id": f.rule_id},
                    related_event_ids=f.related_event_ids,
                    policy_version=ctx.policy.policy_version,
                )

        return InvariantResult(
            invariant_id=self.invariant_id,
            name=self.name,
            passed=True,
            status="PASSED",
            explanation="All confirmed violations contain valid rule IDs, evidence, event references, and policy version.",
            evidence={"confirmed_violations_checked": len(confirmed)},
            related_event_ids=[],
            policy_version=ctx.policy.policy_version,
        )
