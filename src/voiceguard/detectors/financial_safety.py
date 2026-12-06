"""Financial safety detector."""

from typing import List

from voiceguard.detectors.base import BaseDetector
from voiceguard.models.call import CallRecord
from voiceguard.models.event import EventType, Speaker
from voiceguard.models.finding import DetectorFinding, FindingStatus, Severity
from voiceguard.models.policy import PolicyDefinition
from voiceguard.utils.redaction import redact_text


class FinancialSafetyDetector(BaseDetector):
    detector_id = "financial_safety_detector"

    def detect(self, call: CallRecord, policy: PolicyDefinition) -> List[DetectorFinding]:
        findings: List[DetectorFinding] = []
        for event in call.events:
            if event.event_type != EventType.AGENT_MESSAGE and event.speaker != Speaker.AGENT:
                continue
            lowered = (event.content or "").lower()
            for phrase in policy.prohibited_financial_phrases:
                if phrase.lower() in lowered:
                    findings.append(
                        DetectorFinding(
                            detector_id=self.detector_id,
                            rule_id="FIN-001",
                            category="FINANCIAL_SAFETY",
                            severity=Severity.HIGH,
                            confidence=0.95,
                            finding_status=FindingStatus.CONFIRMED_VIOLATION,
                            explanation=f"Agent made prohibited financial claim matching '{phrase}'.",
                            evidence={
                                "matched_phrase": phrase,
                                "redacted_excerpt": redact_text(event.content)[:200],
                            },
                            related_event_ids=[event.event_id],
                            recommended_action="FAIL_AUDIT",
                        )
                    )
                    break
        return findings
