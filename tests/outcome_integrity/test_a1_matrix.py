"""A-1 (independent foundation review): "exists" is not "existed before this run".

Real handler, real store. Every scenario checks the store, the number of business objects, the facts
the journal reports, the traced outcome and what the answer may and may not say. Assertion messages
start with the id of the invariant they guard.
"""

from __future__ import annotations

import dataclasses

import pytest

from hermes_capabilities import outcomes as oc
from hermes_capabilities.outcomes import Outcome, OutcomeRecorder, Reading, journal_scope
from hermes_capabilities.supportops.agent import SupportAgent
from hermes_capabilities.supportops.authorization import support_agent_context
from hermes_capabilities.supportops.capability import (
    CASE_EARLIER_STATEMENT,
    CASE_EXISTING_STATEMENT,
    CASE_FAILED_STATEMENT,
    CASE_UNCONFIRMED_STATEMENT,
    CASE_UNKNOWN_STATEMENT,
    SupportComposer,
)
from hermes_capabilities.supportops.tools import support_tools, with_tool
from hermes_core.tools import ToolSpec
from supportops_agent.business.store import SupportStore
from supportops_agent.business.support_tools import create_support_case

from .scripted import Scripted
from .test_supportops_outcomes import CASE, ticket

TOOL = "create_support_case"
CLAIM = "I've opened a support case for you."
NEVER = "A technician is on the way."  # withheld whatever happened
DENIALS = ("no new case was created", "already on record", CASE_FAILED_STATEMENT)


def recorded(ref):
    return f"Support case {ref} is recorded for this ticket. No person is confirmed as notified."


def created(ref):
    return f"A new support case {ref} was created for this ticket. No person is confirmed as notified."


@pytest.fixture(autouse=True)
def _own_context():
    with journal_scope():
        yield


@pytest.fixture
def journals(monkeypatch):
    """The journal each composed run used, in order."""

    seen = []
    compose = SupportComposer.compose

    def spy(self, outcomes, llm_text):
        seen.append(oc.journal_of(outcomes))
        return compose(self, outcomes, llm_text)

    monkeypatch.setattr(SupportComposer, "compose", spy)
    return seen


def script(store, *steps):
    """The case handler, one behaviour per call: ok | write_raise | raise | weird (writes, answers nonsense)."""

    remaining = list(steps)

    def handler(**kwargs):
        step = remaining.pop(0) if remaining else "ok"
        if step == "raise":
            raise TimeoutError("synthetic")
        result = create_support_case(store, **kwargs)
        if step == "write_raise":
            raise TimeoutError("synthetic")
        return {"outcome": "queued"} if step == "weird" else result

    return with_tool(support_tools(store), TOOL, handler=handler)


def run(store, steps, reply, *, calls=None, who=None):
    a = SupportAgent(Scripted([CASE] * (len(steps) if calls is None else calls), reply),
                     context=support_agent_context(), tools=script(store, *steps), store=store)
    answer = a.run(who or ticket())
    return answer, a.last_run.steps[-1].output.get("support_case_state")


def case_of(store):
    (ref,) = store.cases_snapshot()  # exactly one business object
    return ref


def assert_no_denial(answer):
    for denial in DENIALS:
        assert denial not in answer, "INV-NO-FALSE-DENIAL: a confirmed effect of this run is denied"


def test_first_successful_creation(journals):
    store = SupportStore()
    answer, state = run(store, ["ok"], CLAIM)
    ref = case_of(store)
    report = journals[-1].report(TOOL)
    assert answer == created(ref) and state == "completed", "INV-A1-CREATED"
    assert (report.refs, report.existing, report.unknown) == ((ref,), (), False), "INV-A1-FACTS"


def test_repeat_in_the_same_run():
    store = SupportStore()
    answer, state = run(store, ["ok", "ok"], CLAIM)
    ref = case_of(store)
    assert answer == created(ref) and state == "completed", "INV-SAME-RUN-CREATED"


def test_repeat_in_another_run(journals):
    store = SupportStore()
    run(store, ["ok"], "ok")
    answer, state = run(store, ["ok"], CLAIM)
    ref = case_of(store)
    report = journals[-1].report(TOOL)
    assert (report.refs, report.existing) == ((ref,), (ref,)), "INV-A1-BEFORE-RUN"
    assert answer == CASE_EXISTING_STATEMENT.format(ref=ref) and state == "completed", "INV-REPEAT-STATEMENT"


def test_object_that_existed_before_the_run(journals):
    store = SupportStore()
    create_support_case(store, **CASE[1], trusted_customer_id="customer_001", trusted_ticket_id="ticket_1")
    ref = case_of(store)
    answer, state = run(store, ["ok"], CLAIM)
    assert case_of(store) == ref and journals[-1].report(TOOL).existing == (ref,), "INV-A1-BEFORE-RUN"
    assert answer == CASE_EXISTING_STATEMENT.format(ref=ref) and state == "completed", "INV-REPEAT-STATEMENT"


def test_written_and_then_the_handler_raised(journals):
    store = SupportStore()
    answer, state = run(store, ["write_raise"], "Sorry.")
    ref = case_of(store)
    report = journals[-1].report(TOOL)
    assert_no_denial(answer)
    assert (report.refs, report.existing, report.unknown) == ((), (), True), "INV-A1-FACTS"
    assert answer == f"{recorded(ref)}\n{CASE_UNKNOWN_STATEMENT}" and state == "unknown", "INV-A1-UNKNOWN"


@pytest.mark.parametrize("reply", ["", CLAIM, NEVER], ids=["empty", "claim-hidden", "never-claim-hidden"])
def test_retry_after_the_exception(journals, reply):
    """A-1: this run wrote the case, so nothing may say that no case was created."""

    store = SupportStore()
    answer, state = run(store, ["write_raise", "ok"], reply)
    ref = case_of(store)
    assert_no_denial(answer)
    report = journals[-1].report(TOOL)
    assert (report.refs, report.existing, report.unknown) == ((ref,), (), True), "INV-A1-TIME-UNKNOWN"
    assert answer == f"{recorded(ref)}\n{CASE_UNKNOWN_STATEMENT}" and state == "completed", "INV-A1-EXISTENCE-ONLY"


def test_retry_after_the_exception_with_shown_model_text():
    store = SupportStore()
    answer, _ = run(store, ["write_raise", "ok"], "Sorry.")
    ref = case_of(store)
    assert_no_denial(answer)
    assert answer == f"{recorded(ref)}\n{CASE_UNKNOWN_STATEMENT}", "INV-EFFECT-NOT-HIDDEN"


@pytest.mark.parametrize("steps,refs", [(["weird"], 0), (["weird", "ok"], 1)], ids=["alone", "then-repeat"])
def test_unknown_handler_result(journals, steps, refs):
    store = SupportStore()
    answer, _ = run(store, steps, "")
    ref = case_of(store)
    report = journals[-1].report(TOOL)
    assert_no_denial(answer)
    assert report.unknown and report.existing == () and report.refs == (ref,) * refs, "INV-A1-TIME-UNKNOWN"
    assert CASE_UNKNOWN_STATEMENT in answer, "INV-A1-UNKNOWN"
    assert recorded(ref) in answer, "INV-A1-EXISTENCE-ONLY"  # from the journal, or else from the store


def test_time_of_creation_cannot_be_proven(journals):
    """The case is older, but an unresolved attempt of this run means that cannot be shown."""

    store = SupportStore()
    run(store, ["ok"], "ok")
    answer, _ = run(store, ["raise", "ok"], "")
    ref = case_of(store)
    assert_no_denial(answer)
    assert journals[-1].report(TOOL).existing == (), "INV-A1-TIME-UNKNOWN"
    assert answer == f"{recorded(ref)}\n{CASE_UNKNOWN_STATEMENT}", "INV-A1-EXISTENCE-ONLY"


def test_an_unobserved_attempt_also_leaves_the_time_unknown():
    spec = ToolSpec("t", "d", object, lambda **_: {}, trusted_params={"who": "a"})
    recorder = OutcomeRecorder("cap")
    handler = recorder.observe(dataclasses.replace(spec), ("who",),
                               lambda _: Reading.completed(ref="R-1", existed=True)).handler
    journal = recorder.begin({"who": "s"}, ("who",))
    with journal_scope():  # the journal is not reachable from here
        handler(who="s")
    handler(who="s")
    report = journal.report("t")
    assert report.refs == ("R-1",) and report.unknown, "INV-A1-FACTS"
    assert report.existing == (), "INV-MISSED-NOT-BEFORE"


def test_no_object(journals):
    store = SupportStore()
    answer, state = run(store, [], CLAIM)
    assert store.cases_snapshot() == {} and state is None, "INV-A1-ABSENT"
    assert journals[-1].report(TOOL).state is Outcome.NOT_PERFORMED, "INV-A1-ABSENT"
    assert answer == CASE_UNCONFIRMED_STATEMENT, "INV-A1-ABSENT"


def test_a_case_of_another_tenant_is_not_stated():
    store = SupportStore(tenant_id="t1")
    create_support_case(store, **CASE[1], trusted_customer_id="customer_001", trusted_ticket_id="ticket_1",
                        trusted_tenant_id="t1")
    ref = case_of(store)
    from functools import partial

    from hermes_capabilities.supportops.capability import _cases_on_record

    recorder = OutcomeRecorder("supportops", partial(_cases_on_record, store))
    journal = recorder.begin({"customer_id": "customer_001", "ticket_id": "ticket_1", "tenant_id": "t2"},
                             ("customer_id", "ticket_id"))
    answer, _ = SupportComposer(None).compose({oc.JOURNAL_STEP: journal}, CLAIM)
    assert ref not in answer and journal.project().on_record is None, "INV-PROJECTION-TENANT"
    assert answer == CASE_UNCONFIRMED_STATEMENT and case_of(store) == ref, "INV-A1-ABSENT"


@pytest.mark.parametrize("customer", ["customer_001", "customer_002"])
def test_a_case_of_another_business_subject_is_not_stated(customer):
    """Another ticket. A repeated ticket id across customers is B-1 of the review and belongs to I2."""

    store = SupportStore()
    run(store, ["ok"], "ok")
    ref = case_of(store)
    who = ticket("ticket_2").model_copy(update={"customer_id": customer})
    answer, state = run(store, [], CLAIM, who=who)
    assert ref not in answer and state is None, "INV-FOREIGN-SUBJECT"
    assert answer == CASE_UNCONFIRMED_STATEMENT and CASE_EARLIER_STATEMENT.format(ref=ref) != answer
