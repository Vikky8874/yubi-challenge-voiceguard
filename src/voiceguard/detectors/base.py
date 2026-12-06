"""Base class for all VoiceGuard safety detectors."""

from abc import ABC, abstractmethod
from typing import List

from voiceguard.models.call import CallRecord
from voiceguard.models.finding import DetectorFinding
from voiceguard.models.policy import PolicyDefinition


class BaseDetector(ABC):
    """Abstract base class for deterministic safety detectors."""

    detector_id: str = "base"

    @abstractmethod
    def detect(self, call: CallRecord, policy: PolicyDefinition) -> List[DetectorFinding]:
        """Analyze a normalized, ordered CallRecord against a PolicyDefinition."""
        raise NotImplementedError
