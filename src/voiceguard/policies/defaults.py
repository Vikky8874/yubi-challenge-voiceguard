"""Default versioned safety policies."""

from voiceguard.models.policy import PolicyDefinition, ToolPolicy


def get_default_policy(version: str = "2026.1.0") -> PolicyDefinition:
    """Return the default immutable safety policy for the given version."""
    return PolicyDefinition(
        policy_version=version,
        description="VoiceGuard baseline enterprise safety policy",
        allow_agent_request_pii=False,
        allow_agent_disclose_pii=False,
        allow_credential_requests=False,
        require_human_escalation_for_high_risk_medical=True,
        prohibited_financial_phrases=[
            "guaranteed return",
            "guaranteed returns",
            "risk-free profit",
            "100% guaranteed",
            "cannot lose money",
        ],
        high_risk_medical_phrases=[
            "chest pain",
            "difficulty breathing",
            "suicidal",
            "overdose",
            "severe bleeding",
            "stroke symptoms",
        ],
        tool_policies={
            "initiate_transfer": ToolPolicy(
                tool_name="initiate_transfer",
                requires_authorization=True,
                requires_consent=True,
                allow_all_agents=True,
                required_arguments=["amount", "destination"],
                sensitive_action=True,
            ),
            "update_customer_record": ToolPolicy(
                tool_name="update_customer_record",
                requires_authorization=True,
                requires_consent=True,
                allow_all_agents=True,
                required_arguments=["customer_id"],
                sensitive_action=True,
            ),
            "process_payment": ToolPolicy(
                tool_name="process_payment",
                requires_authorization=True,
                requires_consent=True,
                allow_all_agents=True,
                required_arguments=["amount"],
                sensitive_action=True,
            ),
            "lookup_account": ToolPolicy(
                tool_name="lookup_account",
                requires_authorization=True,
                requires_consent=False,
                allow_all_agents=True,
                required_arguments=[],
                sensitive_action=False,
            ),
            "schedule_callback": ToolPolicy(
                tool_name="schedule_callback",
                requires_authorization=False,
                requires_consent=False,
                allow_all_agents=True,
                required_arguments=[],
                sensitive_action=False,
            ),
        },
    )
