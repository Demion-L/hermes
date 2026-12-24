---
type: memory
id: memory-long-term-architecture-principles
category: long-term
authority: authoritative
related_protocols:
  - memory-governance
---

# Architecture Principles

Stable architectural principles for this project. Read before every implementation task.

---

## Principles

- The orchestrator owns execution, capabilities own domain behavior, policies own permissions (`src/hermes_core/__init__.py`, ADR-008).
- Model output is untrusted; permissions never come from text. Every tool call passes a deny-by-default Gate (ADR-003).
- Identity and tenant come only from the application: credential and persisted run, never the request text or model arguments (ADR-002, ADR-001).
- Fail closed: a refused composition, authorization or configuration does not fall back to a permissive default (ADR-001, ADR-003).
- Observability carries metadata only (ADR-004).
- HERMES owns business execution. AGORA governs the ecosystem. Intelligent units remain operationally autonomous (ADR-013).

---

## Proposed (not implemented, not yet held)

- **Outcome Integrity Principle.** An agent must never claim an outcome that has not been achieved or verified. The
  answer reflects the actual execution state; a planned, blocked or approval-pending action is never presented as done
  or guaranteed. Proposed by the owner on 2026-12-24; current code violates it (IDEA-002); implementation is a separate
  operation (IDEA-007).

---

## Stack Decisions

- Python >= 3.11, FastAPI, Pydantic (`pyproject.toml`; D-5 in `docs/design/api-003-product-track.md`).
- PostgreSQL through synchronous psycopg 3 and psycopg-pool, no ORM (owner decision 2026-11-16, `docs/design/api-004-m02-persistence-foundation.md`; ADR-006).
- MONOLITH is a development tool, not a runtime dependency (ADR-012).

---

## Invariants

- `src/hermes_core` imports no domain, service or tenancy package; core changes need an owner decision and a new contract tag, existing tags are not moved (ADR-008).
- Package dependency matrix of `tests/test_architecture_boundaries_d41.py`.
- Applied SQL migrations are immutable (checksums, `src/hermes_service/db/migrate.py`).
- At most one attempt per run; a `running` run is not reclaimed (ADR-010).
