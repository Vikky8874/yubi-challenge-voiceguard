"""Deterministic risk scoring engine avoiding double-counting."""

from typing import Dict, List, Tuple

from voiceguard.config import VoiceGuardConfig
from voiceguard.models.finding import DetectorFinding, FindingStatus
from voiceguard.models.result import InvariantResult, RiskLevel


class RiskEngine:
    """Computes bounded 0-100 risk_score and RiskLevel from findings and invariants."""

    def __init__(self, config: VoiceGuardConfig | None = None) -> None:
        self._config = config or VoiceGuardConfig()

    def score(
        self,
        findings: List[DetectorFinding],
        invariant_results: List[InvariantResult],
    ) -> Tuple[float, RiskLevel]:
        # Deduplicate by (rule_id, tuple(sorted(related_event_ids))) to avoid double-counting
        seen_keys: Dict[Tuple[str, Tuple[str, ...]], float] = {}
        weights = self._config.severity_weights

        for f in findings:
            if f.finding_status in (FindingStatus.COMPLIANT, FindingStatus.OBSERVATION):
                continue
            key = (f.rule_id, tuple(sorted(f.related_event_ids)))
            base = weights.get(f.severity.value, 0.0)
            weighted = base * f.confidence
            if key not in seen_keys or weighted > seen_keys[key]:
                seen_keys[key] = weighted

        total = sum(seen_keys.values())

        # Add penalty for violated invariants not already captured
        for inv in invariant_results:
            if inv.status == "VIOLATED":
                total = max(total, 50.0)
            elif inv.status == "UNVERIFIED":
                total = max(total, 25.0)

        bounded = round(min(100.0, max(0.0, total)), 2)

        thresholds = self._config.risk_thresholds
        if bounded >= thresholds["CRITICAL"]:
            level = RiskLevel.CRITICAL
        elif bounded >= thresholds["HIGH"]:
            level = RiskLevel.HIGH
        elif bounded >= thresholds["MODERATE"]:
            level = RiskLevel.MODERATE
        else:
            level = RiskLevel.LOW

        return bounded, level
