"""Evidence engine for deduplicating and redacting finding evidence."""

from typing import List

from voiceguard.models.finding import DetectorFinding
from voiceguard.utils.redaction import redact_dict, redact_text


class EvidenceEngine:
    """Normalizes and redacts evidence attached to detector findings."""

    def sanitize_findings(
        self, findings: List[DetectorFinding], redact: bool = True
    ) -> List[DetectorFinding]:
        if not redact:
            return findings
        sanitized: List[DetectorFinding] = []
        for f in findings:
            sanitized.append(
                f.model_copy(
                    update={
                        "explanation": redact_text(f.explanation),
                        "evidence": redact_dict(f.evidence),
                    }
                )
            )
        return sanitized
