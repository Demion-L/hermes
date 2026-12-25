"""Outcome Integrity: what actually happened to a business action (HERMES-VER-001, ADR-014).

*An agent must never claim an outcome that has not been achieved or verified.*

The only source of "completed" is the tool handler's own result, observed where the handler is
called. The runtime reaches a handler only after the Authorization Gate answers ALLOW, so a denied,
approval-pending, never-requested or badly-formed call leaves no record and reads as not performed.
Nothing here reads model text, classification or urgency to decide what happened.

The ledger is in memory, one per built capability, and is not business state: after a rebuild or a
restart it holds nothing, so every claim made from an empty ledger is "not confirmed", never
"did not happen".

``claims_unconfirmed_action`` is a different, weaker thing: a keyword heuristic over free model text
(English and Russian). It catches common phrasings, not every way of saying something was done. A
capability that needs a guarantee must not show free model text at all.
"""

from __future__ import annotations

import dataclasses
import re
import threading
from collections.abc import Callable, Mapping
from enum import StrEnum

from hermes_core.tools import ToolSpec

__all__ = ["ActionLedger", "ActionReport", "Outcome", "claims_unconfirmed_action"]


class Outcome(StrEnum):
    NOT_PERFORMED = "not_performed"  # no handler call: proposed only, denied, approval missing, not requested
    FAILED = "failed"  # the handler ran and answered that it did nothing
    UNKNOWN = "unknown"  # the handler raised or its answer cannot be read: an effect may exist
    COMPLETED = "completed"  # the handler answered that the record exists


@dataclasses.dataclass(frozen=True)
class ActionReport:
    refs: tuple[str, ...] = ()  # references of completed records, in order, without duplicates
    completed: bool = False
    failed: bool = False
    unknown: bool = False

    @property
    def state(self) -> Outcome:
        """The most informative single label (trace only; wording must use the three flags)."""

        if self.completed:
            return Outcome.COMPLETED
        if self.unknown:
            return Outcome.UNKNOWN
        return Outcome.FAILED if self.failed else Outcome.NOT_PERFORMED


class ActionLedger:
    """Outcomes keyed by (action, trusted subject). Thread-safe."""

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._attempts: dict[tuple[str, tuple[str, ...]], list[tuple[Outcome, str]]] = {}

    def observe(
        self,
        spec: ToolSpec,
        action: str,
        subject_params: tuple[str, ...],
        completed_ref: Callable[[Mapping[str, object]], str | None],
    ) -> ToolSpec:
        """Copy of ``spec`` whose handler records its own outcome.

        ``subject_params`` name handler kwargs that must be ``trusted_params`` of the tool: they are
        injected by the executor after the model arguments, so the model cannot choose the subject.
        ``completed_ref`` returns the record reference when the handler's answer confirms the record,
        ``None`` when the answer says nothing was done.
        """

        if not set(subject_params) <= set(spec.trusted_params):
            raise ValueError("subject must come from trusted parameters")
        handler = spec.handler

        def observed(**kwargs):
            subject = tuple(kwargs.get(name) for name in subject_params)
            if not all(isinstance(part, str) and part for part in subject):
                return handler(**kwargs)  # unattributable: the handler itself fails closed
            with self._lock:
                attempts = self._attempts.setdefault((action, subject), [])
                index = len(attempts)
                attempts.append((Outcome.UNKNOWN, ""))  # stays if the handler raises
            result = handler(**kwargs)
            try:
                ref = completed_ref(result)
                if ref is None:
                    entry = (Outcome.FAILED if isinstance(result, Mapping) else Outcome.UNKNOWN, "")
                elif isinstance(ref, str) and ref:
                    entry = (Outcome.COMPLETED, ref)
                else:
                    entry = (Outcome.UNKNOWN, "")
            except Exception:  # noqa: BLE001 - an unreadable answer is not a confirmation
                entry = (Outcome.UNKNOWN, "")
            with self._lock:
                attempts[index] = entry
            return result

        return dataclasses.replace(spec, handler=observed)

    def report(self, action: str, subject: object) -> ActionReport:
        """Report for one subject. A missing or malformed subject is UNKNOWN, never a confirmation."""

        if not (isinstance(subject, tuple) and subject and all(isinstance(p, str) and p for p in subject)):
            return ActionReport(unknown=True)
        with self._lock:
            attempts = list(self._attempts.get((action, subject), ()))
        refs = tuple(dict.fromkeys(ref for outcome, ref in attempts if outcome is Outcome.COMPLETED))
        return ActionReport(
            refs=refs,
            completed=bool(refs),
            failed=any(outcome is Outcome.FAILED for outcome, _ in attempts),
            unknown=any(outcome is Outcome.UNKNOWN for outcome, _ in attempts),
        )


# --- free model text: bounded keyword heuristic ---------------------------------------------------

_WHO = r"(technician|engineer|plumber|electrician|courier|team|manager|agent|specialist|someone|somebody|colleague|help)"
_RECORD = r"(case|ticket|work order|request|complaint|claim|escalation)"
_DONE = r"(created|opened|filed|raised|logged|submitted|registered|recorded|escalated|forwarded|passed)"

# Nothing in the platform notifies, dispatches or schedules, so these are never confirmable.
_NEVER_CONFIRMABLE = (
    r"\b(notified|informed|alerted|paged|dispatched|dispatching)\b",
    r"\b(we|i)('ve| have| has)?( already| just)? (contacted|called|emailed|messaged|texted|sent)\b",
    rf"\b{_WHO}\b[^.!?\n]{{0,40}}\b(contacted|called|sent|assigned|scheduled|booked)\b",
    rf"\b{_WHO}\b[^.!?\n]{{0,40}}\bon (the|their|its|his|her) way\b",
    rf"\b{_WHO}('ll| will| is going to| is coming| are coming)\b",
    r"\b(we|i)('ll| will) (arrive|call|contact|reach out|send|be there|be with you|fix|visit|follow up|respond)\b",
    r"\b(will|to) (arrive|be resolved|be fixed|be repaired)\b",
    # no tool can refund, cancel, change or ship anything
    r"\brefund (has been |was |is )?(already )?(issued|processed|approved|sent|completed)\b",
    r"\b(we|i)('ve| have| has)?( already| just)? (refunded|cancelled|canceled|changed|updated|shipped|replaced|reset)\b",
    r"(мы |я )(вернули|вернул|отменил|отменили|изменил|изменили)\b",
    r"возврат\s+(уже\s+)?(оформлен|выполнен|произвед[её]н|одобрен|отправлен)",
    r"уведом(ил|лен|лён|им)",
    r"опове(стил|щен|щён)",
    r"(мастер|техник|специалист|бригад|сантехник|электрик|менеджер|сотрудник)[а-яё]*[^.!?\n]{0,40}"
    r"(выехал|выехала|приед|прибуд|направлен|отправлен|в пути|свяж|перезвон)",
    r"(свяжемся|перезвоним|приедем|выехали|направили|отправили|направил[а]?|отправил[а]?)\b",
)

# Confirmable by a record of the action: allowed only when that record is confirmed.
_NEEDS_RECORD = (
    rf"\b{_RECORD}\b[^.!?\n]{{0,60}}\b{_DONE}\b",
    rf"\b(we|i)('ve| have| has)?( already| just)? {_DONE}\b",
    rf"\b{_DONE}\b (a |an |the |your |this )(new |support )?{_RECORD}\b",
    r"(заявк|обращени|кейс|наряд|тикет)[а-яё]*[^.!?\n]{0,60}(создан|открыт|зарегистрирован|передан|принят|оформлен)",
    r"(создал|открыл|зарегистрировал|оформил|передал|эскалировал)(а|и)?\b",
    r"(создана|создан|открыта|зарегистрирована|оформлена)\s+(новая\s+)?(заявк|обращени|кейс)",
)

_NEVER_RE = re.compile("|".join(_NEVER_CONFIRMABLE))
_RECORD_RE = re.compile("|".join(_NEEDS_RECORD))


def claims_unconfirmed_action(text: str, *, record_confirmed: bool) -> bool:
    """True if ``text`` appears to assert an outcome the application cannot confirm (heuristic)."""

    normalized = re.sub(r"[ \t]+", " ", (text or "").replace("’", "'")).casefold()
    if _NEVER_RE.search(normalized):
        return True
    return not record_confirmed and bool(_RECORD_RE.search(normalized))
