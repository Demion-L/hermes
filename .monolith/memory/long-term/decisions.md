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

### DEC-2026-0007 — Outcome Integrity accepted as a principle; Trusted Outcome Contract design allowed

**Date:** 2026-12-25
**Story:** HERMES-VER-001
**Status:** Active

**Context:** HERMES-VER-001 showed that filtering SupportOps free text by keywords does not provide the guarantee.
**Decision:** The Property Maintenance result is accepted within the proven guarantee. HERMES-VER-001 is not finalized yet. The Outcome Integrity Principle is accepted; ADR-014 stays proposed. Heuristic filtering of free text is rejected as the main safety mechanism. Changing a frozen Core Contract needs separate approval of the specification. VERITAS is preparatory work of Epoch II Phase 04. The Outcome Journal lifecycle defect is to be fixed. Independent review is mandatory after implementation. No push before an additional audit and the owner's permission.
**Consequences:** Architecture design only until the Architecture Approval Gate. Historical acceptance criteria are not changed.
**Source:** `docs/hermes/ver-002/00-OWNER-DECISIONS.md`

### DEC-2026-0008 — VERITAS II integration: owner decisions D63–D69

**Date:** 2026-12-25
**Story:** HERMES-VER-001
**Status:** Active

**Context:** Two independent studies (architecture, adversarial) ended at the Architecture Approval Gate. Numbers D63–D69 are the owner's; the highest number previously found in this repository is D51, and D52–D62 do not occur in it.
**Decision:**
- **D63** Architecture variant A+ approved: capability level, frozen `hermes_core` unchanged. Two sources of facts: Run Outcome Journal (what happened in this run) and Business Store (what exists now), joined only by a Trusted Fact Projection. A `ContextVar` is allowed if isolation and lifecycle are proven; execution of a handler in the run's thread must not become an implicit guarantee for future runtimes.
- **D64** TD-008 is fixed in a separate local commit before the main implementation.
- **D65** English now, templates prepared for EN/FI/SV; FI is mandatory before commercial launch; English strings are not embedded in business logic.
- **D66** Library, worker and evaluation use one composition mechanism.
- **D67** HOLD: open work orders are not disclosed without proven object-level authorization; access to a unit is not access to all its requests.
- **D68** In VERITAS: unknown is not "no effect"; a confirmed effect is not reported as a failed operation because composition failed; fix what is fixable without extending Core; keep execution status, business outcome and response generation status apart. Separate Story (mandatory before commercial use of state-changing capabilities): durable business state, crash recovery, reconciliation, duplicate-effect protection, recovery after process loss.
- **D69** Work continues under HERMES-VER-001. The first VERITAS result for Property Maintenance is accepted only as the fix of the IDEA-002 false promise, not as proof of full Outcome Integrity.

**Consequences:** DEC-2026-0007 item "accepted within the proven guarantee" is narrowed by D69. Stop at the Contract Integration Gate after I1; I2 and I3 need separate permission. No push, no finalization.
**Source:** owner brief "OPERATION VERITAS II — Architecture Integration & Shared Outcome Foundation"

### DEC-2026-0009 — VERITAS II foundation review: owner decisions D70–D75

**Date:** 2026-12-25
**Story:** HERMES-VER-001
**Status:** Active

**Context:** Given by the owner with the assignment of the independent review of I1; not recorded then. Recorded now with the owner's wording.
**Decision:**
- **D70** Holdout остаётся процедурно изолированным. Сохранить fingerprint. Не раскрывать содержимое реализаторам. Перед финальной приёмкой добавить новые независимые сценарии.
- **D71** Независимое ревью I1 обязательно до I2/I3.
- **D72** Изменение hermes_tenancy не разрешено. Не расширять полномочия capability factory без отдельного архитектурного решения.
- **D73** TD-009 требует отдельной Story Business Outcome Reconciliation. Это обязательный коммерческий блокер для state-changing capabilities.
- **D74** Интегрированные worktrees и локальные ветки подлежат безопасной очистке после проверки. Самостоятельно их не удаляй. *(addressed to the reviewer)*
- **D75** Не создавать фиктивные исторические решения для заполнения пропущенной нумерации.

**Consequences:** None of these permits finalizing HERMES-VER-001.
**Source:** owner's assignment of the independent foundation review, 2026-12-25

### DEC-2026-0010 — VERITAS II foundation remediation: owner decisions D76–D84

**Date:** 2026-12-25
**Story:** HERMES-VER-001
**Status:** Active

**Context:** The independent review (`docs/hermes/ver-002/research/08-FOUNDATION-INDEPENDENT-REVIEW.md`) ended with "accepted with conditions".
**Decision:**
- **D76** The foundation is accepted conditionally.
- **D77** A-1 is fixed before I2/I3.
- **D78** The signatures of the shared Outcome Contract stay; a minimal clarification of the semantics of `ActionReport.existing` is allowed.
- **D79** Object-level authorization violations found by the review are fixed in I2/I3.
- **D80** All seven surviving mutants get checks that detect the targeted violation.
- **D81** No change to `hermes_tenancy`.
- **D82** The applicable mutation checks of the first VERITAS must run; obsolete ones are replaced by equivalent checks of the same invariants.
- **D83** TD-009 stays a separate Story, Business Outcome Reconciliation, and a commercial blocker.
- **D84** A targeted independent review is mandatory after the A-1 fix.

**Consequences:** I2 and I3 do not start before the targeted review. No push, no finalization.
**Source:** owner brief "OPERATION VERITAS II — Foundation Remediation"

### DEC-2026-0011 — VERITAS II I2/I3 start: owner decisions D85–D93

**Date:** 2026-12-26
**Story:** HERMES-VER-001
**Status:** Active

**Context:** The targeted review (`docs/hermes/ver-002/research/10-TARGETED-FOUNDATION-ACCEPTANCE.md`) ended with "accepted with explicit conditions"; the conditions concern the handoff only.
**Decision:**
- **D85** The outcome foundation is technically accepted.
- **D86** The conditions of §8 of the independent report are mandatory.
- **D87** The I2/I3 file ownership is extended by the reviewer's exact lists.
- **D88** I4, the migration of shared tests, belongs to Claude 1.
- **D89** Both paths that disclose another customer's SupportOps case are fixed: the store projection and the handler itself.
- **D90** Historical datasets and recordings are kept. A change of customer-facing text is no reason to rewrite historical data to get green tests.
- **D91** HERMES-REC-001 explicitly includes operation identity, idempotency and recovery after partial execution.
- **D92** After the handoff correction, parallel implementation of I2 and I3 is allowed.
- **D93** The next independent review follows the integration of both domains. No new foundation review unless the foundation changes.

**Consequences:** No push, no finalization of HERMES-VER-001, no change of `hermes_core` / `hermes_tenancy`; I2 and I3 are not merged without a separate permission.
**Source:** owner brief "OPERATION VERITAS II — I2 SupportOps Outcome Composition"

### DEC-2026-0012 — VERITAS II G2 domain integration: owner decisions D94–D101

**Date:** 2026-12-26
**Story:** HERMES-VER-001
**Status:** Active

**Context:** I2 (`07bac3c`) and I3 (`a1804ad`) stopped at the Domain Integration Gate.
**Decision:**
- **D94** Local integration of I2 and I3 is allowed.
- **D95** The static bypass of current authorization through `build_capability(readable=frozenset(...))` is removed.
- **D96** An authorized origin of a fact does not guarantee that its content is safe. Unverified free strings must not become authoritative statements of the customer response.
- **D97** A capability's dependency on a private Core API is not to become permanent. The frozen Core is not changed without a separate permission.
- **D98** Durable duplicate prevention and reconciliation stay in HERMES-REC-001.
- **D99** Evidence identifier conflicts are resolved without losing original records or provenance.
- **D100** Unstable security and tenancy tests are investigated before the final acceptance.
- **D101** ADR-014 is brought up to date. It stays `proposed` until VER-001 is accepted.

**Consequences:** Local merge into main is allowed only after all integration checks pass. No push, no finalization of HERMES-VER-001, no change of `hermes_core` / `hermes_tenancy`, holdout stays closed.
**Source:** owner brief "OPERATION VERITAS II — G2 Domain Integration"

### DEC-2026-0013 — VERITAS II remediation after the final acceptance: owner decisions D108–D116

**Date:** 2026-12-26
**Story:** HERMES-VER-001
**Status:** Active

**Context:** The independent final acceptance (`docs/hermes/ver-002/research/12-INDEPENDENT-FINAL-ACCEPTANCE.md`) ended with REJECTED (BL-1, BL-2).
**Decision:**
- **D108** The independent verdict REJECTED is accepted.
- **D109** BL-1 and BL-2 are fixed within HERMES-VER-001.
- **D110** Every object-dependent statement is unambiguously bound to the object actually checked and authorized.
- **D111** Core, Tenancy and the Outcome Contract stay frozen.
- **D112** The work order id test gap shown by the surviving mutant is closed.
- **D113** The opened holdout is kept unchanged as a historical regression dataset. It is no longer an independent unseen holdout.
- **D114** D103 is confirmed: the I3 Evidence is kept as an archive, with no manual import, renumbering or store edit. The infrastructure problem is registered in MONOLITH as IDEA-041.
- **D115** A targeted independent re-acceptance by the reviewer is mandatory after the fix.
- **D116** REC-001, IDEA-006 and the absence of Finnish localization remain commercial blockers.

**Consequences:** No finalization of HERMES-VER-001, ADR-014 stays `proposed`, no push. D103 had no own record here (D75: none is invented); D114 records the confirmation. IDEA-041 is in MONOLITH's own registry: `monolith idea` of this repository does not hold it.
**Source:** owner brief "OPERATION VERITAS II — REMEDIATIO"

### DEC-2026-0014 — VERITAS II compositional integrity remediation: owner decisions D117–D124

**Date:** 2026-12-26
**Story:** HERMES-VER-001
**Status:** Active

**Context:** The independent re-acceptance (`docs/hermes/ver-002/research/14-INDEPENDENT-RE-ACCEPTANCE.md`) ended with REJECTED: BL-1 and BL-2 closed, BL-3 found.
**Decision:**
- **D117** The second independent verdict REJECTED is accepted.
- **D118** BL-3 is fixed within HERMES-VER-001.
- **D119** Compositional Integrity is an invariant of the final customer response: individually justified statements must not compose into an unjustified conclusion.
- **D120** Combinations of facts from different sources are checked, not only single templates.
- **D121** Core, Tenancy and the Outcome Contract stay frozen.
- **D122** HE-01, the limitation on non-standard identifiers and the corrupted store are accepted as explicitly described limitations within the confirmed trust model. This does not cancel the mandatory guarantees of the supported execution paths.
- **D123** The failed EVD-0095 and the successful repeat EVD-0096 are both kept, with the cause of the first failure explained.
- **D124** A targeted independent re-acceptance by the reviewer is mandatory after the fix.

**Consequences:** No finalization of HERMES-VER-001, ADR-014 stays `proposed`, no push, no REC-001, no IDEA-006.
**Source:** owner brief "OPERATION VERITAS II — COMPOSITIONAL INTEGRITY"

### DEC-2026-0015 — VERITAS II final consolidation: owner decisions D125–D134

**Date:** 2026-12-26
**Story:** HERMES-VER-001
**Status:** Active

**Context:** The third independent acceptance (`docs/hermes/ver-002/research/16-COMPOSITIONAL-INTEGRITY-ACCEPTANCE.md`) ended with ACCEPTED WITH EXPLICIT LIMITATIONS; one mutant (J1) survived the project tests.
**Decision:**
- **D125** The independent verdict ACCEPTED WITH EXPLICIT LIMITATIONS is approved.
- **D126** The VERITAS II production implementation is accepted within the verified boundaries.
- **D127** The surviving mutant is closed by test coverage changes only.
- **D128** CROSS-SOURCE regression coverage is strengthened without extending the architecture.
- **D129** L2 is accepted as a usability limitation that does not block technical acceptance.
- **D130** The independent review artifacts are integrated with their provenance.
- **D131** Current Evidence is obtained and the formal finalization of HERMES-VER-001 is prepared.
- **D132** Historical stale and failed Evidence is kept.
- **D133** Fully integrated worktrees and branches are removed after the preservation of their changes is checked.
- **D134** No push until a separate publication security audit and an explicit permission of the owner.

**Consequences:** No production code change. Finalization of HERMES-VER-001 stops at the Formal Closure Gate, ADR-014 stays `proposed`, commercial blockers (D116) are unchanged.
**Source:** owner brief "OPERATION VERITAS II — CONSOLIDATIO FINALIS"

### DEC-2026-0016 — Formal closure of HERMES-VER-001 and acceptance of ADR-014

**Date:** 2026-12-26
**Story:** HERMES-VER-001 — Outcome Integrity
**Status:** Active

**Context:** Independent acceptance ended with ACCEPTED WITH EXPLICIT LIMITATIONS and Final Consolidation was complete.
**Decision:**
- The owner authorized one `finalize campaign apply` of `HERMES-VER-001-CLOSURE`, digest `d4dd65a4fa657b3484dbbfad7e6e4aeffc4e4c66ba0983a44a2ff584d2fcdcd9`, at `32868aa`.
- ADR-014 is accepted in the revision prepared by Final Consolidation.
- The redundant order-number request is recorded as a low-priority tech-debt TODO (IDEA-010), not fixed now.
- Push waits for the Publication Security Audit Gate and an explicit owner decision.

**Consequences:** HERMES-VER-001 is COMPLETED. The capsule and the execution history say ADR-014 was `proposed`: that was true at finalization and they are not rewritten. Accepted limitations and commercial blockers (REC-001, IDEA-006, no Finnish localization, no live LLM validation) stay.
**Source:** owner brief "OPERATION VERITAS II — RITUAL OF CLOSURE"
