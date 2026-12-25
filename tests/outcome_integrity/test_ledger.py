"""``ActionLedger``: only the handler's own answer can make an action "completed"."""

from __future__ import annotations

import pytest
from pydantic import BaseModel

from hermes_capabilities.outcomes import ActionLedger, Outcome
from hermes_core.tools import ToolSpec

SUBJECT = ("s", "r1")


class Args(BaseModel):
    pass


def observed(answer, *, params=("who", "what")):
    def handler(**_):
        if isinstance(answer, BaseException):
            raise answer
        return answer

    ledger = ActionLedger()
    spec = ToolSpec("t", "d", Args, handler, trusted_params={"who": "a", "what": "b"})
    return ledger, ledger.observe(spec, "x", params, lambda r: r.get("ref")).handler


def call(answer, **kwargs):
    ledger, handler = observed(answer)
    try:
        handler(**(kwargs or {"who": "s", "what": "r1"}))
    except BaseException:  # noqa: BLE001
        pass
    return ledger.report("x", SUBJECT)


@pytest.mark.parametrize("answer,state", [
    ({"ref": "R-1"}, Outcome.COMPLETED),
    ({}, Outcome.FAILED),
    (None, Outcome.UNKNOWN),
    ("done", Outcome.UNKNOWN),
    ({"ref": 7}, Outcome.UNKNOWN),
    (TimeoutError(), Outcome.UNKNOWN),
    (KeyboardInterrupt(), Outcome.UNKNOWN),
])
def test_states(answer, state):
    assert call(answer).state is state


def test_never_called_is_not_performed_and_no_subject_is_unknown():
    ledger, _ = observed({"ref": "R-1"})
    assert ledger.report("x", SUBJECT).state is Outcome.NOT_PERFORMED
    for bad in (None, (), ("s", None), ("s", ""), "s"):
        assert ledger.report("x", bad).state is Outcome.UNKNOWN


def test_an_unattributable_call_confirms_nothing():
    assert call({"ref": "R-1"}, who=None, what="r1").completed is False


def test_the_subject_must_be_trusted_not_a_model_argument():
    with pytest.raises(ValueError):
        observed({}, params=("reason",))
