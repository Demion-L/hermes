"""Outcome Integrity: trusted facts about business actions (HERMES-VER-001, ADR-014).

*An agent must never claim an outcome that has not been achieved or verified.*

Two sources of facts, never mixed silently:

* the **run journal** — what happened in THIS run, written where a tool handler is called;
* the **business store** — what exists now, read for the run's trusted subject only.

The runtime reaches a handler only after the Authorization Gate answers ALLOW, so a denied,
approval-pending, never-requested or badly-formed call leaves no record and reads as not performed.
Model text, model arguments, classification and urgency are never a fact.

Three things are kept apart: ``Execution`` (did the handler return), ``Outcome`` (what the business
operation did) and response generation (``AgentRuntime.last_run.status``, not recorded here). A
composer or model failure after an effect changes only the last one.

Binding: ``JournalStep`` creates the journal of a run and binds it to the current context; the
handler wrapper finds it there; the composer receives the same object in its ``outcomes``. The wrapper
only observes, it never decides what executes (that is the Gate and the handler). A call whose run
journal is not reachable (another thread or context) or does not match the call marks the journals
concerned as having missed that operation, which reads UNKNOWN. Nothing is kept per ticket: the journal dies with
its run.

The store is read only when a composer asks, and only if the application gave the capability a
reader at all: the grant is the application's, never the capability's.

``claims_unconfirmed_action`` at the bottom is a different, weaker thing: a keyword heuristic over
free model text. It catches common phrasings, not every way of saying something was done. A
capability that needs a guarantee must not show free model text at all.
"""

from __future__ import annotations

import contextlib
import dataclasses
import re
import threading
import uuid
import weakref
from collections.abc import Callable, Iterable, Iterator, Mapping
from contextvars import ContextVar
from enum import StrEnum
from types import MappingProxyType

from hermes_core.contracts import PreStepResult, RunRequest
from hermes_core.tools import ToolSpec
from hermes_core.trace import AgentStepType

__all__ = [
    "ActionReport", "Execution", "FactProjection", "JOURNAL_STEP", "JournalStep",
    "Label", "OperationRecord", "Outcome", "OutcomeRecorder", "Provenance", "Reading", "RunJournal",
    "StoredRecord", "Subject", "claims_unconfirmed_action", "journal_of", "journal_scope",
]

JOURNAL_STEP = "action_subject"


class Outcome(StrEnum):
    NOT_PERFORMED = "not_performed"  # no handler call: proposed only, denied, approval missing, not requested
    FAILED = "failed"  # the handler ran and answered that it did nothing
    UNKNOWN = "unknown"  # the handler raised or its answer cannot be read: an effect may exist
    COMPLETED = "completed"  # the handler answered that the record exists


class Execution(StrEnum):
    NOT_RETURNED = "not_returned"  # raised, or still running
    RETURNED = "returned"  # says nothing about the business operation


class Provenance(StrEnum):
    HANDLER_RESULT = "handler_result"
    BUSINESS_STORE = "business_store"


class Label(str):
    """Display text that the capability asserts comes from a system-of-record field.

    Never wrap a model argument, user input or free text of an external system in it.
    """


_IDENTIFIER_RE = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.:-]{0,63}")


def _checked(facts: Mapping[str, object]) -> Mapping[str, object]:
    """Read-only copy; rejects anything that is not an identifier, a number, a flag or a ``Label``."""

    for name, value in facts.items():
        if isinstance(value, Label):
            ok = 0 < len(value) <= 80 and value.isprintable()
        elif isinstance(value, str):
            ok = _IDENTIFIER_RE.fullmatch(value) is not None
        else:
            ok = type(value) in (int, bool)
        if not ok:
            raise ValueError(f"not a trusted fact: {name}")
    return MappingProxyType(dict(facts))


@dataclasses.dataclass(frozen=True)
class Reading:
    """How one handler answer reads. Only a completed operation carries facts.

    The record reference is the fact ``ref``; without it a completion cannot be named.
    """

    outcome: Outcome
    facts: Mapping[str, object] = dataclasses.field(default_factory=dict)
    existed: bool = False  # there before this CALL; says nothing about "before this run"

    def __post_init__(self) -> None:
        if self.outcome is Outcome.NOT_PERFORMED:
            raise ValueError("a called handler cannot read as not performed")
        if self.outcome is Outcome.COMPLETED:
            if not isinstance(self.facts.get("ref"), str):
                raise ValueError("a completion needs a reference")
        elif self.facts or self.existed:
            raise ValueError("only a completed operation carries facts")
        object.__setattr__(self, "facts", _checked(self.facts))

    @classmethod
    def completed(cls, *, existed: bool = False, **facts: object) -> Reading:
        return cls(Outcome.COMPLETED, facts, existed)

    @classmethod
    def failed(cls) -> Reading:
        return cls(Outcome.FAILED)

    @classmethod
    def unknown(cls) -> Reading:
        return cls(Outcome.UNKNOWN)


Reader = Callable[[object], Reading]


@dataclasses.dataclass(frozen=True)
class Subject:
    """Whose business this is. Built from the application's trusted context only."""

    keys: tuple[str, ...]
    tenant: str | None = None


@dataclasses.dataclass(frozen=True)
class OperationRecord:
    journal_id: str  # the run's journal (not the trace run id, which capabilities do not receive)
    sequence: int
    capability: str
    operation: str  # tool name
    subject: Subject
    execution: Execution
    outcome: Outcome
    facts: Mapping[str, object]
    existed: bool = False
    provenance: Provenance = Provenance.HANDLER_RESULT


@dataclasses.dataclass(frozen=True)
class StoredRecord:
    """A record the business store holds for the subject. Existing is not "created in this run"."""

    operation: str  # the tool that writes such records
    ref: str
    facts: Mapping[str, object] = dataclasses.field(default_factory=dict)
    provenance: Provenance = Provenance.BUSINESS_STORE

    def __post_init__(self) -> None:
        _checked({"ref": self.ref})
        object.__setattr__(self, "facts", _checked(self.facts))


StoreReader = Callable[[Subject], Iterable[StoredRecord]]  # authorizes by the subject, never wider


@dataclasses.dataclass(frozen=True)
class ActionReport:
    refs: tuple[str, ...] = ()  # references of completed records, in order, without duplicates
    completed: bool = False
    failed: bool = False
    unknown: bool = False
    # Those of ``refs`` PROVEN not created by this run: every confirmation said "already there" and no
    # attempt of the operation is unresolved. For a ref outside it, with ``unknown`` set, only its
    # existence may be stated: when it was created cannot be told.
    existing: tuple[str, ...] = ()

    @property
    def state(self) -> Outcome:
        """The most informative single label (trace only; wording must use the three flags)."""

        if self.completed:
            return Outcome.COMPLETED
        if self.unknown:
            return Outcome.UNKNOWN
        return Outcome.FAILED if self.failed else Outcome.NOT_PERFORMED


@dataclasses.dataclass(frozen=True)
class FactProjection:
    """Everything a composer may state about business records."""

    this_run: tuple[OperationRecord, ...]
    on_record: tuple[StoredRecord, ...] | None  # None: not granted or could not be read


_NO_JOURNALS: Mapping[str, "RunJournal"] = MappingProxyType({})
_BOUND: ContextVar[Mapping[str, "RunJournal"]] = ContextVar("hermes_run_journals", default=_NO_JOURNALS)


@contextlib.contextmanager
def journal_scope() -> Iterator[None]:
    """Forget every journal bound inside the block, also when the block raises."""

    token = _BOUND.set(_NO_JOURNALS)
    try:
        yield
    finally:
        _BOUND.reset(token)


class RunJournal:
    """Outcomes of one run of one capability for one subject."""

    def __init__(self, capability: str, subject: Subject | None, read_store: StoreReader | None = None) -> None:
        self.journal_id = uuid.uuid4().hex
        self.capability = capability
        self.subject = subject  # None: nothing can be attributed; every report is UNKNOWN
        self._read_store = read_store
        self._lock = threading.Lock()
        self._records: list[OperationRecord] = []
        self._closed = False
        self._missed: set[str] = set()  # operations that ran where this journal could not be reached
        self._stored: tuple[StoredRecord, ...] | None = None
        self._loaded = False

    def _load(self) -> tuple[StoredRecord, ...] | None:
        """Read once, on first use: a run that states nothing about the past reads nothing."""

        if not self._loaded:
            self._loaded = True
            if self.subject is not None and self._read_store is not None:
                try:
                    records = tuple(self._read_store(self.subject))
                    if all(isinstance(r, StoredRecord) for r in records):
                        self._stored = records
                except Exception:  # noqa: BLE001 - unreadable is not "no records"
                    pass
        return self._stored

    @property
    def records(self) -> tuple[OperationRecord, ...]:
        with self._lock:
            return tuple(self._records)

    def report(self, operation: str) -> ActionReport:
        """This run only. An unattributable journal is UNKNOWN, never a confirmation."""

        if self.subject is None:
            return ActionReport(unknown=True)
        entries = [r for r in self.records if r.operation == operation]
        done = [r for r in entries if r.outcome is Outcome.COMPLETED]
        refs = tuple(dict.fromkeys(r.facts["ref"] for r in done))
        created = {r.facts["ref"] for r in done if not r.existed}
        unresolved = operation in self._missed or any(r.outcome is Outcome.UNKNOWN for r in entries)
        return ActionReport(
            refs=refs,
            completed=bool(refs),
            failed=any(r.outcome is Outcome.FAILED for r in entries),
            unknown=unresolved,
            # an unresolved attempt may be the one that wrote what a later call found
            existing=() if unresolved else tuple(ref for ref in refs if ref not in created),
        )

    def on_record(self, operation: str) -> tuple[str, ...]:
        """References the store holds now (this run's included); empty also when not readable."""

        return tuple(r.ref for r in self._load() or () if r.operation == operation)

    def project(self) -> FactProjection:
        return FactProjection(self.records, self._load())

    def close(self) -> None:
        """No further records under this journal; unbind it from the current context."""

        with self._lock:
            self._closed = True
        bound = _BOUND.get()
        if bound.get(self.capability) is self:
            _BOUND.set(MappingProxyType({k: v for k, v in bound.items() if k != self.capability}))

    def _start(self, operation: str, subject: Subject) -> int | None:
        """Reserve a record (UNKNOWN until read) or ``None`` if this call is not this run's."""

        with self._lock:
            if self._closed or self.subject != subject:
                return None
            index = len(self._records)
            self._records.append(OperationRecord(
                self.journal_id, index, self.capability, operation, subject,
                Execution.NOT_RETURNED, Outcome.UNKNOWN, MappingProxyType({}),
            ))
            return index

    def _finish(self, index: int, reading: Reading) -> None:
        with self._lock:
            self._records[index] = dataclasses.replace(
                self._records[index], execution=Execution.RETURNED, outcome=reading.outcome,
                facts=reading.facts, existed=reading.existed,
            )


class OutcomeRecorder:
    """One per built capability: configuration plus weak references to the journals still alive."""

    def __init__(self, capability: str, read_store: StoreReader | None = None) -> None:
        self.capability = capability
        self._read_store = read_store
        self._lock = threading.Lock()
        self._live: weakref.WeakSet[RunJournal] = weakref.WeakSet()

    def _miss(self, operation: str, parts: tuple[str, ...]) -> None:
        with self._lock:
            live = list(self._live)
        for journal in live:
            if not journal._closed and journal.subject is not None and journal.subject.keys == parts:
                journal._missed.add(operation)

    def begin(self, trusted: Mapping[str, object], keys: tuple[str, ...]) -> RunJournal:
        parts = tuple(trusted.get(key) for key in keys)
        tenant = trusted.get("tenant_id")
        subject = (
            Subject(parts, tenant if isinstance(tenant, str) else None)
            if parts and all(isinstance(p, str) and p for p in parts)
            else None
        )
        journal = RunJournal(self.capability, subject, self._read_store)
        with self._lock:
            self._live.add(journal)
        _BOUND.set(MappingProxyType({**_BOUND.get(), self.capability: journal}))
        return journal

    def observe(self, spec: ToolSpec, subject_params: tuple[str, ...], reader: Reader) -> ToolSpec:
        """Copy of ``spec`` whose handler records its own outcome.

        ``subject_params`` name handler kwargs that must be ``trusted_params`` of the tool, in the
        order of the journal's ``keys``: the executor injects them after the model arguments.
        """

        if not set(subject_params) <= set(spec.trusted_params):
            raise ValueError("subject must come from trusted parameters")
        handler, operation, capability = spec.handler, spec.name, self.capability

        def observed(**kwargs):
            parts = tuple(kwargs.get(name) for name in subject_params)
            if not all(isinstance(part, str) and part for part in parts):
                return handler(**kwargs)  # unattributable: the handler itself fails closed
            tenant = kwargs.get("trusted_tenant_id")
            journal = _BOUND.get().get(capability)
            if tenant is None and journal is not None and journal.subject is not None:
                tenant = journal.subject.tenant  # this tool is not tenant-bound
            index = None if journal is None else journal._start(operation, Subject(parts, tenant))
            if index is None:
                if journal is not None and not journal._closed:
                    journal._missed.add(operation)  # e.g. tool and journal disagree on the subject keys
                self._miss(operation, parts)
                return handler(**kwargs)
            result = handler(**kwargs)  # a raise leaves the record NOT_RETURNED / UNKNOWN
            try:
                reading = reader(result)
                if not isinstance(reading, Reading):
                    reading = Reading.unknown()
            except Exception:  # noqa: BLE001 - an unreadable answer is not a confirmation
                reading = Reading.unknown()
            journal._finish(index, reading)
            return result

        return dataclasses.replace(spec, handler=observed)


class JournalStep:
    """Pre-step that opens the run's journal. A run that ends before composing leaves it bound until
    the run's ``journal_scope`` or context ends."""

    name = JOURNAL_STEP
    step_type = AgentStepType.POLICY_DECISION
    on_failure = "continue"

    def __init__(self, recorder: OutcomeRecorder, keys: tuple[str, ...]) -> None:
        self._recorder, self._keys = recorder, keys

    def run(self, request: RunRequest, prior) -> PreStepResult:
        return PreStepResult(outcome=self._recorder.begin(request.trusted, self._keys), record=False)


def journal_of(outcomes: Mapping[str, object]) -> RunJournal:
    """The composer's journal. Missing means unknown, never "nothing happened"."""

    journal = outcomes.get(JOURNAL_STEP)
    return journal if isinstance(journal, RunJournal) else RunJournal("", None)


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
