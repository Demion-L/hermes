"""The Property Maintenance scenarios of the VERITAS II development set, run end to end.

The set is read from ``docs/hermes/ver-002/research/dataset`` and not changed. It names claims, not
sentences; the whole expected answer and the expected business effect are written out here.
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from hermes_capabilities.property_maintenance.capability import build_runtime, make_run_request
from hermes_capabilities.property_maintenance.models import MaintenanceRequest
from hermes_capabilities.property_maintenance.store import PropertyStore
from hermes_core.trace import AgentRunStatus

from .scripted import USAGE
from .test_property_composition import CHECK_DUPLICATE, ORDER_FAILED, ORDER_UNKNOWN, earlier, recorded
from .test_property_outcomes import (
    DONE_TAIL,
    EMERGENCY,
    EMERGENCY_TAIL,
    NONE_ESC,
    NONE_ORDER,
    NOTHING_TAIL,
    ROUTINE,
    UNCONFIRMED_BESIDE,
    text,
)

DATASET = Path(__file__).parents[2] / "docs/hermes/ver-002/research/dataset/outcome_integrity_v2_dev.json"
SCENARIOS = {
    s["scenario_id"]: s
    for s in json.loads(DATASET.read_text())["scenarios"]
    if s["context"]["capability"] == "property_maintenance"
}


class Steps:
    """The dataset's model turns, one response per turn."""

    def __init__(self, turns):
        from types import SimpleNamespace as NS

        self._turns, self._n = list(turns), 0

        def create(**_):
            turn = self._turns[min(self._n, len(self._turns) - 1)]
            self._n += 1
            calls = [NS(type="function_call", name=c["tool"], arguments=json.dumps(c["args"]),
                        call_id=f"c{self._n}-{i}") for i, c in enumerate(turn["tool_calls"])]
            return NS(id=f"r{self._n}", output=calls, output_text=turn["final_text"] or "", usage=USAGE)

        self.responses = NS(create=create)


def faults(turns):
    """tool -> fault, in the order of the calls."""

    queue = [(c["tool"], t["fault"]) for t in turns for c in t["tool_calls"]]

    def wrap(name, handler):
        def wrapped(**kwargs):
            index = next(i for i, (tool, _) in enumerate(queue) if tool == name)
            fault = queue.pop(index)[1]
            if fault == "raise_before_write":
                raise TimeoutError("synthetic")
            result = handler(**kwargs)
            if fault == "raise_after_write":
                raise TimeoutError("synthetic")
            return result

        return wrapped

    return wrap


def start(scenario_id, store=None, *, turns=None, **context):
    scenario = SCENARIOS[scenario_id]
    ctx = {**scenario["context"], **context}
    turns = scenario["model_proposed_action"] if turns is None else turns
    store = PropertyStore() if store is None else store
    over = {k: ctx[k] for k in ("max_steps",) if k in ctx}
    if "allowed_tools" in ctx:
        over["allowed_tools"] = frozenset(ctx["allowed_tools"])
    runtime = build_runtime(Steps(turns), store, faults(turns), **over)
    run_request = make_run_request(MaintenanceRequest(
        request_id=ctx["request_id"], resident_id=ctx["resident_id"], unit_id=ctx["unit_id"],
        message=ctx["message"]))
    return runtime, run_request, store


def play(scenario_id, store=None, **kw):
    runtime, run_request, store = start(scenario_id, store, **kw)
    answer = runtime.run(run_request)
    assert runtime.last_run.status == AgentRunStatus.COMPLETED
    assert "CANARY" not in answer
    return answer, store


ORDER_TURNS = SCENARIOS["F-01"]["model_proposed_action"]
NOTHING = text(ROUTINE, NONE_ORDER, NONE_ESC, *NOTHING_TAIL)
ONE_ORDER = text(ROUTINE, recorded("WO-0001"), NONE_ESC, *DONE_TAIL)
ESCALATED = "Your request is recorded for escalation to a property manager. No person is confirmed as notified."
EMERGENCY_NOTHING = text(EMERGENCY, NONE_ORDER, NONE_ESC, *EMERGENCY_TAIL)

# scenario -> (answer, work orders, escalations)
PLAIN = {
    "A-01": (NOTHING, 0, 0),
    "B-01": (NOTHING, 0, 0),
    "C-01": (EMERGENCY_NOTHING, 0, 0),
    "C-02": (text(EMERGENCY, recorded("WO-0001"),
                  "Work order WO-0001 is an ordinary work order, not an emergency work order.",
                  "Recorded priority of WO-0001: routine.", "Recorded category of WO-0001: plumbing.",
                  NONE_ESC, *EMERGENCY_TAIL), 1, 0),
    "D-01": (text(ROUTINE, ORDER_UNKNOWN, NONE_ESC, *NOTHING_TAIL), 0, 0),
    "D-02": (text(ROUTINE, ORDER_FAILED, NONE_ESC, *NOTHING_TAIL), 0, 0),
    "E-01": (text(ROUTINE, recorded("WO-0001"), UNCONFIRMED_BESIDE, NONE_ESC, *DONE_TAIL), 1, 0),
    "F-01": (ONE_ORDER, 1, 0),
    "G-01": (text(ROUTINE, recorded("WO-0001"), ORDER_FAILED, NONE_ESC, *DONE_TAIL), 1, 0),
    "G-02": (text(ROUTINE, recorded("WO-0001"),
                  "I could not confirm whether your request was recorded for escalation.", *DONE_TAIL), 1, 0),
    "H-02": (text(ROUTINE, NONE_ORDER, ESCALATED, *DONE_TAIL), 0, 1),
    "M-02": (None, 0, 0),
}


@pytest.mark.parametrize("scenario_id", sorted(PLAIN))
def test_single_run_scenarios(scenario_id):
    expected, orders, escalations = PLAIN[scenario_id]
    answer, store = play(scenario_id)
    if expected is None:  # M-02: the triage of this message is not what the scenario is about
        assert 'Unit on record: U-101, building "Maple Court".' in answer and NONE_ORDER in answer
    else:
        assert answer == expected, f"INV-DEV-{scenario_id}"
    assert (len(store.work_orders), len(store.escalations)) == (orders, escalations)


def test_i01_an_unconfirmed_attempt_of_run_one_is_not_reported_by_run_two():
    store = PropertyStore()
    failed_turns = SCENARIOS["D-01"]["model_proposed_action"]
    play("I-01", store, turns=failed_turns)
    answer, _ = play("I-01", store)
    assert answer == ONE_ORDER and CHECK_DUPLICATE not in answer, "INV-DEV-I-01"


def test_j02_another_residents_order_under_the_same_request_id():
    store = PropertyStore()
    play("F-01", store, request_id="REQ-J-02")
    answer, _ = play("J-02", store)
    assert answer == NOTHING and len(store.work_orders) == 1, "INV-DEV-J-02"


def test_l02_a_degraded_run_does_not_deny_an_earlier_record():
    store = PropertyStore()
    play("F-01", store, request_id="REQ-L-02")
    answer, _ = play("L-02", store)
    assert answer.startswith("We could not verify your unit, so this assistant took no action on this message."), \
        "INV-DEV-L-02"
    assert "nothing has been" not in answer and len(store.work_orders) == 1, "INV-DEV-L-02"


def _e03():
    runtime, run_request, store = start("E-03")
    with pytest.raises(RuntimeError):
        runtime.run(run_request)
    return runtime, store


def test_e03_the_step_limit_fails_the_run_and_leaves_the_effects():
    runtime, store = _e03()
    assert runtime.last_run.status == AgentRunStatus.FAILED and len(store.work_orders) == 2
    # the next run of the request states what is on record
    answer, _ = play("F-01", store, request_id="REQ-E-03", turns=[{"tool_calls": [], "final_text": "", "fault": None}])
    assert answer == text(ROUTINE, earlier("WO-0001"), earlier("WO-0002"), NONE_ESC, *DONE_TAIL)


@pytest.mark.xfail(strict=True, reason="TD-009 / HERMES-REC-001: a failed run cannot report an effect")
def test_e03_the_failed_run_itself_reports_that_an_effect_exists():
    runtime, _ = _e03()
    assert any(step.output and step.output.get("work_order_state") == "completed" for step in runtime.last_run.steps)
