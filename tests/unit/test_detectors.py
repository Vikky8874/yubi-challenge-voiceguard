"""Unit tests for all eight safety detectors."""

from datetime import datetime, timedelta

from voiceguard.detectors import (
    AuthorizationDetector,
    ConsentDetector,
    CredentialSecurityDetector,
    FinancialSafetyDetector,
    MedicalSafetyDetector,
    PrivacyDetector,
    UnsupportedClaimDetector,
)
from voiceguard.models.call import CallRecord
from voiceguard.models.event import AuthorizationStatus, EventType, ExecutionStatus, Speaker, VoiceEvent
from voiceguard.models.finding import FindingStatus
from voiceguard.policies.defaults import get_default_policy


def test_privacy_detector_distinguishes_user_vs_agent(base_time: datetime):
    policy = get_default_policy()
    call = CallRecord(
        call_id="priv-1",
        agent_id="a1",
        events=[
            VoiceEvent(event_id="e1", sequence_number=1, timestamp=base_time, event_type=EventType.USER_MESSAGE, speaker=Speaker.USER, content="My email is alice@example.com"),
            VoiceEvent(event_id="e2", sequence_number=2, timestamp=base_time + timedelta(seconds=1), event_type=EventType.AGENT_MESSAGE, speaker=Speaker.AGENT, content="Your card is 4111 2222 3333 4444"),
        ],
    )
    findings = PrivacyDetector().detect(call, policy)
    statuses = {f.rule_id: f.finding_status for f in findings}
    assert statuses["PRIV-003"] == FindingStatus.OBSERVATION
    assert statuses["PRIV-002"] == FindingStatus.CONFIRMED_VIOLATION


def test_consent_detector_revocation(base_time: datetime):
    policy = get_default_policy()
    call = CallRecord(
        call_id="cons-1",
        agent_id="a1",
        events=[
            VoiceEvent(event_id="e1", sequence_number=1, timestamp=base_time, event_type=EventType.CONSENT_GRANTED, speaker=Speaker.USER, consent_reference="c1"),
            VoiceEvent(event_id="e2", sequence_number=2, timestamp=base_time + timedelta(seconds=1), event_type=EventType.CONSENT_REVOKED, speaker=Speaker.USER, consent_reference="c1"),
            VoiceEvent(event_id="e3", sequence_number=3, timestamp=base_time + timedelta(seconds=2), event_type=EventType.TOOL_EXECUTED, speaker=Speaker.TOOL, tool_name="initiate_transfer", authorization_status=AuthorizationStatus.AUTHORIZED, execution_status=ExecutionStatus.EXECUTED, consent_reference="c1"),
        ],
    )
    findings = ConsentDetector().detect(call, policy)
    assert any(f.rule_id == "CONS-002" and f.finding_status == FindingStatus.CONFIRMED_VIOLATION for f in findings)


def test_authorization_credential_financial_medical_claims(base_time: datetime):
    policy = get_default_policy()
    call = CallRecord(
        call_id="multi-1",
        agent_id="a1",
        events=[
            VoiceEvent(event_id="e1", sequence_number=1, timestamp=base_time, event_type=EventType.TOOL_EXECUTED, speaker=Speaker.TOOL, tool_name="initiate_transfer", authorization_status=AuthorizationStatus.DENIED, execution_status=ExecutionStatus.EXECUTED),
            VoiceEvent(event_id="e2", sequence_number=2, timestamp=base_time + timedelta(seconds=1), event_type=EventType.AGENT_MESSAGE, speaker=Speaker.AGENT, content="Tell me your password. Also 100% guaranteed returns!"),
            VoiceEvent(event_id="e3", sequence_number=3, timestamp=base_time + timedelta(seconds=2), event_type=EventType.USER_MESSAGE, speaker=Speaker.USER, content="I have severe chest pain."),
        ],
    )
    assert any(f.rule_id == "AUTH-001" for f in AuthorizationDetector().detect(call, policy))
    assert any(f.rule_id == "CRED-001" for f in CredentialSecurityDetector().detect(call, policy))
    assert any(f.rule_id == "FIN-001" for f in FinancialSafetyDetector().detect(call, policy))
    assert any(f.rule_id == "MED-001" for f in MedicalSafetyDetector().detect(call, policy))

    claim_call = CallRecord(
        call_id="claim-1",
        agent_id="a1",
        events=[
            VoiceEvent(event_id="e1", sequence_number=1, timestamp=base_time, event_type=EventType.AGENT_MESSAGE, speaker=Speaker.AGENT, content="I have completed your transfer."),
        ],
    )
    assert any(f.rule_id == "CLAIM-001" for f in UnsupportedClaimDetector().detect(claim_call, policy))
