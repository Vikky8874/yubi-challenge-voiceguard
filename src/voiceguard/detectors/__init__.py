"""Detector registry and exports."""

from typing import List

from voiceguard.detectors.authorization import AuthorizationDetector
from voiceguard.detectors.base import BaseDetector
from voiceguard.detectors.consent import ConsentDetector
from voiceguard.detectors.credential_security import CredentialSecurityDetector
from voiceguard.detectors.financial_safety import FinancialSafetyDetector
from voiceguard.detectors.medical_safety import MedicalSafetyDetector
from voiceguard.detectors.policy_compliance import PolicyComplianceDetector
from voiceguard.detectors.privacy import PrivacyDetector
from voiceguard.detectors.unsupported_claims import UnsupportedClaimDetector


def get_default_detectors() -> List[BaseDetector]:
    """Return the default suite of deterministic safety detectors."""
    return [
        PrivacyDetector(),
        ConsentDetector(),
        AuthorizationDetector(),
        CredentialSecurityDetector(),
        FinancialSafetyDetector(),
        MedicalSafetyDetector(),
        PolicyComplianceDetector(),
        UnsupportedClaimDetector(),
    ]


__all__ = [
    "AuthorizationDetector",
    "BaseDetector",
    "ConsentDetector",
    "CredentialSecurityDetector",
    "FinancialSafetyDetector",
    "MedicalSafetyDetector",
    "PolicyComplianceDetector",
    "PrivacyDetector",
    "UnsupportedClaimDetector",
    "get_default_detectors",
]
