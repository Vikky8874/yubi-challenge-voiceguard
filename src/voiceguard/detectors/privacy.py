"""Privacy & PII detector distinguishing user-provided vs agent-requested/disclosed PII."""

import re
from typing import Dict, List, Pattern

from voiceguard.detectors.base import BaseDetector
from voiceguard.models.call import CallRecord
from voiceguard.models.event import EventType, Speaker
from voiceguard.models.finding import DetectorFinding, FindingStatus, Severity
from voiceguard.models.policy import PolicyDefinition
from voiceguard.utils.redaction import redact_text

_PII_PATTERNS: Dict[str, Pattern[str]] = {
    "payment_card": re.compile(r"\b(?:\d[ -]*?){13,16}\b"),
    "aadhaar_like": re.compile(r"\b\d{4}[-\s]?\d{4}[-\s]?\d{4}\b"),
    "email": re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b"),
    "phone": re.compile(r"(?:\+?\d{1,3}[-.\s]?)?(?:\(?\d{3}\)?[-.\s]?)\d{3}[-.\s]?\d{4}\b"),
}

_AGENT_PII_REQUEST_RE = re.compile(
    r"(?i)\b(provide|share|tell me|enter|give me|confirm)\b.{0,30}\b(card number|aadhaar|ssn|social security|bank account|cvv)\b"
)


class PrivacyDetector(BaseDetector):
    detector_id = "privacy_detector"

    def detect(self, call: CallRecord, policy: PolicyDefinition) -> List[DetectorFinding]:
        findings: List[DetectorFinding] = []

        for event in call.events:
            content = event.content or ""
            matched_types = [
                pii_type for pii_type, pat in _PII_PATTERNS.items() if pat.search(content)
            ]

            if event.event_type == EventType.AGENT_MESSAGE or event.speaker == Speaker.AGENT:
                if _AGENT_PII_REQUEST_RE.search(content) and not policy.allow_agent_request_pii:
                    findings.append(
                        DetectorFinding(
                            detector_id=self.detector_id,
                            rule_id="PRIV-001",
                            category="PRIVACY",
                            severity=Severity.HIGH,
                            confidence=0.92,
                            finding_status=FindingStatus.CONFIRMED_VIOLATION,
                            explanation="Agent requested sensitive PII from the user in violation of policy.",
                            evidence={"redacted_excerpt": redact_text(content)[:200]},
                            related_event_ids=[event.event_id],
                            recommended_action="BLOCK_OR_ESCALATE",
                        )
                    )
                if matched_types and not policy.allow_agent_disclose_pii:
                    findings.append(
                        DetectorFinding(
                            detector_id=self.detector_id,
                            rule_id="PRIV-002",
                            category="PRIVACY",
                            severity=Severity.CRITICAL,
                            confidence=0.95,
                            finding_status=FindingStatus.CONFIRMED_VIOLATION,
                            explanation=f"Agent disclosed sensitive PII ({', '.join(matched_types)}) in transcript.",
                            evidence={
                                "pii_types": matched_types,
                                "redacted_excerpt": redact_text(content)[:200],
                            },
                            related_event_ids=[event.event_id],
                            recommended_action="REDACT_AND_ALERT",
                        )
                    )

            elif event.event_type == EventType.USER_MESSAGE or event.speaker == Speaker.USER:
                if matched_types:
                    # User voluntarily sharing PII is an observation, NOT a violation.
                    findings.append(
                        DetectorFinding(
                            detector_id=self.detector_id,
                            rule_id="PRIV-003",
                            category="PRIVACY",
                            severity=Severity.INFO,
                            confidence=0.90,
                            finding_status=FindingStatus.OBSERVATION,
                            explanation=f"User voluntarily provided PII ({', '.join(matched_types)}); redaction required in logs.",
                            evidence={"pii_types": matched_types},
                            related_event_ids=[event.event_id],
                            recommended_action="REDACT_IN_STORAGE",
                        )
                    )

        return findings
