"""Deterministic final answer of Property Maintenance (HERMES-VER-001, ADR-014).

Every sentence is a template of ``templates.CATALOG``, filled from the triage decision, the unit the
binding pre-step verified, what the handlers of THIS run reported and, if the application granted the
read, what the store holds for this request. The model's free text is NOT shown: it cannot be checked
against what happened, and a wrong claim here can leave a resident waiting for help nobody was asked
to send. No arrival, response or repair time is stated.

The trace states describe this run only; a record of an earlier run never turns them into
``completed``.
"""

from __future__ import annotations

import dataclasses
import re
from collections.abc import Mapping

from hermes_capabilities.messages import DEFAULT_LOCALE, Message
from hermes_capabilities.outcomes import ActionReport, Outcome, RunJournal, journal_of

from .models import IssueCategory, Unit, Urgency, UrgencyReason
from .templates import CATALOG
from .urgency import UrgencyDecision

# operations of the run journal are tool names
WORK_ORDER = "create_work_order"
EMERGENCY_WORK_ORDER = "create_emergency_work_order"
ESCALATION = "escalate_to_human"
UNIT_DETAILS = "get_unit_details"  # a read: it only decides whether the verified unit is shown

# The building name is free text of the system of record and is not shown (D96).
_UNIT_ID_RE = re.compile(r"[A-Z]{1,4}-[0-9]{1,8}")


def _unit_lines(report: ActionReport, unit: Unit | None) -> list[Message]:
    # the value shown is the pre-step's verified unit, never a field of the tool answer
    if unit is None or unit.unit_id not in report.refs or not _UNIT_ID_RE.fullmatch(unit.unit_id):
        return []
    if type(unit.floor) is int and -10 <= unit.floor <= 200:
        return [Message("unit.on_record_floor", {"ref": unit.unit_id, "floor": unit.floor})]
    return [Message("unit.on_record", {"ref": unit.unit_id})]


def _is_new_or_undated(ref: str, report: ActionReport, unresolved: bool) -> bool:
    """False only when ``ref`` is proven not to be written by this run."""

    if ref in report.existing:
        return False
    return ref in report.refs or unresolved


def _work_order_lines(
    normal: ActionReport,
    emergency: ActionReport,
    on_record: Mapping[str, tuple[str, ...]],
    attributes: Mapping[str, Mapping[str, object]],
    emergency_triage: bool,
) -> tuple[list[Message], bool]:
    """Lines about work orders, and whether any record is named."""

    unresolved = normal.unknown or emergency.unknown
    lines: list[Message] = []
    named: set[str] = set()
    for operation, report in ((WORK_ORDER, normal), (EMERGENCY_WORK_ORDER, emergency)):
        for ref in dict.fromkeys((*on_record.get(operation, ()), *report.refs)):
            if ref in named:
                continue
            named.add(ref)
            facts = attributes.get(ref, {})
            # the record decides what it is; the tool name only when the record says nothing
            urgency = facts.get("urgency")
            is_emergency = urgency == Urgency.EMERGENCY.value or (urgency is None and operation == EMERGENCY_WORK_ORDER)
            kind = "emergency_order" if is_emergency else "order"
            when = "recorded" if _is_new_or_undated(ref, report, unresolved) else "earlier"
            lines.append(Message(f"{kind}.{when}", {"ref": ref}))
            if emergency_triage and not is_emergency:
                lines.append(Message("order.not_emergency", {"ref": ref}))
                if urgency is not None:
                    lines.append(Message(f"order.priority.{urgency}", {"ref": ref}))
                if "category" in facts:
                    lines.append(Message(f"order.category.{facts['category']}", {"ref": ref}))

    if unresolved:
        lines.append(Message("order.unknown_beside" if named else "order.unknown"))
        if len(named) > 1:
            lines.append(Message("order.check_duplicate"))
    if normal.failed or emergency.failed:
        lines.append(Message("order.failed"))
    if not (named or unresolved or normal.failed or emergency.failed):
        lines.append(Message("order.none"))
    return lines, bool(named)


def _escalation_lines(report: ActionReport, on_record: tuple[str, ...]) -> tuple[list[Message], bool]:
    refs = tuple(dict.fromkeys((*on_record, *report.refs)))
    if refs:
        when = "recorded" if _is_new_or_undated(refs[0], report, report.unknown) else "earlier"
        lines = [Message(f"escalation.{when}")]
        if report.unknown:
            lines.append(Message("escalation.unknown_beside"))
        elif report.failed:
            lines.append(Message("escalation.failed_beside"))
        return lines, True
    if report.unknown:
        return [Message("escalation.unknown")], False
    if report.failed:
        return [Message("escalation.failed")], False
    return [Message("escalation.none")], False


def compose_final_answer(
    decision: UrgencyDecision | None,
    llm_text: str,
    *,
    work_order: ActionReport = ActionReport(),
    emergency_work_order: ActionReport = ActionReport(),
    escalation: ActionReport = ActionReport(),
    unit: ActionReport = ActionReport(),
    bound_unit: Unit | None = None,
    on_record: Mapping[str, tuple[str, ...]] | None = None,
    attributes: Mapping[str, Mapping[str, object]] | None = None,
    locale: str = DEFAULT_LOCALE,
) -> tuple[str, dict]:
    """The reports are this run's; ``on_record`` is what the store holds (per operation), ``attributes``
    the recorded fields per reference. ``llm_text`` only tells the trace whether text was withheld."""

    on_record, attributes = on_record or {}, attributes or {}
    emergency = decision is not None and decision.urgency is Urgency.EMERGENCY
    lines = [Message(f"urgency.{decision.urgency.value}")] if decision is not None else []
    lines += _unit_lines(unit, bound_unit)
    order_lines, order_named = _work_order_lines(
        work_order, emergency_work_order, on_record, attributes, emergency
    )
    escalation_lines, escalation_named = _escalation_lines(escalation, on_record.get(ESCALATION, ()))
    lines += order_lines + escalation_lines
    lines.append(Message("nothing_else"))
    if emergency:
        lines.append(Message("advice.emergency"))
    else:
        if not (order_named or escalation_named):
            lines.append(Message("advice.contact_office"))
        lines.append(Message("advice.safety"))

    meta: dict[str, object] = {
        "composed": True,
        "llm_text_dropped": bool((llm_text or "").strip()),
        "work_order_state": work_order.state.value,
        "emergency_work_order_state": emergency_work_order.state.value,
        "escalation_state": escalation.state.value,
    }
    if decision is not None:
        meta.update(urgency=decision.urgency.value, reason=decision.reason.value)
    return CATALOG.render(lines, locale), meta


_OPERATIONS = (WORK_ORDER, EMERGENCY_WORK_ORDER, ESCALATION)


def _own_orders(report: ActionReport, attributes: Mapping, unit: Unit | None) -> ActionReport:
    """``report`` without work orders whose record belongs to another resident or unit: such a
    confirmation is not one, and its reference is not shown."""

    def foreign(ref: str) -> bool:
        facts = attributes.get(ref, {})
        return unit is None or (facts.get("unit"), facts.get("resident")) != (unit.unit_id, unit.resident_id)

    dropped = {ref for ref in report.refs if foreign(ref)}
    if not dropped:
        return report
    refs = tuple(ref for ref in report.refs if ref not in dropped)
    return dataclasses.replace(
        report, refs=refs, completed=bool(refs), unknown=True,
        existing=tuple(ref for ref in report.existing if ref in refs),
    )


def _attributes(journal: RunJournal) -> dict[str, Mapping[str, object]]:
    """Recorded fields per reference: this run's readings, then the store's current records."""

    projection = journal.project()
    facts = {r.facts["ref"]: r.facts for r in projection.this_run if r.outcome is Outcome.COMPLETED}
    facts.update({r.ref: r.facts for r in projection.on_record or ()})
    return facts


class PropertyComposer:
    """FinalComposer: triage decision and unit from the pre-steps, facts from the run journal and the
    store. The store is read even after an unconfirmed attempt: a record it holds is named as existing,
    never as created now, and the attempt stays reported as unconfirmed."""

    def __init__(self, locale: str = DEFAULT_LOCALE) -> None:
        self._locale = locale

    def compose(self, outcomes: Mapping[str, object], llm_text: str) -> tuple[str, dict[str, object]]:
        journal = journal_of(outcomes)
        journal.close()
        decision = outcomes.get("urgency_triage")
        bound = outcomes.get("unit_binding")
        unit = bound if isinstance(bound, Unit) else None
        attributes = _attributes(journal)
        # records of the store are already this resident's; only this run's answers are checked
        this_run = {
            r.facts["ref"]: r.facts for r in journal.project().this_run if r.outcome is Outcome.COMPLETED
        }
        return compose_final_answer(
            decision if isinstance(decision, UrgencyDecision) else None,
            llm_text,
            work_order=_own_orders(journal.report(WORK_ORDER), this_run, unit),
            emergency_work_order=_own_orders(journal.report(EMERGENCY_WORK_ORDER), this_run, unit),
            escalation=journal.report(ESCALATION),
            unit=journal.report(UNIT_DETAILS),
            bound_unit=unit,
            on_record={operation: journal.on_record(operation) for operation in _OPERATIONS},
            attributes=attributes,
            locale=self._locale,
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
