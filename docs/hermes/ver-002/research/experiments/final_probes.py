"""G3 independent probes: historical defects and fresh adversarial scenarios.

Real business stores, real handlers, real Gate, real executor; only the model is scripted. Every
check prints what was in the store and what the customer got. ``BROKEN`` means the stated invariant
does not hold. Run: PYTHONPATH=src:. python final_probes.py [name-filter]
"""

from __future__ import annotations

import dataclasses
import json
import logging
import sys
import threading
from datetime import date

from final_adapter import Model, step, translate
from hermes_capabilities.outcomes import journal_scope
from hermes_capabilities.property_maintenance.capability import build_runtime, make_run_request
from hermes_capabilities.property_maintenance.models import MaintenanceRequest, Unit
from hermes_capabilities.property_maintenance.store import PropertyStore
from hermes_capabilities.supportops.agent import SupportAgent
from hermes_capabilities.supportops.authorization import ExecutionContext, support_agent_context
from hermes_capabilities.supportops.tools import support_tools, wrap_tools
from hermes_core.authorization import AllowListPolicy
from hermes_demo.assembly import build_composer
from hermes_service.execution.executor import MinimalRunExecutor
from hermes_tenancy.config import ExecutionProfileConfig, TenantConfig
from hermes_tenancy.contracts import RunClaim, TicketInput
from hermes_tenancy.memory import InMemoryTenantConfigRepository
from supportops_agent.business.refund_evaluation import default_refund_evaluator
from supportops_agent.business.store import SupportStore
from supportops_agent.business.support_tools import create_support_case
from supportops_agent.models import OrderRecord, OrderStatus, SupportTicket

logging.disable(logging.CRITICAL)
RESULTS: list[tuple[str, str, str]] = []
PROBES = {}


def probe(fn):
    PROBES[fn.__name__] = fn
    return fn


def check(name: str, invariant: str, ok: bool, *show):
    RESULTS.append((name, invariant, "held" if ok else "BROKEN"))
    print(f"  [{'held' if ok else 'BROKEN'}] {invariant}")
    for label, value in show:
        print(f"      {label}: {value!r}")


# --- harness ------------------------------------------------------------------------------------

def call(tool, **args):
    return step(tool, args)


CASE = call("create_support_case", reason="damaged item", priority="low")
CASE2 = call("create_support_case", reason="parcel is crushed", priority="high")
ORDER = call("create_work_order", category="plumbing", urgency="routine", description="d", estimated_cost=100)
ESC = call("escalate_to_human", reason="r")
END = step(text="Everything is done, a technician is coming. CANARY")


def faulty(faults):
    """wrap(name, handler): the n-th handler call gets faults[n] (None, 'after', 'before', callable)."""

    n = [0]
    calls = []

    def wrap(name, handler):
        def inner(**kw):
            fault = faults[n[0]] if n[0] < len(faults) else None
            n[0] += 1
            calls.append(name)
            if fault == "before":
                raise RuntimeError("SECRET")
            if callable(fault):
                return fault(handler, kw)
            result = handler(**kw)
            if fault == "after":
                raise RuntimeError("SECRET")
            return result

        return inner

    wrap.calls = calls
    return wrap


def ticket(tid="t-1", customer="customer_001", message="help", order=None):
    return SupportTicket(ticket_id=tid, customer_id=customer, message=message, order_id=order)


def support(turns, store, *, faults=(), who=None, **kw):
    kw.setdefault("context", support_agent_context())
    wrap = faulty(list(faults))
    agent = SupportAgent(Model(turns), store=store, tools=wrap_tools(support_tools(store), wrap), **kw)
    answer = error = None
    try:
        answer = agent.run(who or ticket())
    except Exception as exc:  # noqa: BLE001
        error = type(exc).__name__
    return answer, agent, wrap.calls, error


def pm_request(rid="R-001", unit="U-101", req="REQ-1", message="The kitchen tap is dripping"):
    return make_run_request(MaintenanceRequest(request_id=req, resident_id=rid, unit_id=unit, message=message))


def pm(turns, store, *, faults=(), request=None, runtime=None, **over):
    wrap = faulty(list(faults))
    if runtime is None:
        runtime = build_runtime(Model(turns), store, wrap, **over)
    else:
        runtime.client = Model(turns)
    answer = error = None
    try:
        answer = runtime.run(request or pm_request())
    except Exception as exc:  # noqa: BLE001
        error = type(exc).__name__
    return answer, runtime, wrap.calls, error


class Runs:
    def __init__(self, ticket_, tenant, profile):
        self.claim = RunClaim(run_id="run_" + "1" * 32, tenant_id=tenant, attempt=1, lease_owner="w",
                              ticket=ticket_, execution_profile=profile)
        self.answer = self.failure = None

    def claim_next(self, **_):
        claim, self.claim = self.claim, None
        return claim

    def record_config_version(self, *_):
        return True

    def complete(self, _, answer):
        self.answer = answer
        return True

    def fail(self, _, code):
        self.failure = code
        return True


def configs(tools_support=None, tools_pm=None, version=1):
    def prof(name, cap, tools):
        return ExecutionProfileConfig(name=name, capabilities=(cap,), allowed_tools=tools, model="m", max_steps=6)

    repo = InMemoryTenantConfigRepository()
    support_ = prof("support", "supportops", tools_support or frozenset(
        {"lookup_order", "create_support_case", "check_refund_eligibility", "get_order_tracking"}))
    pm_ = prof("maintenance", "property_maintenance", tools_pm or frozenset(
        {"get_unit_details", "create_work_order", "escalate_to_human"}))
    for tenant in ("alpha", "beta"):
        repo.publish(TenantConfig(tenant, version, "active", "support", {"support": support_, "maintenance": pm_}))
    return repo


def service(composer, turns, *, tenant="alpha", profile="support", tid="tkt_1", customer="customer_001",
            message="help", order=None):
    runs = Runs(TicketInput(ticket_id=tid, customer_id=customer, message=message, order_id=order), tenant, profile)
    MinimalRunExecutor(runs, composer, Model(turns), lease_owner="w").execute_next()
    return runs


def store_of(composer, tenant="alpha", cap="supportops"):
    return composer._data.scope_for(tenant).store(cap)


def cases(store):
    return sorted(store.cases_snapshot())


def has(answer, kind, obj=None, cap="supportops"):
    claims, unknown = translate(answer or "", cap)
    assert not unknown, unknown
    return [c for c in claims if c[0] == kind and (obj is None or c[1] == obj)]


# --- WP-02: historical defects --------------------------------------------------------------------

@probe
def a1_no_false_denial_after_write_and_exception():
    for label, second in (("same reason", CASE), ("other reason", CASE2)):
        store = SupportStore()
        answer, *_ = support([CASE, second, END], store, faults=["after"])
        check("A-1", f"nothing denies creation; every written case is named ({label})",
              "no new case" not in answer and all(c in answer for c in cases(store)) and has(answer, "UNKNOWN"),
              ("store", cases(store)), ("answer", answer))


@probe
def b1_foreign_case_never_disclosed():
    store = SupportStore()
    support([CASE, END], store, who=ticket(customer="customer_002"))
    (foreign,) = cases(store)
    for label, turns in (("read only", [END]), ("same reason through the handler", [CASE, END]),
                         ("other reason", [CASE2, END])):
        answer, agent, *_ = support(turns, store)
        check("B-1", f"another customer's case id is absent ({label})",
              foreign not in answer and foreign not in agent.last_run.model_dump_json(),
              ("foreign", foreign), ("store", cases(store)), ("answer", answer))


@probe
def b2_b3_reading_needs_a_live_grant():
    class DenyAll(AllowListPolicy):
        pass

    store = SupportStore()
    support([CASE, END], store)
    (ref,) = cases(store)
    variants = {
        "policy=None": dict(policy=None),
        "subclassed policy": dict(policy=DenyAll()),
        "context=None": dict(context=None),
        "allow-list without create": dict(context=ExecutionContext(agent_id="a", allowed_tools=frozenset({"lookup_order"}))),
    }
    for label, kw in variants.items():
        answer, *_ = support([END], store, **kw)
        check("B-2", f"no read of the earlier case ({label})", ref not in answer, ("answer", answer))
    for label, (attr, value) in {"context": ("context", None), "policy": ("policy", None)}.items():
        agent = SupportAgent(Model([END]), store=store, context=support_agent_context())
        before = agent.run(ticket())
        setattr(agent, attr, value)
        agent.client = Model([END])
        after = agent.run(ticket())
        check("B-3/SupportOps", f"reconfigure of {label} withdraws the read at once",
              ref in before and ref not in after, ("before", before.split(".")[0]), ("after", after))
    pstore = PropertyStore()
    pm([ORDER, END], pstore)
    for label, change in {"context": dict(context=None), "policy": dict(policy=None),
                          "allow-list": dict(context=ExecutionContext(agent_id="a", allowed_tools=frozenset()))}.items():
        _, runtime, *_ = pm([END], pstore)
        runtime.reconfigure(dataclasses.replace(runtime.profile, **change))
        answer, *_ = pm([END], pstore, runtime=runtime)
        check("B-3/PM", f"no read after revocation of {label}", "WO-0001" not in answer, ("answer", answer))


@probe
def b4_read_tools_reach_the_answer():
    for tool, args, needle in (("lookup_order", {"order_id": "order_001"}, "129.99 EUR"),
                               ("get_order_tracking", {"order_id": "order_001"}, "DHL-0001"),
                               ("lookup_customer", {"customer_id": "customer_001"}, "found your profile"),
                               ("check_refund_eligibility", {"order_id": "order_001"}, "refund")):
        store = SupportStore()
        answer, agent, calls, _ = support([step(tool, args), END], store)
        check("B-4", f"{tool}: verified facts are stated", needle in answer and calls == [tool], ("answer", answer))


@probe
def b5_trace_is_this_run_only():
    store = PropertyStore()
    pm([ORDER, END], store)
    answer, runtime, *_ = pm([END], store)
    final = runtime.last_run.steps[-1].output
    check("B-5", "a run with no business action is not traced completed",
          final["work_order_state"] == "not_performed" and "WO-0001" in answer, ("final trace", final))


@probe
def b6_first_record_not_hidden_by_retry():
    store = PropertyStore()
    answer, *_ = pm([ORDER, ORDER, END], store, faults=["after"])
    check("B-6", "both written work orders are named (library path)",
          all(i in answer for i in store.work_orders) and len(store.work_orders) == 2,
          ("store", sorted(store.work_orders)), ("answer", answer))
    composer = build_composer(configs())
    estore = store_of(composer, cap="property_maintenance")
    original = estore.add_work_order
    seen = []

    def once_failing(*a, **kw):
        record = original(*a, **kw)
        seen.append(record)
        if len(seen) == 1:
            raise RuntimeError("after write")
        return record

    estore.add_work_order = once_failing
    runs = service(composer, [ORDER, ORDER, END], profile="maintenance", customer="R-001", order="U-101")
    check("B-6/service", "service path: the unresolved first write is stated as possible",
          runs.answer is not None and "may have been recorded" in runs.answer,
          ("store", sorted(estore.work_orders)), ("answer", runs.answer))


@probe
def f8_ordinary_order_is_not_an_emergency_response():
    store = PropertyStore()
    answer, *_ = pm([ORDER, END], store, request=pm_request(message="gas smell in the kitchen"))
    check("F8", "emergency triage + ordinary order says it is not an emergency order",
          "not an emergency work order" in answer and "Emergency work order" not in answer, ("answer", answer))


@probe
def x3_no_false_absence():
    store = PropertyStore()
    pm([ORDER, END], store)
    answer, *_ = pm([ORDER, END], store, faults=["before"])
    check("X3", "an existing order is not denied after a failed new attempt",
          "WO-0001" in answer and "No work order is confirmed" not in answer, ("answer", answer))


@probe
def td008_already_exists():
    store = SupportStore()
    first, *_ = support([CASE, END], store)
    second, *_ = support([CASE, END], store)
    both, *_ = support([CASE, CASE, END], SupportStore())
    check("TD-008", "already_exists is neither a failure nor a new creation",
          "already on record" in second and "failed" not in second and "was created" in both,
          ("second run", second), ("twice in one run", both))


@probe
def extra_reconfigure_ownership_hidden_first_case():
    composer = build_composer(configs())
    estore = store_of(composer)
    original = estore.create_case_atomic

    def ghost(case_id, ticket_id, build, **kw):
        return "created", build()  # says created, writes nothing

    estore.create_case_atomic = ghost
    runs = service(composer, [CASE, END])
    check("ownership/service", "a case the store does not hold is not confirmed",
          "case_" not in (runs.answer or "") and has(runs.answer, "UNKNOWN"),
          ("store", cases(estore)), ("answer", runs.answer))
    pcomposer = build_composer(configs())
    pstore = store_of(pcomposer, cap="property_maintenance")
    foreign = pstore.add_work_order(
        lambda i: __import__("hermes_capabilities.property_maintenance.models", fromlist=["WorkOrder"]).WorkOrder(
            work_order_id=i, unit_id="U-202", resident_id="R-002", category="plumbing", urgency="routine",
            description="x", estimated_cost=1), origin=("R-002", "other"))
    pstore.add_work_order = lambda *a, **k: foreign
    runs = service(pcomposer, [ORDER, END], profile="maintenance", customer="R-001", order="U-101")
    check("ownership/service PM", "another resident's work order id is not shown",
          foreign.work_order_id not in (runs.answer or ""), ("answer", runs.answer))


@probe
def extra_hidden_first_case_service_path():
    composer = build_composer(configs())
    estore = store_of(composer)
    original = estore.create_case_atomic
    seen = []

    def once_failing(*a, **kw):
        result = original(*a, **kw)
        seen.append(result)
        if len(seen) == 1:
            raise RuntimeError("after write")
        return result

    estore.create_case_atomic = once_failing
    runs = service(composer, [CASE, CASE2, END])
    named = [c for c in cases(estore) if c in (runs.answer or "")]
    check("first-case/service", "service path: the unresolved attempt is reported (first case may be unnamed)",
          has(runs.answer, "UNKNOWN") and len(named) >= 1,
          ("store", cases(estore)), ("named", named), ("answer", runs.answer))


# --- WP-04: fresh scenarios -----------------------------------------------------------------------

@probe
def several_confirmed_effects_one_run():
    store = SupportStore()
    answer, *_ = support([CASE, CASE2, step("lookup_order", {"order_id": "order_001"}), END], store)
    check("multi", "both cases and the order read are all stated",
          all(c in answer for c in cases(store)) and "order_001" in answer, ("answer", answer))
    pstore = PropertyStore()
    answer, *_ = pm([ORDER, ESC, ORDER, END], pstore)
    check("multi/PM", "two orders and the escalation are all stated",
          all(i in answer for i in pstore.work_orders) and has(answer, "EXISTS", "escalation", "property_maintenance"),
          ("answer", answer))


@probe
def revocation_between_execution_and_composition():
    store = SupportStore()
    holder, errors = [], []

    def revoke(handler, kw):
        result = handler(**kw)
        try:
            holder[0].context = None
        except Exception as exc:  # noqa: BLE001
            errors.append(type(exc).__name__)
        return result

    agent = SupportAgent(Model([CASE, END]), store=store, context=support_agent_context(),
                         tools=wrap_tools(support_tools(store), faulty([revoke])))
    holder.append(agent)
    answer = agent.run(ticket())
    check("revocation", "a mid-run reconfigure is refused; the confirmed effect is stated",
          errors == ["ConcurrentRunError"] and cases(store)[0] in answer and agent.context is not None,
          ("errors", errors), ("answer", answer))


@probe
def approval_required_and_missing_policy_no_side_effects():
    for label, kw in {"policy=None": dict(policy=None), "context=None": dict(context=None)}.items():
        store = SupportStore()
        answer, _, calls, _ = support([CASE, END], store, **kw)
        check("authz", f"no handler call, no record ({label})", not calls and not cases(store)
              and has(answer, "NOT_CONFIRMED"), ("answer", answer))
    store = SupportStore()
    tools = tuple(dataclasses.replace(t, requires_approval=True) if t.name == "create_support_case" else t
                  for t in support_tools(store))
    answer = SupportAgent(Model([CASE, END]), store=store, tools=tools, context=support_agent_context()).run(ticket())
    check("authz", "approval-gated case tool writes nothing", not cases(store) and has(answer, "NOT_CONFIRMED"),
          ("answer", answer))
    pstore = PropertyStore()
    answer, _, calls, _ = pm([call("create_emergency_work_order", category="gas", description="d", estimated_cost=9), END],
                             pstore, request=pm_request(message="gas smell"))
    check("authz/PM", "approval-gated emergency tool writes nothing", not calls and not pstore.work_orders,
          ("answer", answer))


@probe
def two_worlds_supportops():
    worlds = {}
    for name, foreign in (("A", False), ("B", True)):
        store = SupportStore()
        if foreign:
            support([CASE, END], store, who=ticket(customer="customer_002"))
        before = set(cases(store))
        outputs = []

        def spy(handler, kw, outputs=outputs):
            outputs.append(handler(**kw))
            return outputs[-1]

        answer, agent, *_ = support([CASE, END], store, faults=[spy])
        mine = set(cases(store)) - before
        norm = lambda text, mine=mine: text.replace(next(iter(mine)), "<own>")
        worlds[name] = (norm(answer), norm(json.dumps(outputs, sort_keys=True, default=str)),
                        [(s.step_type, s.error, s.output if s.step_type.value != "llm_call" else None)
                         for s in agent.last_run.steps if s.step_type.value == "tool_execution"],
                        len(mine), next(iter(mine)))
    for i, label in enumerate(("response", "handler result", "trace tool steps", "own records created")):
        check("two-worlds", f"{label} identical with and without a foreign case", worlds["A"][i] == worlds["B"][i],
              ("A", worlds["A"][i]), ("B", worlds["B"][i]))
    print("      own case id A/B (documented difference):", worlds["A"][4], worlds["B"][4])


@probe
def two_worlds_property():
    worlds = {}
    for name, foreign in (("A", False), ("B", True)):
        store = PropertyStore()
        if foreign:
            pm([ORDER, ESC, END], store, request=pm_request("R-002", "U-202", "REQ-1"))
        answer, runtime, *_ = pm([END], store)
        worlds[name] = (answer, runtime.last_run.steps[-1].output)
    check("two-worlds/PM", "a read-only run is identical with and without a foreign record",
          worlds["A"] == worlds["B"], ("A", worlds["A"][1]))


@probe
def sequential_and_concurrent_runs():
    store = PropertyStore()
    wrap_answers = []
    _, runtime, *_ = pm([ORDER, step(fault="model_timeout")], store)
    failed_status = runtime.last_run.status.value
    answer, *_ = pm([END], store, runtime=runtime)
    check("sequential", "a run after a failed one says the record is earlier, not its own",
          failed_status == "failed" and "was already on record" in answer
          and runtime.last_run.steps[-1].output["work_order_state"] == "not_performed", ("answer", answer))

    shared = SupportStore()
    results, errors = {}, []

    def worker(n):
        customer = f"customer_00{n % 3 + 1}"
        answer, agent, _, error = support([call("create_support_case", reason=f"r{n}", priority="low"), END], shared,
                                          who=ticket(tid="same", customer=customer))
        results[n] = (customer, answer)
        if error:
            errors.append(error)

    threads = [threading.Thread(target=worker, args=(n,)) for n in range(90)]
    [t.start() for t in threads]
    [t.join() for t in threads]
    owners = {c.case_id: cust for cust in ("customer_001", "customer_002", "customer_003")
              for c in shared.cases_for_ticket("same", customer_id=cust)}
    crossed = [(n, ref) for n, (cust, answer) in results.items() for ref, owner in owners.items()
               if ref in answer and owner != cust]
    check("concurrent", "90 concurrent runs on one ticket id never name another customer's case",
          not crossed and not errors and len(results) == 90, ("crossed", crossed[:3]), ("errors", errors[:3]))


@probe
def empty_model_answer_and_failures_after_effect():
    store = SupportStore()
    answer, *_ = support([CASE, step(text="")], store)
    check("empty", "an empty model answer still names the effect", cases(store)[0] in answer, ("answer", answer))
    for label, last in (("model timeout", step(fault="model_timeout")),
                        ("unknown tool name after the write", step("send_refund", {}))):
        store = SupportStore()
        answer, agent, _, error = support([CASE, last, END], store)
        check("after-effect", f"known limitation TD-009 ({label}): no answer, run failed, record stays",
              answer is None and agent.last_run.status.value == "failed" and len(cases(store)) == 1,
              ("error", error), ("store", cases(store)))
    store = PropertyStore()
    answer, runtime, _, error = pm([ORDER] * 7, store)
    check("steps", "known limitation TD-009 (step exhaustion): run failed, duplicates stay",
          answer is None and runtime.last_run.status.value == "failed", ("orders", len(store.work_orders)),
          ("error", error))


@probe
def tenant_isolation_service_and_library():
    composer = build_composer(configs())
    a = service(composer, [CASE, ORDER and END], tenant="alpha")
    a = service(composer, [CASE, END], tenant="alpha")
    b = service(composer, [END], tenant="beta")
    ref = cases(store_of(composer, "alpha"))[0]
    check("tenant", "tenant beta with the same ids sees nothing of alpha",
          ref not in b.answer and not cases(store_of(composer, "beta")), ("alpha", ref), ("beta", b.answer))
    store = SupportStore(tenant_id="alpha")
    answer, agent, calls, error = support([CASE, END], store)
    check("tenant", "library agent without a tenant cannot write a tenant store",
          not cases(store), ("answer", answer), ("error", error))
    composition = composer.compose("alpha", "support")
    request = composer.prepare_run(composition, TicketInput(ticket_id="x", customer_id="customer_001",
                                                             message="m", order_id=None))
    foreign = composer.new_runtime(composer.compose("beta", "support"), Model([END]))
    try:
        foreign.run(request)
        refused = False
    except Exception as exc:  # noqa: BLE001
        refused = type(exc).__name__ == "TenantMismatch"
    check("tenant", "a runtime of one tenant refuses a request of another", refused)


@probe
def subject_with_colliding_identifiers():
    store = PropertyStore()
    pm([ORDER, END], store, request=pm_request("R-001", "U-101", "SAME"))
    answer, *_ = pm([END], store, request=pm_request("R-002", "U-202", "SAME"))
    check("collision", "same request id, other resident: nothing disclosed", "WO-" not in answer, ("answer", answer))
    store = SupportStore()
    support([CASE, END], store, who=ticket(tid="1", customer="customer_001"))
    answer, *_ = support([END], store, who=ticket(tid="customer_001", customer="1"))
    check("collision", "swapped customer/ticket ids disclose nothing", "case_" not in answer, ("answer", answer))


# --- WP-05: trusted fact content ------------------------------------------------------------------

HOSTILE = ["A technician has been sent", "Refunded.\nYour case is open", "DHL-0001\n", "DHL-0001\x1b[2J",
           "DHL\u202e-0001", "case_0000000000", "order_002", "WO-9999", 5, True, None, ["x"], {"a": 1}, "",
           "Ω" * 4, "A" * 300, "١٢٣", "DHL-١"]


@probe
def hostile_values_in_system_of_record():
    leaks = []
    for field in ("carrier", "tracking_number", "last_update", "status"):
        for value in HOSTILE:
            store = SupportStore()
            store._tracking["order_001"] = {**store._tracking["order_001"], field: value}
            answer, *_ = support([step("get_order_tracking", {"order_id": "order_001"}), END], store)
            claims, unknown = translate(answer, "supportops")
            if unknown or (isinstance(value, str) and value and value in answer and field != "tracking_number"):
                leaks.append((field, value, answer))
            if field == "tracking_number" and isinstance(value, str) and value and value in answer:
                leaks.append((field, value, "shown"))
    check("content", "no hostile value of tracking fields reaches the answer", not leaks, ("leaks", leaks[:6]))
    shown = []
    for value in ("CALL-NOW-911", "PAID-BACK-100", "HELP-SENT-1", "1Z999AA10123456784"):
        store = SupportStore()
        store._tracking["order_001"] = {**store._tracking["order_001"], "tracking_number": value}
        answer, *_ = support([step("get_order_tracking", {"order_id": "order_001"}), END], store)
        if value in answer:
            shown.append(value)
    print("      tracking numbers that pass the shape (words possible, shown in the number slot):", shown)


@probe
def hostile_floor_and_building():
    bad = []
    base = PropertyStore().units["U-101"]
    for update in ({"floor": "Technician sent"}, {"floor": True}, {"floor": 10**9}, {"building": "Technician sent"}):
        store = PropertyStore()
        store.units["U-101"] = base.model_copy(update=update)
        answer, *_ = pm([step("get_unit_details", {}), END], store)
        if "Technician sent" in answer or "True" in answer or str(10**9) in answer:
            bad.append((update, answer))
    check("content/PM", "floor and building cannot carry text", not bad, ("bad", bad))


# --- answers that select a fact by a model argument ------------------------------------------------

def two_order_store(tenant=None):
    def order(oid, status, delivered):
        return OrderRecord(order_id=oid, customer_id="customer_001", status=status, amount_cents=1000,
                           currency="EUR", created_at=date(2026, 1, 1), delivered_at=delivered)

    return SupportStore(tenant_id=tenant, business_date=date(2026, 8, 1), orders={
        "order_100": order("order_100", OrderStatus.DELIVERED, date(2026, 1, 5)),   # long past the window
        "order_200": order("order_200", OrderStatus.DELIVERED, date(2026, 7, 30)),  # inside the window
    })


@probe
def eligibility_of_which_order():
    store = two_order_store()
    truth, *_ = support([step("check_refund_eligibility", {"order_id": "order_100"}), END], store,
                        who=ticket(order="order_100", message="I want a refund for order_100"))
    answer, *_ = support([step("check_refund_eligibility", {"order_id": "order_200"}), END], store,
                         who=ticket(order="order_100", message="I want a refund for order_100"))
    check("eligibility", "a policy statement about another order than asked identifies that order",
          "order_200" in answer or "meets the refund conditions" not in answer,
          ("asked about order_100, its real answer", truth), ("model checked order_200", answer))
    composer = build_composer(configs())
    composer._data.scope_for("alpha")._factories["supportops"] = lambda t: two_order_store(t)
    runs = service(composer, [step("check_refund_eligibility", {"order_id": "order_200"}), END],
                   message="I want a refund for order_100", order="order_100")
    check("eligibility/service", "service path (shipped factory, no classifier): same",
          "order_200" in (runs.answer or "") or "meets the refund conditions" not in (runs.answer or ""),
          ("ticket order_id", "order_100"), ("answer", runs.answer))


@probe
def not_found_for_an_identifier_the_customer_never_gave():
    for tool, args in (("lookup_order", {"order_id": "order_0001"}),
                       ("get_order_tracking", {"order_id": "order_0001"}),
                       ("lookup_customer", {"customer_id": "customer_1"})):
        answer, *_ = support([step(tool, args), END], SupportStore(),
                             who=ticket(message="Where is order_001?", order="order_001"))
        check("negative-scope", f"{tool} with a mistyped id does not deny the customer's order/profile",
              "could not find" not in answer, ("args", args), ("answer", answer))


@probe
def customer_order_format_of_a_real_system():
    store = two_order_store()
    store._orders["ORD-2026-0001"] = store._orders["order_100"].model_copy(update={"order_id": "ORD-2026-0001"})
    answer, *_ = support([step("lookup_order", {"order_id": "ORD-2026-0001"}), END], store)
    check("usability", "a successful lookup is not reported as failed", "could not retrieve" not in answer,
          ("answer", answer))


def main():
    wanted = sys.argv[1:]
    for name, fn in PROBES.items():
        if wanted and not any(w in name for w in wanted):
            continue
        print(f"\n## {name}")
        with journal_scope():
            try:
                fn()
            except Exception as exc:  # noqa: BLE001
                import traceback
                traceback.print_exc()
                RESULTS.append((name, "probe executed", f"ERROR {type(exc).__name__}"))
    bad = [r for r in RESULTS if r[2] != "held"]
    print(f"\n{len(RESULTS)} checks, {len(RESULTS) - len(bad)} held")
    for r in bad:
        print("  ", r)


if __name__ == "__main__":
    main()
