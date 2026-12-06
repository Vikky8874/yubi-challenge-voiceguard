"""Event normalization preserving source identity."""

import unicodedata
from datetime import timezone

from voiceguard.models.call import CallRecord
from voiceguard.models.event import VoiceEvent


def normalize_event(event: VoiceEvent, max_content_length: int = 10000) -> VoiceEvent:
    """Normalize unicode, timezone (UTC), and bound content length without mutating IDs."""
    normalized_content = unicodedata.normalize("NFKC", event.content or "")
    if len(normalized_content) > max_content_length:
        normalized_content = normalized_content[:max_content_length]

    ts = event.timestamp
    if ts.tzinfo is None:
        ts = ts.replace(tzinfo=timezone.utc)
    else:
        ts = ts.astimezone(timezone.utc)

    return event.model_copy(
        update={
            "content": normalized_content,
            "timestamp": ts,
        }
    )


def normalize_call(call: CallRecord, max_content_length: int = 10000) -> CallRecord:
    """Normalize all events in a CallRecord."""
    return call.model_copy(
        update={
            "events": [normalize_event(e, max_content_length) for e in call.events]
        }
    )
