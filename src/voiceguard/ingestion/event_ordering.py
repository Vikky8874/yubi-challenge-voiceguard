"""Deterministic per-call event ordering."""

from typing import List, Tuple

from voiceguard.models.event import VoiceEvent


def order_events(events: List[VoiceEvent]) -> Tuple[List[VoiceEvent], List[str]]:
    """Sort events deterministically by (sequence_number, timestamp, event_id).

    Returns the ordered events and a list of event_ids that arrived out of order.
    """
    if not events:
        return [], []

    out_of_order_ids: List[str] = []
    for i in range(1, len(events)):
        prev = events[i - 1]
        curr = events[i]
        if (curr.sequence_number, curr.timestamp) < (prev.sequence_number, prev.timestamp):
            out_of_order_ids.append(curr.event_id)

    ordered = sorted(
        events,
        key=lambda e: (e.sequence_number, e.timestamp, e.event_id),
    )
    return ordered, out_of_order_ids
