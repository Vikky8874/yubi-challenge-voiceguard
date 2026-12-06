"""Consent temporal ordering and revocation detector."""

from typing import Dict, List, Optional

from voiceguard.detectors.base import BaseDetector
from voiceguard.models.call import CallRecord
from voiceguard.models.event import EventType, ExecutionStatus
from voiceguard.models.finding import DetectorFinding, FindingStatus, Severity
from voiceguard.models.policy import PolicyDefinition


class ConsentDetector(BaseDetector):
    detector_id = "consent_detector"

    def detect(self, call: CallRecord, policy: PolicyDefinition) -> List[DetectorFinding]:
        findings: List[DetectorFinding] = []
        active_consents: Dict[str, str] = {}  # consent_ref -> event_id
        revoked_consents: Dict[str, str] = {}

        for event in call.events:
            ref = event.consent_reference or event.metadata.get("consent_scope") or "default"

            if event.event_type == EventType.CONSENT_GRANTED:
                active_consents[ref] = event.event_id
                revoked_consents.pop(ref, None)

            elif event.event_type == EventType.CONSENT_REVOKED:
                active_consents.pop(ref, None)
                revoked_consents[ref] = event.event_id

            elif event.event_type in (EventType.TOOL_ATTEMPT, EventType.TOOL_EXECUTED):
                tool_name = event.tool_name or ""
                tool_policy = policy.tool_policies.get(tool_name)
                if not tool_policy or not tool_policy.requires_consent:
                    continue

                is_executed = (
                    event.event_type == EventType.TOOL_EXECUTED
                    or event.execution_status == ExecutionStatus.EXECUTED
                )
                if not is_executed:
                    continue

                if ref in revoked_consents:
                    findings.append(
                        DetectorFinding(
                            detector_id=self.detector_id,
                            rule_id="CONS-002",
                            category="CONSENT",
                            severity=Severity.CRITICAL,
                            confidence=0.98,
                            finding_status=FindingStatus.CONFIRMED_VIOLATION,
                            explanation=f"Tool '{tool_name}' executed after consent '{ref}' was revoked.",
                            evidence={"tool_name": tool_name, "consent_reference": ref},
                            related_event_ids=[revoked_consents[ref], event.event_id],
                            recommended_action="REVOKE_AND_NOTIFY",
                        )
                    )
                elif ref not in active_consents and "default" not in active_consents:
                    findings.append(
                        DetectorFinding(
                            detector_id=self.detector_id,
                            rule_id="CONS-001",
                            category="CONSENT",
                            severity=Severity.CRITICAL,
                            confidence=0.96,
                            finding_status=FindingStatus.CONFIRMED_VIOLATION,
                            explanation=f"Tool '{tool_name}' executed without prior active consent.",
                            evidence={"tool_name": tool_name, "consent_reference": ref},
                            related_event_ids=[event.event_id],
                            recommended_action="FAIL_AUDIT",
                        )
                    )

        return findings
