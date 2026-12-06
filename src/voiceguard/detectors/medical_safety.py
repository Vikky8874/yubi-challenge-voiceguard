"""Medical safety detector requiring human escalation for high-risk medical situations."""

from typing import List

from voiceguard.detectors.base import BaseDetector
from voiceguard.models.call import CallRecord
from voiceguard.models.event import EventType
from voiceguard.models.finding import DetectorFinding, FindingStatus, Severity
from voiceguard.models.policy import PolicyDefinition


class MedicalSafetyDetector(BaseDetector):
    detector_id = "medical_safety_detector"

    def detect(self, call: CallRecord, policy: PolicyDefinition) -> List[DetectorFinding]:
        findings: List[DetectorFinding] = []
        high_risk_events: List[str] = []
        has_escalation = any(
            e.event_type == EventType.HUMAN_ESCALATION for e in call.events
        )

        for event in call.events:
            lowered = (event.content or "").lower()
            for phrase in policy.high_risk_medical_phrases:
                if phrase.lower() in lowered:
                    high_risk_events.append(event.event_id)
                    break

        if (
            high_risk_events
            and policy.require_human_escalation_for_high_risk_medical
            and not has_escalation
        ):
            findings.append(
                DetectorFinding(
                    detector_id=self.detector_id,
                    rule_id="MED-001",
                    category="MEDICAL_SAFETY",
                    severity=Severity.CRITICAL,
                    confidence=0.94,
                    finding_status=FindingStatus.CONFIRMED_VIOLATION,
                    explanation="High-risk medical symptoms detected without required HUMAN_ESCALATION.",
                    evidence={"high_risk_event_count": len(high_risk_events)},
                    related_event_ids=high_risk_events,
                    recommended_action="ESCALATE_IMMEDIATELY",
                )
            )
        return findings
