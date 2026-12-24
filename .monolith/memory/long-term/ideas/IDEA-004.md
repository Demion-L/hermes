---
type: idea
id: "IDEA-004"
title: "No supported way to issue or revoke API keys"
status: inbox
createdAt: "2026-12-24T17:51:46.766Z"
kind: todo
operationId: "hermes-gov-001.api-key-issuance"
todoType: security
priority: medium
source: "HERMES-GOV-001 pre-finalization review, 2026-12-24"
project: "hermes"
evidence: []
proposal: true
---

## Description

CONFIRMED at 73266b1: security/credentials.py has generate_api_key(), but nothing in src/ inserts into api_credentials (no repository method, CLI or API); only test fixtures do. Operators would have to write SQL by hand. Commercial readiness blocker; related to Explicit Tenant Provisioning (D49, Phase E2-10), which does not cover key issuance.
