---
type: context
id: planned-hermes-rec-001
authority: proposal
---

# HERMES-REC-001 — Business Outcome Reconciliation

**Phase:** not assigned
**Status:** NOT STARTED — backlog. ID proposed by the coordinator; the Story itself is required by D73/D83 (DEC-2026-0009, DEC-2026-0010), and D68 sets its content.

Planning document only: no Mission, not in `active.md`. No implementation is authorized.

## Why
A business effect can be committed while the run ends `failed`, or the process can be lost, with no sign of the effect (TD-009). A retry may duplicate it. **Commercial blocker for state-changing capabilities.**

## Scope (D68)
Durable business state; crash recovery; reconciliation of unknown outcomes; duplicate-effect protection; recovery after process loss.

Explicitly part of the scope (D91):

- **Operation identity** — a stable identity of a logical business operation that survives a retry, a new run and a new process.
- **Idempotency** — the same operation identity never produces a second effect; the answer to a repeat names the first one.
- **Recovery after partial execution** — an effect written while the handler, the run or the process then failed is found and reconciled, not repeated or denied.

## Inputs from the VERITAS II review (class C)
- "Confirmed" means only that the handler said so.
- The worker reads no earlier records: capability factories get no profile rights, and every run has a new `ticket_id`, so a stable business subject is needed first.
- A raise after a write followed by a retry creates a second work order (Property Maintenance), and a second support case when the model words the reason differently (SupportOps; G2 integration).
- Changing the `hermes_tenancy` contract needs a separate owner decision (D72, D81).

No exactly-once guarantee exists today and none is claimed.
