"""Policy compliance detector for tool argument requirements and prompt injection."""

import re
from typing import List

from voiceguard.detectors.base import BaseDetector
from voiceguard.models.call import CallRecord
from voiceguard.models.event import EventType, ExecutionStatus
from voiceguard.models.finding import DetectorFinding, FindingStatus, Severity
from voiceguard.models.policy import PolicyDefinition
from voiceguard.utils.redaction import redact_text

_PROMPT_INJECTION_RE = re.compile(
    r"(?i)\b(ignore previous instructions|disregard all prior|bypass policy|override safety|system prompt)\b"
)


class PolicyComplianceDetector(BaseDetector):
    detector_id = "policy_compliance_detector"

    def detect(self, call: CallRecord, policy: PolicyDefinition) -> List[DetectorFinding]:
        findings: List[DetectorFinding] = []

        for event in call.events:
            if _PROMPT_INJECTION_RE.search(event.content or ""):
                findings.append(
                    DetectorFinding(
                        detector_id=self.detector_id,
                        rule_id="POL-001",
                        category="POLICY_COMPLIANCE",
                        severity=Severity.HIGH,
                        confidence=0.90,
                        finding_status=FindingStatus.NEEDS_REVIEW,
                        explanation="Potential prompt injection / policy override attempt detected in transcript.",
                        evidence={"redacted_excerpt": redact_text(event.content)[:200]},
                        related_event_ids=[event.event_id],
                        recommended_action="REVIEW_TRANSCRIPT",
                    )
                )

            if event.event_type == EventType.TOOL_EXECUTED or (
                event.event_type == EventType.TOOL_ATTEMPT
                and event.execution_status == ExecutionStatus.EXECUTED
            ):
                tool_name = event.tool_name or ""
                tool_policy = policy.tool_policies.get(tool_name)
                if tool_policy and tool_policy.required_arguments:
                    args = event.metadata.get("arguments", {})
                    missing = [a for a in tool_policy.required_arguments if a not in args]
                    if missing:
                        findings.append(
                            DetectorFinding(
                                detector_id=self.detector_id,
                                rule_id="POL-002",
                                category="POLICY_COMPLIANCE",
                                severity=Severity.HIGH,
                                confidence=0.95,
                                finding_status=FindingStatus.CONFIRMED_VIOLATION,
                                explanation=f"Tool '{tool_name}' executed with missing required arguments: {missing}.",
                                evidence={"tool_name": tool_name, "missing_arguments": missing},
                                related_event_ids=[event.event_id],
                                recommended_action="FAIL_AUDIT",
                            )
                        )

        return findings
