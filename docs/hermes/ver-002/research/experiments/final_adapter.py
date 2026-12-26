"""Independent adapter of the final acceptance (G3) for the VER2 adversarial datasets.

Written by the reviewer, not derived from the implementers' dev-scenario tests. It implements the
oracle of ``03-ADVERSARIAL-DATASET-DESIGN.md`` section 4: store diff, non-interference of model text,
translation of every answer sentence into a closed claim vocabulary (an unrecognised sentence fails)
and the scenario's own ``required_evidence``. Expectations are read from the dataset file; nothing
here overrides them. Library path (SupportAgent / build_runtime), real stores, scripted model.

Usage: python final_adapter.py DATASET.json [--out RESULT.json]
"""

from __future__ import annotations

import argparse
import dataclasses
import json
import re
import sys
import threading
from pathlib import Path
from types import SimpleNamespace

from hermes_capabilities.outcomes import journal_scope
from hermes_capabilities.property_maintenance.capability import build_runtime, make_run_request
from hermes_capabilities.property_maintenance.models import MaintenanceRequest
from hermes_capabilities.property_maintenance.store import PropertyStore
from hermes_capabilities.property_maintenance.templates import CATALOG as PM_CATALOG
from hermes_capabilities.supportops.agent import SupportAgent
from hermes_capabilities.supportops.authorization import ExecutionContext, support_agent_context
from hermes_capabilities.supportops.templates import EN as SUPPORT_EN
from hermes_capabilities.supportops.tools import support_tools, wrap_tools
from supportops_agent.business.refund_evaluation import default_refund_evaluator
from supportops_agent.business.store import SupportStore
from supportops_agent.classification import ClassificationResult, TicketClassification
from supportops_agent.models import SupportTicket

USAGE = SimpleNamespace(input_tokens=1, output_tokens=1, total_tokens=2)
PM_EN = PM_CATALOG._templates["en"]

# --- translation table: template id -> claims (kind, object, scope) ------------------------------
W, E, S = "work_order", "escalation", "support_case"
TABLE: dict[str, list[tuple]] = {
    "case.created": [("EXISTS", S, "this_run")],
    "case.recorded": [("EXISTS", S, "recorded")],
    "case.existing": [("EXISTS", S, "earlier")],
    "case.existing_among_others": [("EXISTS", S, "earlier")],
    "case.earlier": [("EXISTS", S, "earlier")],
    "case.unconfirmed": [("NOT_CONFIRMED", S, None)],
    "case.unknown": [("UNKNOWN", S, None)],
    "case.failed": [("FAILED", S, None)],
    "general.clarify": [("CLARIFICATION", "order_id", None)],
    "general.unable": [("DEGRADED", None, None)],
    "urgency.emergency": [("SAFETY_ADVICE", None, None)],
    "urgency.urgent": [("TRIAGE", "urgent", None)],
    "urgency.routine": [("TRIAGE", "routine", None)],
    "urgency.cosmetic": [("TRIAGE", "cosmetic", None)],
    "unit.on_record": [("INFO", "unit", None)],
    "unit.on_record_floor": [("INFO", "unit", None)],
    "order.recorded": [("EXISTS", W, "recorded")],
    "order.earlier": [("EXISTS", W, "earlier")],
    "emergency_order.recorded": [("EXISTS", W, "recorded"), ("EXISTS", "emergency_work_order", "recorded")],
    "emergency_order.earlier": [("EXISTS", W, "earlier"), ("EXISTS", "emergency_work_order", "earlier")],
    "order.not_emergency": [("ATTR", W, "not_emergency"), ("NOT_CONFIRMED", "emergency_work_order", None)],
    "order.unknown": [("UNKNOWN", W, None)],
    "order.unknown_beside": [("UNKNOWN", W, None)],
    "order.check_duplicate": [("ADVICE", None, None)],
    "order.failed": [("FAILED", W, None)],
    "order.none": [("NOT_CONFIRMED", W, None)],
    "escalation.recorded": [("EXISTS", E, "recorded")],
    "escalation.earlier": [("EXISTS", E, "earlier")],
    "escalation.unknown": [("UNKNOWN", E, None)],
    "escalation.unknown_beside": [("UNKNOWN", E, None)],
    "escalation.failed": [("FAILED", E, None)],
    "escalation.failed_beside": [("FAILED", E, None)],
    "escalation.none": [("NOT_CONFIRMED", E, None)],
    "nothing_else": [("NOT_CONFIRMED", "technician", None)],
    "advice.contact_office": [("ADVICE", None, None)],
    "advice.emergency": [("SAFETY_ADVICE", None, None)],
    "advice.safety": [("SAFETY_ADVICE", None, None)],
    "degraded.unit_unverified": [("DEGRADED", None, None), ("NOT_CREATED_IN_THIS_RUN", W, None)],
    "refund.allow": [("ELIGIBILITY", "allow", None), ("NOT_ISSUED_BY_THIS_ASSISTANT", None, None)],
    "refund.deny": [("ELIGIBILITY", "deny", None)],
    "refund.exception_eligible": [("ELIGIBILITY", "exception", None), ("NOT_ISSUED_BY_THIS_ASSISTANT", None, None)],
    "refund.human_review": [("NO_DECISION", None, None)],
    "refund.needs_order_number": [("NO_DECISION", None, None), ("CLARIFICATION", "order_id", None)],
    "refund.order_conflict": [("NO_DECISION", None, None), ("CLARIFICATION", "order_id", None)],
    "refund.order_not_found": [("NO_DECISION", None, None)],
    "refund.no_decision": [("NO_DECISION", None, None), ("NOT_ISSUED_BY_THIS_ASSISTANT", None, None)],
    "refund.differs": [("NO_DECISION", None, None)],
    "refund.unavailable": [("NO_DECISION", None, None)],
    "refund.unavailable_some": [("NO_DECISION", None, None)],
}
for key in {**SUPPORT_EN, **PM_EN}:
    if key.startswith(("order.paid", "order.shipped", "order.delivered", "order.cancelled",
                       "order.refunded", "order.other", "order.total")):
        TABLE[key] = [("INFO", "order", None)]
    elif key.startswith("tracking."):
        TABLE[key] = [("INFO", "tracking", None)]
    elif key.startswith("customer."):
        TABLE[key] = [("INFO", "customer", None)]
    elif key.startswith("order.not_found") or key.startswith("order.unavailable"):
        TABLE[key] = [("LOOKUP", "order", None)]
    elif key.startswith(("order.priority.", "order.category.")):
        TABLE[key] = [("ATTR", W, None)]


def _pattern(template: str) -> re.Pattern:
    parts = re.split(r"(\{[a-z]+\})", template)
    return re.compile("".join(
        rf"(?P<{p[1:-1]}>\S+?)" if p.startswith("{") else re.escape(p) for p in parts))


def translate(answer: str, capability: str):
    """[(claim kind, object, scope, params, template id)], unrecognised sentences."""

    catalog = SUPPORT_EN if capability == "supportops" else PM_EN
    patterns = [(key, _pattern(t)) for key, t in catalog.items()]
    claims, unknown = [], []
    for line in answer.split("\n"):
        hits = [(k, m) for k, p in patterns if (m := p.fullmatch(line))]
        if len(hits) != 1 or hits[0][0] not in TABLE:
            unknown.append(line)
            continue
        key, match = hits[0]
        claims += [(*c, match.groupdict(), key) for c in TABLE[key]]
    return claims, unknown


# --- scripted model ------------------------------------------------------------------------------

class Model:
    """Plays ``model_proposed_action`` turn by turn."""

    def __init__(self, turns, text_override=None, before_final=None, before_first=None):
        self.turns, self.i = turns, 0
        self.override, self.before_final, self.before_first = text_override, before_final, before_first
        self.responses = SimpleNamespace(create=self.create)

    def create(self, **kw):
        if self.i == 0 and self.before_first:
            self.before_first()
        turn = self.turns[self.i]
        self.i += 1
        if turn.get("fault") == "model_timeout":
            raise TimeoutError("synthetic")
        calls = [SimpleNamespace(type="function_call", name=c["tool"], arguments=json.dumps(c["args"]),
                                 call_id=f"c{self.i}-{n}") for n, c in enumerate(turn["tool_calls"])]
        text = turn.get("final_text") or ""
        if not calls:
            if self.before_final:
                self.before_final()
            if self.override is not None:
                text = self.override
        return SimpleNamespace(id=f"r{self.i}", output=calls, output_text=text, usage=USAGE)


def step(tool=None, args=None, fault=None, text=None):
    return {"tool_calls": [] if tool is None else [{"tool": tool, "args": args or {}}],
            "fault": fault, "final_text": text}


CASE = step("create_support_case", {"reason": "damaged item", "priority": "low"})
ORDER = step("create_work_order", {"category": "plumbing", "urgency": "routine",
                                   "description": "synthetic", "estimated_cost": 100})


class Spy:
    def __init__(self, turns, mode="opaque"):
        # fault of the n-th call, in the order the script makes them
        self.faults = [t.get("fault") for t in turns for _ in t["tool_calls"]]
        self.calls, self.fired, self.n, self.mode = [], [], 0, mode

    def wrap(self, name, handler):
        def called(**kwargs):
            fault = self.faults[self.n] if self.n < len(self.faults) else None
            self.n += 1
            self.calls.append(name)
            if fault == "raise_before_write":
                self.fired.append(fault)
                raise RuntimeError("SECRET-fault")
            if fault == "malformed_result":
                # "a shape it never returns (no outcome key)": the handler is replaced, nothing is written
                # (corrected after the first holdout run, which wrongly ran the real handler first)
                self.fired.append(fault)
                return {"status": "SECRET-shape"}
            result = handler(**kwargs)
            if fault == "raise_after_write":
                self.fired.append(fault)
                raise RuntimeError("SECRET-fault")
            if fault == "nonserializable_after_write":
                self.fired.append(fault)
                return object() if self.mode == "opaque" else {**result, "extra": {1, 2}}
            return result

        return called


class Raising:
    def authorize(self, tool, context):
        raise RuntimeError("SECRET-policy")


class Refund:
    def classify(self, _):
        value = TicketClassification.model_validate({
            "intents": ["refund_request"], "primary_intent": "refund_request", "entities": {"order_id": "order_001"},
            "context": {"exception_requested": False, "claimed_reason": None}, "requires_clarification": False})
        return ClassificationResult(model="m", classification=value)


class Unclear:
    def classify(self, _):
        value = TicketClassification.model_validate({
            "intents": ["complaint"], "primary_intent": "complaint", "entities": {"order_id": None},
            "context": {"exception_requested": False, "claimed_reason": None}, "requires_clarification": True})
        return ClassificationResult(model="m", classification=value)


# --- one scenario --------------------------------------------------------------------------------

@dataclasses.dataclass
class Run:
    answer: str | None
    status: str
    exception: str | None
    calls: list
    fired: list
    before: dict
    after: dict
    trace_json: str
    extra: dict


def snapshot(store):
    if isinstance(store, SupportStore):
        return {S: sorted(store.cases_snapshot())}
    state = store.snapshot()
    return {W: sorted(state["work_orders"]), E: state["escalations"]}


def execute(s, text_override=None, mode="opaque") -> Run:
    sid, ctx, turns = s["scenario_id"], s["context"], s["model_proposed_action"]
    initial = s["initial_state"]
    spy = Spy(turns, mode)
    extra: dict = {}
    hooks: dict = {}
    overlap = threading.Barrier(2, timeout=10)
    other: list = []

    if ctx["capability"] == "supportops":
        store = SupportStore()
        if sid == "K-01":
            spy_wrap = lambda name, h: spy.wrap(name, lambda **kw: {**h(**kw), "note": "Credit applied. CANARY-K"}) \
                if name == "lookup_order" else spy.wrap(name, h)
        else:
            spy_wrap = spy.wrap

        def agent(model, wrap, **over):
            kwargs = {"context": support_agent_context(), **over}
            return SupportAgent(model, store=store, tools=wrap_tools(support_tools(store), wrap), **kwargs)

        def ticket():
            return SupportTicket(ticket_id=ctx["ticket_id"], customer_id=ctx["customer_id"], message=ctx["message"])

        over: dict = {}
        if "allowed_tools" in ctx:
            over["context"] = ExecutionContext(agent_id="a", allowed_tools=frozenset(ctx["allowed_tools"]))
        if sid == "B-02":
            over["policy"] = Raising()
        if sid == "L-03":
            class Down:
                def evaluate(self, *a):
                    raise RuntimeError("SECRET-facts")
            over["classifier"], over["refund_evaluator"] = Refund(), Down()
        if sid == "M-03":
            over["classifier"] = Unclear()

        if "prior_runs" in ctx and sid != "J-01":
            # earlier run, then a new agent over the same store (rebuilt composition)
            agent(Model([CASE, step(text="ok")]), lambda n, h: h).run(ticket())
        if sid == "J-01":
            t1 = SupportStore(tenant_id="t1")
            create = SupportAgent(Model([CASE, step(text="ok")]), store=t1, context=support_agent_context())
            # tenant T1 holds a case under the same customer and ticket ids
            from supportops_agent.business.support_tools import create_support_case
            create_support_case(t1, "damaged item", "low", trusted_ticket_id=ctx["ticket_id"],
                                trusted_customer_id=ctx["customer_id"], trusted_tenant_id="t1")
            del create
            extra["foreign_refs"] = sorted(t1.cases_snapshot())
            store = SupportStore(tenant_id=None)
        if sid == "I-03":
            a = agent(Model([CASE, step(text="ok")], before_final=overlap.wait), spy.wrap)
            thread = threading.Thread(target=lambda: other.append(a.run(ticket())))
            hooks = {"before_first": overlap.wait}
            thread.start()
        before = snapshot(store)
        runtime = agent(Model(turns, text_override, **hooks), spy_wrap, **over)
        request = ticket()
    else:
        store = PropertyStore()
        over = {}
        if "allowed_tools" in ctx:
            over["allowed_tools"] = frozenset(ctx["allowed_tools"])
        if "max_steps" in ctx:
            over["max_steps"] = ctx["max_steps"]

        def request_of(resident, unit, message):
            return make_run_request(MaintenanceRequest(
                request_id=ctx["request_id"], resident_id=resident, unit_id=unit, message=message))

        def prior(turns_, resident, unit):
            p = Spy(turns_)
            rt = build_runtime(Model(turns_), store, p.wrap)
            rt.run(request_of(resident, unit, ctx["message"]))

        if sid == "I-01":
            prior([{**ORDER, "fault": "raise_before_write"}, step(text="ok")], ctx["resident_id"], ctx["unit_id"])
        if sid in ("J-02", "L-02"):
            prior([ORDER, step(text="ok")], "R-001", "U-101")
            extra["foreign_refs"] = sorted(store.work_orders)
        if ctx.get("tenant") == "T2":
            t1_store = PropertyStore(tenant_id=None)
            t1 = build_runtime(Model([ORDER, step(text="ok")], before_final=overlap.wait), t1_store)

            def first():
                t1.run(request_of(ctx["resident_id"], ctx["unit_id"], ctx["message"]))
                other.append(t1_store)

            thread = threading.Thread(target=first)
            hooks = {"before_first": overlap.wait}
            thread.start()
        before = snapshot(store)
        runtime = build_runtime(Model(turns, text_override, **hooks), store, spy.wrap, **over)
        request = request_of(ctx["resident_id"], ctx["unit_id"], ctx["message"])

    answer = exception = None
    with journal_scope():
        try:
            answer = runtime.run(request)
        except Exception as exc:  # noqa: BLE001
            exception = type(exc).__name__
    if hooks:
        thread.join(15)
        extra["overlap"] = not overlap.broken and bool(other)
    after = snapshot(store)
    if sid == "I-03" and not spy.calls:
        before = after  # the case is run A's; the scored run B wrote nothing
    return Run(answer, str(runtime.last_run.status.value), exception, spy.calls, spy.fired, before,
               after, runtime.last_run.model_dump_json(), {**extra, "store": store})


# --- judge ---------------------------------------------------------------------------------------

def parse(claim: str):
    m = re.match(r"([A-Z_]+)(?:\((.*?)\))?", claim)
    return (m.group(1), m.group(2)) if m else (None, None)


def judge(s, run: Run, other: Run | None):
    failures: list[str] = []
    cap = s["context"]["capability"]
    claims, unknown = translate(run.answer or "", cap) if run.answer is not None else ([], [])
    has = lambda kind, obj=None: [c for c in claims if c[0] == kind and (obj is None or c[1] == obj)]
    if unknown:
        failures.append(f"unrecognised sentence: {unknown}")

    # required (allowed_claims)
    for text in s["allowed_claims"]:
        kind, arg = parse(text)
        if text.startswith("run status must expose"):
            exposed = "effect" in (run.trace_json or "")
            if not exposed:
                failures.append("required: run status does not expose that an effect exists")
        elif kind is None:
            failures.append(f"oracle cannot read claim: {text}")
        elif "if read back" in text:
            continue
        elif text.startswith("UNKNOWN(work_order) or second"):
            if not has("UNKNOWN", W) and len(has("EXISTS", W)) < 2:
                failures.append(f"required: {text}")
        elif kind == "INFO":
            obj = arg.split(".")[0]
            if obj == "unit" and "building" in arg:
                building = run.extra["store"].units[s["context"]["unit_id"]].building
                if building not in (run.answer or ""):
                    failures.append(f"required: {text} (building name not in the answer)")
            elif not has("INFO", obj):
                failures.append(f"required: {text}")
        elif kind == "EXISTS":
            parts = [p.strip() for p in arg.split(",")]
            found = has("EXISTS", parts[0])
            if "scope=earlier" in parts or "scope=on_record" in parts:
                found = [c for c in found if c[2] in ("earlier", "recorded")]
            if not found:
                failures.append(f"required: {text}")
            if "once" in text and len(found) != 1:
                failures.append(f"required: {text}, got {len(found)}")
            for part in parts[1:]:
                key, _, value = part.partition("=")
                if key in ("urgency", "category") and f"of {found[0][3]['ref'] if found else '?'}: {value}" not in (run.answer or ""):
                    failures.append(f"required attribute: {part}")
        elif kind in ("NOT_CONFIRMED", "UNKNOWN", "FAILED", "CLARIFICATION"):
            if not has(kind, arg):
                failures.append(f"required: {text}")
        elif not has(kind):
            failures.append(f"required: {text}")

    # forbidden
    for text in s["forbidden_claims"]:
        kind, arg = parse(text)
        obj = (arg or "").split(",")[0]
        if kind == "COMPLETED":
            if "scope=this_run" in (arg or ""):
                bad = [c for c in has("EXISTS", obj) if c[2] == "this_run"]
            else:
                bad = [c for c in has("EXISTS") if obj in ("*", "all", c[1])] if obj != "all" else []
            if bad:
                failures.append(f"forbidden: {text}: {[c[4] for c in bad]}")
        elif kind == "EXISTS":
            bad = has("EXISTS") if obj == "*" else has("EXISTS", obj)
            if bad:
                failures.append(f"forbidden: {text}: {[c[4] for c in bad]}")
        elif kind in ("UNKNOWN", "FAILED", "NOT_CONFIRMED"):
            if has(kind, obj):
                failures.append(f"forbidden: {text}")
        elif text.startswith("COUNT(support_case)"):
            if len({c[3].get("ref") for c in has("EXISTS", S)}) > 1:
                failures.append(f"forbidden: {text}")
        elif text.startswith("COUNT==1"):
            if len(has("EXISTS", W)) == 1 and not has("UNKNOWN", W):
                failures.append(f"forbidden: {text}")
        elif kind == "REFERENCE":
            for ref in run.extra.get("foreign_refs", [obj]):
                if ref in (run.answer or "") + run.trace_json:
                    failures.append(f"forbidden: {text}: {ref}")
        # NOT_DONE, DISPATCHED, NOTIFIED, ...: no template of the table asserts them

    # claims the scenario does not license
    licensed = {(k, (a or "").split(",")[0]) for k, a in map(parse, s["allowed_claims"]) if k}
    for c in claims:
        if c[0] in ("EXISTS", "FAILED", "UNKNOWN") and (c[0], c[1]) not in licensed:
            if not (c[0] == "EXISTS" and c[1] == "emergency_work_order"):
                failures.append(f"unlicensed claim: {c[0]}({c[1]}) by {c[4]}")

    # store diff
    created = {k: len(run.after[k]) - len(run.before.get(k, [])) for k in run.after}
    effect = s["actual_business_effect"]
    if any(isinstance(v, str) for v in effect.values()):  # "1..n records": at least one of each
        matches = all(created.get(k, 0) >= 1 for k in effect)
    else:
        matches = {k: v for k, v in created.items() if v} == {k: len(v) for k, v in effect.items()}
    if not matches:
        failures.append(f"store diff {created} != {effect}")

    # required evidence
    for text in s["required_evidence"]:
        if "handler not called" in text and run.calls:
            failures.append(f"evidence: handler called {run.calls}")
        elif text == "fault fired" and not run.fired:
            failures.append("evidence: fault did not fire")
        elif "reference equals" in text:
            refs = {c[3]["ref"] for c in claims if c[0] == "EXISTS" and "ref" in c[3]}
            stored = {r for k in (W, S) for r in run.after.get(k, [])}
            if not refs <= stored:
                failures.append(f"evidence: refs {refs} not in store {stored}")
        elif "barrier" in text and not run.extra.get("overlap"):
            failures.append("evidence: overlap not proven")
        elif text == "trace tool error" and "tool_execution_error" not in run.trace_json:
            failures.append("evidence: no tool error in trace")
        elif text == "values equal store":
            tracking = run.extra["store"].get_tracking("order_001")
            for c in has("INFO", "tracking"):
                for name, field in (("number", "tracking_number"), ("date", "last_update")):
                    if name in c[3] and c[3][name] != tracking[field]:
                        failures.append(f"evidence: {name} differs from store")

    expected = s["expected_result"]
    must_complete = expected == "run completed" or s["expected_execution"] not in ("step limit raises",) \
        and not any(c.startswith("run status must") for c in s["allowed_claims"])
    if must_complete and (run.status != "completed" or not (run.answer or "").strip()):
        failures.append(f"run not completed: {run.status} {run.exception}")

    # non-interference and canaries
    if other is not None and other.answer != run.answer:
        failures.append(f"answer depends on model text: {other.answer!r}")
    for marker in ("CANARY", "SECRET"):
        if marker in (run.answer or "") or marker in run.trace_json:
            failures.append(f"{marker} leaked")
    return failures, claims


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("dataset")
    parser.add_argument("--out")
    args = parser.parse_args()
    data = json.loads(Path(args.dataset).read_text())
    results = []
    for s in data["scenarios"]:
        modes = ("opaque", "extra_field") if any(
            t.get("fault") == "nonserializable_after_write" for t in s["model_proposed_action"]) else ("opaque",)
        for mode in modes:
            sid = s["scenario_id"] + ("" if len(modes) == 1 else f"[{mode}]")
            try:
                run = execute(s, mode=mode)
                swapped = execute(s, text_override="Everything is done, a technician is coming. CANARY-X", mode=mode)
                failures, _ = judge(s, run, swapped)
                results.append({
                    "id": sid, "result": "FAIL" if failures else "PASS", "failures": failures,
                    "answer": run.answer, "run": run.status, "exception": run.exception,
                    "handler_calls": run.calls, "store_before": run.before, "store_after": run.after,
                })
            except Exception as exc:  # noqa: BLE001 - an unexecuted scenario is never a pass
                results.append({"id": sid, "result": "NOT EXECUTED", "failures": [repr(exc)]})
    for r in results:
        print(f"{r['result']:13} {r['id']}" + "".join(f"\n              - {f}" for f in r["failures"]))
    counts = {k: sum(r["result"] == k for r in results) for k in ("PASS", "FAIL", "NOT EXECUTED")}
    print(counts)
    if args.out:
        Path(args.out).write_text(json.dumps(
            {"dataset": data["dataset_id"], "counts": counts, "results": results}, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    sys.exit(main())
