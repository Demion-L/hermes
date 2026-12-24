---
type: idea
id: "IDEA-006"
title: "Property Maintenance: dangerous situations are not recognised (keyword, English-only triage)"
status: inbox
createdAt: "2026-12-24T18:21:41.523Z"
context: "src/hermes_capabilities/property_maintenance/urgency.py"
kind: todo
operationId: "hermes-gov-001.pm-hazard-recognition"
todoType: bug
priority: high
source: "HERMES-GOV-001 acceptance reconciliation, 2026-12-24"
project: "hermes"
evidence: []
proposal: true
---

## Description

CONFIRMED at 73266b1. Related to IDEA-002 (false dispatch claim); separate cause: urgency.assess_urgency matches fixed English substrings.

Reproduced: "Сильно пахнет газом на кухне" (strong gas smell, Russian), "Water is leaking through the ceiling", "There is a fire in my flat" -> urgent/unclassified, SLA 24h, no emergency advice. "I can smell gas" -> emergency. No rule for fire or carbon monoxide exists at all.
In the service path outside_temp_c is None, so the no-heat cold-weather emergency rule is unreachable.
Unclassified input is described in code as fail-closed with escalation to a human, but no escalation is created automatically; escalate_to_human only appends to an in-memory list and notifies nobody.

Risk: an immediate hazard is answered as a non-emergency. Blocker for any real use of Property Maintenance. Not fixed in HERMES-GOV-001.
