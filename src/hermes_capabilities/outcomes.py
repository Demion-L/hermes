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
    existing: tuple[str, ...] = ()  # those of ``refs`` that no attempt created: they were there before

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
        self._attempts: dict[tuple[str, tuple[str, ...]], list[tuple[int, Outcome, str, bool]]] = {}
        self._sequence = 0

    def mark(self) -> int:
        """Position to pass as ``since`` to see only the attempts made after this call."""

        with self._lock:
            return self._sequence

    def observe(
        self,
        spec: ToolSpec,
        action: str,
        subject_params: tuple[str, ...],
        completed_ref: Callable[[Mapping[str, object]], str | None],
        existed: Callable[[Mapping[str, object]], bool] = lambda _result: False,
    ) -> ToolSpec:
        """Copy of ``spec`` whose handler records its own outcome.

        ``subject_params`` name handler kwargs that must be ``trusted_params`` of the tool: they are
        injected by the executor after the model arguments, so the model cannot choose the subject.
        ``completed_ref`` returns the record reference when the handler's answer confirms the record,
        ``None`` when the answer says nothing was done. ``existed`` tells a confirmed record that was
        already there from one this call created.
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
                self._sequence += 1
                number = self._sequence
                attempts.append((number, Outcome.UNKNOWN, "", False))  # stays if the handler raises
            result = handler(**kwargs)
            try:
                ref = completed_ref(result)
                if ref is None:
                    entry = (Outcome.FAILED if isinstance(result, Mapping) else Outcome.UNKNOWN, "", False)
                elif isinstance(ref, str) and ref:
                    entry = (Outcome.COMPLETED, ref, existed(result))
                else:
                    entry = (Outcome.UNKNOWN, "", False)
            except Exception:  # noqa: BLE001 - an unreadable answer is not a confirmation
                entry = (Outcome.UNKNOWN, "", False)
            with self._lock:
                attempts[index] = (number, *entry)
            return result

        return dataclasses.replace(spec, handler=observed)

    def report(self, action: str, subject: object, *, since: int = 0) -> ActionReport:
        """Report for one subject. A missing or malformed subject is UNKNOWN, never a confirmation."""

        if not (isinstance(subject, tuple) and subject and all(isinstance(p, str) and p for p in subject)):
            return ActionReport(unknown=True)
        with self._lock:
            attempts = [(o, r, e) for n, o, r, e in self._attempts.get((action, subject), ()) if n > since]
        refs = tuple(dict.fromkeys(ref for outcome, ref, _ in attempts if outcome is Outcome.COMPLETED))
        created = {ref for outcome, ref, was_there in attempts if outcome is Outcome.COMPLETED and not was_there}
        return ActionReport(
            refs=refs,
            completed=bool(refs),
            failed=any(outcome is Outcome.FAILED for outcome, _, _ in attempts),
            unknown=any(outcome is Outcome.UNKNOWN for outcome, _, _ in attempts),
            existing=tuple(ref for ref in refs if ref not in created),
        )


# --- free model text: bounded keyword heuristic ---------------------------------------------------

_WHO = r"(technician|engineer|plumber|electrician|courier|team|manager|agent|specialist|someone|somebody|colleague|help)"
_RECORD = r"(case|ticket|work order|request|complaint|claim|escalation)"
_DONE = r"(created|opened|filed|raised|logged|submitted|registered|recorded|escalated|flagged|referred|forwarded|passed)"
# between a record noun and the verb: anything inside one sentence; only a negation that stands
# directly before the verb turns the claim off (a wider rule let real claims through)
_GAP = r"[^.!?\n]{0,60}?"
_NOT = r"(?<!not )(?<!not been )(?<!not yet )(?<!not yet been )(?<!n't )(?<!n't been )(?<!never been )(?<!не )"
_VISIT = r"(arrive|call|contact|visit|come|be there|be with you|reach out|fix|repair|respond|follow up)"
_RU_WHO = r"(мастер|техник|специалист|бригад|сантехник|электрик|инженер|курьер|менеджер|сотрудник)"

# Nothing in the platform notifies, dispatches, schedules, refunds or changes orders.
_NEVER_CONFIRMABLE = (
    r"\b(notified|informed|alerted|paged|dispatched|dispatching|en route)\b",
    r"\b(we|i)('ve| have| has)?( already| just)? (contacted|called|emailed|messaged|texted|sent)\b",
    rf"\b{_WHO}\b[^.!?\n]{{0,40}}\b(contacted|called|sent|assigned|scheduled|booked)\b",
    rf"\b{_WHO}\b[^.!?\n]{{0,40}}\bon (the|their|its|his|her) way\b",
    rf"\b{_WHO}('ll| will| is going to) (\w+ly )?{_VISIT}\b",
    rf"\b{_WHO} (is|are) coming\b",
    rf"\b(we|i)('ll| will) ({_VISIT}|send)\b",
    r"\b(problem|issue|fault|leak) will be (resolved|fixed|repaired)\b",
    r"\b(escalated|flagged|referred|forwarded)\b[^.!?\n]{0,30}\bto (the )?police\b",
    r"\brefund( has been| have been| was| is)?( now| already| successfully)* (issued|processed|approved|sent|completed|submitted|initiated)\b",
    r"\brefund is (on (its|the) way|coming)\b",
    r"\b(we|i)('ve| have| has)?( already| just)? (refunded|cancelled|canceled|changed|updated|shipped|replaced|reset)\b",
    r"\b(issued|processed|approved|submitted|initiated|filed|arranged)\b (a |an |the |your )?(full |partial )?"
    r"(refund|replacement|cancellation|insurance claim)\b",
    r"\b(order|subscription) (has|have) been (successfully )?(cancelled|canceled|refunded|changed|updated)\b",
    r"(мы |я )(вернули|вернул|отменил|отменили|изменил|изменили)\b",
    r"\bзаказ (уже |успешно )?отмен[её]н\b",
    r"возврат(?:(?!\bне\b)[^.!?\n]){0,20}?(оформлен|выполнен|произвед[её]н|одобрен|отправлен)",
    r"(оформил|выполнил|произв[её]л|одобрил)(а|и)? возврат",
    r"уведом(ил|лен|лён|им)",
    r"опове(стил|щен|щён)",
    r"сообщил(а|и)? (менеджер|команд|специалист|мастер|техник)",
    rf"{_RU_WHO}[а-яё]*[^.!?\n]{{0,40}}?(выехал|приед|прибуд|направлен|отправлен|в пути|свяж|перезвон)",
    r"(свяж(емся|утся|ется)|перезвон(им|ят|ит)|приед(ем|ет|ут)|выехал(а|и)?)\b",
    rf"(направил|отправил)(а|и)? ((к )?(вам )?{_RU_WHO}|(вам )?(письмо|уведомлени|сообщени|запрос|жалоб))",
)

# Confirmable by a record of the action: allowed only when that record is confirmed.
_NEEDS_RECORD = (
    rf"\b{_RECORD}\b{_GAP}{_NOT}\b{_DONE}\b",
    rf"\b(we|i)('ve| have| has)?( already| just)? {_DONE}\b",
    rf"\b{_DONE}\b (a |an |the |your |this )(new |support )?{_RECORD}\b",
    rf"(заявк|обращени|кейс|наряд|тикет)[а-яё]*{_GAP}{_NOT}(создан|открыт|зарегистрирован|передан|принят|оформлен)",
    r"\b(case|ticket) is (now |already )?open\b",
    r"(создал|открыл|зарегистрировал|оформил|передал|эскалировал)(а|и)?\b",
    r"(?<!не )(создана|создан|открыта|зарегистрирована|оформлена)\s+(новая\s+)?(заявк|обращени|кейс)",
)

_NEVER_RE = re.compile("|".join(_NEVER_CONFIRMABLE))
_RECORD_RE = re.compile("|".join(_NEEDS_RECORD))
_NEGATED_RE = re.compile(rf"\bno (new )?(support )?{_RECORD}\b")
_CASE_ID_RE = re.compile(r"\bcase[-_][0-9a-z]*\d[0-9a-z]*")


def claims_unconfirmed_action(text: str, *, record_confirmed: bool, confirmed_refs: tuple[str, ...] = ()) -> bool:
    """True if ``text`` appears to assert an outcome the application cannot confirm (heuristic).

    A quoted case identifier must be one of ``confirmed_refs``.
    """

    normalized = re.sub(r"[ \t]+", " ", (text or "").replace("’", "'")).casefold()
    if _NEVER_RE.search(normalized):
        return True
    if set(_CASE_ID_RE.findall(normalized)) - {ref.casefold() for ref in confirmed_refs}:
        return True
    return not record_confirmed and bool(_RECORD_RE.search(_NEGATED_RE.sub("", normalized)))
