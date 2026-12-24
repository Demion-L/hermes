---
type: memory
id: memory-long-term-decisions
category: long-term
authority: authoritative
related_protocols:
  - memory-governance
---

# Decisions

Project decisions that are **not** ADRs (`DEC-…` records). Architecture Decision Records are not listed or summarised here: if this project keeps ADRs, their only index is `docs/adr/README.md`.

Updated by the finalize-story skill when a story records a decision that is not an ADR.

---

## Decision Template

```
### DEC-YYYY-XXXX — Decision Title

**Date:** YYYY-MM-DD
**Story:** STORY X.Y — Story Name
**Status:** Active | Superseded | Deprecated

**Context:** Why this decision was needed.
**Decision:** What was decided.
**Consequences:** What changes as a result.
```

---

## Decisions

<!-- Decisions are recorded here as stories are finalized. -->

### DEC-2026-0001 — Demo refund policy v1

**Date:** 2026-11-04
**Story:** none — recorded retroactively on 2026-12-24 (HERMES-GOV-001), not by finalize-story
**Status:** Active

**Context:** The learning project uses a deterministic demonstration refund policy.
**Decision:** 40-day window from the verified delivery date, plus 5 days in which an exception may be considered.
**Consequences:** Not a statement of any real store's rules.
**Source:** `.monolith/context/retrospective/owner-decision-refund-policy-v1.md`

### DEC-2026-0002 — One support case per ticket (temporary)

**Date:** 2026-11-15
**Story:** none — recorded retroactively on 2026-12-24 (HERMES-GOV-001), not by finalize-story
**Status:** Active

**Context:** Automatic re-execution must not duplicate support cases.
**Decision:** At most one support case per ticket, with a stable operation identifier.
**Consequences:** A temporary Demo MVP business limit, not a platform contract.
**Source:** `docs/design/api-003-product-track.md` (D-6)

### DEC-2026-0003 — Synthetic data only

**Date:** 2026-11-15
**Story:** none — recorded retroactively on 2026-12-24 (HERMES-GOV-001), not by finalize-story
**Status:** Active

**Context:** Customer data would reach a third-party LLM provider.
**Decision:** Development uses synthetic data only; a real launch needs a separate compliance review.
**Consequences:** No production or commercial readiness is claimed.
**Source:** `docs/design/api-003-product-track.md` (D-8)

### DEC-2026-0004 — Project identity: HERMES

**Date:** 2026-11-27
**Story:** none — recorded retroactively on 2026-12-24 (HERMES-GOV-001), not by finalize-story
**Status:** Active

**Context:** The project moved to Epoch II.
**Decision:** The project is called HERMES; SupportOps Agent is the Epoch I name and the first domain.
**Consequences:** Code, history and contracts are inherited; technical renaming is ADR-009.
**Source:** `docs/hermes/00-owner-decision-2026-11-27.md` (D1–D3)

### DEC-2026-0005 — E2P03-03 accepted with a known deviation

**Date:** 2026-12-24
**Story:** HERMES-E2P03-03
**Status:** Active

**Context:** The acceptance criterion requires a migration that can be rolled back on an empty database. No down migration exists and nothing tests a rollback of 0002.
**Decision:** The historical scope is accepted with a known deviation. That criterion item is NOT fulfilled and is not changed.
**Consequences:** Migrations are forward-only. A verified database recovery procedure does not exist; this limits commercial readiness. Not a precedent.
**Source:** `docs/hermes/gov-001/07-DECISION-E2P03-03.md`

### DEC-2026-0006 — Deviations accepted for E2P02-02, E2P02-05, E2P03-05, E2P03-07; Core Contracts approved retroactively

**Date:** 2026-12-24
**Story:** HERMES-E2P02-02, HERMES-E2P02-05, HERMES-E2P03-05, HERMES-E2P03-07
**Status:** Active

**Context:** An audit of the retroactive records found criteria that were not met literally.
**Decision:** The historical scope of the four Stories is accepted with the deviations listed in the source. On 2026-12-24 the owner approved the Phase 02 Core Contracts as tagged `hermes-core-contracts-v1`. This is a new, retroactive approval and does not state that any approval took place during Phase 02.
**Consequences:** IDEA-009 (lost security regression coverage) is to be done first, before further changes to authority or business stores. IDEA-008 is separate work. IDEA-002 and IDEA-006 block real use of Property Maintenance. None of this is implemented by HERMES-GOV-001.
**Source:** `docs/hermes/gov-001/08-DECISION-OTHER-DEVIATIONS.md`
