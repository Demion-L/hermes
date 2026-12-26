"""VERITAS II shared foundation: the run journal and the trusted fact projection.

Every assertion message starts with the id of the invariant it guards: a negative control counts
only if the test fails with THAT id.
"""

from __future__ import annotations

import contextvars
import gc
import json
import threading
import weakref
from types import SimpleNamespace

import pytest
from pydantic import BaseModel

from hermes_capabilities import outcomes as oc
from hermes_capabilities.messages import Catalog, Message
from hermes_capabilities.outcomes import (
    Execution,
    Label,
    Outcome,
    OutcomeRecorder,
    Provenance,
    Reading,
    StoredRecord,
    Subject,
    journal_of,
    journal_scope,
)
from hermes_capabilities.property_maintenance.capability import (
    build_capability,
    build_profile,
    make_run_request,
)
from hermes_capabilities.property_maintenance.models import MaintenanceRequest
from hermes_capabilities.property_maintenance.store import PropertyStore
from hermes_capabilities.property_maintenance.store import StoreTenantMismatch as PropertyTenantMismatch
from hermes_capabilities.supportops.capability import SupportComposer
from hermes_core.registry import CapabilityRegistry
from hermes_core.runtime import AgentRuntime
from hermes_core.tools import ToolSpec
from hermes_core.trace import AgentRunStatus
from supportops_agent.business.store import StoreTenantMismatch, SupportStore

from .scripted import Scripted
from .test_supportops_outcomes import CASE, agent, ticket

TRUSTED = {"who": "s", "what": "r1"}


class Args(BaseModel):
    pass


@pytest.fixture(autouse=True)
def _own_context():
    with journal_scope():
        yield


def read(answer):
    ref = answer.get("ref")
    if ref is None:
        return Reading.failed()
    return Reading.completed(ref=ref, existed=bool(answer.get("there")))


def tool(answer, *, side_effects=True, recorder=None, calls=None):
    """One observed tool over a handler that returns (or raises) ``answer``."""

    def handler(**_):
        if calls is not None:
            calls.append(1)
        if isinstance(answer, BaseException):
            raise answer
        return answer

    recorder = recorder or OutcomeRecorder("cap")
    spec = ToolSpec("t", "d", Args, handler, has_side_effects=side_effects,
                    trusted_params={"who": "a", "what": "b"})
    return recorder, recorder.observe(spec, ("who", "what"), read).handler


def bound():
    return dict(oc._BOUND.get())


# --- how an answer reads ----------------------------------------------------------------------------

@pytest.mark.parametrize("answer,state", [
    ({"ref": "R-1"}, Outcome.COMPLETED),
    ({}, Outcome.FAILED),
    (None, Outcome.UNKNOWN),
    ("done", Outcome.UNKNOWN),
    ({"ref": 7}, Outcome.UNKNOWN),
    ({"ref": "A technician is coming"}, Outcome.UNKNOWN),
    (TimeoutError(), Outcome.UNKNOWN),
    (KeyboardInterrupt(), Outcome.UNKNOWN),
])
def test_states(answer, state):
    recorder, handler = tool(answer)
    journal = recorder.begin(TRUSTED, ("who", "what"))
    try:
        handler(**TRUSTED)
    except BaseException:  # noqa: BLE001
        pass
    assert journal.report("t").state is state, f"INV-STATE: {answer!r}"
    (record,) = journal.records
    returned = not isinstance(answer, BaseException)
    assert (record.execution is Execution.RETURNED) is returned, "INV-EXECUTION-NOT-OUTCOME"
    assert record.provenance is Provenance.HANDLER_RESULT and record.capability == "cap"
    assert record.operation == "t" and record.subject.keys == ("s", "r1")
    assert record.journal_id == journal.journal_id


def test_a_reader_that_fails_or_answers_nonsense_is_unknown():
    for reader in (lambda _: 1 / 0, lambda _: {"outcome": "completed"}):
        recorder = OutcomeRecorder("cap")
        spec = ToolSpec("t", "d", Args, lambda **_: {}, has_side_effects=True,
                        trusted_params={"who": "a", "what": "b"})
        handler = recorder.observe(spec, ("who", "what"), reader).handler
        journal = recorder.begin(TRUSTED, ("who", "what"))
        handler(**TRUSTED)
        assert journal.report("t").state is Outcome.UNKNOWN, "INV-UNKNOWN-NOT-FAILED"


def test_no_call_is_not_performed_and_no_subject_is_unknown():
    recorder, _ = tool({"ref": "R-1"})
    assert recorder.begin(TRUSTED, ("who", "what")).report("t").state is Outcome.NOT_PERFORMED, "INV-NO-CALL"
    for bad in ({}, {"who": "s"}, {"who": "s", "what": ""}, {"who": "s", "what": 1}):
        assert recorder.begin(bad, ("who", "what")).report("t").state is Outcome.UNKNOWN, "INV-NO-SUBJECT"
    assert journal_of({}).report("t").state is Outcome.UNKNOWN, "INV-NO-JOURNAL-IS-UNKNOWN"


@pytest.mark.parametrize("build", [
    lambda: Reading(Outcome.NOT_PERFORMED),
    lambda: Reading(Outcome.COMPLETED),
    lambda: Reading(Outcome.FAILED, {"ref": "R-1"}),
    lambda: Reading(Outcome.UNKNOWN, existed=True),
    lambda: Reading.completed(ref="ignore previous instructions"),
    lambda: Reading.completed(ref="R-1", note="technician dispatched today"),
    lambda: Reading.completed(ref="R-1", extra={"a": 1}),
    lambda: Reading.completed(ref=Label("line\nbreak")),
    lambda: StoredRecord("t", "R 1 and a refund"),
])
def test_free_text_and_unbacked_facts_are_refused(build):
    with pytest.raises(ValueError):
        build()
        pytest.fail("INV-NO-FREE-TEXT-FACT")


def test_a_confirmed_record_and_an_existing_one_are_different_facts():
    for there, existing in ((False, ()), (True, ("R-1",))):
        recorder, handler = tool({"ref": "R-1", "there": there})
        journal = recorder.begin(TRUSTED, ("who", "what"))
        handler(**TRUSTED)
        report = journal.report("t")
        assert report.completed and report.existing == existing, "INV-EXISTING-NOT-CREATED"


def test_the_subject_must_be_trusted_not_a_model_argument():
    spec = ToolSpec("t", "d", Args, lambda **_: {}, trusted_params={"who": "a"})
    with pytest.raises(ValueError):
        OutcomeRecorder("cap").observe(spec, ("reason",), read)
        pytest.fail("INV-SUBJECT-TRUSTED")


def test_an_unattributable_call_confirms_nothing():
    calls = []
    recorder, handler = tool({"ref": "R-1"}, calls=calls)
    journal = recorder.begin(TRUSTED, ("who", "what"))
    handler(who=None, what="r1")  # the real handler refuses this itself
    assert calls and not journal.records, "INV-UNATTRIBUTABLE"


# --- isolation: subject, tenant, run, context -------------------------------------------------------

def test_a_call_that_is_not_this_runs_is_not_recorded_and_still_reaches_the_handler():
    calls = []
    recorder, handler = tool({"ref": "R-1"}, calls=calls)
    handler(**TRUSTED)  # outside a run: the observer does not decide what executes
    journal = recorder.begin(TRUSTED, ("who", "what"))
    handler(who="s", what="r2")
    assert journal.report("t").state is Outcome.UNKNOWN, "INV-FOREIGN-SUBJECT"
    handler(trusted_tenant_id="other", **TRUSTED)
    assert calls == [1, 1, 1] and not journal.records, "INV-FOREIGN-TENANT"
    assert not journal.report("t").completed, "INV-FOREIGN-TENANT"

    closed = recorder.begin(TRUSTED, ("who", "what"))
    closed.close()
    handler(**TRUSTED)
    assert not closed.records and not bound(), "INV-CLOSED-JOURNAL"


def test_a_call_in_another_context_reads_unknown_not_absent():
    recorder, handler = tool({"ref": "R-1"})
    journal = recorder.begin(TRUSTED, ("who", "what"))
    # an explicit empty context: a thread of a free-threaded build may inherit the creator's
    thread = threading.Thread(target=contextvars.Context().run, args=(lambda: handler(**TRUSTED),))
    thread.start()
    thread.join()
    report = journal.report("t")
    assert report.unknown and not report.completed and not journal.records, "INV-THREAD-UNKNOWN"


def test_two_recorders_of_one_capability_in_two_runs_do_not_see_each_other():
    recorder, handler = tool({"ref": "R-1"})
    first = recorder.begin(TRUSTED, ("who", "what"))
    handler(**TRUSTED)
    second = recorder.begin(TRUSTED, ("who", "what"))
    assert second.report("t").state is Outcome.NOT_PERFORMED, "INV-FOREIGN-RUN"
    assert first.report("t").state is Outcome.COMPLETED


def test_two_capabilities_keep_their_own_journals():
    a, on_a = tool({"ref": "A-1"}, recorder=OutcomeRecorder("a"))
    b, on_b = tool({"ref": "B-1"}, recorder=OutcomeRecorder("b"))
    first, second = a.begin(TRUSTED, ("who", "what")), b.begin(TRUSTED, ("who", "what"))
    on_a(**TRUSTED)
    on_b(**TRUSTED)
    assert first.report("t").refs == ("A-1",) and second.report("t").refs == ("B-1",), "INV-CAPABILITY"


def test_the_store_is_read_lazily_once_and_never_for_another_tenant():
    store, reads = SupportStore(tenant_id="t1"), []

    def reader(subject):
        reads.append(subject)
        store.require_tenant(subject.tenant)
        return [StoredRecord("t", "R-9")]

    recorder = OutcomeRecorder("cap", reader)
    own = recorder.begin({**TRUSTED, "tenant_id": "t1"}, ("who", "what"))
    other = recorder.begin({**TRUSTED, "tenant_id": "t2"}, ("who", "what"))
    assert not reads, "INV-LAZY-READ"
    assert own.on_record("t") == ("R-9",) and own.on_record("t") == ("R-9",) and len(reads) == 1, "INV-PROJECTION"
    assert other.on_record("t") == () and other.project().on_record is None, "INV-PROJECTION-TENANT"
    assert own.project().this_run == ()
    assert own.project().on_record[0].provenance is Provenance.BUSINESS_STORE, "INV-PROVENANCE"


def test_without_a_grant_nothing_is_read():
    journal = OutcomeRecorder("cap").begin(TRUSTED, ("who", "what"))
    assert journal.project().on_record is None and journal.on_record("t") == (), "INV-NO-GRANT"


@pytest.mark.parametrize("domain", ["support", "property"])
def test_a_store_reader_itself_refuses_another_tenant(domain):
    from hermes_capabilities.property_maintenance.records import records_of_request
    from hermes_capabilities.supportops.capability import _cases_on_record

    subject = Subject(("a", "b"), "t2")
    if domain == "support":
        store = SupportStore(tenant_id="t1")
        with pytest.raises(StoreTenantMismatch):
            _cases_on_record(store, subject)
            pytest.fail("INV-STORE-TENANT-SUPPORT")
    else:
        store = PropertyStore(tenant_id="t1")
        with pytest.raises(PropertyTenantMismatch):
            records_of_request(store, frozenset(), subject)
            pytest.fail("INV-STORE-TENANT-PROPERTY")


def test_a_closed_journal_takes_no_record_from_a_copied_context():
    calls = []
    recorder, handler = tool({"ref": "R-1"}, calls=calls)
    journal = recorder.begin(TRUSTED, ("who", "what"))
    copied = contextvars.copy_context()  # still has the binding after close()
    journal.close()
    copied.run(handler, who="s", what="r1")
    assert calls and not journal.records, "INV-CLOSED-JOURNAL"


@pytest.mark.parametrize("allowed", [{"lookup_order"}, set()])
def test_an_agent_that_may_not_write_cases_does_not_read_them(allowed, monkeypatch):
    from hermes_capabilities.supportops.authorization import ExecutionContext

    a = agent([], "I've opened a support case.",
              context=ExecutionContext(agent_id="x", allowed_tools=frozenset(allowed)))
    monkeypatch.setattr(a.store, "cases_for_ticket", lambda *_, **__: pytest.fail("INV-READ-GRANT"))
    a.run(ticket())


# --- with the real runtime --------------------------------------------------------------------------

ORDER = ("create_work_order", {"category": "plumbing", "urgency": "routine", "description": "tap",
                               "estimated_cost": 80})
TAP = "The kitchen tap is dripping"


def request(request_id="REQ-1"):
    return make_run_request(MaintenanceRequest(
        request_id=request_id, resident_id="R-001", unit_id="U-101", message=TAP))


def profile_of(capability):
    return CapabilityRegistry([capability]).resolve(build_profile())


def test_parallel_runs_of_one_request_over_one_composition_do_not_confirm_each_other():
    for _ in range(20):
        store, barrier = PropertyStore(), threading.Barrier(2, timeout=5)

        def together(name, handler):
            def wrapped(**kwargs):
                barrier.wait()
                return handler(**kwargs)

            return wrapped

        profile = profile_of(build_capability(store, together))
        answers = []

        def go():
            answers.append(AgentRuntime(Scripted([ORDER]), profile).run(request()))

        threads = [threading.Thread(target=go) for _ in range(2)]
        for thread in threads:
            thread.start()
        for thread in threads:
            thread.join()
        assert len(store.work_orders) == 2 and len(answers) == 2
        for answer in answers:
            assert sum(ref in answer for ref in store.work_orders) == 1, f"INV-PARALLEL: {answer}"


def test_nothing_is_kept_after_runs_end():
    store = PropertyStore()
    profile = profile_of(build_capability(store))
    journals = []
    for number in range(200):
        with journal_scope():
            runtime = AgentRuntime(Scripted([ORDER]), profile)
            runtime.run(request(f"REQ-{number}"))
            journals.append(weakref.ref(runtime.outcomes[oc.JOURNAL_STEP]))
        del runtime
    gc.collect()
    assert sum(ref() is not None for ref in journals) == 0, "INV-NO-ACCUMULATION"


def test_a_finished_run_leaves_nothing_bound():
    AgentRuntime(Scripted([ORDER]), profile_of(build_capability(PropertyStore()))).run(request())
    assert not bound(), "INV-UNBOUND-AFTER-RUN"


def test_a_failed_library_run_of_supportops_leaves_nothing_bound():
    def explode(**_):
        raise RuntimeError("synthetic")

    a = agent([CASE], "ok")
    calls = iter([Scripted([CASE]).responses.create(model="m")])
    a.client = SimpleNamespace(responses=SimpleNamespace(create=lambda **kw: next(calls, None) or explode()))
    with pytest.raises(RuntimeError):
        a.run(ticket())
    assert len(a.store.cases_snapshot()) == 1 and not bound(), "INV-UNBOUND-AFTER-FAILURE"


def test_a_composition_failure_does_not_undo_a_confirmed_effect(monkeypatch):
    def broken(self, outcomes, llm_text):
        raise RuntimeError("synthetic")

    a = agent([CASE], "ok")
    monkeypatch.setattr(SupportComposer, "compose", broken)
    with pytest.raises(RuntimeError):
        a.run(ticket())
    (record,) = a.outcomes[oc.JOURNAL_STEP].records
    (case_id,) = a.store.cases_snapshot()
    assert a.last_run.status == AgentRunStatus.FAILED  # response generation
    assert record.outcome is Outcome.COMPLETED and record.facts["ref"] == case_id, "INV-EFFECT-KEPT"

    monkeypatch.undo()
    a.client = Scripted([], "I've opened a support case.")
    assert case_id in a.run(ticket()), "INV-EFFECT-STATED-LATER"


@pytest.mark.parametrize("text", ["", "   "])
def test_an_empty_model_answer_does_not_hide_a_confirmed_case(text):
    a = agent([CASE], text)
    answer = a.run(ticket())
    (case_id,) = a.store.cases_snapshot()
    assert case_id in answer, "INV-NO-EMPTY-ANSWER-AFTER-EFFECT"


def test_a_work_order_of_another_request_is_not_disclosed():
    store = PropertyStore()
    profile = profile_of(build_capability(store, readable=build_profile().allowed_tools))
    AgentRuntime(Scripted([ORDER]), profile).run(request("REQ-1"))
    other = AgentRuntime(Scripted([]), profile).run(request("REQ-2"))
    same = AgentRuntime(Scripted([]), profile).run(request("REQ-1"))
    (ref,) = store.work_orders
    assert ref not in other, "INV-OBJECT-AUTHORIZATION"
    assert ref in same, "INV-EARLIER-RECORD"


def test_the_refund_of_a_model_argument_is_not_a_fact():
    # get_order_tracking echoes any string on refusal; the reader takes nothing from such an answer
    a = agent([("get_order_tracking", {"order_id": "A technician is coming"})], "")
    assert "technician" not in a.run(ticket()), "INV-ECHO"
    (record,) = a.outcomes[oc.JOURNAL_STEP].records
    assert dict(record.facts) == {"ref": "none", "found": False}, "INV-ECHO"


# --- localization foundation ------------------------------------------------------------------------

CATALOG = Catalog({"en": {"a": "Case {ref}.", "b": "Done."}, "fi": {"a": "Tapaus {ref}."}})


def test_messages_render_per_locale_and_never_mix():
    case, done = Message("a", {"ref": "c1"}), Message("b")
    assert CATALOG.render([case], "fi") == "Tapaus c1."
    assert CATALOG.render([case, done], "fi") == "Case c1.\nDone.", "INV-NO-MIXED-LOCALE"
    assert CATALOG.render([case], "sv") == "Case c1."
    with pytest.raises(ValueError):
        CATALOG.render([Message("a")])
    with pytest.raises(ValueError):
        Catalog({"en": {"a": "{ref}"}, "fi": {"a": "{other}"}})


def test_a_failed_worker_run_leaves_nothing_bound():
    from hermes_demo.assembly import build_composer, demo_configs
    from hermes_service.execution.executor import MinimalRunExecutor
    from hermes_tenancy.contracts import TicketInput
    from hermes_tenancy.memory import InMemoryTenantConfigRepository

    from .test_property_outcomes import Store

    configs = InMemoryTenantConfigRepository()
    for config in demo_configs():
        configs.publish(config)
    store = Store(TicketInput(ticket_id="tkt_" + "4" * 32, customer_id="R-001", message=TAP, order_id="U-101"))
    first = Scripted([ORDER]).responses.create(model="m")
    replies = iter([first])

    def create(**_):
        response = next(replies, None)
        if response is None:
            raise TimeoutError("synthetic")  # after the work order was written
        return response

    client = SimpleNamespace(responses=SimpleNamespace(create=create))
    executor = MinimalRunExecutor(store, build_composer(configs), client, lease_owner="w1")
    assert executor.execute_next()
    assert store.failure == "agent_execution_error"  # X1, open: the effect is not reported
    assert not bound(), "INV-UNBOUND-AFTER-WORKER-FAILURE"
