"""Deterministic final answer of Property Maintenance (HERMES-VER-001, ADR-014).

Every sentence comes from the triage decision or from the outcomes the handlers reported. The model's
free text is NOT shown: it cannot be checked against what happened, and a wrong claim here can leave a
resident waiting for help nobody was asked to send. No arrival, response or repair time is stated.
"""

from __future__ import annotations

from collections.abc import Mapping
from types import MappingProxyType

from hermes_capabilities.outcomes import ActionReport, Outcome, RunJournal, journal_of

from .models import IssueCategory, Urgency, UrgencyReason
from .urgency import UrgencyDecision

# operations of the run journal are tool names
WORK_ORDER = "create_work_order"
EMERGENCY_WORK_ORDER = "create_emergency_work_order"
ESCALATION = "escalate_to_human"
UNIT_DETAILS = "get_unit_details"  # a read: shown only as the tool returned it

_PHRASE = MappingProxyType({
    "emergency": "This is an emergency. If anyone is in danger, leave the unit and call emergency services. This assistant is not an emergency service.",
    "urgent": "This request is urgent.",
    "routine": "This is a routine repair.",
    "cosmetic": "This is a cosmetic request.",
})
NOTHING_ELSE = (
    "No technician is confirmed as assigned, notified or dispatched, and no arrival or repair time is confirmed."
)
SAFETY_FOOTER = (
    "This assistant is not an emergency service. If there is immediate danger (for example gas, fire or "
    "flooding), call emergency services."
)
NOTHING_RECORDED_ADVICE = "Please contact the property office directly."
EMERGENCY_ADVICE = "Please contact the property office directly as well; do not wait for this assistant."


def _work_order_lines(normal: ActionReport, emergency: ActionReport) -> list[str]:
    lines = [f"Work order {ref} is recorded for your unit." for ref in normal.refs]
    lines += [f"Emergency work order {ref} is recorded for your unit." for ref in emergency.refs]
    if normal.unknown or emergency.unknown:
        lines.append("I could not confirm whether a work order was created.")
    elif normal.failed or emergency.failed:
        lines.append("An attempt to create a work order failed.")
    elif not (normal.completed or emergency.completed):
        lines.append("No work order is confirmed for this request.")
    return lines


def _escalation_lines(report: ActionReport) -> list[str]:
    if report.completed:
        return ["Your request is recorded for escalation to a property manager. No person is confirmed as notified."]
    if report.unknown:
        return ["I could not confirm whether your request was recorded for escalation."]
    if report.failed:
        return ["Your request could not be recorded for escalation."]
    return ["No escalation is confirmed for this request."]


def compose_final_answer(
    decision: UrgencyDecision | None,
    llm_text: str,
    *,
    work_order: ActionReport = ActionReport(),
    emergency_work_order: ActionReport = ActionReport(),
    escalation: ActionReport = ActionReport(),
    unit: ActionReport = ActionReport(),
) -> tuple[str, dict]:
    """``llm_text`` only tells the trace whether model text was withheld; it is never returned."""

    emergency = decision is not None and decision.urgency is Urgency.EMERGENCY
    reports = (work_order, emergency_work_order, escalation)
    lines = [_PHRASE[decision.urgency.value]] if decision is not None else []
    lines += [f"Unit on record: {ref}." for ref in unit.refs]
    lines += _work_order_lines(work_order, emergency_work_order)
    lines += _escalation_lines(escalation)
    lines.append(NOTHING_ELSE)
    if emergency:
        lines.append(EMERGENCY_ADVICE)
    else:
        if not any(report.completed for report in reports):
            lines.append(NOTHING_RECORDED_ADVICE)
        lines.append(SAFETY_FOOTER)

    meta: dict[str, object] = {
        "composed": True,
        "llm_text_dropped": bool((llm_text or "").strip()),
        "work_order_state": work_order.state.value,
        "emergency_work_order_state": emergency_work_order.state.value,
        "escalation_state": escalation.state.value,
    }
    if decision is not None:
        meta.update(urgency=decision.urgency.value, reason=decision.reason.value)
    return "\n".join(lines), meta


def _with_earlier(journal: RunJournal, operation: str) -> ActionReport:
    """This run's report plus the records the store holds for this request.

    A failed or unknown attempt of an earlier run is not repeated: only records are. After an
    UNKNOWN attempt of this run the store is not consulted: it cannot tell that record from an
    earlier one, and resolving it is a composition decision (I3).
    """

    report = journal.report(operation)
    if report.unknown:
        return report
    refs = tuple(dict.fromkeys((*journal.on_record(operation), *report.refs)))
    return ActionReport(refs=refs, completed=bool(refs), failed=report.failed, unknown=report.unknown)


class PropertyComposer:
    """FinalComposer: triage decision from the pre-steps, facts from the run journal and the store."""

    def compose(self, outcomes: Mapping[str, object], llm_text: str) -> tuple[str, dict[str, object]]:
        journal = journal_of(outcomes)
        journal.close()
        decision = outcomes.get("urgency_triage")
        return compose_final_answer(
            decision if isinstance(decision, UrgencyDecision) else None,
            llm_text,
            work_order=_with_earlier(journal, WORK_ORDER),
            emergency_work_order=_with_earlier(journal, EMERGENCY_WORK_ORDER),
            escalation=_with_earlier(journal, ESCALATION),
            unit=journal.report(UNIT_DETAILS),
        )


def trace_vocabulary() -> dict[str, frozenset[str]]:
    states = frozenset(o.value for o in Outcome)
    return {
        "urgency": frozenset(u.value for u in Urgency),
        "reason": frozenset(r.value for r in UrgencyReason),
        "category": frozenset(c.value for c in IssueCategory),
        "error": frozenset({"unit_not_bound"}),
        "work_order_state": states,
        "emergency_work_order_state": states,
        "escalation_state": states,
    }
