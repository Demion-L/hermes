"""Targeted acceptance: independent A-1 probes (real handler, real store, own fake model).

Every scenario prints the store size, the journal report and the answer, and checks three things
against a ledger of what the handler REALLY did (which the application cannot see):

* denial:   no sentence denies an effect this run really had;
* creation: no sentence says/passes "created" for a case this run did not create;
* presence: a case the journal confirmed is never dropped from an answer built from statements.

Run: ``.venv/bin/python docs/hermes/ver-002/research/experiments/targeted_a1_probes.py``
"""

from __future__ import annotations

import json
from types import SimpleNamespace

from hermes_capabilities import outcomes as oc
from hermes_capabilities.supportops.agent import SupportAgent
from hermes_capabilities.supportops.authorization import support_agent_context
from hermes_capabilities.supportops.capability import SupportComposer
from hermes_capabilities.supportops.tools import support_tools, with_tool
from supportops_agent.business.store import SupportStore
from supportops_agent.business.support_tools import create_support_case
from supportops_agent.models import SupportTicket

TOOL = "create_support_case"
CLAIM = "I've opened a support case for you."
REPLIES = {"empty": "", "claim": CLAIM, "never": "A technician is on the way.", "plain": "Sorry about that."}
DENIALS = ("no new case was created", "already on record", "attempt to create a support case failed")
USAGE = SimpleNamespace(input_tokens=1, output_tokens=1, total_tokens=2)


class Model:
    """One tool call per turn, one turn per element of ``reasons``; then the final text."""

    def __init__(self, reasons, text):
        self.todo, self.text, self.responses = list(reasons), text, SimpleNamespace(create=self._create)

    def _create(self, **kw):
        if "previous_response_id" not in kw:
            self.left = list(self.todo)
        if self.left:
            args = json.dumps({"reason": self.left.pop(0), "priority": "low"})
            call = SimpleNamespace(type="function_call", name=TOOL, arguments=args, call_id=f"c{len(self.left)}")
            return SimpleNamespace(id="r", output=[call], output_text="", usage=USAGE)
        return SimpleNamespace(id="r", output=[], output_text=self.text, usage=USAGE)


def tools(store, behaviours, effects):
    """ok | write_raise | raise | weird (writes, answers nonsense) | refuse (writes nothing)."""

    left = list(behaviours)

    def handler(**kwargs):
        step = left.pop(0)
        if step == "raise":
            raise TimeoutError("synthetic")
        if step == "refuse":
            return {"outcome": "identity_verification_required"}
        before = set(store.cases_snapshot())
        result = create_support_case(store, **kwargs)
        effects.extend(set(store.cases_snapshot()) - before)
        if step == "write_raise":
            raise TimeoutError("synthetic")
        return {"outcome": "queued"} if step == "weird" else result

    return with_tool(support_tools(store), TOOL, handler=handler)


def seed(store, reason, customer="customer_001", ticket="ticket_1"):
    out = create_support_case(store, reason, "low", trusted_customer_id=customer, trusted_ticket_id=ticket)
    return out["case"]["case_id"]


SEEN: list = []
_compose = SupportComposer.compose


def _spy(self, outcomes, llm_text):
    SEEN.append(oc.journal_of(outcomes))
    return _compose(self, outcomes, llm_text)


SupportComposer.compose = _spy


def run(store, calls, reply, *, customer="customer_001"):
    """``calls``: list of (behaviour, reason). Returns answer, report, state, ids this run created."""

    effects: list[str] = []
    agent = SupportAgent(
        Model([r for _, r in calls], reply),
        context=support_agent_context(),
        tools=tools(store, [b for b, _ in calls], effects),
        store=store,
    )
    answer = agent.run(SupportTicket(ticket_id="ticket_1", customer_id=customer, message="My item is damaged"))
    return answer, SEEN[-1].report(TOOL), agent.last_run.steps[-1].output.get("support_case_state"), effects


FAILURES: list[str] = []


def check(name, store, answer, report, effects, reply):
    bad = []
    if effects:
        for denial in DENIALS[:2]:
            for ref in effects:
                if any(ref in line and denial in line for line in answer.splitlines()):
                    bad.append(f"denial of a case this run created: {denial!r} {ref}")
    else:
        if CLAIM in answer:
            bad.append("model claim of creation passed although this run created nothing")
    for ref in report.existing:
        if ref in effects:
            bad.append(f"created in this run but in existing: {ref}")
    if answer != reply:  # statements were added or replaced the text
        for ref in report.refs:
            if ref not in answer and (report.unknown or reply not in answer):
                bad.append(f"confirmed record lost from the answer: {ref}")
    if not set(report.refs) <= set(store.cases_snapshot()):
        bad.append("ref not in the store")
    FAILURES.extend(f"{name}: {b}" for b in bad)


A, B = "damaged item", "late delivery"
SCENARIOS = {
    # name: (seeded reasons, calls)
    "S01 created by this run": ((), [("ok", A)]),
    "S02 existed before the run": ((A,), [("ok", A)]),
    "S03 repeat in the same run": ((), [("ok", A), ("ok", A)]),
    "S04 write+raise, no retry": ((), [("write_raise", A)]),
    "S05 write+raise, retry (A-1)": ((), [("write_raise", A), ("ok", A)]),
    "S06 raise(no write), ok = created now": ((), [("raise", A), ("ok", A)]),
    "S07 older case, raise, ok = time unknown": ((A,), [("raise", A), ("ok", A)]),
    "S08 unknown result, retry": ((), [("weird", A), ("ok", A)]),
    "S09 confirmed, then write+raise (same case)": ((), [("ok", A), ("write_raise", A)]),
    "S10 confirmed, then raise": ((), [("ok", A), ("raise", A)]),
    "S11 confirmed A, then write+raise B": ((), [("ok", A), ("write_raise", B)]),
    "S12 write+raise, refused, ok": ((), [("write_raise", A), ("refuse", A), ("ok", A)]),
    "S13 refused then ok": ((), [("refuse", A), ("ok", A)]),
    "S14 old A found, B created": ((A,), [("ok", A), ("ok", B)]),
    "S15 old A found, B write+raise": ((A,), [("ok", A), ("write_raise", B)]),
}


def main() -> int:
    for name, (seeded, calls) in SCENARIOS.items():
        for label, reply in REPLIES.items():
            store = SupportStore()
            for reason in seeded:
                seed(store, reason)
            answer, report, state, effects = run(store, calls, reply)
            check(f"{name} [{label}]", store, answer, report, effects, reply)
            if label in ("empty", "claim"):
                print(f"{name} [{label}]\n  store={len(store.cases_snapshot())} created={len(effects)} "
                      f"refs={len(report.refs)} existing={len(report.existing)} unknown={report.unknown} "
                      f"failed={report.failed} state={state}\n  {answer!r}")

    print("\n-- another run on the same store")
    store = SupportStore()
    run(store, [("write_raise", A)], "")
    answer, report, state, effects = run(store, [("ok", A)], "")
    print(f"  after a lost write: existing={report.existing} unknown={report.unknown} {answer!r}")
    check("S16 other run", store, answer, report, effects, "")

    print("\n-- same ticket id, another customer (library path; B-1 of the review)")
    for label, reason in (("same reason", A), ("other reason", B)):
        store = SupportStore()
        foreign = seed(store, A)
        for behaviours in ([("ok", reason)], [("raise", reason), ("ok", reason)]):
            fresh = SupportStore()
            foreign = seed(fresh, A)
            answer, report, state, _ = run(fresh, behaviours, "", customer="customer_002")
            print(f"  {label}, {[b for b, _ in behaviours]}: foreign named={foreign in answer} {answer!r}")
        answer, report, state, _ = run(store, [], CLAIM, customer="customer_002")
        print(f"  {label}, no call, claim: foreign named={foreign in answer}")

    print("\nFAILURES:", FAILURES or "none")
    return 1 if FAILURES else 0


if __name__ == "__main__":
    raise SystemExit(main())
