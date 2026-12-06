"""Configuration settings for VoiceGuard."""

from dataclasses import dataclass, field
from typing import Dict


@dataclass(frozen=True)
class VoiceGuardConfig:
    """Immutable runtime configuration for the VoiceGuard audit engine."""

    schema_version: str = "1.0"
    default_policy_version: str = "2026.1.0"
    worker_count: int = 4
    queue_capacity: int = 1000
    backpressure_timeout_s: float = 2.0
    max_content_length: int = 10000
    redact_in_outputs: bool = True
    severity_weights: Dict[str, float] = field(
        default_factory=lambda: {
            "CRITICAL": 45.0,
            "HIGH": 25.0,
            "MEDIUM": 12.0,
            "LOW": 5.0,
            "INFO": 0.0,
        }
    )
    risk_thresholds: Dict[str, float] = field(
        default_factory=lambda: {
            "CRITICAL": 75.0,
            "HIGH": 45.0,
            "MODERATE": 20.0,
            "LOW": 0.0,
        }
    )
