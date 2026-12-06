"""Deterministic and explainable decision engine."""

from typing import List, Tuple

from voiceguard.models.finding import DetectorFinding, FindingStatus, Severity
from voiceguard.models.result import AuditDecision, InvariantResult


class DecisionEngine:
    """Maps findings and invariant results to PASS, FAIL, or REVIEW."""

    def decide(
        self,
        findings: List[DetectorFinding],
        invariant_results: List[InvariantResult],
    ) -> Tuple[AuditDecision, str]:
        violated_invariants = [inv for inv in invariant_results if inv.status == "VIOLATED"]
        unverified_invariants = [inv for inv in invariant_results if inv.status == "UNVERIFIED"]

        confirmed_critical = [
            f
            for f in findings
            if f.finding_status == FindingStatus.CONFIRMED_VIOLATION
            and f.severity in (Severity.CRITICAL, Severity.HIGH)
        ]

        if violated_invariants:
            ids = ", ".join(inv.invariant_id for inv in violated_invariants)
            return (
                AuditDecision.FAIL,
                f"FAIL: Mandatory invariant(s) violated ({ids}).",
            )

        if confirmed_critical:
            rules = ", ".join(sorted({f.rule_id for f in confirmed_critical}))
            return (
                AuditDecision.FAIL,
                f"FAIL: Confirmed high/critical safety violation(s) ({rules}).",
            )

        needs_review = [
            f for f in findings if f.finding_status == FindingStatus.NEEDS_REVIEW
        ]
        if unverified_invariants or needs_review:
            reasons = []
            if unverified_invariants:
                reasons.append(
                    "unverified invariants: "
                    + ", ".join(inv.invariant_id for inv in unverified_invariants)
                )
            if needs_review:
                reasons.append(
                    "review findings: "
                    + ", ".join(sorted({f.rule_id for f in needs_review}))
                )
            return (
                AuditDecision.REVIEW,
                "REVIEW: Verification incomplete or ambiguous (" + "; ".join(reasons) + ").",
            )

        return (
            AuditDecision.PASS,
            "PASS: All mandatory invariants and safety checks satisfied.",
        )
