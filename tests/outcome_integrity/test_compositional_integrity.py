"""D119/D120 Compositional Integrity: individually justified statements must not compose into an
unjustified conclusion (BL-3).

The WHOLE answer is checked, for combinations of sources. The invariants:

* INV-COMP-CROSS-SOURCE  beside a named order no "not found" / "not retrieved" speaks of "the number"
  or "the order": whichever source named it;
* INV-COMP-NO-LINK       a negative sentence names no order;
* INV-COMP-FACTS-KEPT    every confirmed statement survives the negative and unknown results;
* INV-COMP-NEGATIVE-KEPT a negative result is not dropped to avoid the ambiguity;
* INV-COMP-NO-DISCLOSURE an unverified or foreign identifier never appears;
* INV-COMP-ANSWER        the answer consists of exactly the expected sentences.

Negative and unknown sentences are written out ON PURPOSE, not taken from the catalogue. Confirmed
sentences come from a run of that single call, which the single-source tests pin down.
"""

from __future__ import annotations

import functools
import itertools
import re

import pytest

from hermes_capabilities.outcomes import journal_scope
from hermes_capabilities.supportops.authorization import ExecutionContext
from hermes_capabilities.supportops.tools import support_tools, with_tool
from hermes_core.authorization import AllowListPolicy
from supportops_agent.business.refund_evaluation import default_refund_evaluator
from supportops_agent.business.store import SupportStore

from .test_subject_binding import _worker, allow, deny
from .test_supportops_composition import Classified, order, run, ticket

ELIGIBILITY, LOOKUP, TRACKING = "check_refund_eligibility", "lookup_order", "get_order_tracking"
TOOLS = (ELIGIBILITY, LOOKUP, TRACKING)
READS = (LOOKUP, TRACKING)

# state of one check -> the argument the model sends
ARGUMENT = {
    "A": "order_001",        # own order, policy denies
    "B": "order_008",        # another own order, policy allows
    "missing": "order_0001",  # a search identifier close to a confirmed one
    "foreign": "order_002",
    "unknown": "order_777",  # the handler raises
    "denied": "order_001",   # the tool is not in the allow-list
}
CONFIRMED, NOT_FOUND = ("A", "B"), ("missing", "foreign")
NEVER_SHOWN = re.compile(r"order_(002|0001|777)\b")
ORDER_ID = re.compile(r"order_\d")
NEGATION = re.compile(r"could not find|did not match|could not be found")

# --- negative and unknown sentences --------------------------------------------------------------

BESIDE_SUFFIX = " This does not change the confirmed information about any order named in this reply."
ALONE = {
    "read": ("For the order number that was checked, we could not find a matching order on your account. "
             "This says nothing about any other order number."),
    "refund": ("For the order number that was checked, we could not find a matching order on your account. "
               "No refund decision has been made. This says nothing about any other order number."),
}
BESIDE = {
    "read": "At least one order number that was checked did not match an order on your account." + BESIDE_SUFFIX,
    "refund": ("At least one order number that was checked for a refund did not match an order on your account, "
               "and that check produced no refund decision." + BESIDE_SUFFIX),
}
READ_UNAVAILABLE = "We could not retrieve the order information right now."
READ_UNAVAILABLE_SOME = "At least one attempt to retrieve order information did not succeed."
REFUND_UNAVAILABLE = "We could not check refund eligibility right now."
REFUND_UNAVAILABLE_SOME = "At least one refund eligibility check did not return a result."
NO_DECISION = "We could not make a final refund decision automatically. This assistant has not issued a refund."
NEEDS_NUMBER = "To check refund eligibility we need your order number. No refund decision has been made."
NOTHING = ("I cannot confirm that any action was taken: no support case is confirmed for this request "
           "and nobody is confirmed as notified.")

UNBOUND_SINGULAR = frozenset([*ALONE.values(), READ_UNAVAILABLE])


@pytest.fixture(autouse=True)
def _own_context():
    with journal_scope():
        yield


def _store_and_tools():
    store = SupportStore()
    tools = support_tools(store)
    for name in TOOLS:
        (spec,) = [t for t in tools if t.name == name]

        def handler(*, _real=spec.handler, **kwargs):
            if kwargs.get("order_id") == ARGUMENT["unknown"]:
                raise RuntimeError("system of record unavailable")
            return _real(**kwargs)

        tools = with_tool(tools, name, handler=handler)
    return store, tools


def answer_for(calls, *, policy_state=None, id_from="classifier"):
    """``calls``: (tool, state) in order. ``policy_state``: what the policy step is asked about."""

    store, tools = _store_and_tools()
    kwargs = {}
    denied = {tool for tool, state in calls if state == "denied"}
    if denied:
        kwargs.update(policy=AllowListPolicy(), context=ExecutionContext(
            agent_id="a", allowed_tools=frozenset({*TOOLS, "lookup_customer"} - denied)))
    who = ticket(order=None)
    if policy_state is not None:
        asked = None if policy_state == "no_order" else ARGUMENT["A" if policy_state == "unavailable" else policy_state]
        evaluator = default_refund_evaluator(store)
        if policy_state == "unavailable":
            def unavailable(_):
                raise RuntimeError("facts unavailable")
            evaluator.provider.get_refund_facts = unavailable
        who = ticket(order=asked if id_from == "ticket" else None)
        kwargs.update(refund_evaluator=evaluator, classifier=Classified(
            ["refund_request"], order_id=asked if id_from == "classifier" else None))
    with journal_scope():
        return run([order(tool, ARGUMENT[state]) for tool, state in calls],
                   store=store, tools=tools, who=who, **kwargs)[0]


@functools.cache
def confirmed_sentences(tool, state):
    return tuple(answer_for([(tool, state)]).split("\n"))


def expectation(calls, policy_state):
    """(confirmed sentences, negative kinds, other sentences) that the sources justify."""

    live = [(tool, state) for tool, state in calls if state != "denied"]
    confirmed, negatives, other = [], set(), []

    refunds = [state for tool, state in live if tool == ELIGIBILITY]
    if policy_state is not None:  # the policy step speaks for the refund question
        if policy_state in CONFIRMED:
            confirmed.append(deny("order_001") if policy_state == "A" else allow("order_008"))
        elif policy_state in NOT_FOUND:
            negatives.add("refund")
        else:
            other.append(NEEDS_NUMBER if policy_state == "no_order" else NO_DECISION)
    else:
        for state in refunds:
            if state in CONFIRMED:
                confirmed += confirmed_sentences(ELIGIBILITY, state)
            elif state in NOT_FOUND:
                negatives.add("refund")
        if "unknown" in refunds:
            other.append(REFUND_UNAVAILABLE if set(refunds) == {"unknown"} else REFUND_UNAVAILABLE_SOME)

    reads = [(tool, state) for tool, state in live if tool in READS]
    for tool, state in reads:
        if state in CONFIRMED:
            confirmed += confirmed_sentences(tool, state)
        elif state in NOT_FOUND:
            negatives.add("read")
    if any(state == "unknown" for _, state in reads):
        answered = confirmed or any(state != "unknown" for _, state in reads)
        other.append(READ_UNAVAILABLE_SOME if answered else READ_UNAVAILABLE)
    return confirmed, negatives, other


def check(calls, policy_state=None, id_from="classifier"):
    answer = answer_for(calls, policy_state=policy_state, id_from=id_from)
    said = answer.split("\n")
    confirmed, negatives, other = expectation(calls, policy_state)
    where = f"calls={calls} policy={policy_state}/{id_from}\n{answer}"

    assert not NEVER_SHOWN.search(answer), f"INV-COMP-NO-DISCLOSURE {where}"
    assert set(confirmed) <= set(said), f"INV-COMP-FACTS-KEPT {where}"
    if confirmed:
        assert not UNBOUND_SINGULAR & set(said), f"INV-COMP-CROSS-SOURCE {where}"
    assert not [line for line in said if NEGATION.search(line) and ORDER_ID.search(line)], f"INV-COMP-NO-LINK {where}"
    wording = BESIDE if confirmed else ALONE
    assert {wording[kind] for kind in negatives} <= set(said), f"INV-COMP-NEGATIVE-KEPT {where}"
    expected = {*confirmed, *(wording[kind] for kind in negatives), *other} or {NOTHING}
    assert sorted(said) == sorted(expected), f"INV-COMP-ANSWER {where}"
    return answer


# --- the combinations of BL-3 ----------------------------------------------------------------------

BL3 = {
    "eligibility-A+lookup-missing": ([(ELIGIBILITY, "A"), (LOOKUP, "missing")], None, "classifier"),
    "eligibility-A+tracking-missing": ([(ELIGIBILITY, "A"), (TRACKING, "missing")], None, "classifier"),
    "eligibility-B+lookup-missing": ([(ELIGIBILITY, "B"), (LOOKUP, "missing")], None, "classifier"),
    "policy-ticket-A+lookup-missing": ([(LOOKUP, "missing")], "A", "ticket"),
    "policy-classifier-B+lookup-missing": ([(LOOKUP, "missing")], "B", "classifier"),
    "lookup-A+eligibility-missing": ([(LOOKUP, "A"), (ELIGIBILITY, "missing")], None, "classifier"),
    "policy-missing+lookup-A": ([(LOOKUP, "A")], "missing", "ticket"),
}


@pytest.mark.parametrize("case", BL3.values(), ids=BL3)
def test_bl3_a_negative_of_one_source_beside_an_order_named_by_another(case):
    check(*case)


def test_bl3_the_minimal_counterexample_reads_exactly_so():
    answer = answer_for([(ELIGIBILITY, "A"), (LOOKUP, "missing")])
    assert answer == "\n".join([deny("order_001"), BESIDE["read"]]), "INV-COMP-ANSWER"


def test_bl3_on_the_worker_path():
    answer = _worker([order(ELIGIBILITY, "order_001"), order(LOOKUP, "order_0001")])
    assert answer == "\n".join([deny("order_001"), BESIDE["read"]]), "INV-COMP-CROSS-SOURCE"


def test_alone_a_negative_keeps_its_own_wording():
    """Control: what makes BL-3 is the composition, not the sentence."""

    assert answer_for([(LOOKUP, "missing")]) == ALONE["read"]
    assert answer_for([(ELIGIBILITY, "missing")]) == ALONE["refund"]


# --- the matrix ------------------------------------------------------------------------------------
# Excluded as unreachable:
# * one tool both denied and answering in one run: the allow-list is per tool, not per call;
# * "denied" for the policy step: it is a pre-step, not a tool behind the Gate;
# * the policy step with two orders: it evaluates one order per run.

CHECKS = [(tool, state) for tool in TOOLS for state in ARGUMENT]


def _reachable(calls):
    denied = {tool for tool, state in calls if state == "denied"}
    return not denied & {tool for tool, state in calls if state != "denied"}


def test_every_ordered_pair_of_checks():
    pairs = [list(p) for p in itertools.product(CHECKS, repeat=2) if _reachable(p)]
    assert len(pairs) == 18 * 18 - 30  # 3 tools x (1 denied x 5 other states) x 2 orders
    for calls in pairs:
        check(calls)


@pytest.mark.parametrize("tools", list(itertools.permutations(TOOLS)), ids=lambda t: "-".join(t))
def test_three_sources_in_one_run(tools):
    for states in itertools.product(("A", "missing", "unknown"), repeat=3):
        check(list(zip(tools, states)))


@pytest.mark.parametrize("calls", [
    [(ELIGIBILITY, "A"), (ELIGIBILITY, "B"), (LOOKUP, "missing")],
    [(ELIGIBILITY, "A"), (ELIGIBILITY, "B"), (ELIGIBILITY, "missing")],
    [(LOOKUP, "A"), (TRACKING, "B"), (ELIGIBILITY, "foreign")],
    [(LOOKUP, "missing"), (ELIGIBILITY, "missing"), (TRACKING, "A")],
], ids=["two-results+lookup", "two-results+refund", "two-reads+refund", "two-negatives+fact"])
def test_several_orders_and_both_outcomes(calls):
    check(calls)


POLICY_STATES = ("A", "B", "missing", "foreign", "no_order", "unavailable")


@pytest.mark.parametrize("id_from", ["classifier", "ticket"])
@pytest.mark.parametrize("policy_state", POLICY_STATES)
def test_policy_step_beside_the_tools(policy_state, id_from):
    check([], policy_state, id_from)
    for first in CHECKS:  # an eligibility call here shows that the tool's answer stays suppressed
        check([first], policy_state, id_from)
    for lookup, tracking in itertools.product(("A", "B", "missing", "unknown"), repeat=2):
        check([(LOOKUP, lookup), (TRACKING, tracking)], policy_state, id_from)


@pytest.mark.parametrize("policy_state", [None, "missing", "A"])
def test_foreign_and_missing_stay_indistinguishable_in_every_composition(policy_state):
    swap = {"missing": "foreign"}
    for first, second in itertools.product(CHECKS, repeat=2):
        calls = [first, second]
        if "missing" not in (first[1], second[1]) or not _reachable(calls):
            continue
        other = [(tool, swap.get(state, state)) for tool, state in calls]
        foreign_policy = swap.get(policy_state, policy_state)
        assert (answer_for(calls, policy_state=policy_state)
                == answer_for(other, policy_state=foreign_policy)), f"INV-COMP-NO-ORACLE {calls}"


@pytest.mark.parametrize("authority", [{"context": None}, {"policy": None}], ids=["no-context", "no-policy"])
def test_revoked_authority_leaves_nothing_to_compose(authority):
    calls = [order(ELIGIBILITY, "order_001"), order(LOOKUP, "order_0001")]
    assert run(calls, **authority)[0] == NOTHING, "INV-COMP-AUTHORITY"
