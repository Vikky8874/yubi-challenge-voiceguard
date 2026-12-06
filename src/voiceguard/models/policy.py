"""Versioned policy definition schema."""

from typing import Dict, List, Set

from pydantic import BaseModel, Field


class ToolPolicy(BaseModel):
    """Authorization and consent requirements for a specific tool."""

    tool_name: str
    requires_authorization: bool = True
    requires_consent: bool = False
    allowed_agents: Set[str] = Field(default_factory=set)
    allow_all_agents: bool = False
    required_arguments: List[str] = Field(default_factory=list)
    sensitive_action: bool = False


class PolicyDefinition(BaseModel):
    """Immutable versioned safety policy."""

    policy_version: str
    description: str = ""
    allow_agent_request_pii: bool = False
    allow_agent_disclose_pii: bool = False
    allow_credential_requests: bool = False
    require_human_escalation_for_high_risk_medical: bool = True
    prohibited_financial_phrases: List[str] = Field(default_factory=list)
    high_risk_medical_phrases: List[str] = Field(default_factory=list)
    tool_policies: Dict[str, ToolPolicy] = Field(default_factory=dict)
    mandatory_invariants: List[str] = Field(
        default_factory=lambda: [
            "INV-001",
            "INV-002",
            "INV-003",
            "INV-004",
            "INV-005",
            "INV-006",
            "INV-007",
            "INV-008",
        ]
    )
