"""TD-008: a repeated ``create_support_case`` (real handler, real store) is neither new nor failed."""

from __future__ import annotations

import pytest

from hermes_capabilities.supportops.capability import (
    CASE_EXISTING_STATEMENT,
    CASE_FAILED_STATEMENT,
    CASE_UNKNOWN_STATEMENT,
)
from hermes_capabilities.supportops.tools import support_tools, with_tool

from .scripted import Scripted
from .test_supportops_outcomes import CASE, agent, ticket

CLAIM = "I've opened a support case for you."


def test_a_repeated_case_is_reported_as_existing_not_as_failed_or_new():
    a = agent([CASE], CLAIM)
    assert a.run(ticket()) == CLAIM
    (case_id,) = a.store.cases_snapshot()

    a.client = Scripted([CASE], CLAIM)
    second = a.run(ticket())
    assert list(a.store.cases_snapshot()) == [case_id], "INV-REPEAT-STORE: a second case was written"
    assert CASE_FAILED_STATEMENT not in second, "INV-REPEAT-NOT-FAILED: existing case reported as failure"
    assert CLAIM not in second, "INV-REPEAT-NOT-NEW: creation claimed for an existing case"
    assert second == CASE_EXISTING_STATEMENT.format(ref=case_id), "INV-REPEAT-STATEMENT"
    assert a.last_run.steps[-1].output["support_case_state"] == "completed", "INV-REPEAT-STATE"


def test_two_identical_calls_in_one_run_still_back_the_creation():
    a = agent([CASE, CASE], CLAIM)
    assert a.run(ticket()) == CLAIM and len(a.store.cases_snapshot()) == 1, "INV-SAME-RUN-CREATED"


@pytest.mark.parametrize("answer,line", [
    ({"outcome": "ticket_context_required"}, CASE_FAILED_STATEMENT),
    ({"outcome": "identity_verification_required"}, CASE_FAILED_STATEMENT),
    ({"outcome": "existing", "case": {"case_id": "case_1"}}, CASE_UNKNOWN_STATEMENT),
    ({"outcome": "queued"}, CASE_UNKNOWN_STATEMENT),
    ({"outcome": "created"}, CASE_UNKNOWN_STATEMENT),
    (None, CASE_UNKNOWN_STATEMENT),
], ids=["no-ticket", "no-identity", "not-a-store-word", "new-word", "no-record", "none"])
def test_only_the_handlers_own_words_are_read(answer, line):
    tools = with_tool(support_tools(), "create_support_case", handler=lambda **_: answer)
    assert agent([CASE], "Sorry.", tools=tools).run(ticket()) == f"Sorry.\n\n{line}", "INV-KNOWN-ANSWERS-ONLY"
