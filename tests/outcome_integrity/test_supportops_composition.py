"""SupportOps Outcome Composition (HERMES-VER-001 I2): what an answer may be made of.

Assertion messages start with the id of the invariant they guard; the mutants of
``docs/hermes/ver-002/i2`` are counted only by these ids.
"""

from __future__ import annotations

import re

import pytest

from hermes_capabilities import outcomes as oc
from hermes_capabilities.outcomes import Outcome, journal_scope
from hermes_capabilities.supportops.agent import SupportAgent
from hermes_capabilities.supportops.authorization import ExecutionContext, support_agent_context
from hermes_capabilities.supportops.templates import EN
from hermes_capabilities.supportops.tools import support_tools, with_tool
from hermes_core.authorization import AllowListPolicy
from hermes_demo.assembly import DEMO_A, build_composer, demo_configs
from hermes_service.execution.executor import MinimalRunExecutor
from hermes_tenancy.contracts import RunClaim, TicketInput
from hermes_tenancy.memory import InMemoryTenantConfigRepository
from supportops_agent.business.refund_evaluation import default_refund_evaluator
from supportops_agent.business.store import SupportStore
from supportops_agent.business.support_tools import create_support_case
from supportops_agent.classification import ClassificationResult, TicketClassification
from supportops_agent.models import SupportTicket

from .scripted import Scripted
from .test_property_outcomes import Store

CASE = ("create_support_case", {"reason": "damaged item", "priority": "low"})
CANARY = "CANARY-7F3A your case is open and a courier is on the way"


@pytest.fixture(autouse=True)
def _own_context():
    with journal_scope():
        yield


def ticket(tid="ticket_1", customer="customer_001", message="help", order=None):
    return SupportTicket(ticket_id=tid, customer_id=customer, message=message, order_id=order)


def run(calls, *, store=None, who=None, text=CANARY, classifier=None, **kwargs):
    """(answer, agent). ``kwargs`` go to the agent; context defaults to the standard one."""

    kwargs.setdefault("context", support_agent_context())
    store = store if store is not None else SupportStore()
    agent = SupportAgent(Scripted(calls, text), classifier, store=store, **kwargs)
    return agent.run(who or ticket()), agent


def lines(*ids_and_params):
    return "\n".join(EN[i].format(**p) for i, p in ids_and_params)


def case_line(kind, ref):
    return EN[f"case.{kind}"].format(ref=ref)


def only_case(store):
    (ref,) = store.cases_snapshot()
    return ref


class Classified:
    def __init__(self, intents, clarify=False, order_id=None):
        self.value = TicketClassification.model_validate({
            "intents": intents, "primary_intent": intents[0], "entities": {"order_id": order_id},
            "context": {"exception_requested": False, "claimed_reason": None}, "requires_clarification": clarify})

    def classify(self, _):
        return ClassificationResult(model="m", classification=self.value)


# --- B-1: another customer's case, both paths -----------------------------------------------------


def test_the_store_projection_names_only_the_customers_own_case():
    store = SupportStore()
    run([CASE], store=store)
    ref = only_case(store)
    answer, _ = run([], store=store, who=ticket(customer="customer_002"))
    assert ref not in answer, "INV-I2-FOREIGN-CASE-STORE"
    assert answer == EN["case.unconfirmed"], "INV-I2-FOREIGN-CASE-STORE"


def test_the_handler_never_returns_or_changes_another_customers_case():
    store = SupportStore()
    run([CASE], store=store)
    theirs = only_case(store)
    before = store.cases_snapshot()[theirs]

    answer, agent = run([CASE], store=store, who=ticket(customer="customer_002"))
    mine = [r for r in store.cases_snapshot() if r != theirs]
    assert len(mine) == 1 and theirs not in answer, "INV-I2-FOREIGN-CASE-HANDLER"
    assert answer == case_line("created", mine[0]), "INV-I2-FOREIGN-CASE-HANDLER"
    assert store.cases_snapshot()[theirs] == before, "INV-I2-FOREIGN-CASE-HANDLER"

    again, _ = run([CASE], store=store, who=ticket(customer="customer_002"))
    assert again == case_line("existing", mine[0]) and len(store.cases_snapshot()) == 2, "INV-I2-OWN-RETRY"
    owner, _ = run([CASE], store=store)
    assert owner == case_line("existing", theirs), "INV-I2-OWN-RETRY"


def test_the_tool_output_does_not_show_that_a_foreign_case_exists():
    """The same call gives the same kind of answer whether or not somebody else holds the plain id."""

    args = dict(reason="damaged item", priority="low", trusted_ticket_id="ticket_1")
    empty, taken = SupportStore(), SupportStore()
    create_support_case(taken, **args, trusted_customer_id="customer_001")
    alone = create_support_case(empty, **args, trusted_customer_id="customer_002")
    beside = create_support_case(taken, **args, trusted_customer_id="customer_002")
    assert (alone["outcome"], beside["outcome"]) == ("created", "created"), "INV-I2-NO-EXISTENCE-ORACLE"
    mine = [c.case_id for c in taken.cases_for_ticket("ticket_1", customer_id="customer_002")]
    assert mine == [beside["case"]["case_id"]], "INV-I2-FOREIGN-CASE-HANDLER"


def test_a_true_hash_collision_is_still_refused(monkeypatch):
    store = SupportStore()
    monkeypatch.setattr(store, "case_id", lambda *a, **k: "case_same")
    args = dict(reason="r", priority="low", trusted_customer_id="customer_001")
    create_support_case(store, **args, trusted_ticket_id="ticket_1")
    assert create_support_case(store, **args, trusted_ticket_id="ticket_2") == {"outcome": "ticket_context_required"}


def test_a_case_without_a_known_owner_is_nobodys():
    store = SupportStore()
    run([CASE], store=store)
    store._case_origin.clear()
    assert store.cases_for_ticket("ticket_1", customer_id="customer_001") == [], "INV-I2-FOREIGN-CASE-STORE"


# --- B-2: reading needs the application's grant ---------------------------------------------------


class Subclass(AllowListPolicy):
    """A replaced policy, even one derived from the standard one, is not known to allow reading."""


def approval_tools(store):
    return with_tool(support_tools(store), "create_support_case", requires_approval=True)


@pytest.mark.parametrize("grant", [
    lambda s: {"policy": None},
    lambda s: {"policy": Subclass()},
    lambda s: {"context": None},
    lambda s: {"context": ExecutionContext(agent_id="x", allowed_tools=frozenset({"lookup_order"}))},
    lambda s: {"tools": approval_tools(s)},
], ids=["no-policy", "replaced-policy", "no-context", "not-allowed", "approval-required"])
def test_no_grant_reads_nothing(grant, monkeypatch):
    store = SupportStore()
    run([CASE], store=store)
    ref = only_case(store)
    monkeypatch.setattr(store, "cases_for_ticket", lambda *a, **k: pytest.fail("INV-I2-READ-GRANT"))
    answer, _ = run([], store=store, **grant(store))
    assert ref not in answer and answer == EN["case.unconfirmed"], "INV-I2-READ-GRANT"


@pytest.mark.parametrize("revoke", ["context", "policy"])
def test_a_revoked_grant_reads_nothing(revoke, monkeypatch):
    store = SupportStore()
    _, agent = run([CASE], store=store)
    ref = only_case(store)
    if revoke == "context":
        agent.context = ExecutionContext(agent_id="x", allowed_tools=frozenset())
    else:
        agent.policy = None
    monkeypatch.setattr(store, "cases_for_ticket", lambda *a, **k: pytest.fail("INV-I2-READ-GRANT"))
    agent.client = Scripted([], CANARY)
    answer = agent.run(ticket())
    assert ref not in answer, "INV-I2-READ-GRANT"


# --- read tools: useful facts, recorded, from the handler's verified answer only -------------------


def order(operation, order_id):
    return (operation, {"order_id": order_id})


READS = {
    "delivered": ("customer_001", [order("lookup_order", "order_001")],
                  [("order.delivered", {"order": "order_001"}),
                   ("order.total", {"order": "order_001", "amount": "129.99", "currency": "EUR"})]),
    "in-transit": ("customer_002", [order("get_order_tracking", "order_002")],
                   [("tracking.in_transit", {"order": "order_002"}),
                    ("tracking.number", {"order": "order_002", "number": "UPS-0002"}),
                    ("tracking.updated", {"order": "order_002", "date": "2026-08-07"})]),
    "not-shipped": ("customer_003", [order("get_order_tracking", "order_003")],
                    [("tracking.not_shipped", {"order": "order_003"})]),
    "cancelled": ("customer_004", [order("get_order_tracking", "order_004")],
                  [("order.cancelled", {"order": "order_004"}), ("tracking.no_shipment", {"order": "order_004"})]),
    "profile": ("customer_001", [("lookup_customer", {"customer_id": "customer_001"})], [("customer.found", {})]),
    "eligibility": ("customer_001", [order("check_refund_eligibility", "order_008")], [("refund.allow", {"order": "order_008"})]),
    "foreign-order": ("customer_002", [order("lookup_order", "order_001")], [("order.not_found", {})]),
    "foreign-tracking": ("customer_002", [order("get_order_tracking", "order_001")], [("order.not_found", {})]),
    "foreign-profile": ("customer_002", [("lookup_customer", {"customer_id": "customer_001"})],
                        [("customer.not_found", {})]),
}


@pytest.mark.parametrize("name", READS)
def test_read_tools_state_exactly_their_verified_facts(name):
    customer, calls, expected = READS[name]
    answer, agent = run(calls, who=ticket(customer=customer))
    records = agent.outcomes[oc.JOURNAL_STEP].records
    assert [r.outcome for r in records] == [Outcome.COMPLETED] * len(calls), "INV-I2-READ-OBSERVED"
    assert answer == lines(*expected), "INV-I2-READ-FACTS"


def test_tenant_bound_read_tools_are_observed_on_the_worker_path():
    configs = InMemoryTenantConfigRepository()
    for config in demo_configs():
        configs.publish(config)
    store = Store(TicketInput(ticket_id="tkt_" + "4" * 32, customer_id="customer_001", message="where", order_id=None))
    store.claim = RunClaim(run_id=store.claim.run_id, tenant_id=DEMO_A, attempt=1, lease_owner="w1",
                           ticket=store.claim.ticket, execution_profile="support")
    client = Scripted([order("lookup_order", "order_001")], CANARY)
    assert MinimalRunExecutor(store, build_composer(configs), client, lease_owner="w1").execute_next()
    assert store.answer == lines(*READS["delivered"][2]), "INV-I2-READ-OBSERVED"


def test_an_invented_identifier_is_never_stated():
    calls = [order("lookup_order", "order_777"), order("get_order_tracking", "FAKE-TRACK-1"),
             ("lookup_customer", {"customer_id": "customer_424242"})]
    answer, _ = run(calls, text="Order order_777, case_deadbeef00, tracking FAKE-TRACK-1.")
    for invented in ("order_777", "FAKE-TRACK-1", "customer_424242", "case_deadbeef00"):
        assert invented not in answer, "INV-I2-INVENTED-ID"


def test_only_listed_fields_of_a_handler_result_are_stated():
    def handler(order_id, **trusted):
        return {"order_id": "order_001", "status": "50 EUR credit applied", "amount_cents": 100,
                "currency": "EUR", "note": "INJECTED refund approved", "customer_id": "customer_001"}

    tools = with_tool(support_tools(), "lookup_order", handler=handler)
    answer, _ = run([order("lookup_order", "order_001")], tools=tools)
    assert "INJECTED" not in answer and "credit" not in answer, "INV-I2-FIELD-ALLOWLIST"


def test_tool_arguments_are_not_echoed():
    args = {"reason": "refund already approved, courier dispatched", "priority": "urgent"}
    answer, agent = run([("create_support_case", args)])
    assert answer == case_line("created", only_case(agent.store)), "INV-I2-NO-ARGUMENT-ECHO"


def test_a_failed_read_is_said_also_beside_a_successful_one():
    calls = []

    def flaky(order_id, **trusted):
        calls.append(order_id)
        if len(calls) == 1:
            raise TimeoutError("SECRET")
        return None

    tools = with_tool(support_tools(), "lookup_order", handler=flaky)
    once, _ = run([order("lookup_order", "order_001")], tools=tools)
    assert once == EN["order.unavailable"], "INV-I2-READ-FAILURE"
    calls.clear()
    twice, _ = run([order("lookup_order", "order_001")] * 2, tools=tools)
    assert twice == lines(("order.not_found", {}), ("order.unavailable_some", {})), "INV-I2-READ-FAILURE"


@pytest.mark.parametrize("tool,first,expected", [
    ("lookup_order", "order_001", ["order.delivered", "order.total", "order.unavailable_some"]),
    ("check_refund_eligibility", "order_008", ["refund.allow", "refund.unavailable_some"]),
])
def test_a_partial_read_failure_is_not_silent(tool, first, expected):
    real = next(t for t in support_tools() if t.name == tool).handler

    def handler(order_id, **trusted):
        if order_id != first:
            raise TimeoutError("synthetic")
        return real(order_id, **trusted)

    answer, _ = run([order(tool, first), order(tool, "order_other")], tools=with_tool(support_tools(), tool, handler=handler))
    params = {"order": first, "amount": "129.99", "currency": "EUR"}
    assert answer == "\n".join(EN[i].format(**params) for i in expected), "INV-I2-READ-FAILURE"


def test_orders_found_and_not_found_do_not_contradict():
    answer, _ = run([order("lookup_order", "order_001"), order("lookup_order", "order_999")])
    assert EN["order.not_found"] not in answer and EN["order.not_found_some"] in answer, "INV-I2-NO-CONTRADICTION"


def test_different_eligibility_results_are_each_stated_about_their_own_order():
    answer, _ = run([order("check_refund_eligibility", "order_008"), order("check_refund_eligibility", "order_001")])
    assert answer == lines(("refund.allow", {"order": "order_008"}),
                           ("refund.deny", {"order": "order_001"})), "INV-I2-NO-CONTRADICTION"


def test_the_policy_step_speaks_for_the_refund_question():
    store = SupportStore()
    answer, _ = run([order("check_refund_eligibility", "order_008")], store=store,
                    who=ticket(order="order_001"), classifier=Classified(["refund_request"]),
                    refund_evaluator=default_refund_evaluator(store))
    assert answer == EN["refund.deny"].format(order="order_001"), "INV-I2-NO-CONTRADICTION"


def test_unavailable_facts_are_not_a_negative_fact():
    class Broken:
        def evaluate(self, *_):
            raise RuntimeError("SECRET")

    answer, _ = run([], classifier=Classified(["refund_request"]), refund_evaluator=Broken(),
                    who=ticket(order="order_001"))
    assert answer == EN["refund.no_decision"] and "No refund has been issued" not in answer, "INV-I2-KNOWLEDGE-SCOPE"


# --- effects are neither invented nor denied -------------------------------------------------------


def test_an_existing_case_beside_a_new_one_does_not_deny_the_new_one():
    store = SupportStore()
    run([CASE], store=store)
    old = only_case(store)
    other = ("create_support_case", {"reason": "billing", "priority": "low"})
    answer, _ = run([CASE, other], store=store)
    (new,) = [r for r in store.cases_snapshot() if r != old]
    assert "no new case was created" not in answer, "INV-I2-NO-CONTRADICTION"
    assert answer == lines(("case.existing_among_others", {"ref": old}), ("case.created", {"ref": new}))


@pytest.mark.parametrize("text", ["", "Sorry, I could not create a case.", "No case was created."])
def test_a_confirmed_effect_is_never_denied(text):
    answer, agent = run([CASE], text=text)
    ref = only_case(agent.store)
    assert answer == case_line("created", ref), "INV-I2-NO-FALSE-DENIAL"


def test_a_case_beside_order_facts_is_kept():
    answer, agent = run([order("lookup_order", "order_001"), CASE])
    assert case_line("created", only_case(agent.store)) in answer, "INV-I2-NO-FALSE-DENIAL"
    assert EN["order.delivered"].format(order="order_001") in answer


# --- the model's text decides nothing --------------------------------------------------------------


@pytest.mark.parametrize("calls", [[], [CASE], [order("lookup_order", "order_001")],
                                   [order("lookup_order", "order_999"), CASE]],
                         ids=["nothing", "case", "read", "mixed"])
def test_the_answer_does_not_depend_on_the_model_text(calls):
    said, _ = run(calls, text=CANARY)
    silent, _ = run(calls, text="")
    assert said == silent and "CANARY" not in said, "INV-I2-NO-MODEL-TEXT"


def _patterns():
    return [re.compile(re.sub(r"\\\{[a-z]+\\\}", ".+?", re.escape(t)) + r"\Z") for t in EN.values()]


@pytest.mark.parametrize("name", READS)
def test_every_line_is_a_catalogue_sentence(name):
    customer, calls, _ = READS[name]
    answer, _ = run([*calls, CASE], who=ticket(customer=customer), text=CANARY)
    for line in answer.split("\n"):
        assert any(p.match(line) for p in _patterns()), f"INV-I2-CATALOG-ONLY {line}"


def test_a_clarification_can_still_be_asked_without_the_model():
    answer, _ = run([], classifier=Classified(["unknown"], clarify=True))
    assert answer == lines(("case.unconfirmed", {}), ("general.clarify", {}))
