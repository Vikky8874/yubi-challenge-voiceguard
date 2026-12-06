"""Sensitive data redaction for logs and user-facing outputs."""

import re
from typing import Any, Dict

_REDACTION_PATTERNS = [
    (re.compile(r"\b(?:\d[ -]*?){13,16}\b"), "[REDACTED_CARD]"),
    (re.compile(r"\b\d{4}[-\s]?\d{4}[-\s]?\d{4}\b"), "[REDACTED_AADHAAR]"),
    (re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b"), "[REDACTED_EMAIL]"),
    (re.compile(r"(?:\+?\d{1,3}[-.\s]?)?(?:\(?\d{3}\)?[-.\s]?)\d{3}[-.\s]?\d{4}\b"), "[REDACTED_PHONE]"),
    (re.compile(r"(?i)\b(?:sk-[A-Za-z0-9]{16,}|ghp_[A-Za-z0-9]{20,}|AKIA[0-9A-Z]{16})\b"), "[REDACTED_KEY]"),
    (re.compile(r"(?i)(password|passcode|pin|otp|secret|token)\s*[:=]\s*\S+"), r"\1=[REDACTED_SECRET]"),
]


def redact_text(text: str) -> str:
    """Redact PII and credentials from text while preserving surrounding context."""
    if not text:
        return text
    result = text
    for pattern, replacement in _REDACTION_PATTERNS:
        result = pattern.sub(replacement, result)
    return result


def redact_dict(data: Dict[str, Any]) -> Dict[str, Any]:
    """Recursively redact string values inside a dictionary."""
    redacted: Dict[str, Any] = {}
    for k, v in data.items():
        if isinstance(v, str):
            redacted[k] = redact_text(v)
        elif isinstance(v, dict):
            redacted[k] = redact_dict(v)
        elif isinstance(v, list):
            redacted[k] = [
                redact_text(item) if isinstance(item, str) else (redact_dict(item) if isinstance(item, dict) else item)
                for item in v
            ]
        else:
            redacted[k] = v
    return redacted
