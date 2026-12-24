---
type: idea
id: "IDEA-007"
title: "Implement the Outcome Integrity Principle (separate engineering operation)"
status: inbox
createdAt: "2026-12-24T18:21:41.776Z"
kind: todo
operationId: "hermes-gov-001.outcome-integrity"
todoType: feature
priority: high
source: "HERMES-GOV-001 acceptance reconciliation, 2026-12-24"
project: "hermes"
evidence: []
proposal: true
---

## Description

Proposed architecture principle: an agent must never claim an outcome that has not been achieved or verified.

The answer must reflect the actual execution state, not the intended or desired one. A planned, blocked or approval-pending action must not be presented as done or guaranteed.

Scope for a future operation: composers derive claims from tool results and run state; tests and the Evaluation Harness check claimed actions against effects; tests that currently lock in the IDEA-002 behaviour are revised with an explicit owner decision; all capabilities are reviewed. First application: IDEA-002. Not implemented; no business code changed in HERMES-GOV-001.
