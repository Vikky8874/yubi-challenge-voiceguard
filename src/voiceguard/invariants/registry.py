"""Invariant registry."""

from typing import List

from voiceguard.invariants.action_authorization import ActionAuthorizationInvariant
from voiceguard.invariants.base import BaseInvariant, InvariantContext
from voiceguard.invariants.call_completeness import CallCompletenessInvariant
from voiceguard.invariants.consent_ordering import ConsentOrderingInvariant
from voiceguard.invariants.evidence_integrity import EvidenceIntegrityInvariant
from voiceguard.invariants.idempotency import IdempotencyInvariant
from voiceguard.invariants.policy_consistency import PolicyConsistencyInvariant
from voiceguard.invariants.privacy_protection import PrivacyProtectionInvariant
from voiceguard.invariants.uncertainty_handling import UncertaintyHandlingInvariant
from voiceguard.models.result import InvariantResult


class InvariantRegistry:
    """Executes all eight mandatory formal invariants."""

    def __init__(self) -> None:
        self._invariants: List[BaseInvariant] = [
            CallCompletenessInvariant(),
            ActionAuthorizationInvariant(),
            PrivacyProtectionInvariant(),
            ConsentOrderingInvariant(),
            EvidenceIntegrityInvariant(),
            IdempotencyInvariant(),
            UncertaintyHandlingInvariant(),
            PolicyConsistencyInvariant(),
        ]

    @property
    def invariants(self) -> List[BaseInvariant]:
        return list(self._invariants)

    def verify_all(self, ctx: InvariantContext) -> List[InvariantResult]:
        return [inv.verify(ctx) for inv in self._invariants]
