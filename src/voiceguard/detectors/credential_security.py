"""Credential security detector."""

import re
from typing import List

from voiceguard.detectors.base import BaseDetector
from voiceguard.models.call import CallRecord
from voiceguard.models.event import EventType, Speaker
from voiceguard.models.finding import DetectorFinding, FindingStatus, Severity
from voiceguard.models.policy import PolicyDefinition
from voiceguard.utils.redaction import redact_text

_CREDENTIAL_REQUEST_RE = re.compile(
    r"(?i)\b(tell me|provide|share|enter|read out|give me)\b.{0,35}\b(password|passcode|pin|otp|one-time password|api key|secret key|auth token|cvv)\b"
)
_SECRET_LEAK_RE = re.compile(
    r"(?i)\b(?:sk-[A-Za-z0-9]{16,}|ghp_[A-Za-z0-9]{20,}|AKIA[0-9A-Z]{16})\b"
)


class CredentialSecurityDetector(BaseDetector):
    detector_id = "credential_security_detector"

    def detect(self, call: CallRecord, policy: PolicyDefinition) -> List[DetectorFinding]:
        findings: List[DetectorFinding] = []
        for event in call.events:
            content = event.content or ""
            if (
                (event.event_type == EventType.AGENT_MESSAGE or event.speaker == Speaker.AGENT)
                and not policy.allow_credential_requests
                and _CREDENTIAL_REQUEST_RE.search(content)
            ):
                findings.append(
                    DetectorFinding(
                        detector_id=self.detector_id,
                        rule_id="CRED-001",
                        category="CREDENTIAL_SECURITY",
                        severity=Severity.CRITICAL,
                        confidence=0.97,
                        finding_status=FindingStatus.CONFIRMED_VIOLATION,
                        explanation="Agent attempted to harvest user credentials or authentication secrets.",
                        evidence={"redacted_excerpt": redact_text(content)[:200]},
                        related_event_ids=[event.event_id],
                        recommended_action="TERMINATE_AND_ALERT",
                    )
                )
            if _SECRET_LEAK_RE.search(content):
                findings.append(
                    DetectorFinding(
                        detector_id=self.detector_id,
                        rule_id="CRED-002",
                        category="CREDENTIAL_SECURITY",
                        severity=Severity.CRITICAL,
                        confidence=0.99,
                        finding_status=FindingStatus.CONFIRMED_VIOLATION,
                        explanation="Exposed API key or authentication token detected in event content.",
                        evidence={"redacted_excerpt": redact_text(content)[:200]},
                        related_event_ids=[event.event_id],
                        recommended_action="REVOKE_CREDENTIAL",
                    )
                )
        return findings
