"""VERITAS II G2 integration: live read grant, content of shown values, object isolation.

Assertion messages start with the id of the invariant they guard; the mutants of
``docs/hermes/ver-002/integration`` are counted only by these ids.
"""

from __future__ import annotations

import dataclasses
import string
from types import SimpleNamespace

import pytest

from hermes_capabilities.outcomes import journal_scope
from hermes_capabilities.property_maintenance import templates as pm_templates
from hermes_capabilities.property_maintenance.capability import (
    build_capability,
    build_runtime,
    resolve,
)
from hermes_capabilities.property_maintenance.store import PropertyStore
from hermes_capabilities.supportops.agent import SupportAgent
from hermes_capabilities.supportops.authorization import ExecutionContext, support_agent_context
from hermes_capabilities.supportops.capability import SUPPORT_CAPABILITY_ID, support_capability
from hermes_capabilities.supportops.templates import EN
from hermes_capabilities.supportops.tools import support_tools, with_tool
from hermes_core.authorization import AllowListPolicy
from hermes_core.contracts import RunRequest, TrustedContext
from hermes_core.registry import CapabilityRegistry
from hermes_core.runtime import AgentRuntime
from supportops_agent.business import mock_data
from supportops_agent.business.store import SupportStore
from supportops_agent.business.support_tools import create_support_case

from tests.tenancy.real_stand import build_real_stand
from tests.tenancy.real_stand import ticket as stand_ticket

from .scripted import Scripted
from .test_foundation import ORDER, bound, request
from .test_supportops_composition import CASE, case_line, lines, only_case, order, run, ticket


@pytest.fixture(autouse=True)
def _own_context():
    with journal_scope():
        yield


class Spied:
    """Counts reads of earlier records through ``name`` of ``store``."""

    def __init__(self, store, name):
        self.calls = 0
        real = getattr(store, name)

        def spy(*args, **kwargs):
            self.calls += 1
            return real(*args, **kwargs)

        setattr(store, name, spy)


class OtherPolicy(AllowListPolicy):
    pass


REVOCATIONS = {
    "no-context": lambda p: {"context": None},
    "tool-not-listed": lambda p: {"context": ExecutionContext(
        agent_id=p.context.agent_id, allowed_tools=frozenset())},
    "no-policy": lambda p: {"policy": None},
    "replaced-policy": lambda p: {"policy": OtherPolicy()},
}


def revoked(profile, how):
    return dataclasses.replace(profile, **REVOCATIONS[how](profile))


# --- D95: a read grant is the one in force at the moment of the read -------------------------------


@pytest.mark.parametrize("how", sorted(REVOCATIONS))
def test_supportops_reconfigure_withdraws_the_read_at_once(how):
    store = SupportStore()
    _, agent = run([CASE], store=store)
    ref = only_case(store)
    agent.client = Scripted([])
    reads = Spied(store, "cases_for_ticket")
    assert ref in agent.run(ticket()) and reads.calls == 1, "INV-LIVE-GRANT-READS"

    agent.reconfigure(revoked(agent.profile, how))
    answer = agent.run(ticket())
    assert ref not in answer and reads.calls == 1, "INV-LIVE-GRANT-SUPPORT"
    assert answer == EN["case.unconfirmed"], "INV-LIVE-GRANT-SUPPORT"


@pytest.mark.parametrize("how", sorted(REVOCATIONS))
def test_property_reconfigure_withdraws_the_read_at_once(how):
    store = PropertyStore()
    runtime = build_runtime(Scripted([ORDER]), store)
    runtime.run(request())
    (ref,) = store.work_orders
    runtime.client = Scripted([])
    reads = Spied(store, "work_orders_for_request")
    assert ref in runtime.run(request()) and reads.calls == 1, "INV-LIVE-GRANT-READS"

    runtime.reconfigure(revoked(runtime.profile, how))
    answer = runtime.run(request())
    assert ref not in answer and reads.calls == 1, "INV-LIVE-GRANT-PROPERTY"


def test_no_public_function_takes_a_static_read_grant():
    """If one did, a profile built from it would still read after the context was withdrawn."""

    store = PropertyStore()
    runtime = build_runtime(Scripted([ORDER]), store)
    runtime.run(request())
    (ref,) = store.work_orders
    allowed = runtime.profile.context.allowed_tools
    for build in (
        lambda: CapabilityRegistry([build_capability(store, readable=allowed)]).resolve(_pm_profile()),
        lambda: resolve(store, readable=allowed),
    ):
        try:
            profile = build()
        except (TypeError, ValueError):
            continue  # no such form
        other = AgentRuntime(Scripted([]), profile)
        other.reconfigure(dataclasses.replace(profile, context=None))
        assert ref not in other.run(request()), "INV-NO-STATIC-READ-GRANT"


def _pm_profile():
    from hermes_capabilities.property_maintenance.capability import build_profile

    return build_profile()


def test_a_copy_of_the_profile_in_another_runtime_reads_nothing():
    pm = PropertyStore()
    owner = build_runtime(Scripted([ORDER]), pm)
    owner.run(request())
    (ref,) = pm.work_orders
    assert ref not in AgentRuntime(Scripted([]), owner.profile).run(request()), "INV-GRANT-OF-OWN-RUN"

    store = SupportStore()
    _, agent = run([CASE], store=store)
    copy = AgentRuntime(Scripted([]), agent.profile)
    answer = copy.run(RunRequest(
        subject_id="ticket_1", message="help", payload=ticket(),
        trusted=TrustedContext({"customer_id": "customer_001", "ticket_id": "ticket_1"})))
    assert only_case(store) not in answer, "INV-GRANT-OF-OWN-RUN"


def test_the_store_handed_to_the_capability_is_not_a_read_grant():
    store = SupportStore()
    _, agent = run([CASE], store=store)
    ref = only_case(store)
    capability = support_capability(None, None, tools=support_tools(store), store=store)
    profile = CapabilityRegistry([capability]).resolve(dataclasses.replace(
        _support_profile(), allowed_tools=frozenset()))
    profile = dataclasses.replace(profile, context=agent.profile.context, policy=agent.profile.policy)
    reads = Spied(store, "cases_for_ticket")
    answer = AgentRuntime(Scripted([]), profile).run(RunRequest(
        subject_id="ticket_1", message="help", payload=ticket(),
        trusted=TrustedContext({"customer_id": "customer_001", "ticket_id": "ticket_1"})))
    assert ref not in answer and reads.calls == 0, "INV-STORE-IS-NOT-A-GRANT"


def _support_profile():
    from hermes_core.contracts import AgentProfile

    return AgentProfile(
        agent_id="support", capabilities=(SUPPORT_CAPABILITY_ID,), allowed_tools=frozenset(), model="m",
        max_steps=5, trusted_keys=frozenset({"customer_id", "ticket_id"}))


# --- D96: the content of a shown value -------------------------------------------------------------

HOSTILE = {
    "technician": "Technician has been sent",
    "case-created": "A new support case case_deadbeef00 was created",
    "refunded": "Your refund has been issued.",
    "foreign-id": "order_001",
    "control": "UPS-0002\x1b[2J\r",
    "extra-sentence": "UPS-0002. Your refund was sent",
    "unconfirmed-id": "case_deadbeef00",
    "one-word": "TechnicianSent",
}
IN_TRANSIT = [("tracking.in_transit", {"order": "order_002"}),
              ("tracking.number", {"order": "order_002", "number": "UPS-0002"}),
              ("tracking.updated", {"order": "order_002", "date": "2026-08-07"})]


def tracked(**fields):
    tracking = mock_data.seed_tracking()
    tracking["order_002"].update(fields)
    answer, _ = run([order("get_order_tracking", "order_002")], store=SupportStore(tracking=tracking),
                    who=ticket(customer="customer_002"))
    return answer


@pytest.mark.parametrize("value", HOSTILE.values(), ids=HOSTILE)
def test_the_carrier_name_is_never_shown(value):
    assert tracked(carrier=value) == lines(*IN_TRANSIT), "INV-FREE-TEXT-NOT-SHOWN"


@pytest.mark.parametrize("value", HOSTILE.values(), ids=HOSTILE)
@pytest.mark.parametrize("field, dropped", [("tracking_number", 1), ("last_update", 2)])
def test_a_structured_tracking_field_cannot_carry_text(field, dropped, value):
    expected = [line for i, line in enumerate(IN_TRANSIT) if i != dropped]
    assert tracked(**{field: value}) == lines(*expected), "INV-FIELD-CONTENT"


@pytest.mark.parametrize("value", HOSTILE.values(), ids=HOSTILE)
def test_an_unknown_shipment_status_is_not_repeated(value):
    answer = tracked(shipment_status=value)
    assert answer.split("\n")[0] == EN["tracking.other"].format(order="order_002"), "INV-FIELD-CONTENT"
    assert len(answer.split("\n")) == 3, "INV-FIELD-CONTENT"


@pytest.mark.parametrize("number", ["DHL-0001", "FDX-ALT-2", "1Z999AA10123456784", "JJFI12345678901234"])
def test_an_ordinary_tracking_number_is_shown(number):
    assert f"Tracking number for order order_002: {number}." in tracked(tracking_number=number)


def test_an_impossible_date_is_not_shown():
    assert "2026-13-45" not in tracked(last_update="2026-13-45"), "INV-FIELD-CONTENT"


def order_answer(**forged):
    real = {"order_id": "order_001", "customer_id": "customer_001", "status": "delivered",
            "amount_cents": 12999, "currency": "EUR", "created_at": "2026-07-20", **forged}
    store = SupportStore()
    tools = with_tool(support_tools(store), "lookup_order", handler=lambda **kw: real)
    answer, _ = run([order("lookup_order", "order_001")], store=store, tools=tools)
    return answer


@pytest.mark.parametrize("forged", [
    {"order_id": "order_002"},   # exists, another customer's
    {"order_id": "order_999"},   # well formed, does not exist
    {"order_id": "Technician-has-been-sent"},
], ids=["foreign", "unconfirmed", "text"])
def test_an_order_is_named_only_if_it_is_the_customers(forged):
    answer = order_answer(**forged)
    assert forged["order_id"] not in answer, "INV-VALUE-OWNERSHIP"
    assert answer == EN["order.unavailable"], "INV-VALUE-OWNERSHIP"


@pytest.mark.parametrize("forged", [
    {"currency": "EUR. Refund sent"}, {"currency": "Refunded"}, {"amount_cents": "1 and refunded"},
])
def test_an_amount_or_currency_of_the_wrong_shape_is_not_shown(forged):
    assert order_answer(**forged) == EN["order.unavailable"], "INV-FIELD-CONTENT"


@pytest.mark.parametrize("case_id", ["case_deadbeef00", "Technician-has-been-sent"])
def test_a_case_the_store_does_not_hold_for_the_caller_is_not_confirmed(case_id):
    store = SupportStore()
    fake = {"outcome": "created", "case": {"case_id": case_id}}
    tools = with_tool(support_tools(store), "create_support_case", handler=lambda **kw: fake)
    answer, _ = run([CASE], store=store, tools=tools)
    assert case_id not in answer, "INV-CASE-IS-ON-RECORD"
    assert answer == EN["case.unknown"], "INV-CASE-IS-ON-RECORD"


@pytest.mark.parametrize("owner", [("R-002", "U-101"), ("R-001", "U-202")], ids=["resident", "unit"])
def test_a_work_order_of_somebody_else_is_not_confirmed(owner):
    store = PropertyStore()
    runtime = build_runtime(Scripted([ORDER]), store)
    runtime.run(request("REQ-1"))
    (ref,) = store.work_orders
    store.work_orders[ref] = store.work_orders[ref].model_copy(
        update={"resident_id": owner[0], "unit_id": owner[1]})
    forged = {"outcome": "created", "work_order_id": ref}
    runtime = build_runtime(
        Scripted([ORDER]), store,
        lambda name, h: (lambda **kw: forged) if name == "create_work_order" else h)
    answer = runtime.run(request("REQ-2"))
    assert ref not in answer, "INV-VALUE-OWNERSHIP"
    assert "I could not confirm whether a work order was created." in answer, "INV-VALUE-OWNERSHIP"


def test_a_floor_that_is_not_a_number_is_not_shown():
    store = PropertyStore()
    store.units["U-101"] = store.units["U-101"].model_copy(update={"floor": "Technician has been sent"})
    answer = build_runtime(Scripted([("get_unit_details", {})]), store).run(request())
    assert "Technician" not in answer and "Unit on record: U-101." in answer, "INV-FIELD-CONTENT"


def test_no_template_has_a_slot_outside_the_checked_values():
    def slots(catalog):
        return {name for text in catalog.values() for _, name, _, _ in string.Formatter().parse(text) if name}

    assert slots(EN) == {"ref", "order", "amount", "currency", "number", "date"}, "INV-NO-NEW-SLOT"
    assert slots(pm_templates._EN) == {"ref", "floor"}, "INV-NO-NEW-SLOT"


# --- WP-05: an own case where another customer holds the plain id ----------------------------------


def _attempt(with_foreign):
    store = SupportStore()
    foreign = None
    if with_foreign:
        create_support_case(store, CASE[1]["reason"], CASE[1]["priority"],
                            trusted_ticket_id="ticket_1", trusted_customer_id="customer_002")
        (foreign,) = store.cases_snapshot().items()
    results = []

    def recording(**kwargs):
        results.append(create_support_case(store, **kwargs))
        return results[-1]

    tools = with_tool(support_tools(store), "create_support_case", handler=recording)
    answer, agent = run([CASE], store=store, tools=tools)
    mine = [c for c in store.cases_snapshot() if foreign is None or c != foreign[0]]
    return store, foreign, results, answer, agent, mine


def _trace(agent, ref):
    steps = [s.model_dump(mode="json", exclude={"step_id", "started_at", "finished_at", "duration_ms", "timestamp"})
             for s in agent.last_run.steps]
    return repr(steps).replace(ref, "<case>")


def test_a_foreign_case_under_the_plain_id_changes_nothing_the_caller_can_see():
    store_a, _, results_a, answer_a, agent_a, (ref_a,) = _attempt(False)
    store_b, (theirs, before), results_b, answer_b, agent_b, (ref_b,) = _attempt(True)

    assert answer_a.replace(ref_a, "<case>") == answer_b.replace(ref_b, "<case>"), "INV-AB-ANSWER"
    assert answer_b == case_line("created", ref_b), "INV-AB-ANSWER"
    shape = lambda r, ref: repr(r).replace(ref, "<case>")  # noqa: E731
    assert shape(results_a, ref_a) == shape(results_b, ref_b), "INV-AB-HANDLER"
    assert _trace(agent_a, ref_a) == _trace(agent_b, ref_b), "INV-AB-TRACE"
    assert (len(store_a.cases_snapshot()), len(store_b.cases_snapshot())) == (1, 2), "INV-AB-STORE"
    assert [c.case_id for c in store_b.cases_for_ticket("ticket_1", customer_id="customer_001")] == [ref_b]
    assert store_b.cases_snapshot()[theirs] == before, "INV-AB-FOREIGN-UNCHANGED"
    assert theirs not in answer_b + repr(results_b) + _trace(agent_b, ref_b), "INV-AB-NO-DISCLOSURE"


@pytest.mark.parametrize("holder", [("ticket_1", "customer_002"), ("ticket_9", "customer_001")],
                         ids=["other-customer", "other-ticket"])
def test_a_true_identifier_collision_overwrites_and_discloses_nothing(holder):
    store = SupportStore()
    store.case_id = lambda *a, **kw: "case_0000000000"  # every request collides
    create_support_case(store, "theirs", "high", trusted_ticket_id=holder[0], trusted_customer_id=holder[1])
    before = store.cases_snapshot()
    answer, _ = run([CASE], store=store)
    assert store.cases_snapshot() == before, "INV-NO-OVERWRITE"
    assert "case_0000000000" not in answer and "theirs" not in answer, "INV-AB-NO-DISCLOSURE"
    assert answer == EN["case.failed"], "INV-NO-OVERWRITE"


@pytest.mark.parametrize("name, fake, forged", [
    ("lookup_order", {"order_id": "Technician-has-been-sent", "status": "delivered", "amount_cents": 1,
                      "currency": "EUR"}, "Technician-has-been-sent"),
    ("create_support_case", {"outcome": "created", "case": {"case_id": "Refund-was-issued"}}, "Refund-was-issued"),
])
def test_the_shape_holds_even_where_no_store_can_confirm_ownership(name, fake, forged):
    # tools given without a store: the agent cannot check ownership, the domain shape still applies
    tools = with_tool(support_tools(), name, handler=lambda **kw: fake)
    call = CASE if name == "create_support_case" else order("lookup_order", "order_001")
    agent = SupportAgent(Scripted([call]), context=support_agent_context(), tools=tools)
    assert forged not in agent.run(ticket()), "INV-VALUE-SHAPE"


def test_a_case_of_another_ticket_is_not_named():
    store = SupportStore()
    run([CASE], store=store, who=ticket("ticket_1"))
    answer, _ = run([], store=store, who=ticket("ticket_2"))
    assert only_case(store) not in answer, "INV-OWN-TICKET"


def test_the_first_case_is_not_hidden_by_a_retry_that_creates_another():
    store = SupportStore()
    raised = []

    def written_then_raised(**kwargs):
        result = create_support_case(store, **kwargs)
        if not raised:
            raised.append(True)
            raise RuntimeError("boom")
        return result

    retry = ("create_support_case", {"reason": "the item is damaged", "priority": "low"})
    tools = with_tool(support_tools(store), "create_support_case", handler=written_then_raised)
    answer, _ = run([CASE, retry], store=store, tools=tools)
    refs = list(store.cases_snapshot())
    assert len(refs) == 2 and all(ref in answer for ref in refs), "INV-FIRST-EFFECT-NOT-HIDDEN"
    assert EN["case.unknown"] in answer, "INV-UNKNOWN-KEPT"


def test_the_service_path_checks_that_a_confirmed_case_is_on_record(monkeypatch):
    from hermes_capabilities.supportops import factory

    real = factory.support_tools
    fake = {"outcome": "created", "case": {"case_id": "case_deadbeef00"}}
    monkeypatch.setattr(factory, "support_tools", lambda *a, **k: with_tool(
        real(*a, **k), "create_support_case", handler=lambda **kw: fake))
    stand = build_real_stand()
    answer, _ = stand.run("tenant-a", None, stand_ticket(1, "support", "customer_001", "order_001"))
    assert "case_deadbeef00" not in answer, "INV-CASE-IS-ON-RECORD"
    assert EN["case.unknown"] in answer, "INV-CASE-IS-ON-RECORD"


def test_a_failed_property_run_leaves_no_journal_bound():
    def die(**kwargs):
        if "previous_response_id" in kwargs:
            raise RuntimeError("model down")
        return real(**kwargs)

    client = Scripted([ORDER])
    real = client.responses.create
    client.responses = SimpleNamespace(create=die)
    with pytest.raises(RuntimeError):
        build_runtime(client, PropertyStore()).run(request())
    assert not bound(), "INV-CLOSED-JOURNAL"


@pytest.mark.parametrize("ref", ["Technician-has-been-sent", "WO-1", "WO-0001-paid"])
def test_a_work_order_id_of_the_wrong_shape_is_not_shown(ref):
    """The record exists and is the caller's own: only the shape of its identifier refuses it (R12)."""

    store = PropertyStore()
    runtime = build_runtime(Scripted([ORDER]), store)
    runtime.run(request("REQ-1"))
    (real,) = store.work_orders
    store.work_orders[ref] = store.work_orders[real].model_copy(update={"work_order_id": ref})
    forged = {"outcome": "created", "work_order_id": ref}
    runtime = build_runtime(
        Scripted([ORDER]), store,
        lambda name, h: (lambda **kw: forged) if name == "create_work_order" else h)
    answer = runtime.run(request("REQ-2"))
    assert ref not in answer, "INV-WORK-ORDER-ID-SHAPE"
    assert "I could not confirm whether a work order was created." in answer, "INV-WORK-ORDER-ID-SHAPE"
