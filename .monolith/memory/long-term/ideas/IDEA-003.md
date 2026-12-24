---
type: idea
id: "IDEA-003"
title: "No production composition root for the HTTP API"
status: inbox
createdAt: "2026-12-24T17:51:46.523Z"
kind: todo
operationId: "hermes-gov-001.http-composition-root"
todoType: feature
priority: medium
source: "HERMES-GOV-001 pre-finalization review, 2026-12-24"
project: "hermes"
evidence: []
proposal: true
---

## Description

CONFIRMED at 73266b1: hermes_service.app.create_app has no caller outside tests. `uvicorn --factory hermes_service.app:create_app` serves only /healthz and /readyz; /v1 is mounted only when a caller supplies a credential repository, pepper and tickets router. No console script or server entry point exists. Related limitations: /readyz does not check the database; no rate limiting. Commercial readiness blocker; not listed among the D49 conditions.
