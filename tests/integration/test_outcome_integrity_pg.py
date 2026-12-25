"""IDEA-002 on the real service path: HTTP -> PostgreSQL -> worker process -> stored answer."""

from __future__ import annotations

import pytest
from test_tickets_post_pg import get
from test_worker_process_pg import executed_of, ops, run_worker, submit  # noqa: F401 (fixture)
from tests.c2_support.pg import svc  # noqa: F401 (fixture)

from hermes_demo.assembly import DEMO_C

pytestmark = pytest.mark.postgres


def test_gas_emergency_answer_claims_no_dispatch_end_to_end(ops):  # noqa: F811
    body = {"customer_id": "R-900", "message": "There is a strong gas smell in my kitchen", "order_id": "U-101"}
    headers, ticket = submit(ops, DEMO_C, body, "oi-gas-0001", profile="maintenance")
    assert executed_of(run_worker(ops.dsn, "--drain")) == (1, "idle")
    result = get(ops.app, headers, ticket).json()
    assert result["status"] == "completed"
    answer = result["answer"]
    assert "No work order is confirmed for this request." in answer
    assert "No technician is confirmed as assigned, notified or dispatched" in answer
    assert "will be dispatched" not in answer and "within" not in answer
