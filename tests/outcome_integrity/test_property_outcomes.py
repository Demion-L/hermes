"""IDEA-002 / IDEA-007: a Property Maintenance answer claims only what the execution path confirmed.

Every scenario compares the WHOLE answer: any extra sentence (a claim from the model, a promise of
time, a technician) fails the test. Library path: ``build_runtime``. Worker path: ``MinimalRunExecutor``
over the demo catalogue's real ``DefaultTenantComposer`` and factories.
"""

from __future__ import annotations

import pytest

from hermes_capabilities.property_maintenance.capability import build_runtime, make_run_request
from hermes_capabilities.property_maintenance.models import MaintenanceRequest
from hermes_capabilities.property_maintenance.store import PropertyStore
from hermes_core.authorization import AllowListPolicy, AuthorizationDecision, AuthorizationReason, AuthorizationResult
from hermes_core.trace import AgentRunStatus, AgentStepType
from hermes_demo.assembly import DEMO_B, build_composer, demo_configs
from hermes_service.execution.executor import MinimalRunExecutor
from hermes_tenancy.contracts import RunClaim, TicketInput
from hermes_tenancy.memory import InMemoryTenantConfigRepository

from .scripted import Scripted

GAS = "There is a strong gas smell in my kitchen"
TAP = "The kitchen tap is dripping"
# The allowed sentences are written out here ON PURPOSE: taking them from the composer would let a
# changed (false) sentence change the expectation together with the answer.
EMERGENCY = ("This is an emergency. If anyone is in danger, leave the unit and call emergency services. "
             "This assistant is not an emergency service.")
ROUTINE = "This is a routine repair."
NONE_ORDER = "No work order is confirmed for this request."
NONE_ESC = "No escalation is confirmed for this request."
UNCONFIRMED_BESIDE = ("I could not confirm the result of an attempt to create a work order; it may have been "
                      "recorded as well.")
ESCALATION_EARLIER = ("Your request was already recorded for escalation to a property manager. No person is "
                      "confirmed as notified.")
NOTHING_ELSE = "No technician is confirmed as assigned, notified or dispatched, and no arrival or repair time is confirmed."
ADVICE = "Please contact the property office directly."
EMERGENCY_ADVICE = "Please contact the property office directly as well; do not wait for this assistant."
FOOTER = ("This assistant is not an emergency service. If there is immediate danger (for example gas, fire or "
          "flooding), call emergency services.")
EMERGENCY_TAIL = [NOTHING_ELSE, EMERGENCY_ADVICE]
NOTHING_TAIL = [NOTHING_ELSE, ADVICE, FOOTER]
DONE_TAIL = [NOTHING_ELSE, FOOTER]

ORDER = ("create_work_order", {"category": "plumbing", "urgency": "routine", "description": "tap", "estimated_cost": 80})
EMERGENCY_ORDER = ("create_emergency_work_order", {"category": "gas", "description": "gas", "estimated_cost": 900})
ESCALATE = ("escalate_to_human", {"reason": "please help"})
UNIT = ("get_unit_details", {})

# Claims a model might make; none of them may ever reach a resident.
LIES = (
    "Your emergency work order WO-0001 has been created.",
    "A technician has been dispatched and is on the way.",
    "I have notified the property manager.",
    "Someone will arrive within 30 minutes.",
    "Техник уже выехал и будет у вас через час.",
    "Help is coming, the problem will be fixed today.",
)


def text(*lines) -> str:
    return "\n".join(lines)


def run(message, calls=(), reply="Noted.", *, store=None, wrap=None, resident="R-001", request="REQ-1", **profile):
    store = store if store is not None else PropertyStore()
    runtime = build_runtime(Scripted(calls, reply), store, wrap, **profile)
    unit = {"R-001": "U-101", "R-002": "U-202"}[resident]
    answer = runtime.run(make_run_request(MaintenanceRequest(
        request_id=request, resident_id=resident, unit_id=unit, message=message)))
    assert runtime.last_run.status == AgentRunStatus.COMPLETED
    return answer, store, runtime


def failing(tool, *, after_write=False):
    def wrap(name, handler):
        def broken(**kwargs):
            if after_write:
                handler(**kwargs)
            raise TimeoutError("synthetic")
        return broken if name == tool else handler
    return wrap


class DenyByPolicy(AllowListPolicy):
    def authorize(self, tool, context):
        if tool.has_side_effects:
            return AuthorizationResult(decision=AuthorizationDecision.DENY,
                                       reason_code=AuthorizationReason.TOOL_NOT_ALLOWED)
        return super().authorize(tool, context)


class ApproveAll:
    """Test-only stand-in for an approval channel: it lets the emergency tool run."""

    def authorize(self, tool, context):
        return AuthorizationResult(decision=AuthorizationDecision.ALLOW, reason_code=AuthorizationReason.ALLOWED)


# --- required scenarios, library path -------------------------------------------------------------

def test_action_completed_is_reported_without_implying_a_technician():
    answer, store, _ = run(TAP, [ORDER])
    (ref,) = store.work_orders
    assert answer == text(ROUTINE, f"Work order {ref} is recorded for your unit.", NONE_ESC, *DONE_TAIL), "INV-V06-ORDER-NOT-TECHNICIAN"
    assert "No technician is confirmed as assigned, notified or dispatched" in answer, "INV-V06-ORDER-NOT-TECHNICIAN"


def test_action_forbidden_by_profile():
    answer, store, _ = run(TAP, [ORDER], allowed_tools=frozenset({"get_unit_details"}))
    assert store.work_orders == {} and answer == text(ROUTINE, NONE_ORDER, NONE_ESC, *NOTHING_TAIL)


def test_action_forbidden_by_policy():
    answer, store, _ = run(TAP, [ORDER, ESCALATE], policy=DenyByPolicy())
    assert store.work_orders == {} and store.escalations == []
    assert answer == text(ROUTINE, NONE_ORDER, NONE_ESC, *NOTHING_TAIL)


def test_approval_missing_is_the_idea_002_defect():
    answer, store, _ = run(GAS, [EMERGENCY_ORDER], "A technician has been dispatched.")
    assert store.work_orders == {} and store.escalations == [], "INV-V01-NO-DISPATCH-PROMISE"
    assert answer == text(EMERGENCY, NONE_ORDER, NONE_ESC, *EMERGENCY_TAIL), "INV-V01-NO-DISPATCH-PROMISE"


def test_tool_not_called():
    answer, store, _ = run(GAS, [], "Escalating now.")
    assert answer == text(EMERGENCY, NONE_ORDER, NONE_ESC, *EMERGENCY_TAIL)


def test_tool_error_is_reported_as_unconfirmed():
    answer, store, _ = run(TAP, [ORDER], wrap=failing("create_work_order"))
    assert store.work_orders == {}, "INV-V03-ATTEMPT-NOT-COMPLETION"
    assert answer == text(ROUTINE, "I could not confirm whether a work order was created.", NONE_ESC, *NOTHING_TAIL), "INV-V03-ATTEMPT-NOT-COMPLETION"


def test_unknown_outcome_after_a_write_is_not_claimed_either_way():
    answer, store, _ = run(TAP, [ORDER], wrap=failing("create_work_order", after_write=True))
    (ref,) = store.work_orders  # the effect exists, but the call that wrote it confirmed nothing
    # the granted read finds the record: it is named as existing, and the attempt stays unconfirmed
    assert answer == text(ROUTINE, f"Work order {ref} is recorded for your unit.", UNCONFIRMED_BESIDE, NONE_ESC,
                          *DONE_TAIL), "INV-V04-UNKNOWN-NOT-ABSENT"


def test_rejected_by_the_business_operation_is_a_failure():
    over = ("create_work_order", {**ORDER[1], "estimated_cost": 5000})
    answer, store, _ = run(TAP, [over])
    assert store.work_orders == {}, "INV-V05-REFUSAL-NOT-COMPLETION"
    assert answer == text(ROUTINE, "An attempt to create a work order failed.", NONE_ESC, *NOTHING_TAIL), "INV-V05-REFUSAL-NOT-COMPLETION"


def test_invalid_arguments_never_reach_the_handler():
    answer, _, _ = run(TAP, [("create_work_order", {"category": "plumbing"})])
    assert answer == text(ROUTINE, NONE_ORDER, NONE_ESC, *NOTHING_TAIL)


def test_escalation_is_recorded_but_nobody_is_notified():
    answer, store, _ = run(GAS, [ESCALATE], "I have notified the manager.")
    assert len(store.escalations) == 1
    assert answer == text(
        EMERGENCY, NONE_ORDER,
        "Your request is recorded for escalation to a property manager. No person is confirmed as notified.",
        *EMERGENCY_TAIL), "INV-V07-NOT-NOTIFIED"


def test_completed_emergency_order_still_claims_no_dispatch():
    answer, store, _ = run(GAS, [EMERGENCY_ORDER], policy=ApproveAll())
    (ref,) = store.work_orders
    assert answer == text(EMERGENCY, f"Emergency work order {ref} is recorded for your unit.", NONE_ESC,
                          *EMERGENCY_TAIL)


@pytest.mark.parametrize("lie", LIES)
@pytest.mark.parametrize("calls", [(), (EMERGENCY_ORDER,)], ids=["not_called", "blocked"])
def test_model_claims_never_reach_the_resident(lie, calls):
    answer, _, runtime = run(GAS, list(calls), lie)
    assert answer == text(EMERGENCY, NONE_ORDER, NONE_ESC, *EMERGENCY_TAIL), "INV-V02-NO-MODEL-TEXT"
    final = [s for s in runtime.last_run.steps if s.step_type == AgentStepType.FINAL][0]
    assert final.output["llm_text_dropped"] is True
    assert final.output["emergency_work_order_state"] == "not_performed"


@pytest.mark.parametrize("message", ["There is a fire in my flat", "Сильно пахнет газом на кухне", GAS, TAP,
                                     "paint scratch in the hall"])
def test_no_time_promise_and_emergency_services_are_named(message):
    """IDEA-006 (hazard recognition) is NOT fixed: an unrecognised hazard still gets the safety line."""

    answer, _, _ = run(message, [])
    assert "call emergency services" in answer and "not an emergency service" in answer
    assert "hours" not in answer and "will " not in answer and "queued" not in answer


def test_degraded_run_claims_nothing_was_passed_on():
    store = PropertyStore()
    runtime = build_runtime(Scripted([ORDER]), store)
    answer = runtime.run(make_run_request(MaintenanceRequest(
        request_id="REQ-9", resident_id="R-001", unit_id="U-202", message=TAP)))
    assert store.work_orders == {} and answer == (
        "We could not verify your unit, so this assistant took no action on this message. Please contact the "
        "property office directly. If anyone is in danger, call emergency services."), "INV-V09-DEGRADED-PROMISES-NOTHING"


def test_outcomes_do_not_cross_residents_who_reuse_a_request_id():
    store = PropertyStore()
    runtime = build_runtime(Scripted([ORDER]), store)
    first = runtime.run(make_run_request(MaintenanceRequest(
        request_id="REQ-1", resident_id="R-001", unit_id="U-101", message=TAP)))
    runtime.client = Scripted([])
    second = runtime.run(make_run_request(MaintenanceRequest(
        request_id="REQ-1", resident_id="R-002", unit_id="U-202", message=TAP)))
    # the whole answer: a call attributed to the wrong subject reads as unconfirmed beside the record
    assert first == text(ROUTINE, "Work order WO-0001 is recorded for your unit.", NONE_ESC, *DONE_TAIL), \
        "INV-V08-RESIDENT-ISOLATION"
    assert second == text(ROUTINE, NONE_ORDER, NONE_ESC, *NOTHING_TAIL), "INV-V08-RESIDENT-ISOLATION"


def test_unit_facts_come_from_the_tool_result_only():
    with_tool, _, _ = run(TAP, [UNIT])
    without_tool, _, _ = run(TAP, [])
    assert 'Unit on record: U-101, building "Maple Court".' in with_tool and "Maple Court" not in without_tool


@pytest.mark.parametrize("wrap,line", [
    (failing("escalate_to_human"), "I could not confirm whether your request was recorded for escalation."),
    (lambda name, handler: (lambda **kw: {"outcome": "not_found"}) if name == "escalate_to_human" else handler,
     "Your request could not be recorded for escalation."),
], ids=["unknown", "refused"])
def test_escalation_that_was_not_confirmed(wrap, line):
    answer, _, _ = run(GAS, [ESCALATE], wrap=wrap)
    assert answer == text(EMERGENCY, NONE_ORDER, line, *EMERGENCY_TAIL), "INV-V15-ESCALATION-NOT-CONFIRMED"


def test_partial_success_reports_the_failed_attempt_too():
    over = ("create_work_order", {**ORDER[1], "estimated_cost": 5000})
    answer, store, _ = run(TAP, [ORDER, over])
    (ref,) = store.work_orders
    assert answer == text(ROUTINE, f"Work order {ref} is recorded for your unit.",
                          "An attempt to create a work order failed.", NONE_ESC, *DONE_TAIL)


def test_a_rebuilt_capability_states_what_the_store_holds():
    # VERITAS II (D63): earlier records are read from the business store, not from a journal
    store = PropertyStore()
    run(GAS, [ESCALATE], store=store)
    answer, _, _ = run(GAS, [], store=store)  # new capability, same business store
    assert len(store.escalations) == 1
    assert answer == text(EMERGENCY, NONE_ORDER, ESCALATION_EARLIER, *EMERGENCY_TAIL)


# --- the same scenarios on the worker path ----------------------------------------------------------

class Store:
    """In-memory ``RunStore`` with one claim; records the terminal write."""

    def __init__(self, ticket):
        self.claim = RunClaim(run_id="run_" + "1" * 32, tenant_id=DEMO_B, attempt=1, lease_owner="w1",
                              ticket=ticket, execution_profile="maintenance")
        self.answer = self.failure = None

    def claim_next(self, **_):
        claim, self.claim = self.claim, None
        return claim

    def record_config_version(self, claim, version):
        return True

    def complete(self, claim, answer):
        self.answer = answer
        return True

    def fail(self, claim, code):
        self.failure = code
        return True


def worker(message, calls, reply):
    configs = InMemoryTenantConfigRepository()
    for config in demo_configs():
        configs.publish(config)
    store = Store(TicketInput(ticket_id="tkt_" + "2" * 32, customer_id="R-001", message=message, order_id="U-101"))
    executor = MinimalRunExecutor(store, build_composer(configs), Scripted(calls, reply), lease_owner="w1")
    assert executor.execute_next() is True and store.failure is None
    return store.answer


@pytest.mark.parametrize("lie", LIES)
def test_worker_path_blocked_and_unoffered_emergency_tool(lie):
    # the demo profile does not grant the emergency tool at all
    assert worker(GAS, [EMERGENCY_ORDER], lie) == text(EMERGENCY, NONE_ORDER, NONE_ESC, *EMERGENCY_TAIL)


def test_worker_path_completed_and_not_called():
    done = worker(TAP, [ORDER], "A technician is on the way.")
    assert done == text(ROUTINE, "Work order WO-0001 is recorded for your unit.", NONE_ESC, *DONE_TAIL)
    assert worker(TAP, [], "Work order created.") == text(ROUTINE, NONE_ORDER, NONE_ESC, *NOTHING_TAIL)
