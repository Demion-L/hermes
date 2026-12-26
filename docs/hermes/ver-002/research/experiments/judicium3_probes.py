"""VERITAS II · JUDICIUM TERTIUM: independent composition probes around ``_compositional``.

Real stores, handlers, Gate and executor; the model (and classifier) is scripted. The oracle does not
use the project's catalogue: it reads each answer line as named / negative / unknown by its form.
Covers check states the implementer's matrix does not: an unknown result that NAMES an order,
differing results for one order, the shipment branches the seed reaches, invalid arguments, support
case and profile sentences beside orders.

Run from the project root:
  PYTHONPATH=src:.:docs/hermes/ver-002/research/experiments .venv/bin/python \
      docs/hermes/ver-002/research/experiments/judicium3_probes.py
Exit code 1 if any property is broken. The same file runs against 59605e4 to show detection.
"""

from __future__ import annotations

import contextlib
import itertools
import logging
import re
import sys

from final_adapter import Model, step
from hermes_capabilities.outcomes import journal_scope
from hermes_capabilities.supportops.agent import SupportAgent
from hermes_capabilities.supportops.authorization import support_agent_context
from hermes_capabilities.supportops.tools import support_tools, with_tool
from supportops_agent.business.policy import RefundPolicyEngine
from supportops_agent.business.refund_evaluation import default_refund_evaluator
from supportops_agent.business.store import SupportStore
from supportops_agent.classification import ClassificationResult, TicketClassification
from supportops_agent.models import SupportTicket

logging.disable(logging.CRITICAL)

R, L, T, C, CASE = ("check_refund_eligibility", "lookup_order", "get_order_tracking",
                    "lookup_customer", "create_support_case")

NAMED = re.compile(r"\b[Oo]rder (order_\d+)\b")
NEGATIVE = re.compile(r"could not find a matching order|did not match an order|could not be found")
UNKNOWN = re.compile(r"could not (retrieve|check)|did not succeed|did not return a result|could not make a final")
# a definite singular referent with no name of its own: beside a named order it reads as that order
DEFINITE = re.compile(r"\bthe order (number that was checked|information)\b|\bthat order\b|\bthis order\b", re.I)

OWN = sorted(o for o, r in SupportStore()._orders.items() if r.customer_id == "customer_001")
FOREIGN = sorted(o for o, r in SupportStore()._orders.items() if r.customer_id != "customer_001")


def call(tool, arg):
    key = {C: "customer_id"}.get(tool, "order_id")
    if tool == CASE:
        return step(tool, {"reason": "damaged item", "priority": "low"})
    if arg == "<none>":
        return step(tool, {})
    return step(tool, {key: arg})


def policy_classifier(order_id):
    data = TicketClassification.fallback().model_dump(mode="json")
    data.update(intents=["refund_request"], primary_intent="refund_request", requires_clarification=False)
    data["entities"]["order_id"] = order_id

    class Fixed:
        def classify(self, _):
            return ClassificationResult(classification=TicketClassification.model_validate(data))

    return Fixed()


@contextlib.contextmanager
def engine_fault(fail=(), flip=()):
    """The policy engine raises for ``fail`` and alternates its decision input for ``flip``."""

    real, seen = RefundPolicyEngine.evaluate, {}

    def evaluate(self, *, facts, today):
        if facts.order_id in fail:
            raise RuntimeError("engine")
        if facts.order_id in flip:
            seen[facts.order_id] = seen.get(facts.order_id, 0) + 1
            if seen[facts.order_id] % 2 == 0:
                today = today.replace(year=today.year + 5)
        return real(self, facts=facts, today=today)

    RefundPolicyEngine.evaluate = evaluate
    try:
        yield
    finally:
        RefundPolicyEngine.evaluate = real


def answer_for(checks, *, policy=None, fail=(), flip=(), raising=()):
    """``checks``: (tool, argument). ``policy``: the order the policy step is asked about."""

    store = SupportStore()
    tools = support_tools(store)
    for name in (R, L, T):
        (spec,) = [t for t in tools if t.name == name]

        def handler(*, _real=spec.handler, **kwargs):
            if kwargs.get("order_id") in raising:
                raise RuntimeError("system of record unavailable")
            return _real(**kwargs)

        tools = with_tool(tools, name, handler=handler)
    kwargs = {"context": support_agent_context()}
    classifier = None
    if policy is not None:
        kwargs["refund_evaluator"] = default_refund_evaluator(store)
        classifier = policy_classifier(policy)
    turns = [*(call(*c) for c in checks), step(text="All done, refunded. CANARY")]
    with engine_fault(fail, flip), journal_scope():
        agent = SupportAgent(Model(turns), classifier, store=store, tools=tools, **kwargs)
        ticket = SupportTicket(ticket_id="t-1", customer_id="customer_001", message="help", order_id=None)
        return agent.run(ticket)


BROKEN: dict[str, list] = {}
COUNT = 0


def broken(prop, where, answer):
    BROKEN.setdefault(prop, []).append((where, answer))


def judge(where, answer, arguments, *, negative=False, unknown=False):
    global COUNT
    COUNT += 1
    said = answer.split("\n")
    named = {o for l in said if not NEGATIVE.search(l) for o in NAMED.findall(l)}
    if named and any(DEFINITE.search(l) for l in said):
        broken("REFERENT", where, answer)
    if any(NEGATIVE.search(l) and re.search(r"order_\d", l) for l in said):
        broken("NO-LINK", where, answer)
    hidden = [a for a in arguments if a not in OWN and re.search(rf"\b{re.escape(a)}\b", answer)]
    if hidden or "CANARY" in answer:
        broken("NO-DISCLOSURE", where, answer)
    if negative and not any(NEGATIVE.search(l) for l in said):
        broken("NEGATIVE-KEPT", where, answer)
    if unknown and not any(UNKNOWN.search(l) or "no refund decision" in l or "could not confirm" in l
                           or "different results" in l for l in said):
        broken("UNKNOWN-KEPT", where, answer)


# --- the space -----------------------------------------------------------------------------------

MISSING, FOREIGN_ID = "order_0001", FOREIGN[0]
BOOM = "order_777"
atoms = []  # (label, check, kind, kwargs)
for o in OWN:
    atoms += [(f"{t}:{o}", (t, o), "fact", {}) for t in (R, L, T)]
    atoms.append((f"{R}:{o}:engine-error", (R, o), "named-unknown", {"fail": (o,)}))
for t in (R, L, T):
    atoms += [
        (f"{t}:missing", (t, MISSING), "negative", {}),
        (f"{t}:foreign", (t, FOREIGN_ID), "negative", {}),
        (f"{t}:raises", (t, BOOM), "unknown", {"raising": (BOOM,)}),
        (f"{t}:no-args", (t, "<none>"), "invalid", {}),
    ]
atoms += [("customer:other", (C, "customer_002"), "other", {}),
          ("customer:own", (C, "customer_001"), "other", {}),
          ("case", (CASE, ""), "other", {})]


def merge(*kws):
    out = {}
    for kw in kws:
        for k, v in kw.items():
            out[k] = tuple({*out.get(k, ()), *v})
    return out


def compatible(items):
    """An engine fault is per order: it must not turn another atom's fact into an error."""

    failing = {o for i in items for o in i[3].get("fail", ())}
    return not any(i[2] == "fact" and i[1][0] == R and i[1][1] in failing for i in items)


alone = {a[0]: answer_for([a[1]], **a[3]).split("\n") for a in atoms}


def run_items(items, **extra):
    kw = merge(*(i[3] for i in items), {k: v for k, v in extra.items() if k != "policy"})
    if "policy" in extra:
        kw["policy"] = extra["policy"]
    answer = answer_for([i[1] for i in items], **kw)
    where = (tuple(i[0] for i in items), extra)
    policy = extra.get("policy")
    seen = [i for i in items if not (policy and i[1][0] == R)]  # the policy step speaks for refunds
    judge(where, answer, [i[1][1] for i in items if i[1][1].startswith("order_")],
          negative=any(i[2] == "negative" for i in seen),
          unknown=any(i[2] in ("unknown", "named-unknown") for i in seen))
    for i in seen:
        if i[2] == "fact":
            missing = [l for l in alone[i[0]] if NAMED.search(l) and l not in answer.split("\n")]
            if missing:
                broken("FACTS-KEPT", where, answer)
    return answer


for pair in itertools.product(atoms, repeat=2):
    if compatible(pair):
        run_items(pair)
# the named-unknown / negative / unknown core in triples, every order of arrival
core = [a for a in atoms if a[0] in {f"{R}:{OWN[0]}:engine-error", f"{L}:{OWN[0]}", f"{T}:{OWN[0]}",
                                     f"{R}:missing", f"{L}:missing", f"{R}:raises", f"{L}:raises",
                                     f"{L}:no-args", "case", "customer:other"}]
for triple in itertools.product(core, repeat=3):
    if compatible(triple):
        run_items(triple)
# policy step beside the tools
for asked in (OWN[0], OWN[-1], MISSING, FOREIGN_ID):
    for extra in ({"policy": asked}, {"policy": asked, "fail": (asked,)} if asked in OWN else None):
        if extra is None:
            continue
        for a in atoms:
            if compatible([a]) and not (a[1][0] == R and a[2] == "fact" and a[1][1] in extra.get("fail", ())):
                run_items((a,), **extra)
# two different results for one order, beside a negative
for tail in ([(L, MISSING)], [(T, MISSING)], [(L, BOOM)], [(R, MISSING)]):
    # order_008 is allowed today and denied five years later: the two checks really differ
    answer = answer_for([(R, OWN[-1]), (R, OWN[-1]), *tail], flip=(OWN[-1],), raising=(BOOM,))
    if "gave different results" not in answer:
        broken("PROBE-SETUP", tail[0], answer)
    judge((("differs", tail[0]), {}), answer, [OWN[-1], MISSING], negative=tail[0][1] == MISSING,
          unknown=True)
    print(f"--- differs + {tail[0]}\n{answer}")

# foreign equals missing, in every pair that contains a missing check
for first, second in itertools.product(atoms, repeat=2):
    pair = (first, second)
    if not compatible(pair) or not any(i[0].endswith(":missing") for i in pair):
        continue
    swapped = [(i[1][0], FOREIGN_ID) if i[0].endswith(":missing") else i[1] for i in pair]
    COUNT += 1
    a = answer_for([i[1] for i in pair], **merge(first[3], second[3]))
    b = answer_for(swapped, **merge(first[3], second[3]))
    if a != b:
        broken("NO-ORACLE", (first[0], second[0]), a + "\n--\n" + b)

print(f"\nown orders: {OWN}; atoms: {len(atoms)}; answers judged: {COUNT}")
for prop, items in BROKEN.items():
    print(f"\n## BROKEN {prop}: {len(items)}")
    for where, answer in items[:3]:
        print(f"  {where}\n    " + answer.replace("\n", "\n    "))

print("\n## Observed answers without any named order (read by the reviewer, not judged)")
for label, checks, kw in (
    ("lookup missing + lookup missing", [(L, "order_0001"), (L, "order_0002")], {}),
    ("refund missing + lookup missing", [(R, "order_0001"), (L, "order_0002")], {}),
    ("refund raises + lookup missing", [(R, BOOM), (L, MISSING)], {"raising": (BOOM,)}),
    ("refund missing + lookup raises", [(R, MISSING), (L, BOOM)], {"raising": (BOOM,)}),
    ("lookup missing + lookup raises", [(L, MISSING), (L, BOOM)], {"raising": (BOOM,)}),
):
    print(f"--- {label}\n{answer_for(checks, **kw)}")
print("\n## Observed: an unknown refund check for another number beside a found order")
print(answer_for([(L, OWN[0]), (R, BOOM)], raising=(BOOM,)))

print(f"\nRESULT: {'all properties held' if not BROKEN else 'BROKEN ' + ', '.join(BROKEN)}")
sys.exit(1 if BROKEN else 0)
