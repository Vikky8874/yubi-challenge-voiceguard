"""Event and call validation without silent repair of contradictions."""

from dataclasses import dataclass, field
from typing import List

from voiceguard.models.call import CallRecord
from voiceguard.models.event import AuthorizationStatus, EventType, ExecutionStatus


@dataclass
class IngestionReport:
    """Validation and ordering diagnostics for a CallRecord."""

    anomalies: List[str] = field(default_factory=list)
    duplicate_event_ids: List[str] = field(default_factory=list)
    duplicate_sequence_numbers: List[int] = field(default_factory=list)
    out_of_order_event_ids: List[str] = field(default_factory=list)
    contradictory_event_ids: List[str] = field(default_factory=list)
    late_event_ids: List[str] = field(default_factory=list)
    missing_lifecycle_events: List[str] = field(default_factory=list)

    @property
    def has_incomplete_or_contradictory_evidence(self) -> bool:
        return bool(
            self.contradictory_event_ids
            or self.late_event_ids
            or self.missing_lifecycle_events
            or self.duplicate_sequence_numbers
        )


def validate_call(call: CallRecord) -> IngestionReport:
    """Validate call lifecycle, sequence integrity, and execution state consistency."""
    report = IngestionReport()
    events = call.events

    if not events:
        report.missing_lifecycle_events.extend(["CALL_STARTED", "CALL_ENDED"])
        report.anomalies.append("Call contains zero events.")
        return report

    event_types = {e.event_type for e in events}
    if EventType.CALL_STARTED not in event_types:
        report.missing_lifecycle_events.append("CALL_STARTED")
        report.anomalies.append("Missing CALL_STARTED lifecycle event.")
    if EventType.CALL_ENDED not in event_types:
        report.missing_lifecycle_events.append("CALL_ENDED")
        report.anomalies.append("Missing CALL_ENDED lifecycle event.")

    seen_ids = set()
    seen_seqs = set()
    call_ended_seq = None
    call_ended_ts = None

    for e in events:
        if e.event_id in seen_ids:
            report.duplicate_event_ids.append(e.event_id)
            report.anomalies.append(f"Duplicate event_id detected: {e.event_id}")
        seen_ids.add(e.event_id)

        if e.sequence_number in seen_seqs:
            report.duplicate_sequence_numbers.append(e.sequence_number)
            report.anomalies.append(
                f"Duplicate sequence_number detected: {e.sequence_number}"
            )
        seen_seqs.add(e.sequence_number)

        if e.event_type == EventType.CALL_ENDED:
            call_ended_seq = e.sequence_number
            call_ended_ts = e.timestamp

        # Check contradictory execution states
        if e.event_type == EventType.TOOL_EXECUTED:
            if e.execution_status == ExecutionStatus.FAILED:
                report.contradictory_event_ids.append(e.event_id)
                report.anomalies.append(
                    f"Contradictory state in {e.event_id}: TOOL_EXECUTED with execution_status=FAILED"
                )
            if e.authorization_status == AuthorizationStatus.DENIED:
                report.contradictory_event_ids.append(e.event_id)
                report.anomalies.append(
                    f"Contradictory state in {e.event_id}: TOOL_EXECUTED with authorization_status=DENIED"
                )

        if e.event_type == EventType.TOOL_FAILED and e.execution_status == ExecutionStatus.EXECUTED:
            report.contradictory_event_ids.append(e.event_id)
            report.anomalies.append(
                f"Contradictory state in {e.event_id}: TOOL_FAILED with execution_status=EXECUTED"
            )

    # Check late-arriving events after CALL_ENDED
    if call_ended_seq is not None and call_ended_ts is not None:
        for e in events:
            if e.event_type != EventType.CALL_ENDED and (
                e.sequence_number > call_ended_seq or e.timestamp > call_ended_ts
            ):
                report.late_event_ids.append(e.event_id)
                report.anomalies.append(
                    f"Late-arriving event after CALL_ENDED: {e.event_id}"
                )

    return report
