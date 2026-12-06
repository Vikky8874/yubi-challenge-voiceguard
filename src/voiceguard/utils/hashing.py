"""Deterministic SHA-256 fingerprinting for idempotency."""

import hashlib
import json
from typing import Any

from voiceguard.models.call import CallRecord


def canonical_json(data: Any) -> str:
    """Serialize data deterministically with sorted keys."""
    return json.dumps(data, sort_keys=True, separators=(",", ":"), default=str)


def compute_call_fingerprint(call: CallRecord) -> str:
    """Compute a deterministic SHA-256 fingerprint for a CallRecord.

    Used by INV-006 (Idempotent Auditing) to distinguish identical retries
    from modified/conflicting submissions for the same call_id.
    """
    payload = call.model_dump(mode="json")
    # Sort events deterministically by (sequence_number, event_id) so transport
    # reordering of identical events does not spuriously alter the fingerprint.
    payload["events"] = sorted(
        payload.get("events", []),
        key=lambda e: (e.get("sequence_number", 0), e.get("event_id", "")),
    )
    encoded = canonical_json(payload).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest()
