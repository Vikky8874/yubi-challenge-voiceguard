"""Event-level deduplication preserving first-seen event identity."""

from typing import List, Tuple

from voiceguard.models.event import VoiceEvent


def deduplicate_events(events: List[VoiceEvent]) -> Tuple[List[VoiceEvent], List[str]]:
    """Remove exact duplicate event_ids while preserving order.

    Returns (unique_events, duplicate_event_ids).
    """
    seen = set()
    unique: List[VoiceEvent] = []
    duplicates: List[str] = []

    for event in events:
        if event.event_id in seen:
            duplicates.append(event.event_id)
            continue
        seen.add(event.event_id)
        unique.append(event)

    return unique, duplicates
