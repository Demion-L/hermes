---
type: idea
id: "IDEA-005"
title: "Service worker path runs SupportOps without classification and policy-first refund answer"
status: inbox
createdAt: "2026-12-24T17:51:47.052Z"
kind: todo
operationId: "hermes-gov-001.worker-no-classifier"
todoType: security
priority: medium
source: "HERMES-GOV-001 pre-finalization review, 2026-12-24"
project: "hermes"
evidence: []
proposal: true
---

## Description

CONFIRMED at 73266b1: hermes_demo/assembly.py builds SupportOpsCapabilityFactory() without classifier_factory, so the classification step, its fail-closed behaviour and the deterministic refund part of the answer (with filtering of refund-topic model text) are absent in the service path. Deny-by-default gate and ownership checks do apply. Phase 3 acceptance criteria were written for the library SupportAgent; this is a gap of the service path. Before a live model is used there, decide whether these guarantees are required.
