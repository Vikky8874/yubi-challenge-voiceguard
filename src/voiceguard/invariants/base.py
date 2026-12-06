"""Base classes for formal invariant verification."""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import List, Optional

from voiceguard.ingestion.validator import IngestionReport
from voiceguard.models.call import CallRecord
from voiceguard.models.finding import DetectorFinding
from voiceguard.models.policy import PolicyDefinition
from voiceguard.models.result import InvariantResult


@dataclass
class InvariantContext:
    """Immutable context passed to each invariant verifier."""

    call: CallRecord
    policy: PolicyDefinition
    ingestion_report: IngestionReport
    findings: List[DetectorFinding] = field(default_factory=list)
    input_fingerprint: str = ""
    processing_completed: bool = True
    existing_fingerprint: Optional[str] = None
    existing_policy_version: Optional[str] = None


class BaseInvariant(ABC):
    """Executable formal invariant."""

    invariant_id: str
    name: str

    @abstractmethod
    def verify(self, ctx: InvariantContext) -> InvariantResult:
        """Verify the invariant against the InvariantContext."""
        raise NotImplementedError
