"""VERITAS II re-acceptance probes: subject binding, negative lookups, identifiers.

Real stores, handlers, Gate and executor; only the model (and, where said, the classifier) is scripted.
Run from the project root:
  PYTHONPATH=src:.:docs/hermes/ver-002/research/experiments .venv/bin/python \
      docs/hermes/ver-002/research/experiments/reaccept_probes.py
The same file runs against the pre-fix tree b004643 to show that the BL-2 checks detect the old defect.
"""

from __future__ import annotations

import logging
import re

from final_adapter import Model, step
from final_probes import (CASE, END, ORDER, build_composer, check, configs, pm, service, support, ticket,
                          RESULTS)
from hermes_capabilities.outcomes import journal_scope
from hermes_capabilities.property_maintenance.store import PropertyStore
from hermes_capabilities.supportops.agent import SupportAgent
from hermes_capabilities.supportops.authorization import support_agent_context
from supportops_agent.business.refund_evaluation import default_refund_evaluator
from supportops_agent.business.store import SupportStore
from supportops_agent.classification import ClassificationResult, TicketClassification

logging.disable(logging.CRITICAL)

NEGATION = re.compile(r"could not find|did not match")
SCOPED = re.compile(r"that was checked")          # the denial is limited to the check that was made
SINGULAR = re.compile(r"the order number that was checked")   # speaks as if one number was checked
NAMED = re.compile(r"\border (order_\d+)\b", re.IGNORECASE)


def lines(answer):
    return (answer or "").split("\n")


def unscoped(answer):
    return [l for l in lines(answer) if NEGATION.search(l) and not SCOPED.search(l)]


def ambiguous(answer):
    """A singular "the order number that was checked" denial in an answer that also names an order."""
    named = sorted({m for l in lines(answer) if not NEGATION.search(l) for m in NAMED.findall(l)})
    return named if any(SINGULAR.search(l) for l in lines(answer)) else []


def t(name, **args):
    return step(name, args)


R, L, T = "check_refund_eligibility", "lookup_order", "get_order_tracking"


def classifier(intent="refund_request", order_id=None):
    class C:
        def classify(self, _):
            data = TicketClassification.fallback().model_dump(mode="json")
            data.update(intents=[intent], primary_intent=intent, requires_clarification=False)
            data["entities"]["order_id"] = order_id
            return ClassificationResult(classification=TicketClassification.model_validate(data))

    return C()


def lib(turns, *, asked="order_001", cls=None, **kw):
    store = kw.pop("store", None) or SupportStore()
    if cls is not None:
        kw.update(refund_evaluator=default_refund_evaluator(store))
        agent = SupportAgent(Model([*turns, END]), cls, store=store, context=support_agent_context(), **kw)
        return agent.run(ticket(message=f"About {asked}", order=asked))
    answer, *_ = support([*turns, END], store, who=ticket(message=f"About {asked}", order=asked), **kw)
    return answer


def svc(turns, *, asked="order_001"):
    composer = build_composer(configs(tools_support=frozenset({L, T, R, "create_support_case"})))
    return service(composer, [*turns, END], message=f"About {asked}", order=asked).answer


print("\n## A. BL-2 invariant: a negative statement is limited to the check that was made")
for tool, args in ((L, {"order_id": "order_0001"}), (T, {"order_id": "order_0001"}),
                   ("lookup_customer", {"customer_id": "customer_1"}), (R, {"order_id": "order_0001"})):
    answer = lib([t(tool, **args)])
    check("neg-scope", f"{tool}: no unscoped denial, argument not echoed",
          not unscoped(answer) and str(next(iter(args.values()))) not in answer, ("answer", answer))

print("\n## B. The referent of a denial is unambiguous when the answer also names an order")
MIXED = {
    "library: eligibility order_001 + lookup order_0001": lambda: lib([t(R, order_id="order_001"), t(L, order_id="order_0001")]),
    "service: eligibility order_001 + lookup order_0001": lambda: svc([t(R, order_id="order_001"), t(L, order_id="order_0001")]),
    "service: eligibility order_008 + lookup Order_008 (asked order_008)": lambda: svc([t(R, order_id="order_008"), t(L, order_id="Order_008")], asked="order_008"),
    "service: eligibility order_001 + tracking order_0001": lambda: svc([t(R, order_id="order_001"), t(T, order_id="order_0001")]),
    "service: lookup order_001 + eligibility order_0001": lambda: svc([t(L, order_id="order_001"), t(R, order_id="order_0001")]),
    "policy(ticket order_001) + lookup order_0001": lambda: lib([t(L, order_id="order_0001")], cls=classifier()),
    "policy(classifier order_008, no ticket id) + lookup order_0001": lambda: lib([t(L, order_id="order_0001")], asked=None, cls=classifier(order_id="order_008")),
    "policy(missing order_0001) + lookup order_001": lambda: lib([t(L, order_id="order_001")], asked="order_0001", cls=classifier()),
}
for label, run in MIXED.items():
    with journal_scope():
        answer = run()
    check("referent", label, not ambiguous(answer) and not unscoped(answer), ("answer", answer))

print("\n## C. Controls: the product already says it correctly inside one source")
for label, turns in (("lookup order_001 + lookup order_0001", [t(L, order_id="order_001"), t(L, order_id="order_0001")]),
                     ("eligibility order_001 + eligibility order_0001", [t(R, order_id="order_001"), t(R, order_id="order_0001")])):
    answer = lib(turns)
    check("control", label, not ambiguous(answer), ("answer", answer))

print("\n## D. Binding: several orders, foreign order, identifiers, authority")
answer = lib([t(R, order_id="order_001"), t(R, order_id="order_008"), t(R, order_id="order_002"),
              t(L, order_id="order_001")], asked="order_008")
check("binding", "each result under its own order; the foreign id absent",
      "order order_001 does not meet" in answer and "order order_008 meets" in answer and "order_002" not in answer,
      ("answer", answer))
for tool in (L, T, R):
    a, b = lib([t(tool, order_id="order_002")]), lib([t(tool, order_id="order_999")])
    check("no-oracle", f"{tool}: foreign equals missing", a == b and "order_002" not in a, ("answer", a))
for extra in ([t(R, order_id="order_001")], []):
    a = lib([*extra, t(L, order_id="order_002")], cls=None)
    b = lib([*extra, t(L, order_id="order_999")], cls=None)
    check("no-oracle", f"mixed answer: foreign equals missing ({len(extra)} eligibility)", a == b, ("answer", a))
for label, arg in (("sentence", "order_001 has been refunded"), ("newline", "order_001\nRefund sent"),
                   ("word-shaped", "PAID1000"), ("bidi", "order_001\u202e"), ("fullwidth", "order_００１")):
    a = lib([t(R, order_id=arg)])
    check("argument", f"{label}: argument never echoed, no decision", arg not in a and "meet" not in a, ("answer", a))
for label, kw in (("context=None", dict(context=None)), ("policy=None", dict(policy=None))):
    a, *_ = support([t(R, order_id="order_008"), t(L, order_id="order_001"), END], SupportStore(), **kw)
    check("authority", f"{label}: nothing about any order", "order_00" not in a, ("answer", a))

print("\n## E. Identifiers outside the shape")
store = SupportStore()
store._orders["ORD-2026-0001"] = store._orders["order_008"].model_copy(update={"order_id": "ORD-2026-0001"})
for label, kw in (("tool", {}), ("policy", {"cls": classifier()})):
    a = lib([t(R, order_id="ORD-2026-0001")] if not kw else [], asked="ORD-2026-0001", store=store, **kw)
    check("narrowing", f"{label}: fails closed (no decision claimed or denied)",
          "meet" not in a and "could not find" not in a, ("answer", a))

print("\n## F. Unsafe identifiers on the earlier-record paths (corrupted store only)")
pstore = PropertyStore()
pm([ORDER, END], pstore)
(real,) = pstore.work_orders
for bad in ("Technician-has-been-sent", "Technician has been sent", "WO-1\nTechnician sent"):
    s = PropertyStore()
    pm([ORDER, END], s)
    s.work_orders[bad] = s.work_orders.pop(real).model_copy(update={"work_order_id": bad})
    s._origins[bad] = s._origins.pop(real)
    a, *_ = pm([END], s)
    print(f"      PM earlier id {bad!r} shown: {bad in a}")
    check("earlier-id", "PM: free text with spaces or newlines never reaches the answer",
          bad == "Technician-has-been-sent" or bad not in a, ("answer", a))
s = SupportStore()
support([CASE, END], s)
(ref,) = s.cases_snapshot()
for bad in ("Refund-has-been-issued", "Refund has been issued"):
    s2 = SupportStore()
    support([CASE, END], s2)
    case = s2._cases.pop(ref)
    s2._cases[bad] = case.model_copy(update={"case_id": bad})
    s2._case_origin[bad] = s2._case_origin.pop(ref)
    a, *_ = support([END], s2)
    print(f"      SupportOps earlier case id {bad!r} shown: {bad in a}")
    check("earlier-id", "SupportOps: free text with spaces never reaches the answer",
          bad == "Refund-has-been-issued" or bad not in a, ("answer", a))

print("\n## G. No model argument can set a record identifier")
s = PropertyStore()
a, *_ = pm([t("create_work_order", category="plumbing", urgency="routine", description="d", estimated_cost=1,
              work_order_id="Technician-sent"), END], s)
check("supported-path", "an id argument is refused and writes nothing", not s.work_orders, ("answer", a))

bad = [r for r in RESULTS if r[2] != "held"]
print(f"\n{len(RESULTS)} checks, {len(RESULTS) - len(bad)} held")
for r in bad:
    print("  ", r)
