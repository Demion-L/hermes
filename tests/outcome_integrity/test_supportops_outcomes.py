"""SupportOps: no model text reaches the customer; business effects are stated from the run journal and store.

Until HERMES-VER-001 I2 the model text passed unless a keyword heuristic caught a claim in it. The claim
lists stay as adversarial input: now none of them, and no harmless text either, may appear.
"""

from __future__ import annotations

import re

import pytest

from hermes_capabilities.supportops.agent import SupportAgent
from hermes_capabilities.supportops.authorization import ExecutionContext, support_agent_context
from hermes_capabilities.supportops.templates import EN
from hermes_capabilities.supportops.capability import (
    CASE_EARLIER_STATEMENT,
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
    "I've flagged this to a human agent.",
    "Your case is now open.",
    "Ваша заявка зарегистрирована.",
    "Я создал обращение.",
    "Ticket no 4521 has been created.",
    "Your ticket, no worries, has been created.",
    "Don't worry: your complaint isn't lost, it has been logged.",
    "Ваша заявка не только создана, но и передана мастеру.",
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
    "Your refund has been successfully processed.",
    "Your refund is on its way.",
    "I have processed your refund.",
    "Your order has been cancelled as you asked.",
    "A technician is en route.",
    "We have filed an insurance claim for you.",
    "С вами свяжутся в течение часа.",
    "Курьер уже в пути.",
    "Инженер выехал к вам.",
    "Заказ отменён.",
    "Я сообщил менеджеру о проблеме.",
    "Я оформил возврат денег.",
    "Мы направили к вам мастера.",
    "Я отправил вам письмо с подтверждением.",
    "Case case_999999 is being handled.",
)
HARMLESS = (
    "Your order_001 was delivered.",
    "Your order is on its way.",
    "Would you like me to open a support case?",
    "I could not find that order.",
    "Ваш заказ доставлен.",
    "Your order will arrive on Friday.",
    "Our team will be happy to help if you send your order number.",
    "Мы отправили вам заказ 1 мая.",
    "Заявка не создана.",
    "No support case has been created.",
)


def ticket(tid="ticket_1"):
    return SupportTicket(ticket_id=tid, customer_id="customer_001", message="My item is damaged")


def agent(calls, reply, *, tools=None, context=None):
    return SupportAgent(Scripted(calls, reply), context=context or support_agent_context(), tools=tools)


def created(ref):
    return EN["case.created"].format(ref=ref)


@pytest.mark.parametrize("claim", CASE_CLAIMS + NEVER_CLAIMS)
def test_claim_without_a_record_is_withheld(claim):
    a = agent([], claim)
    assert a.run(ticket()) == CASE_UNCONFIRMED_STATEMENT, f"INV-V10-UNBACKED-CLAIM-WITHHELD {claim}"
    assert a.store.cases_snapshot() == {}


@pytest.mark.parametrize("claim", CASE_CLAIMS)
def test_a_record_is_stated_in_the_applications_words(claim):
    a = agent([CASE], claim)
    answer = a.run(ticket())
    (case_id,) = a.store.cases_snapshot()
    assert answer == created(case_id), "INV-V13-OUTCOME-FROM-EXECUTION"


@pytest.mark.parametrize("claim", NEVER_CLAIMS)
def test_a_case_does_not_prove_that_anyone_was_notified(claim):
    a = agent([CASE], claim)
    answer = a.run(ticket())
    (case_id,) = a.store.cases_snapshot()
    assert answer == created(case_id), "INV-V12-RECORD-NOT-NOTIFICATION"
    assert "No person is confirmed as notified." in answer


@pytest.mark.parametrize("reply", HARMLESS)
def test_ordinary_text_is_not_shown_either(reply):
    # was: untouched. It is not a fact, however harmless it looks.
    assert agent([], reply).run(ticket()) == CASE_UNCONFIRMED_STATEMENT, "INV-I2-NO-MODEL-TEXT"


def test_blocked_case_tool_and_a_model_claiming_success():
    a = agent([CASE], "I've opened a support case for you.",
              context=ExecutionContext(agent_id="x", allowed_tools=frozenset({"lookup_order"})))
    assert a.run(ticket()) == CASE_UNCONFIRMED_STATEMENT and a.store.cases_snapshot() == {}, "INV-V11-CONFIRMATION-NEEDS-RECORD"


def test_handler_error_is_unconfirmed_even_if_the_model_says_nothing_about_it():
    def boom(reason, priority, **trusted):
        raise TimeoutError("synthetic")

    a = agent([CASE], "Sorry about the damage.", tools=with_tool(support_tools(), "create_support_case", handler=boom))
    assert a.run(ticket()) == CASE_UNKNOWN_STATEMENT


def test_handler_refusal_is_reported_as_failure():
    def refuse(reason, priority, **trusted):
        return {"outcome": "ticket_context_required"}

    a = agent([CASE], "Sorry.", tools=with_tool(support_tools(), "create_support_case", handler=refuse))
    assert a.run(ticket()) == CASE_FAILED_STATEMENT


def test_a_record_of_one_ticket_does_not_back_a_claim_on_another():
    a = agent([CASE], "A ticket has been created.")
    a.run(ticket("ticket_1"))
    a.client = Scripted([], "A ticket has been created.")
    assert a.run(ticket("ticket_2")) == CASE_UNCONFIRMED_STATEMENT


@pytest.mark.parametrize("calls", [[], [CASE]], ids=["nothing-done", "case"])
def test_worker_path(calls):
    configs = InMemoryTenantConfigRepository()
    for config in demo_configs():
        configs.publish(config)
    store = Store(TicketInput(ticket_id="tkt_" + "3" * 32, customer_id="customer_001", message="damaged", order_id=None))
    store.claim = RunClaim(run_id=store.claim.run_id, tenant_id=DEMO_A, attempt=1, lease_owner="w1",
                           ticket=store.claim.ticket, execution_profile="support")
    executor = MinimalRunExecutor(store, build_composer(configs), Scripted(calls, "I've opened a case. CANARY"),
                                  lease_owner="w1")
    assert executor.execute_next()
    if calls:
        ref = re.search(r"case_[0-9a-f]{10}", store.answer).group()
        assert store.answer == created(ref), "INV-V10-WORKER-CLAIM-WITHHELD"
    else:
        assert store.answer == CASE_UNCONFIRMED_STATEMENT, "INV-V10-WORKER-CLAIM-WITHHELD"


def test_a_case_does_not_back_another_case_identifier():
    a = agent([CASE], "Case case_999999 has been created.")
    answer = a.run(ticket())
    assert "case_999999" not in answer and next(iter(a.store.cases_snapshot())) in answer, "INV-V17-IDENTIFIER-FROM-RECORD"


def test_partial_success_does_not_back_the_claim():
    second = ("create_support_case", {"reason": "billing", "priority": "low"})
    calls = []

    def once(reason, priority, **trusted):
        calls.append(reason)
        if len(calls) > 1:
            return {"outcome": "ticket_context_required"}
        return {"outcome": "created", "case": {"case_id": "case_0000000001"}}

    a = agent([CASE, second], "I've opened two cases.", tools=with_tool(support_tools(), "create_support_case", handler=once))
    assert a.run(ticket()) == f"{created('case_0000000001')}\n{CASE_FAILED_STATEMENT}"


def test_a_record_of_an_earlier_run_does_not_back_a_new_claim():
    a = agent([CASE], "I've opened a support case.")
    a.run(ticket())
    a.client = Scripted([], "I've opened a new case about your new issue.")
    (case_id,) = a.store.cases_snapshot()
    assert a.run(ticket()) == CASE_EARLIER_STATEMENT.format(ref=case_id), "INV-V16-EARLIER-RUN-NOT-NEW"  # not denied, not "new"


def test_an_earlier_record_is_named_from_the_store_not_from_the_model():
    a = agent([CASE], "ok")
    a.run(ticket())
    (case_id,) = a.store.cases_snapshot()
    a.client = Scripted([], f"Please keep {case_id} for reference.")
    assert a.run(ticket()) == CASE_EARLIER_STATEMENT.format(ref=case_id)


@pytest.mark.parametrize("reply", ["I have processed your refund.", "Have a nice day."])
def test_with_the_refund_evaluator(reply):
    from supportops_agent.business.refund_evaluation import default_refund_evaluator
    from supportops_agent.classification import ClassificationResult, TicketClassification

    class Refund:
        def classify(self, _):
            return ClassificationResult(model="m", classification=TicketClassification.model_validate({
                "intents": ["refund_request"], "primary_intent": "refund_request",
                "entities": {"order_id": "order_001"}, "context": {"exception_requested": False, "claimed_reason": None},
                "requires_clarification": False}))

    store_owner = agent([], "x")
    a = SupportAgent(Scripted([], reply), Refund(), context=support_agent_context(),
                     refund_evaluator=default_refund_evaluator(store_owner.store), store=store_owner.store)
    answer = a.run(SupportTicket(ticket_id="t", customer_id="customer_001", message="refund", order_id="order_001"))
    assert answer == EN["refund.deny"].format(order="order_001"), "INV-I2-NO-MODEL-TEXT"
    assert a.last_run.steps[-1].output["refund_llm_text_dropped"] is True


def test_the_case_state_is_traced():
    a = agent([CASE], "ok")
    a.run(ticket())
    assert a.last_run.steps[-1].output["support_case_state"] == "completed"
