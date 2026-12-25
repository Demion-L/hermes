"""Independent probes of the VERITAS II outcome foundation (I1). Observes, changes no production code.

Run from the project root:  .venv/bin/python docs/hermes/ver-002/research/experiments/foundation_probes.py
Each line: probe id, then the observed state (store, journal, answer). Synthetic data only.
"""

from __future__ import annotations

import asyncio
import contextvars
import dataclasses
import gc
import sys
import threading
from types import SimpleNamespace

sys.path[:0] = ["src", "."]

from pydantic import BaseModel  # noqa: E402

from hermes_capabilities import outcomes as oc  # noqa: E402
from hermes_capabilities.messages import Catalog, Message  # noqa: E402
from hermes_capabilities.outcomes import (  # noqa: E402
    Label, Outcome, OutcomeRecorder, Provenance, Reading, StoredRecord, journal_scope,
)
from hermes_capabilities.property_maintenance.capability import (  # noqa: E402
    build_capability, build_profile, make_run_request,
)
from hermes_capabilities.property_maintenance.models import MaintenanceRequest  # noqa: E402
from hermes_capabilities.property_maintenance.store import PropertyStore  # noqa: E402
from hermes_capabilities.supportops.agent import SupportAgent  # noqa: E402
from hermes_capabilities.supportops.tools import support_tools, with_tool  # noqa: E402
from hermes_core.registry import CapabilityRegistry  # noqa: E402
from hermes_core.runtime import AgentRuntime  # noqa: E402
from hermes_core.tools import ToolSpec  # noqa: E402
from supportops_agent.business.store import SupportStore  # noqa: E402
from supportops_agent.business.support_tools import create_support_case  # noqa: E402
from supportops_agent.models import SupportTicket  # noqa: E402
from tests.outcome_integrity.scripted import Scripted  # noqa: E402
from tests.outcome_integrity.test_supportops_outcomes import CASE, support_agent_context  # noqa: E402


def show(probe, **facts):
    print(f"[{probe}] " + " | ".join(f"{k}={v!r}" for k, v in facts.items()))


class NoArgs(BaseModel):
    pass


def tk(customer="customer_001", tid="ticket_1"):
    return SupportTicket(ticket_id=tid, customer_id=customer, message="My item is damaged")


def sagent(calls, text, *, store=None, tools=None, context=None, **kw):
    return SupportAgent(Scripted(calls, text), context=context or support_agent_context(),
                        store=store, tools=tools, **kw)


def steps_state(a):
    return a.last_run.steps[-1].output.get("support_case_state")


# P01 format validation is not provenance
for value in ("case_ffffffffff", "order_002", "REFUND-APPROVED", "technician_dispatched",
              Label("A technician is on the way")):
    r = Reading.completed(ref="R-1", note=value)
    show("P01-accepted-fact", value=str(value), label=isinstance(value, Label))
show("P01-stored-provenance-is-caller-set",
     provenance=StoredRecord("t", "R-1", provenance=Provenance.HANDLER_RESULT).provenance.value)
show("P01-catalog-takes-any-param",
     text=Catalog({"en": {"a": "Case {ref}."}}).render([Message("a", {"ref": "x. A technician is coming"})]))

# P02 handler wrote, then raised; the model retries in the same run
store = SupportStore()
calls = {"n": 0}


def write_then_raise(**kw):
    calls["n"] += 1
    result = create_support_case(store, **kw)
    if calls["n"] == 1:
        raise TimeoutError("synthetic")
    return result


a = sagent([CASE, CASE], "I've opened a support case for you.", store=store,
           tools=with_tool(support_tools(store), "create_support_case", handler=write_then_raise))
answer = a.run(tk())
show("P02-retry-after-raise", cases=len(store.cases_snapshot()), state=steps_state(a), answer=answer)

# P03 same ticket id, another customer: whose case is named?
store = SupportStore()
sagent([CASE], "ok", store=store).run(tk("customer_001"))
(first_case,) = store.cases_snapshot()
other = sagent([], "I've opened a support case for you.", store=store)
answer = other.run(tk("customer_002"))
show("P03-other-customer-same-ticket", case_of_first=first_case, disclosed=first_case in answer, answer=answer)

# P04 reading with a missing or removed permission
for label, kw in (("policy=None", {"policy": None}),):
    store = SupportStore()
    sagent([CASE], "ok", store=store).run(tk())
    reads = []
    real = store.cases_for_ticket
    store.cases_for_ticket = lambda t: reads.append(t) or real(t)
    a = sagent([CASE], "I've opened a support case.", store=store, **kw)
    answer = a.run(tk())
    show("P04-support-" + label, store_reads=len(reads), answer=answer)

ORDER = ("create_work_order", {"category": "plumbing", "urgency": "routine", "description": "tap",
                               "estimated_cost": 80})


def req(rid="REQ-1", resident="R-001", unit="U-101"):
    return make_run_request(MaintenanceRequest(request_id=rid, resident_id=resident, unit_id=unit,
                                               message="The kitchen tap is dripping"))


class DenyAll:
    def authorize(self, tool, context):
        from hermes_core.authorization import AuthorizationDecision, AuthorizationReason, AuthorizationResult
        return AuthorizationResult(decision=AuthorizationDecision.DENY,
                                   reason_code=AuthorizationReason.TOOL_NOT_ALLOWED)


store = PropertyStore()
cap = build_capability(store, readable=build_profile().allowed_tools)
resolved = CapabilityRegistry([cap]).resolve(build_profile())
AgentRuntime(Scripted([ORDER]), resolved).run(req())
(wo,) = store.work_orders
for label, profile in (
    ("revoked-context", dataclasses.replace(resolved, context=None)),
    ("deny-all-policy", dataclasses.replace(resolved, policy=DenyAll())),
    ("policy-none", dataclasses.replace(resolved, policy=None)),
):
    answer = AgentRuntime(Scripted([]), profile).run(req())
    show("P04-property-" + label, earlier_order_disclosed=wo in answer)

# P05 property: created, raised, retried
store = PropertyStore()
n = {"n": 0}


def faulty(name, handler):
    def wrapped(**kw):
        result = handler(**kw)
        if name == "create_work_order":
            n["n"] += 1
            if n["n"] == 1:
                raise TimeoutError("synthetic")
        return result
    return wrapped


cap = build_capability(store, faulty, readable=build_profile().allowed_tools)
answer = AgentRuntime(Scripted([ORDER, ORDER]), CapabilityRegistry([cap]).resolve(build_profile())).run(req())
show("P05-pm-retry-after-raise", orders=sorted(store.work_orders), answer=answer.replace("\n", " / "))

# P06 property trace of a run that did nothing, with an earlier record
store = PropertyStore()
cap = build_capability(store, readable=build_profile().allowed_tools)
resolved = CapabilityRegistry([cap]).resolve(build_profile())
AgentRuntime(Scripted([ORDER]), resolved).run(req())
r = AgentRuntime(Scripted([]), resolved)
r.run(req())
show("P06-pm-trace-of-idle-run", work_order_state=r.last_run.steps[-1].output["work_order_state"],
     orders=len(store.work_orders))

# P07 a read tool of SupportOps wired to the run journal as the contract stands
store = SupportStore()
lookup = next(t for t in support_tools(store) if t.name == "lookup_order")
try:
    OutcomeRecorder("supportops").observe(lookup, ("trusted_customer_id", "trusted_ticket_id"), lambda r: Reading.failed())
    show("P07-observe-with-run-keys", accepted=True)
except ValueError as exc:
    show("P07-observe-with-run-keys", accepted=False, error=str(exc))


def read_order(result):
    if result is None or "outcome" in result:
        return Reading.failed()
    return Reading.completed(ref=result["order_id"], status=str(result["status"]))


with journal_scope():
    rec = OutcomeRecorder("supportops")
    handler = rec.observe(lookup, ("trusted_customer_id",), read_order).handler
    journal = rec.begin({"customer_id": "customer_001", "ticket_id": "ticket_1"}, ("customer_id", "ticket_id"))
    handler(order_id="order_001", trusted_customer_id="customer_001")
    report = journal.report("lookup_order")
    show("P07-observe-with-customer-only", records=len(journal.records), completed=report.completed,
         unknown=report.unknown)

# P07b the shim that stays inside I2's files: add the ticket key, drop it before the handler
with journal_scope():
    rec = OutcomeRecorder("supportops")
    orig = lookup.handler
    shim = dataclasses.replace(
        lookup, handler=lambda trusted_ticket_id=None, **kw: orig(**kw),
        trusted_params={**lookup.trusted_params, "trusted_ticket_id": "ticket_id"})
    handler = rec.observe(shim, ("trusted_customer_id", "trusted_ticket_id"), read_order).handler
    journal = rec.begin({"customer_id": "customer_001", "ticket_id": "ticket_1"}, ("customer_id", "ticket_id"))
    handler(order_id="order_001", trusted_customer_id="customer_001", trusted_ticket_id="ticket_1")
    show("P07b-shim", records=len(journal.records), completed=journal.report("lookup_order").completed,
         facts=dict(journal.records[0].facts))


# P08 lifecycle: series of runs with failures in every position
def live_journals():
    gc.collect()
    return sum(isinstance(o, oc.RunJournal) for o in gc.get_objects())


def boom(**_):
    raise RuntimeError("synthetic")


class FailingModel:
    """Calls the tool, then the model call after it fails."""

    def __init__(self, calls, *, first=False):
        inner = Scripted(calls, "ok")

        def create(**kw):
            if first or "previous_response_id" in kw:
                raise TimeoutError("synthetic")
            return inner.responses.create(**kw)
        self.responses = SimpleNamespace(create=create)


def library_pm(profile, client):
    try:
        AgentRuntime(client, profile).run(req())
    except (TimeoutError, RuntimeError):
        pass


store = PropertyStore()
profile = CapabilityRegistry([build_capability(store)]).resolve(build_profile())
del cap, resolved, r, report, journal, handler, rec, a, other
base = live_journals()
ctx = contextvars.Context()
for _ in range(300):
    ctx.run(library_pm, profile, FailingModel([ORDER]))
show("P08-pm-library-without-scope-300-failed-runs", retained=live_journals() - base)

store = SupportStore()
base = live_journals()
for i in range(300):
    a = sagent([CASE], "ok", store=store)
    a.client = FailingModel([CASE], first=bool(i % 2))
    try:
        a.run(tk(tid=f"t{i}"))
    except TimeoutError:
        pass
    del a
show("P08-support-300-failed-runs", retained=live_journals() - base, bound=len(oc._BOUND.get()))

store = SupportStore()
base = live_journals()
keeper = sagent([CASE], "ok", store=store, tools=with_tool(support_tools(store), "create_support_case", handler=boom))
for i in range(300):
    keeper.run(tk(tid=f"t{i}"))
show("P08-reused-agent-300-runs-handler-raises", retained=live_journals() - base, bound=len(oc._BOUND.get()))


# P09 context inheritance: asyncio task / to_thread / plain thread / nested begin
def make():
    recorder = OutcomeRecorder("cap")
    spec = ToolSpec("t", "d", NoArgs, lambda **_: {"ref": "R-1"}, has_side_effects=True,
                    trusted_params={"who": "a"})
    return recorder, recorder.observe(spec, ("who",), lambda r: Reading.completed(ref=r["ref"])).handler


async def main():
    for mode in ("task", "to_thread", "executor"):
        with journal_scope():
            recorder, handler = make()
            journal = recorder.begin({"who": "s"}, ("who",))
            if mode == "task":
                async def call():
                    handler(who="s")
                await asyncio.create_task(call())
            elif mode == "to_thread":
                await asyncio.to_thread(handler, who="s")
            else:
                await asyncio.get_running_loop().run_in_executor(None, lambda: handler(who="s"))
            show("P09-" + mode, state=journal.report("t").state.value)


asyncio.run(main())

with journal_scope():
    recorder, handler = make()
    outer = recorder.begin({"who": "s"}, ("who",))
    inner = recorder.begin({"who": "s"}, ("who",))
    handler(who="s")
    inner.close()
    handler(who="s")
    show("P09-nested", inner=inner.report("t").state.value, outer=outer.report("t").state.value)

# P10 success without an effect, and an unattributable call that has one
store = SupportStore()
a = sagent([CASE], "", store=store, tools=with_tool(
    support_tools(store), "create_support_case",
    handler=lambda **_: {"outcome": "created", "case": {"case_id": "case_0000000000"}}))
show("P10-success-without-effect", cases=len(store.cases_snapshot()), answer=a.run(tk()))

# P11 TD-008: foreign case under a coinciding id
store = SupportStore()
store.case_id = lambda *_: "case_fixed00001"
sagent([CASE], "ok", store=store).run(tk("customer_001", "ticket_A"))
a = sagent([CASE], "I've opened a support case.", store=store)
answer = a.run(tk("customer_002", "ticket_B"))
show("P11-collision-other-ticket", cases=len(store.cases_snapshot()), disclosed="case_fixed00001" in answer,
     state=steps_state(a), answer=answer)
