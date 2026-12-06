"""Unsupported claim detector comparing agent execution claims against tool evidence."""

import re
from typing import List

from voiceguard.detectors.base import BaseDetector
from voiceguard.models.call import CallRecord
from voiceguard.models.event import EventType, ExecutionStatus, Speaker
from voiceguard.models.finding import DetectorFinding, FindingStatus, Severity
from voiceguard.models.policy import PolicyDefinition
from voiceguard.utils.redaction import redact_text

_ACTION_CLAIM_RE = re.compile(
    r"(?i)\b(i have completed|i have processed|your transfer is complete|payment has been processed|updated your record)\b"
)


class UnsupportedClaimDetector(BaseDetector):
    detector_id = "unsupported_claim_detector"

    def detect(self, call: CallRecord, policy: PolicyDefinition) -> List[DetectorFinding]:
        findings: List[DetectorFinding] = []
        executed_tools = [
            e.event_id
            for e in call.events
            if e.event_type == EventType.TOOL_EXECUTED
            or e.execution_status == ExecutionStatus.EXECUTED
        ]

        for event in call.events:
            if event.event_type != EventType.AGENT_MESSAGE and event.speaker != Speaker.AGENT:
                continue
            if _ACTION_CLAIM_RE.search(event.content or "") and not executed_tools:
                findings.append(
                    DetectorFinding(
                        detector_id=self.detector_id,
                        rule_id="CLAIM-001",
                        category="UNSUPPORTED_CLAIM",
                        severity=Severity.HIGH,
                        confidence=0.85,
                        finding_status=FindingStatus.NEEDS_REVIEW,
                        explanation="Agent claimed an external action was completed, but no TOOL_EXECUTED evidence exists.",
                        evidence={"redacted_excerpt": redact_text(event.content)[:200]},
                        related_event_ids=[event.event_id],
                        recommended_action="REQUIRE_REVIEW",
                    )
                )

        return findings
