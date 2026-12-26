"""D127/D128: an order can be named by an answer that confirms nothing about it.

``test_compositional_integrity.py`` counts as "named" only a confirmed fact. The product counts every
sentence that carries an order number, including the two that state an UNKNOWN result
(``refund.no_decision_order``, ``refund.differs``). The reviewer's mutant J1 (MIS-0033) used that gap.

Three levels, all deterministic, no model judges any text:

* final answer      the sentences are written out ON PURPOSE and the whole answer is compared;
* allow-list        beside any named order, a sentence that names none must be one listed here, so a
                    NEW wording of an ambiguous sentence fails too, not only the three old literals;
* templates         every order-bearing template triggers composition, and every other order sentence
                    of the catalogue has a declared treatment.

These fix the wording of the one English catalogue. They do not prove that an arbitrary rephrasing in
natural language is unambiguous.
"""

from __future__ import annotations

import re

import pytest

from hermes_capabilities.messages import Message
from hermes_capabilities.outcomes import journal_scope
from hermes_capabilities.supportops import capability
from hermes_capabilities.supportops.templates import EN
from hermes_capabilities.supportops.tools import support_tools, with_tool
from supportops_agent.business.policy import RefundPolicyEngine
from supportops_agent.business.refund_evaluation import default_refund_evaluator
from supportops_agent.business.refund_facts import VerifiedRefundFactsProvider
from supportops_agent.business.store import SupportStore

from .test_compositional_integrity import (
    ALONE,
    BESIDE,
    NEEDS_NUMBER,
    NO_DECISION,
    READ_UNAVAILABLE,
    READ_UNAVAILABLE_SOME,
    REFUND_UNAVAILABLE,
    REFUND_UNAVAILABLE_SOME,
)
from .test_subject_binding import _worker, deny
from .test_supportops_composition import Classified, order, run, ticket

ELIGIBILITY, LOOKUP, TRACKING = "check_refund_eligibility", "lookup_order", "get_order_tracking"

# the order each scenario names without a confirmed result about it
UNDECIDED, FLIPPED = "order_001", "order_008"
MISSING, FOREIGN, BOOM = "order_0001", "order_002", "order_777"


def no_decision(ref):
    return (f"We could not make a final refund decision automatically for order {ref}, "
            "and this assistant has not issued a refund.")


def differs(ref):
    return f"The refund checks for order {ref} gave different results, so no refund decision is stated for it."


ORDER_ID = re.compile(r"order_\d")

# every sentence without an order number that may stand beside one
UNBOUND_BESIDE_NAMED = frozenset({
    BESIDE["read"], BESIDE["refund"], READ_UNAVAILABLE_SOME, REFUND_UNAVAILABLE, REFUND_UNAVAILABLE_SOME,
    NO_DECISION, NEEDS_NUMBER,
})


@pytest.fixture(autouse=True)
def _own_context():
    with journal_scope():
        yield


@pytest.fixture(params=["policy_error", "facts_unavailable"])
def refund_faults(request, monkeypatch):
    """Real handlers. For UNDECIDED the policy engine or the facts provider raises; for FLIPPED every
    second evaluation is five years later, so two checks of one order disagree."""

    real_evaluate, real_facts = RefundPolicyEngine.evaluate, VerifiedRefundFactsProvider.get_refund_facts
    seen = []

    def evaluate(self, *, facts, today):
        if facts.order_id == UNDECIDED and request.param == "policy_error":
            raise RuntimeError("engine")
        if facts.order_id == FLIPPED:
            seen.append(None)
            if len(seen) % 2 == 0:
                today = today.replace(year=today.year + 5)
        return real_evaluate(self, facts=facts, today=today)

    def get_refund_facts(self, order_id):
        if order_id == UNDECIDED and request.param == "facts_unavailable":
            raise RuntimeError("facts")
        return real_facts(self, order_id)

    monkeypatch.setattr(RefundPolicyEngine, "evaluate", evaluate)
    monkeypatch.setattr(VerifiedRefundFactsProvider, "get_refund_facts", get_refund_facts)
    return request.param


def _raising_reads(store):
    tools = support_tools(store)
    for name in (ELIGIBILITY, LOOKUP, TRACKING):
        (spec,) = [t for t in tools if t.name == name]

        def handler(*, _real=spec.handler, **kwargs):
            if kwargs.get("order_id") == BOOM:
                raise RuntimeError("system of record unavailable")
            return _real(**kwargs)

        tools = with_tool(tools, name, handler=handler)
    return tools


def answer_for(calls, *, policy=None):
    """``calls``: (tool, order). ``policy``: the order the policy step is asked about."""

    store = SupportStore()
    kwargs = {"store": store, "tools": _raising_reads(store)}
    if policy is not None:
        kwargs.update(refund_evaluator=default_refund_evaluator(store),
                      classifier=Classified(["refund_request"], order_id=policy))
    with journal_scope():
        return run([order(tool, ref) for tool, ref in calls], who=ticket(order=None), **kwargs)[0]


def check(calls, expected, *, policy=None):
    answer = answer_for(calls, policy=policy)
    said = answer.split("\n")
    where = f"calls={calls} policy={policy}\n{answer}"
    assert ORDER_ID.search(answer), f"INV-NAMED-SETUP {where}"
    unbound = {line for line in said if not ORDER_ID.search(line)}
    assert unbound <= UNBOUND_BESIDE_NAMED, f"INV-NAMED-CROSS-SOURCE {where}"
    assert sorted(said) == sorted(expected), f"INV-NAMED-ANSWER {where}"
    assert not re.search(rf"\b({MISSING}|{FOREIGN}|{BOOM})\b", answer), f"INV-NAMED-NO-DISCLOSURE {where}"
    return answer


# the unknown result that names an order: how it is produced, what it says
SOURCES = {
    "no-decision": ([(ELIGIBILITY, UNDECIDED)], no_decision(UNDECIDED)),
    "differs": ([(ELIGIBILITY, FLIPPED)] * 2, differs(FLIPPED)),
}
# the other check of the same run -> the sentence it adds
BESIDE_IT = {
    "lookup-missing": ([(LOOKUP, MISSING)], BESIDE["read"]),
    "lookup-foreign": ([(LOOKUP, FOREIGN)], BESIDE["read"]),
    "tracking-missing": ([(TRACKING, MISSING)], BESIDE["read"]),
    "eligibility-missing": ([(ELIGIBILITY, MISSING)], BESIDE["refund"]),
    "eligibility-foreign": ([(ELIGIBILITY, FOREIGN)], BESIDE["refund"]),
    "lookup-raises": ([(LOOKUP, BOOM)], READ_UNAVAILABLE_SOME),
    "tracking-raises": ([(TRACKING, BOOM)], READ_UNAVAILABLE_SOME),
    "eligibility-raises": ([(ELIGIBILITY, BOOM)], REFUND_UNAVAILABLE_SOME),
}


@pytest.mark.parametrize("other", BESIDE_IT)
@pytest.mark.parametrize("source", SOURCES)
def test_beside_a_named_unknown_result(refund_faults, source, other):
    calls, sentence = SOURCES[source]
    more, added = BESIDE_IT[other]
    check(calls + more, [sentence, added])
    # the order of retrieval does not change what is said
    check(more + calls, [sentence, added])


@pytest.mark.parametrize("source", SOURCES)
def test_negative_and_unknown_together_beside_a_named_unknown_result(refund_faults, source):
    calls, sentence = SOURCES[source]
    check(calls + [(LOOKUP, MISSING), (TRACKING, BOOM), (ELIGIBILITY, FOREIGN)],
          [sentence, BESIDE["read"], BESIDE["refund"], READ_UNAVAILABLE_SOME])


@pytest.mark.parametrize("source", SOURCES)
def test_foreign_and_missing_stay_indistinguishable_beside_a_named_unknown(refund_faults, source):
    calls, _ = SOURCES[source]
    for tool in (ELIGIBILITY, LOOKUP, TRACKING):
        assert (answer_for(calls + [(tool, FOREIGN)])
                == answer_for(calls + [(tool, MISSING)])), "INV-NAMED-NO-ORACLE"


@pytest.mark.parametrize("other, added, alone", [
    ([(LOOKUP, MISSING)], [BESIDE["read"]], [ALONE["read"]]),
    ([(TRACKING, FOREIGN)], [BESIDE["read"]], [ALONE["read"]]),
    ([(LOOKUP, BOOM)], [READ_UNAVAILABLE_SOME], [READ_UNAVAILABLE]),
    ([(LOOKUP, MISSING), (TRACKING, BOOM)], [BESIDE["read"], READ_UNAVAILABLE_SOME],
     [ALONE["read"], READ_UNAVAILABLE_SOME]),
], ids=["missing", "foreign", "raises", "missing+raises"])
def test_the_policy_step_without_a_decision(refund_faults, other, added, alone):
    """The step verifies the order before the engine runs, so an engine error names it; unavailable
    facts leave it unnamed, and then the sentences keep their own wording."""

    if refund_faults == "policy_error":
        check(other, [no_decision(UNDECIDED), *added], policy=UNDECIDED)
    else:
        said = answer_for(other, policy=UNDECIDED).split("\n")
        assert sorted(said) == sorted([NO_DECISION, *alone]), "INV-NAMED-ANSWER nothing is named"


@pytest.mark.parametrize("source", SOURCES)
def test_a_confirmed_order_is_kept_beside_a_named_unknown_and_a_negative(refund_faults, source):
    calls, sentence = SOURCES[source]
    other = "order_008" if source == "no-decision" else "order_001"
    confirmed = answer_for([(LOOKUP, other)]).split("\n")
    check(calls + [(LOOKUP, other), (TRACKING, MISSING)], [sentence, *confirmed, BESIDE["read"]])


def test_on_the_worker_path(refund_faults):
    answer = _worker([order(ELIGIBILITY, UNDECIDED), order(LOOKUP, MISSING)])
    assert answer == "\n".join([no_decision(UNDECIDED), BESIDE["read"]]), "INV-NAMED-CROSS-SOURCE"


@pytest.mark.parametrize("decision", ["allow", "deny", "exception_eligible", "human_review"])
def test_every_eligibility_decision_counts_as_named(decision):
    store = SupportStore()
    tools = with_tool(support_tools(store), ELIGIBILITY,
                      handler=lambda **kw: {"outcome": "evaluated", "decision": decision})
    with journal_scope():
        answer = run([order(ELIGIBILITY, "order_001"), order(LOOKUP, MISSING)], store=store, tools=tools)[0]
    named, negative = answer.split("\n")
    assert ORDER_ID.search(named), "INV-NAMED-SETUP"
    if decision == "deny":
        assert named == deny("order_001"), "INV-NAMED-ANSWER"
    assert negative == BESIDE["read"], "INV-NAMED-CROSS-SOURCE"


# --- structured level: selected templates ----------------------------------------------------------

ORDER_SENTENCES = [i for i in EN if i.split(".")[0] in ("order", "tracking", "refund")]
NAMING = [i for i in ORDER_SENTENCES if "{order}" in EN[i]]
REWRITTEN = {
    "order.not_found": "order.not_found_some",
    "order.unavailable": "order.unavailable_some",
    "refund.order_not_found": "refund.order_not_found_some",
}
# sentences without an order number that are not rewritten, each because it speaks of no particular
# order's result (L2/L4 describe the usability cost)
UNCHANGED = {
    *REWRITTEN.values(), "refund.unavailable", "refund.unavailable_some", "refund.no_decision",
    "refund.needs_order_number", "refund.order_conflict",
}


def test_every_order_sentence_of_the_catalogue_has_a_declared_treatment():
    """A new template forces a decision: does it name the order, is it rewritten, or may it stay?"""

    assert set(ORDER_SENTENCES) - set(NAMING) == set(REWRITTEN) | UNCHANGED, "INV-NAMED-DECLARED"


@pytest.mark.parametrize("naming", NAMING)
def test_every_order_bearing_template_triggers_composition(naming):
    lines = [Message(naming, {"order": "order_001"}), *map(Message, REWRITTEN)]
    assert [m.id for m in capability._compositional(lines)] == [naming, *REWRITTEN.values()], "INV-NAMED-TRIGGER"


def test_without_a_named_order_no_template_is_replaced():
    lines = [Message(i) for i in REWRITTEN]
    assert capability._compositional(lines) == lines, "INV-NAMED-TRIGGER"
