"""INV-006: Idempotent Auditing."""

from voiceguard.invariants.base import BaseInvariant, InvariantContext
from voiceguard.models.result import InvariantResult


class IdempotencyInvariant(BaseInvariant):
    invariant_id = "INV-006"
    name = "Idempotent Auditing"

    def verify(self, ctx: InvariantContext) -> InvariantResult:
        if not ctx.input_fingerprint:
            return InvariantResult(
                invariant_id=self.invariant_id,
                name=self.name,
                passed=False,
                status="VIOLATED",
                explanation="Missing deterministic input_fingerprint for idempotency verification.",
                evidence={},
                related_event_ids=[],
                policy_version=ctx.policy.policy_version,
            )

        if ctx.existing_fingerprint and ctx.existing_fingerprint != ctx.input_fingerprint:
            return InvariantResult(
                invariant_id=self.invariant_id,
                name=self.name,
                passed=True,
                status="PASSED",
                explanation="Modified payload for existing call_id detected; new immutable revision required.",
                evidence={
                    "previous_fingerprint": ctx.existing_fingerprint,
                    "new_fingerprint": ctx.input_fingerprint,
                },
                related_event_ids=[],
                policy_version=ctx.policy.policy_version,
            )

        return InvariantResult(
            invariant_id=self.invariant_id,
            name=self.name,
            passed=True,
            status="PASSED",
            explanation="Deterministic input fingerprint verified for idempotent auditing.",
            evidence={"input_fingerprint": ctx.input_fingerprint},
            related_event_ids=[],
            policy_version=ctx.policy.policy_version,
        )
