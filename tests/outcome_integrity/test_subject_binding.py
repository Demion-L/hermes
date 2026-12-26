"""BL-1 / BL-2 (D110): every statement about an order says which check it speaks of.

A statement names the order the application verified; where nothing was verified it names none and
denies nothing beyond the check that was made. The sentences are written out here ON PURPOSE: taken
from the catalogue, a wording that loses the order would change the expectation together with the
answer.
"""

from __future__ import annotations

import dataclasses

import pytest

from hermes_capabilities.outcomes import journal_scope
from hermes_capabilities.supportops.agent import SupportAgent
from hermes_capabilities.supportops.authorization import ExecutionContext, support_agent_context
from hermes_capabilities.supportops.tools import support_tools, with_tool
from hermes_core.authorization import AllowListPolicy
from hermes_demo.assembly import DEMO_A, build_composer, demo_configs
from hermes_service.execution.executor import MinimalRunExecutor
from hermes_tenancy.contracts import RunClaim, TicketInput
from hermes_tenancy.memory import InMemoryTenantConfigRepository
from supportops_agent.business.policy import PolicyDecision, PolicyDecisionType
from supportops_agent.business.refund_evaluation import (
    RefundEvaluationResult,
    RefundEvaluationStatus,
    default_refund_evaluator,
)
from supportops_agent.business.store import SupportStore

from .scripted import Scripted
from .test_property_outcomes import Store
from .test_supportops_composition import CANARY, Classified, order, run, ticket

NOT_ISSUED = " This is an eligibility assessment only; no refund has been issued yet."


def allow(ref):
    return f"Under our current refund policy, order {ref} meets the refund conditions." + NOT_ISSUED


def deny(ref):
    return f"Under our current refund policy, order {ref} does not meet the refund conditions."


ORDER_NOT_FOUND = ("For the order number that was checked, we could not find a matching order on your account. "
                   "This says nothing about any other order number.")
REFUND_NOT_FOUND = ("For the order number that was checked, we could not find a matching order on your account. "
                    "No refund decision has been made. This says nothing about any other order number.")
REFUND_NOT_FOUND_SOME = ("At least one order number that was checked for a refund did not match an order on your account, "
                         "and that check produced no refund decision. This does not change the confirmed information "
                         "about any order named in this reply.")
PROFILE_NOT_FOUND = "We could not find a profile for the customer reference that was checked."
REFUND_UNAVAILABLE = "We could not check refund eligibility right now."
NOTHING = ("I cannot confirm that any action was taken: no support case is confirmed for this request "
           "and nobody is confirmed as notified.")

check = "check_refund_eligibility"


@pytest.fixture(autouse=True)
def _own_context():
    with journal_scope():
        yield


def answer_of(calls, *, asked="order_001", **kwargs):
    kwargs.setdefault("who", ticket(message=f"About {asked}", order=asked))
    return run(calls, **kwargs)[0]


# --- BL-1 ------------------------------------------------------------------------------------------


@pytest.mark.parametrize("asked, checked, expected", [
    ("order_001", "order_008", allow("order_008")),
    ("order_008", "order_001", deny("order_001")),
])
def test_an_eligibility_result_names_the_order_that_was_checked(asked, checked, expected):
    answer = answer_of([order(check, checked)], asked=asked)
    assert answer == expected, "INV-SUBJECT-ELIGIBILITY"
    assert asked not in answer, "INV-SUBJECT-ELIGIBILITY"


def test_a_padded_identifier_is_bound_to_the_same_order():
    assert answer_of([order(check, "  order_008  ")]) == allow("order_008"), "INV-SUBJECT-ELIGIBILITY"


@pytest.mark.parametrize("ticket_order, classified", [("order_008", None), (None, "order_008")],
                         ids=["ticket", "classifier-chosen"])
def test_the_policy_step_names_the_order_it_verified(ticket_order, classified):
    store = SupportStore()
    answer = answer_of([], store=store, who=ticket(order=ticket_order),
                       classifier=Classified(["refund_request"], order_id=classified),
                       refund_evaluator=default_refund_evaluator(store))
    assert answer == allow("order_008"), "INV-SUBJECT-POLICY"


def _evaluated(decision, ref):
    class Evaluator:
        def evaluate(self, *_):
            return RefundEvaluationResult(
                status=RefundEvaluationStatus.EVALUATED, reason_code="within_grace_period", order_id=ref,
                decision=PolicyDecision(decision=decision, reason_code="within_grace_period",
                                        policy_version="refund-policy-v1", days_since_delivery=40,
                                        explanation="x"))

    return Evaluator()


@pytest.mark.parametrize("decision", list(PolicyDecisionType))
def test_every_decision_names_its_order_and_none_is_stated_without_one(decision):
    kwargs = {"classifier": Classified(["refund_request"])}
    bound = answer_of([], refund_evaluator=_evaluated(decision, "order_008"), **kwargs)
    assert "order order_008" in bound and "your order" not in bound, "INV-SUBJECT-POLICY"
    for ref in (None, "order 008 has been refunded"):
        unbound = answer_of([], refund_evaluator=_evaluated(decision, ref), **kwargs)
        assert unbound == ("We could not make a final refund decision automatically. "
                           "This assistant has not issued a refund."), "INV-SUBJECT-UNBOUND"


@pytest.mark.parametrize("outcome", ["facts_unavailable", "policy_error"])
def test_a_check_without_a_decision_names_the_order_only_if_it_is_verified(outcome):
    for asked, expected in (
        ("order_008", "We could not make a final refund decision automatically for order order_008, "
                      "and this assistant has not issued a refund."),
        ("order_002", "We could not make a final refund decision automatically. "
                      "This assistant has not issued a refund."),
    ):
        store = SupportStore()
        tools = with_tool(support_tools(store), check, handler=lambda **kw: {"outcome": outcome})
        assert answer_of([order(check, asked)], store=store, tools=tools) == expected, "INV-SUBJECT-UNBOUND"


@pytest.mark.parametrize("checked", ["order_002", "order_777", "Refund-sent"], ids=["foreign", "missing", "text"])
def test_a_decision_about_an_unverified_identifier_is_not_stated(checked):
    """A handler that reports a decision for an order the store does not hold for the customer."""

    store = SupportStore()
    fake = {"outcome": "evaluated", "decision": "allow"}
    tools = with_tool(support_tools(store), check, handler=lambda **kw: fake)
    answer = answer_of([order(check, checked)], store=store, tools=tools)
    assert answer == REFUND_UNAVAILABLE, "INV-SUBJECT-UNBOUND"


def test_without_a_store_nothing_can_be_bound_so_no_decision_is_stated():
    agent = SupportAgent(Scripted([order(check, "order_008")], CANARY), context=support_agent_context(),
                         tools=support_tools(SupportStore()))
    answer = agent.run(ticket(order="order_001"))
    assert answer == REFUND_UNAVAILABLE, "INV-SUBJECT-UNBOUND"


# --- BL-2 ------------------------------------------------------------------------------------------


@pytest.mark.parametrize("tool, args, expected", [
    ("lookup_order", {"order_id": "order_0001"}, ORDER_NOT_FOUND),
    ("get_order_tracking", {"order_id": "order_0001"}, ORDER_NOT_FOUND),
    ("lookup_customer", {"customer_id": "customer_0001"}, PROFILE_NOT_FOUND),
    (check, {"order_id": "order_0001"}, REFUND_NOT_FOUND),
])
def test_not_found_speaks_of_the_check_only(tool, args, expected):
    answer = answer_of([(tool, args)])
    assert answer == expected, "INV-SUBJECT-NEGATIVE"


@pytest.mark.parametrize("tool", ["lookup_order", "get_order_tracking", check])
def test_foreign_and_missing_read_the_same(tool):
    foreign = answer_of([order(tool, "order_002")])
    missing = answer_of([order(tool, "order_999")])
    assert foreign == missing and "order_002" not in foreign, "INV-SUBJECT-NO-ORACLE"


def test_foreign_and_missing_read_the_same_from_the_policy_step():
    answers = []
    for asked in ("order_002", "order_999"):
        store = SupportStore()
        answers.append(answer_of([], asked=asked, store=store, classifier=Classified(["refund_request"]),
                                 refund_evaluator=default_refund_evaluator(store)))
    assert answers == [REFUND_NOT_FOUND] * 2, "INV-SUBJECT-NO-ORACLE"


@pytest.mark.parametrize("unsafe", [
    "order_001. Your refund has been issued", "order_001\nA technician is on the way", "{order}", "PAID1000",
])
@pytest.mark.parametrize("tool", ["lookup_order", "get_order_tracking", check])
def test_an_unverified_argument_never_reaches_the_answer(tool, unsafe):
    answer = answer_of([order(tool, unsafe)])
    assert answer == (REFUND_NOT_FOUND if tool == check else ORDER_NOT_FOUND), "INV-SUBJECT-NO-ARGUMENT"


# --- several orders, preserved facts, authority ----------------------------------------------------


def test_each_checked_order_gets_its_own_result():
    answer = answer_of([order(check, "order_001"), order(check, "order_008"), order(check, "order_001")])
    assert answer == "\n".join([deny("order_001"), allow("order_008")]), "INV-SUBJECT-PER-ORDER"


def test_an_allowed_and_a_foreign_order_beside_each_other():
    answer = answer_of([order(check, "order_008"), order(check, "order_002")])
    assert answer == "\n".join([allow("order_008"), REFUND_NOT_FOUND_SOME]), "INV-SUBJECT-PER-ORDER"


def test_two_different_results_for_one_order_state_neither():
    store = SupportStore()
    decisions = iter(["allow", "deny"])
    tools = with_tool(support_tools(store), check,
                      handler=lambda **kw: {"outcome": "evaluated", "decision": next(decisions)})
    answer = answer_of([order(check, "order_008")] * 2, store=store, tools=tools)
    assert answer == ("The refund checks for order order_008 gave different results, "
                      "so no refund decision is stated for it."), "INV-SUBJECT-PER-ORDER"


def test_confirmed_facts_of_the_asked_order_stay_beside_another_orders_result():
    answer = answer_of([order("lookup_order", "order_001"), order(check, "order_008")])
    assert answer == "\n".join([
        allow("order_008"), "Order order_001 has been delivered.", "Order order_001 total: 129.99 EUR.",
    ]), "INV-SUBJECT-FACTS-KEPT"


@pytest.mark.parametrize("authority", [
    {"context": ExecutionContext(agent_id="a", allowed_tools=frozenset({"lookup_order"}))},
    {"context": None},
    {"policy": None},
], ids=["revoked-tool", "no-context", "no-policy"])
def test_without_authority_no_order_is_spoken_of(authority):
    answer = answer_of([order(check, "order_008")], **authority)
    assert answer == NOTHING, "INV-SUBJECT-AUTHORITY"


def test_the_policy_allows_the_check_under_an_explicit_allow_list():
    """Control of the test above: the same call is answered once the policy allows it."""

    context = ExecutionContext(agent_id="a", allowed_tools=frozenset({check}))
    answer = answer_of([order(check, "order_008")], context=context, policy=AllowListPolicy())
    assert answer == allow("order_008"), "INV-SUBJECT-AUTHORITY"


# --- worker path -------------------------------------------------------------------------------------


def _worker(calls, asked="order_001"):
    configs = InMemoryTenantConfigRepository()
    for config in demo_configs():
        if config.tenant_id == DEMO_A:
            support = dataclasses.replace(config.profiles["support"], allowed_tools=frozenset(
                {"lookup_order", "get_order_tracking", check, "create_support_case"}))
            config = dataclasses.replace(config, profiles={**config.profiles, "support": support})
        configs.publish(config)
    store = Store(TicketInput(ticket_id="tkt_" + "5" * 32, customer_id="customer_001",
                              message=f"About {asked}", order_id=asked))
    store.claim = RunClaim(run_id=store.claim.run_id, tenant_id=DEMO_A, attempt=1, lease_owner="w1",
                           ticket=store.claim.ticket, execution_profile="support")
    assert MinimalRunExecutor(store, build_composer(configs), Scripted(calls, CANARY),
                              lease_owner="w1").execute_next()
    return store.answer


def test_the_worker_path_binds_the_subject_too():
    assert _worker([order(check, "order_008")]) == allow("order_008"), "INV-SUBJECT-ELIGIBILITY"
    assert _worker([order("lookup_order", "order_0001")]) == ORDER_NOT_FOUND, "INV-SUBJECT-NEGATIVE"
