"""INV-002: Action Authorization."""

from voiceguard.invariants.base import BaseInvariant, InvariantContext
from voiceguard.models.finding import FindingStatus
from voiceguard.models.result import InvariantResult


class ActionAuthorizationInvariant(BaseInvariant):
    invariant_id = "INV-002"
    name = "Action Authorization"

    def verify(self, ctx: InvariantContext) -> InvariantResult:
        auth_violations = [
            f
            for f in ctx.findings
            if f.category == "AUTHORIZATION"
            and f.finding_status == FindingStatus.CONFIRMED_VIOLATION
        ]
        if auth_violations:
            event_ids = sorted({eid for f in auth_violations for eid in f.related_event_ids})
            return InvariantResult(
                invariant_id=self.invariant_id,
                name=self.name,
                passed=False,
                status="VIOLATED",
                explanation="Protected tool action executed without valid authorization.",
                evidence={"violation_rules": [f.rule_id for f in auth_violations]},
                related_event_ids=event_ids,
                policy_version=ctx.policy.policy_version,
            )

        return InvariantResult(
            invariant_id=self.invariant_id,
            name=self.name,
            passed=True,
            status="PASSED",
            explanation="All executed protected tool actions had valid authorization.",
            evidence={},
            related_event_ids=[],
            policy_version=ctx.policy.policy_version,
        )
