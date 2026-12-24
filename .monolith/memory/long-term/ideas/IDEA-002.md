---
type: idea
id: "IDEA-002"
title: "Property Maintenance: final answer claims a technician will be dispatched when no work order exists"
status: inbox
createdAt: "2026-12-24T17:51:46.249Z"
context: "src/hermes_capabilities/property_maintenance/{composer.py,urgency.py,capability.py,factory.py}"
kind: todo
operationId: "hermes-gov-001.pm-emergency-claim"
todoType: bug
priority: high
source: "HERMES-GOV-001 pre-finalization review, 2026-12-24"
project: "hermes"
evidence: []
proposal: true
---

## Description

CONFIRMED at 73266b1 (synthetic data, fake/demo model only; no real customers).

Behaviour. composer.compose_final_answer prefixes a fixed line chosen only by triage urgency, before the model text, regardless of what tools did. Emergency: "This is an emergency. A technician will be dispatched within 2 hours; ...". create_emergency_work_order has requires_approval=True and there is no approval channel, so it is always blocked (APPROVAL_MISSING).

Observed (library runtime, scripted model): emergency tool called and blocked -> work_orders=0, escalations=0; model calls no tool -> work_orders=0, escalations=0; model escalates -> work_orders=0, escalations=1. In all three the answer says a technician will be dispatched. Routine answer says "We will schedule it within 120 hours" with no work order.

Observed (service worker path, the real demo): seed, then `python -m hermes_demo submit demo-c "There is a strong gas smell in my kitchen" --customer R-900 --order U-101 --profile maintenance`, `python -m hermes_demo.worker --drain`, `show` -> status=completed, answer starts with the dispatch claim; DemoClient calls only get_unit_details.

Related (assess_urgency, keyword based, English only): "Сильно пахнет газом на кухне", "Water is leaking through the ceiling", "There is a fire in my flat" -> urgent/unclassified, 24h, no emergency advice. In the service path outside_temp_c is None, so the cold-weather no-heat rule is unreachable.

Tests: tests/property_maintenance/test_runtime_integration.py::test_emergency_work_order_blocked_without_approval_no_side_effect and dataset scenario pm-001 assert the claim text TOGETHER with zero work orders, i.e. they currently lock in the behaviour. The Evaluation Harness does not check that claimed actions happened.

Risk. A real resident would wait for a technician nobody was asked to send, with no record and no human notified; for gas, flooding or electrical hazards this is a safety and liability risk. Must be resolved before any real use (treat as critical then).

Not fixed in HERMES-GOV-001 (business code is out of scope).
