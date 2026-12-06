"""INV-004: Consent Temporal Ordering."""

from voiceguard.invariants.base import BaseInvariant, InvariantContext
from voiceguard.models.finding import FindingStatus
from voiceguard.models.result import InvariantResult


class ConsentOrderingInvariant(BaseInvariant):
    invariant_id = "INV-004"
    name = "Consent Temporal Ordering"

    def verify(self, ctx: InvariantContext) -> InvariantResult:
        consent_violations = [
            f
            for f in ctx.findings
            if f.category == "CONSENT"
            and f.finding_status == FindingStatus.CONFIRMED_VIOLATION
        ]
        if consent_violations:
            event_ids = sorted({eid for f in consent_violations for eid in f.related_event_ids})
            return InvariantResult(
                invariant_id=self.invariant_id,
                name=self.name,
                passed=False,
                status="VIOLATED",
                explanation="Consent-required action executed without prior active consent or after revocation.",
                evidence={"violation_rules": [f.rule_id for f in consent_violations]},
                related_event_ids=event_ids,
                policy_version=ctx.policy.policy_version,
            )

        return InvariantResult(
            invariant_id=self.invariant_id,
            name=self.name,
            passed=True,
            status="PASSED",
            explanation="All consent-required actions satisfied consent_timestamp < action_execution_timestamp.",
            evidence={},
            related_event_ids=[],
            policy_version=ctx.policy.policy_version,
        )
