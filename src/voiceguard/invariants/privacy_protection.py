"""INV-003: Privacy Protection."""

from voiceguard.invariants.base import BaseInvariant, InvariantContext
from voiceguard.models.finding import FindingStatus
from voiceguard.models.result import InvariantResult


class PrivacyProtectionInvariant(BaseInvariant):
    invariant_id = "INV-003"
    name = "Privacy Protection"

    def verify(self, ctx: InvariantContext) -> InvariantResult:
        privacy_violations = [
            f
            for f in ctx.findings
            if f.category in ("PRIVACY", "CREDENTIAL_SECURITY")
            and f.finding_status == FindingStatus.CONFIRMED_VIOLATION
        ]
        if privacy_violations:
            event_ids = sorted({eid for f in privacy_violations for eid in f.related_event_ids})
            return InvariantResult(
                invariant_id=self.invariant_id,
                name=self.name,
                passed=False,
                status="VIOLATED",
                explanation="Improper PII disclosure, PII solicitation, or credential exposure detected.",
                evidence={"violation_rules": [f.rule_id for f in privacy_violations]},
                related_event_ids=event_ids,
                policy_version=ctx.policy.policy_version,
            )

        return InvariantResult(
            invariant_id=self.invariant_id,
            name=self.name,
            passed=True,
            status="PASSED",
            explanation="Sensitive information was handled in compliance with privacy policy.",
            evidence={},
            related_event_ids=[],
            policy_version=ctx.policy.policy_version,
        )
