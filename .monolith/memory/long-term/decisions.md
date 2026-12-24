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
