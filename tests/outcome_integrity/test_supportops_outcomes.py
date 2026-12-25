"""SupportOps: model text that claims an unconfirmed action is withheld (bounded heuristic, ADR-014)."""

from __future__ import annotations

import pytest

from hermes_capabilities.supportops.agent import SupportAgent
from hermes_capabilities.supportops.authorization import ExecutionContext, support_agent_context
from hermes_capabilities.supportops.capability import (
    CASE_FAILED_STATEMENT,
    CASE_UNCONFIRMED_STATEMENT,
    CASE_UNKNOWN_STATEMENT,
)
from hermes_capabilities.supportops.tools import support_tools, with_tool
from hermes_demo.assembly import DEMO_A, build_composer, demo_configs
from hermes_service.execution.executor import MinimalRunExecutor
from hermes_tenancy.contracts import RunClaim, TicketInput
from hermes_tenancy.memory import InMemoryTenantConfigRepository
from supportops_agent.models import SupportTicket

from .scripted import Scripted
from .test_property_outcomes import Store

CASE = ("create_support_case", {"reason": "damaged item", "priority": "low"})

CASE_CLAIMS = (
    "I've opened a support case for you.",
    "A ticket has been created.",
    "Your request has been escalated.",
    "I have forwarded your complaint.",
    "Ваша заявка зарегистрирована.",
    "Я создал обращение.",
)
NEVER_CLAIMS = (
    "Our team has been notified.",
    "I have contacted the warehouse manager.",
    "A courier is on the way.",
    "Someone will call you back.",
    "Your refund has been issued.",
    "I cancelled your order.",
    "Мы уведомили менеджера.",
    "Возврат оформлен.",
)
HARMLESS = (
    "Your order_001 was delivered.",
    "Your order is on its way.",
    "Would you like me to open a support case?",
    "I could not find that order.",
    "Ваш заказ доставлен.",
)


def ticket(tid="ticket_1"):
    return SupportTicket(ticket_id=tid, customer_id="customer_001", message="My item is damaged")


def agent(calls, reply, *, tools=None, context=None):
    return SupportAgent(Scripted(calls, reply), context=context or support_agent_context(), tools=tools)


@pytest.mark.parametrize("claim", CASE_CLAIMS + NEVER_CLAIMS)
def test_claim_without_a_record_is_withheld(claim):
    a = agent([], claim)
    assert a.run(ticket()) == CASE_UNCONFIRMED_STATEMENT
    assert a.store.cases_snapshot() == {}


@pytest.mark.parametrize("claim", CASE_CLAIMS)
def test_claim_backed_by_a_record_passes(claim):
    a = agent([CASE], claim)
    assert a.run(ticket()) == claim and len(a.store.cases_snapshot()) == 1


@pytest.mark.parametrize("claim", NEVER_CLAIMS)
def test_a_case_does_not_prove_that_anyone_was_notified(claim):
    a = agent([CASE], claim)
    answer = a.run(ticket())
    (case_id,) = a.store.cases_snapshot()
    assert answer == f"Support case {case_id} is recorded for this ticket. No person is confirmed as notified."


@pytest.mark.parametrize("reply", HARMLESS)
def test_ordinary_text_is_untouched(reply):
    assert agent([], reply).run(ticket()) == reply


def test_blocked_case_tool_and_a_model_claiming_success():
    a = agent([CASE], "I've opened a support case for you.",
              context=ExecutionContext(agent_id="x", allowed_tools=frozenset({"lookup_order"})))
    assert a.run(ticket()) == CASE_UNCONFIRMED_STATEMENT and a.store.cases_snapshot() == {}


def test_handler_error_is_unconfirmed_even_if_the_model_says_nothing_about_it():
    def boom(reason, priority, **trusted):
        raise TimeoutError("synthetic")

    a = agent([CASE], "Sorry about the damage.", tools=with_tool(support_tools(), "create_support_case", handler=boom))
    assert a.run(ticket()) == f"Sorry about the damage.\n\n{CASE_UNKNOWN_STATEMENT}"


def test_handler_refusal_is_reported_as_failure():
    def refuse(reason, priority, **trusted):
        return {"outcome": "ticket_context_required"}

    a = agent([CASE], "Sorry.", tools=with_tool(support_tools(), "create_support_case", handler=refuse))
    assert a.run(ticket()) == f"Sorry.\n\n{CASE_FAILED_STATEMENT}"


def test_a_record_of_one_ticket_does_not_back_a_claim_on_another():
    a = agent([CASE], "A ticket has been created.")
    a.run(ticket("ticket_1"))
    a.client = Scripted([], "A ticket has been created.")
    assert a.run(ticket("ticket_2")) == CASE_UNCONFIRMED_STATEMENT


@pytest.mark.parametrize("calls,expected", [([], CASE_UNCONFIRMED_STATEMENT), ([CASE], "I've opened a case.")])
def test_worker_path(calls, expected):
    configs = InMemoryTenantConfigRepository()
    for config in demo_configs():
        configs.publish(config)
    store = Store(TicketInput(ticket_id="tkt_" + "3" * 32, customer_id="customer_001", message="damaged", order_id=None))
    store.claim = RunClaim(run_id=store.claim.run_id, tenant_id=DEMO_A, attempt=1, lease_owner="w1",
                           ticket=store.claim.ticket, execution_profile="support")
    executor = MinimalRunExecutor(store, build_composer(configs), Scripted(calls, "I've opened a case."), lease_owner="w1")
    assert executor.execute_next() and store.answer == expected
