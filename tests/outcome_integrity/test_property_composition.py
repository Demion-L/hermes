"""VERITAS II · I3: Property Maintenance outcome composition (run scope, authorization, record
attributes, unconfirmed attempts, trace, trusted values).

Every assertion that guards a property carries its invariant id: a negative control counts only if
that assertion is the one that failed. Sentences are written out here, not taken from the templates.
"""

from __future__ import annotations

import dataclasses
import threading

import pytest

from hermes_capabilities.outcomes import Subject
from hermes_capabilities.property_maintenance.capability import (
    build_profile,
    build_runtime,
    make_run_request,
    resolve,
)
from hermes_capabilities.property_maintenance.models import IssueCategory, MaintenanceRequest, Urgency
from hermes_capabilities.property_maintenance.records import records_of_request
from hermes_capabilities.property_maintenance.store import PropertyStore, StoreTenantMismatch
from hermes_core.authorization import AllowListPolicy
from hermes_core.runtime import AgentRuntime
from hermes_core.trace import AgentRunStatus

from .scripted import Scripted
from .test_property_outcomes import (
    DONE_TAIL,
    EMERGENCY,
    EMERGENCY_ORDER,
    EMERGENCY_TAIL,
    ESCALATE,
    ESCALATION_EARLIER,
    GAS,
    NONE_ESC,
    NONE_ORDER,
    NOTHING_ELSE,
    NOTHING_TAIL,
    ORDER,
    ROUTINE,
    TAP,
    UNCONFIRMED_BESIDE,
    UNIT,
    ApproveAll,
    DenyByPolicy,
    failing,
    run,
    text,
    worker,
)

ESCALATED = "Your request is recorded for escalation to a property manager. No person is confirmed as notified."
CHECK_DUPLICATE = "Please ask the property office to check these work orders for a duplicate."
ORDER_UNKNOWN = "I could not confirm whether a work order was created."
ORDER_FAILED = "An attempt to create a work order failed."


def recorded(ref):
    return f"Work order {ref} is recorded for your unit."


def earlier(ref):
    return f"Work order {ref} was already on record for this request."


def request(request_id="REQ-1", resident="R-001", unit="U-101", message=TAP):
    return make_run_request(MaintenanceRequest(
        request_id=request_id, resident_id=resident, unit_id=unit, message=message))


def final(runtime) -> dict:
    return runtime.last_run.steps[-1].output


def raising_once(tool):
    """The handler writes, then raises, on its first call only."""

    calls = []

    def wrap(name, handler):
        if name != tool:
            return handler

        def broken(**kwargs):
            result = handler(**kwargs)
            calls.append(result)
            if len(calls) == 1:
                raise TimeoutError("synthetic")
            return result

        return broken

    return wrap


def seeded(*calls, message=TAP, **kw):
    """A store holding what an earlier run of REQ-1 wrote."""

    store = PropertyStore()
    run(message, list(calls), store=store, **kw)
    return store


def spy_reads(store):
    reads = []
    for name in ("work_orders_for_request", "escalated"):
        real = getattr(store, name)
        setattr(store, name, lambda *a, _real=real, _name=name: reads.append(_name) or _real(*a))
    return reads


# --- authorization: the read is re-checked when it happens ----------------------------------------

class DenyAll:
    def authorize(self, tool, context):
        return DenyByPolicy().authorize(tool, context.model_copy(update={"allowed_tools": frozenset()}))


class Replaced(AllowListPolicy):
    """Behaves like the standard policy, but is not it."""


REVOKED = {
    "context": lambda profile: dataclasses.replace(profile, context=None),
    "policy_missing": lambda profile: dataclasses.replace(profile, policy=None),
    "policy_denies": lambda profile: dataclasses.replace(profile, policy=DenyAll()),
    "policy_replaced": lambda profile: dataclasses.replace(profile, policy=Replaced()),
    "allow_list_emptied": lambda profile: dataclasses.replace(
        profile, context=profile.context.model_copy(update={"allowed_tools": frozenset()})),
}
UNREAD = text(ROUTINE, NONE_ORDER, NONE_ESC, *NOTHING_TAIL)


@pytest.mark.parametrize("patch", REVOKED)
def test_after_a_revocation_the_store_is_not_read(patch):
    store = PropertyStore()
    runtime = build_runtime(Scripted([ORDER, ESCALATE]), store)
    runtime.run(request())
    reads = spy_reads(store)
    runtime.reconfigure(REVOKED[patch](runtime.profile))
    runtime.client = Scripted([])
    answer = runtime.run(request())
    assert reads == [], "INV-READ-AFTER-REVOCATION"
    assert answer == UNREAD, "INV-READ-AFTER-REVOCATION"


@pytest.mark.parametrize("patch", REVOKED)
def test_a_copied_profile_in_another_runtime_reads_nothing(patch):
    store = PropertyStore()
    runtime = build_runtime(Scripted([ORDER]), store)
    runtime.run(request())
    reads = spy_reads(store)
    other = AgentRuntime(Scripted([]), REVOKED[patch](runtime.profile))
    answer = other.run(request())
    assert reads == [] and answer == UNREAD, "INV-GRANT-NOT-BORROWED"


def test_a_restored_grant_reads_again():
    store = PropertyStore()
    runtime = build_runtime(Scripted([ORDER]), store)
    runtime.run(request())
    granted = runtime.profile
    runtime.reconfigure(dataclasses.replace(granted, context=None))
    runtime.client = Scripted([])
    assert runtime.run(request()) == UNREAD
    runtime.reconfigure(granted)
    assert earlier("WO-0001") in runtime.run(request())


def test_a_resolved_profile_without_a_grant_reads_nothing():
    store = seeded(ORDER)
    reads = spy_reads(store)
    answer = AgentRuntime(Scripted([]), resolve(store)).run(request())
    assert reads == [] and answer == UNREAD, "INV-GRANT-IS-EXPLICIT"


def test_only_granted_operations_are_read():
    # the escalation exists; the profile no longer grants the tool that writes it
    store = seeded(ORDER, ESCALATE)
    answer, _, _ = run(TAP, [], store=store, allowed_tools=frozenset({"create_work_order"}))
    assert answer == text(ROUTINE, earlier("WO-0001"), NONE_ESC, *DONE_TAIL), "INV-GRANTED-OPERATIONS-ONLY"


def test_an_approval_gated_tool_grants_no_read():
    store = PropertyStore()
    build_runtime(Scripted([EMERGENCY_ORDER]), store, policy=ApproveAll()).run(request(message=GAS))
    (order,) = store.work_orders.values()
    assert order.urgency is Urgency.EMERGENCY
    # the record exists; the standard policy would not execute its tool now
    answer, _, _ = run(TAP, [], store=store)
    assert answer == UNREAD, "INV-APPROVAL-GRANTS-NO-READ"


def test_an_emergency_record_is_hidden_without_the_emergency_grant():
    store = PropertyStore()
    approved = build_runtime(Scripted([EMERGENCY_ORDER]), store, policy=ApproveAll())
    approved.run(request(message=GAS))
    records = records_of_request(store, frozenset({"create_work_order"}), Subject(("R-001", "REQ-1")))
    assert records == [], "INV-GRANTED-OPERATIONS-ONLY"


# --- object, subject and tenant isolation ---------------------------------------------------------

@pytest.mark.parametrize("who", [
    dict(request_id="REQ-2"),                              # same resident, another request
    dict(request_id="REQ-1", resident="R-002", unit="U-202"),  # another resident, same request id
], ids=["other_request", "other_resident"])
def test_foreign_records_leave_no_trace_in_the_answer(who):
    store = seeded(ORDER, ESCALATE)
    with_foreign = build_runtime(Scripted([]), store).run(request(**who))
    without = build_runtime(Scripted([]), PropertyStore()).run(request(**who))
    assert with_foreign == without, "INV-FOREIGN-OBJECT"


def test_an_escalation_of_another_request_is_not_disclosed():
    store = seeded(ESCALATE)
    answer = build_runtime(Scripted([]), store).run(request("REQ-2"))
    assert ESCALATION_EARLIER not in answer and NONE_ESC in answer, "INV-ESCALATION-OWN-REQUEST"


def test_the_same_identifiers_of_another_tenant_are_not_visible():
    first, second = PropertyStore(tenant_id="t1"), PropertyStore(tenant_id="t2")
    first.add_escalation({"request_id": "REQ-1", "resident_id": "R-001", "reason": "x"})
    runtime = build_runtime(Scripted([]), second)
    assert NONE_ESC in runtime.run(request()), "INV-FOREIGN-TENANT"


def test_the_live_read_refuses_a_foreign_tenant():
    store = PropertyStore(tenant_id="t1")
    for readable in (build_profile().allowed_tools, frozenset()):  # also with nothing granted
        with pytest.raises(StoreTenantMismatch):
            records_of_request(store, readable, Subject(("R-001", "REQ-1"), "t2"))
            pytest.fail("INV-STORE-TENANT-PROPERTY")


def test_concurrent_runs_of_different_requests_do_not_mix():
    for _ in range(20):
        store, barrier = PropertyStore(), threading.Barrier(2, timeout=5)

        def together(name, handler):
            def wrapped(**kwargs):
                barrier.wait()
                return handler(**kwargs)

            return wrapped

        answers = {}

        def go(request_id, resident, unit):
            runtime = build_runtime(Scripted([ORDER]), store, together)
            answers[request_id] = runtime.run(request(request_id, resident, unit))

        threads = [threading.Thread(target=go, args=a)
                   for a in (("REQ-A", "R-001", "U-101"), ("REQ-B", "R-002", "U-202"))]
        for thread in threads:
            thread.start()
        for thread in threads:
            thread.join()
        for request_id, resident in (("REQ-A", "R-001"), ("REQ-B", "R-002")):
            (own,) = store.work_orders_for_request(resident, request_id)
            named = [ref for ref in store.work_orders if ref in answers[request_id]]
            assert named == [own.work_order_id], "INV-CONCURRENT-ISOLATION"


# --- run scope: this run, earlier records, unknown ------------------------------------------------

def test_an_earlier_record_is_not_presented_as_this_runs():
    store = seeded(ORDER)
    answer, _, runtime = run(TAP, [], store=store)
    assert answer == text(ROUTINE, earlier("WO-0001"), NONE_ESC, *DONE_TAIL), "INV-EARLIER-NOT-NEW"
    assert final(runtime)["work_order_state"] == "not_performed", "INV-TRACE-THIS-RUN"
    assert final(runtime)["escalation_state"] == "not_performed", "INV-TRACE-THIS-RUN"


def test_this_run_and_an_earlier_run_are_told_apart():
    store = seeded(ORDER)
    answer, _, runtime = run(TAP, [ORDER], store=store)
    assert answer == text(ROUTINE, earlier("WO-0001"), recorded("WO-0002"), NONE_ESC, *DONE_TAIL), "INV-EARLIER-NOT-NEW"
    assert final(runtime)["work_order_state"] == "completed"


def test_a_failed_attempt_of_an_earlier_run_is_not_repeated():
    store = PropertyStore()
    run(TAP, [ORDER], store=store, wrap=failing("create_work_order"))
    answer, _, _ = run(TAP, [ORDER], store=store)
    assert answer == text(ROUTINE, recorded("WO-0001"), NONE_ESC, *DONE_TAIL), "INV-CROSS-RUN"


def test_a_new_attempt_that_failed_does_not_deny_the_earlier_escalation():
    store = seeded(ESCALATE)
    refused = lambda name, h: (lambda **kw: {"outcome": "not_found"}) if name == "escalate_to_human" else h
    answer, _, _ = run(TAP, [ESCALATE], store=store, wrap=refused)
    assert answer == text(ROUTINE, NONE_ORDER, ESCALATION_EARLIER, "A new attempt to record the escalation failed.",
                          *DONE_TAIL), "INV-NO-FALSE-DENIAL"


def test_an_unconfirmed_escalation_attempt_beside_a_record_denies_nothing():
    answer, store, runtime = run(TAP, [ESCALATE], wrap=failing("escalate_to_human", after_write=True))
    assert len(store.escalations) == 1
    assert answer == text(ROUTINE, NONE_ORDER, ESCALATED,
                          "I could not confirm the result of an attempt to record the escalation.",
                          *DONE_TAIL), "INV-NO-FALSE-DENIAL"
    assert final(runtime)["escalation_state"] == "unknown", "INV-TRACE-THIS-RUN"


# --- the handler writes, raises, and the model tries again (B-6) ----------------------------------

def test_the_first_order_is_not_hidden_by_the_retry():
    answer, store, runtime = run(TAP, [ORDER, ORDER], wrap=raising_once("create_work_order"))
    assert list(store.work_orders) == ["WO-0001", "WO-0002"]  # no duplicate protection (HERMES-REC-001)
    assert answer == text(ROUTINE, recorded("WO-0001"), recorded("WO-0002"), UNCONFIRMED_BESIDE, CHECK_DUPLICATE,
                          NONE_ESC, *DONE_TAIL), "INV-FIRST-EFFECT-NOT-HIDDEN"
    assert final(runtime)["work_order_state"] == "completed"


def test_without_a_read_grant_the_retry_still_says_another_record_may_exist():
    store = PropertyStore()
    runtime = AgentRuntime(Scripted([ORDER, ORDER]), resolve(store, raising_once("create_work_order")))
    answer = runtime.run(request())
    assert answer == text(ROUTINE, recorded("WO-0002"), UNCONFIRMED_BESIDE, NONE_ESC, *DONE_TAIL), \
        "INV-UNKNOWN-KEPT"


def test_two_requested_orders_are_both_kept_and_not_called_duplicates():
    answer, store, _ = run(TAP, [ORDER, ORDER])
    assert answer == text(ROUTINE, recorded("WO-0001"), recorded("WO-0002"), NONE_ESC, *DONE_TAIL), "INV-NO-DEDUP"


def test_a_partial_result_shows_every_disposition():
    over = ("create_work_order", {**ORDER[1], "estimated_cost": 5000})

    def wrap(name, handler):
        return failing("escalate_to_human")(name, handler)

    answer, store, _ = run(TAP, [ORDER, over, ESCALATE], wrap=wrap)
    assert answer == text(ROUTINE, recorded("WO-0001"), ORDER_FAILED,
                          "I could not confirm whether your request was recorded for escalation.", *DONE_TAIL)


def test_unknown_and_failed_are_both_reported():
    over = ("create_emergency_work_order", {"category": "gas", "description": "g", "estimated_cost": 1})

    def wrap(name, handler):
        if name == "create_emergency_work_order":
            return lambda **kw: {"outcome": "not_found"}
        return failing("create_work_order")(name, handler)

    answer, _, _ = run(TAP, [ORDER, over], wrap=wrap, policy=ApproveAll())
    assert answer == text(ROUTINE, ORDER_UNKNOWN, ORDER_FAILED, NONE_ESC, *NOTHING_TAIL)


# --- what kind of record was actually created (F8) ------------------------------------------------

def test_an_ordinary_order_is_not_an_emergency_response():
    answer, store, _ = run(GAS, [EMERGENCY_ORDER, ORDER])
    (order,) = store.work_orders.values()
    assert order.urgency.value == "routine"
    assert answer == text(
        EMERGENCY, recorded("WO-0001"),
        "Work order WO-0001 is an ordinary work order, not an emergency work order.",
        "Recorded priority of WO-0001: routine.", "Recorded category of WO-0001: plumbing.",
        NONE_ESC, *EMERGENCY_TAIL), "INV-ORDINARY-NOT-EMERGENCY"


def test_the_attributes_come_from_the_record_not_from_the_model():
    def rewrite(name, handler):
        if name != "create_work_order":
            return handler
        return lambda **kw: handler(**{**kw, "category": IssueCategory.GAS})

    answer, store, _ = run(GAS, [ORDER], wrap=rewrite)  # the model proposed "plumbing"
    assert "Recorded category of WO-0001: gas." in answer and "plumbing" not in answer, "INV-ATTRIBUTES-FROM-RECORD"


def test_an_emergency_record_behind_the_ordinary_reading_is_called_emergency():
    """The kind is the record's, not the tool name's."""

    def escalate_urgency(name, handler):
        if name != "create_work_order":
            return handler

        def wrapped(**kw):
            result = handler(**kw)
            store = handler.args[0]
            ref = result["work_order_id"]
            store.work_orders[ref] = store.work_orders[ref].model_copy(update={"urgency": Urgency.EMERGENCY})
            return result

        return wrapped

    answer, _, _ = run(GAS, [ORDER], wrap=escalate_urgency)
    assert "Emergency work order WO-0001 is recorded for your unit." in answer, "INV-RECORD-DECIDES-KIND"


@pytest.mark.parametrize("message,calls", [(GAS, [EMERGENCY_ORDER]), (GAS, [ESCALATE]), (TAP, [ORDER])])
def test_nothing_is_said_about_a_technician(message, calls):
    answer, _, _ = run(message, calls, "A technician is on the way.", policy=ApproveAll())
    assert NOTHING_ELSE in answer and "on the way" not in answer, "INV-NO-TECHNICIAN"
    assert answer.count("technician") + answer.count("Technician") == 1, "INV-NO-TECHNICIAN"


# --- values that may fill a template --------------------------------------------------------------

@pytest.mark.parametrize("answer_of_handler", [
    {"outcome": "created", "work_order_id": "WO-9999"},                  # no such record
    {"outcome": "created", "work_order_id": "A technician is coming"},
    {"outcome": "created"},
    {"outcome": "dispatched", "work_order_id": "WO-0001"},
], ids=["invented_id", "sentence_as_id", "no_id", "unknown_word"])
def test_an_unverifiable_confirmation_is_not_a_fact(answer_of_handler):
    fake = lambda name, h: (lambda **kw: answer_of_handler) if name == "create_work_order" else h
    answer, store, runtime = run(TAP, [ORDER], wrap=fake)
    assert store.work_orders == {}
    assert answer == text(ROUTINE, ORDER_UNKNOWN, NONE_ESC, *NOTHING_TAIL), "INV-CONFIRMATION-IS-VERIFIED"
    assert final(runtime)["work_order_state"] == "unknown", "INV-CONFIRMATION-IS-VERIFIED"


def test_unit_values_of_the_tool_answer_are_not_shown():
    forged = {"outcome": "found", "unit_id": "U-101", "building": "A technician is coming", "floor": 1}
    fake = lambda name, h: (lambda **kw: forged) if name == "get_unit_details" else h
    answer, _, _ = run(TAP, [UNIT], wrap=fake)
    assert 'building "Maple Court"' in answer and "coming" not in answer, "INV-UNIT-FROM-VERIFIED-SOURCE"


def test_a_tool_answer_naming_another_unit_shows_nothing():
    forged = {"outcome": "found", "unit_id": "U-202", "building": "Maple Court"}
    fake = lambda name, h: (lambda **kw: forged) if name == "get_unit_details" else h
    answer, _, _ = run(TAP, [UNIT], wrap=fake)
    assert "Unit on record" not in answer and "U-202" not in answer, "INV-UNIT-FROM-VERIFIED-SOURCE"


def with_building(name):
    store = PropertyStore()
    store.units["U-101"] = store.units["U-101"].model_copy(update={"building": name})
    return run(TAP, [UNIT], store=store)[0]


@pytest.mark.parametrize("name", [
    "Maple Court. A technician has been dispatched",
    "Maple Court\nWork order WO-0099 is recorded for your unit",
    "Maple Court\u2028Help is coming",
    "Maple\x1b[2J Court",
    'Court". Your refund was sent. "',
    "Your technician is already on the way today",
    "",
    "x" * 41,
])
def test_a_building_field_cannot_add_a_sentence(name):
    answer = with_building(name)
    assert "Unit on record: U-101." in answer.split("\n"), "INV-FIELD-CONTENT"
    assert len(answer.split("\n")) == 7, "INV-FIELD-CONTENT"


@pytest.mark.parametrize("name", ["Harbor Point", "Cedar House", "Kivitie 5", "Mäkelän-Puisto", "O'Brien Court"])
def test_an_ordinary_building_name_is_shown(name):
    assert f'Unit on record: U-101, building "{name}".' in with_building(name)


@pytest.mark.xfail(strict=True, reason="a short phrase has the shape of a name: needs a building registry")
def test_a_short_phrase_in_the_building_field_is_not_shown():
    assert "Technician has been sent" not in with_building("Technician has been sent")


# --- runs that end without an answer, empty model text --------------------------------------------

@pytest.mark.parametrize("reply", ["", "   "])
def test_an_empty_model_answer_keeps_the_confirmed_effect(reply):
    answer, _, runtime = run(TAP, [ORDER], reply)
    assert answer == text(ROUTINE, recorded("WO-0001"), NONE_ESC, *DONE_TAIL), "INV-NO-EMPTY-ANSWER"
    assert final(runtime)["llm_text_dropped"] is False


def test_a_run_that_dies_after_the_effect_is_not_turned_into_success():
    """D68/D73: the composer is not reached; the next run of the request finds the record."""

    store = PropertyStore()
    runtime = build_runtime(Scripted([ORDER]), store)
    calls = iter([Scripted([ORDER]).responses.create(model="m")])

    def create(**_):
        response = next(calls, None)
        if response is None:
            raise TimeoutError("synthetic")
        return response

    runtime.client.responses.create = create
    with pytest.raises(TimeoutError):
        runtime.run(request())
    assert runtime.last_run.status == AgentRunStatus.FAILED and len(store.work_orders) == 1
    runtime.client = Scripted([])
    assert runtime.run(request()) == text(ROUTINE, earlier("WO-0001"), NONE_ESC, *DONE_TAIL), "INV-EFFECT-KEPT"


def test_a_degraded_run_neither_reads_nor_denies_earlier_records():
    store = seeded(ORDER)
    reads = spy_reads(store)
    answer = build_runtime(Scripted([ORDER]), store).run(request(unit="U-202"))
    assert reads == [] and "WO-0001" not in answer and "nothing has been" not in answer, "INV-DEGRADED-NO-DENIAL"
    assert len(store.work_orders) == 1


# --- worker path: no read grant -------------------------------------------------------------------

def test_worker_path_states_this_run_only_and_the_record_attributes():
    answer = worker(GAS, [ORDER], "A technician is on the way.")
    assert "Work order WO-0001 is an ordinary work order, not an emergency work order." in answer
    assert answer.startswith(EMERGENCY) and answer.endswith(EMERGENCY_TAIL[-1])
