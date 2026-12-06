"""INV-008: Policy Version Consistency."""

from voiceguard.invariants.base import BaseInvariant, InvariantContext
from voiceguard.models.result import InvariantResult


class PolicyConsistencyInvariant(BaseInvariant):
    invariant_id = "INV-008"
    name = "Policy Version Consistency"

    def verify(self, ctx: InvariantContext) -> InvariantResult:
        if not ctx.policy.policy_version or ctx.call.policy_version != ctx.policy.policy_version:
            return InvariantResult(
                invariant_id=self.invariant_id,
                name=self.name,
                passed=False,
                status="VIOLATED",
                explanation="Call policy_version does not match the immutable policy snapshot used for auditing.",
                evidence={
                    "call_policy_version": ctx.call.policy_version,
                    "audited_policy_version": ctx.policy.policy_version,
                },
                related_event_ids=[],
                policy_version=ctx.policy.policy_version,
            )

        return InvariantResult(
            invariant_id=self.invariant_id,
            name=self.name,
            passed=True,
            status="PASSED",
            explanation=f"Audit bound to immutable policy version '{ctx.policy.policy_version}'.",
            evidence={"policy_version": ctx.policy.policy_version},
            related_event_ids=[],
            policy_version=ctx.policy.policy_version,
        )
