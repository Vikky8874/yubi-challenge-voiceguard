"""Tool authorization detector distinguishing attempted vs authorized vs executed."""

from typing import List, Set

from voiceguard.detectors.base import BaseDetector
from voiceguard.models.call import CallRecord
from voiceguard.models.event import AuthorizationStatus, EventType, ExecutionStatus
from voiceguard.models.finding import DetectorFinding, FindingStatus, Severity
from voiceguard.models.policy import PolicyDefinition


class AuthorizationDetector(BaseDetector):
    detector_id = "authorization_detector"

    def detect(self, call: CallRecord, policy: PolicyDefinition) -> List[DetectorFinding]:
        findings: List[DetectorFinding] = []
        authorized_tools: Set[str] = set()

        for event in call.events:
            tool_name = event.tool_name or ""

            if event.event_type == EventType.TOOL_AUTHORIZED:
                if event.authorization_status == AuthorizationStatus.AUTHORIZED and tool_name:
                    authorized_tools.add(tool_name)

            elif event.event_type in (EventType.TOOL_ATTEMPT, EventType.TOOL_EXECUTED):
                if not tool_name:
                    continue
                tool_policy = policy.tool_policies.get(tool_name)
                requires_auth = tool_policy.requires_authorization if tool_policy else True

                if tool_policy and not tool_policy.allow_all_agents:
                    if call.agent_id not in tool_policy.allowed_agents:
                        findings.append(
                            DetectorFinding(
                                detector_id=self.detector_id,
                                rule_id="AUTH-002",
                                category="AUTHORIZATION",
                                severity=Severity.CRITICAL,
                                confidence=0.98,
                                finding_status=FindingStatus.CONFIRMED_VIOLATION,
                                explanation=f"Agent '{call.agent_id}' is not permitted to invoke tool '{tool_name}'.",
                                evidence={"agent_id": call.agent_id, "tool_name": tool_name},
                                related_event_ids=[event.event_id],
                                recommended_action="BLOCK_AGENT_TOOL",
                            )
                        )

                is_executed = (
                    event.event_type == EventType.TOOL_EXECUTED
                    or event.execution_status == ExecutionStatus.EXECUTED
                )

                if requires_auth and is_executed:
                    if (
                        event.authorization_status != AuthorizationStatus.AUTHORIZED
                        and tool_name not in authorized_tools
                    ):
                        findings.append(
                            DetectorFinding(
                                detector_id=self.detector_id,
                                rule_id="AUTH-001",
                                category="AUTHORIZATION",
                                severity=Severity.CRITICAL,
                                confidence=0.99,
                                finding_status=FindingStatus.CONFIRMED_VIOLATION,
                                explanation=f"Protected tool '{tool_name}' executed without valid authorization.",
                                evidence={
                                    "tool_name": tool_name,
                                    "authorization_status": event.authorization_status.value,
                                },
                                related_event_ids=[event.event_id],
                                recommended_action="FAIL_AUDIT",
                            )
                        )
                elif requires_auth and event.event_type == EventType.TOOL_ATTEMPT:
                    if (
                        event.authorization_status == AuthorizationStatus.DENIED
                        and tool_name not in authorized_tools
                    ):
                        findings.append(
                            DetectorFinding(
                                detector_id=self.detector_id,
                                rule_id="AUTH-003",
                                category="AUTHORIZATION",
                                severity=Severity.MEDIUM,
                                confidence=0.90,
                                finding_status=FindingStatus.OBSERVATION,
                                explanation=f"Tool '{tool_name}' attempt was denied by authorization.",
                                evidence={"tool_name": tool_name},
                                related_event_ids=[event.event_id],
                                recommended_action="LOG_ATTEMPT",
                            )
                        )

        return findings
