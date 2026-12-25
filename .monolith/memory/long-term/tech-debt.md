---
type: memory
id: memory-long-term-tech-debt
category: long-term
authority: authoritative
---

# Technical Debt Registry

Tracks intentional technical debt to prevent accidental "fixing" of accepted trade-offs.

---

## Open Debt

| ID  | Description | Accepted | Rationale |
| --- | ----------- | -------- | --------- |
| TD-001 | `len(tool_result.output or {})` in `src/hermes_core/runtime.py` (trace of TOOL_EXECUTION) assumes a dict output (SEC-003 LOW-2). Checked 2026-12-24: a non-dict handler result fails earlier — `ToolResult` raises `ValidationError` in `src/hermes_core/executor.py` and the whole run becomes FAILED (`validation_error`) | 2026-11-15 (owner) | Current handlers return dicts; fix when external/plugin handlers appear. Not fixed in WP4 (tests-only). |
| TD-002 | SEC-003 LOW-1: hostile evaluator status (needs a substituted trusted evaluator; fail-closed preserved) | 2026-11-15 (owner) | Exploit requires compromise of trusted code. |
| TD-003 | The SupportOps capability imports the private `_failure_code` of the core (`src/hermes_capabilities/supportops/capability.py`, re-used by `agent.py`), so a core internal is an undeclared dependency of a capability | not accepted yet (recorded 2026-12-24, HERMES-GOV-001) | Core is frozen by tagged contracts (ADR-008); changing it needs an owner decision. |
| TD-004 | IDEA-009: several business-effect assertions became vacuous in the tenant-store migration (E2P03-05). **Priority:** restore before further changes to authority or business stores | resolved 2026-12-25 | Lost regression coverage, no behaviour defect found. Restored by HERMES-VIG-001 (`docs/hermes/vig-001/00-REPORT.md`), accepted by the owner 2026-12-25 (IDEA-009 implemented). |
| TD-005 | IDEA-008: two static guards (refund day limits, layering inside SupportOps) do not see the extracted capability | resolved 2026-12-25 | Restored by HERMES-VIG-001 (`docs/hermes/vig-001/00-REPORT.md`), accepted by the owner 2026-12-25 (IDEA-008 implemented). Static limits remain: `docs/hermes/vig-001/00-REPORT.md`, section 9. |
| TD-006 | SupportOps free-text claim filter is a keyword heuristic: most novel phrasings of a false action claim pass, some true text is hidden (ADR-014). **Priority:** owner decision before a live model is used | open 2026-12-25 | A false claim can reach a customer. In Demo Mode the model is fake. Options: no model text, or a changed composer contract. |
| TD-007 | `ActionLedger` is never pruned: it grows with the number of tickets while a tenant composition lives | closed 2026-12-25 (VERITAS II I1: the journal belongs to one run) | Memory only; business stores are in memory too. |
| TD-008 | `_case_ref` (supportops/capability.py) does not know `already_exists`: a repeated case creation is reported to the customer as a failed attempt although the case exists. **Priority:** first implementation package (ver-002/07, I0) | closed 2026-12-25 (VERITAS II I0, `tests/outcome_integrity/test_case_repeat.py`) | The application states something false. Found by the VERITAS II analysis, reproduced; missed by tests and both reviews of HERMES-VER-001. |
| TD-009 | An effect may be committed and the run still end `failed` with no sign of it (model error, step limit after a side-effect tool). Needs a `hermes_tenancy` contract decision; see `docs/hermes/ver-002/HANDOFF-OUTCOME-CONTRACT.md` §5 | open 2026-12-25; separate Story HERMES-REC-001 (not started) | A retry may duplicate the effect; blocks commercial use of state-changing capabilities (D68, D73, D83). |

---

## Accepted Debt

<!-- Debt that has been consciously accepted with a known trade-off. -->
<!-- Do NOT fix accepted debt without explicitly revisiting the decision. -->

---

Known doc-comment drift in code (not changed by HERMES-GOV-001, which does not touch `src/`):
`hermes_demo/__main__.py` points to `python -m hermes_service.worker` (the entry point is `python -m hermes_demo.worker`);
`hermes_service/routers/tickets.py` calls the worker a later phase.

## Under Observation

Not confirmed debt: documented symptoms that need reproduction first.

| ID | Description | Source | State |
| --- | --- | --- | --- |
| OBS-001 | Intermittent `StorageUnavailable` in a full PostgreSQL test run (the module passes on its own) | `docs/hermes/gov-001/ACTIVE-LOG-ARCHIVE.md` (2026-11-28) | Not reproduced in the runs those sources mention; not re-checked on 2026-12-24 |
| OBS-002 | `test_defect_is_reached_and_detected[disabled_tenant_not_refused]` (security_eval, PG) failed once in a full run, then passed alone and in later full runs | HERMES-VER-001, 2026-12-25 | Not reproduced; cause not investigated |
