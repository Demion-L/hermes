---
type: memory
id: memory-working-story-index
category: working
topology_role: root
authority: authoritative
related_protocols:
  - memory-governance
---

# Story Index

## Purpose

Fast navigation index for implementation history.

Use this when you need to know:

- where a feature was implemented
- which story changed a module
- why a decision was made

---

# Stories

<!-- Stories are added here as they are finalized via the finalize-story skill. -->
<!-- Format: ## Phase N — Phase Name / ### STORY X.Y — Story Name -->

## Phase 3 — Safety & Policy

### SUPPORTOPS-SEC-003 — Object-Level Authorization & Response Fail-Closed

**Date:** 2026-11-15
**Status:** COMPLETED
**Capsule:** `.monolith/memory/working/phases/phase-3/stories/story-supportops-sec-003-finalization.md`

**Summary:** SEC-003 closed: object-level authorization, fail-closed classification, trusted ticket binding, exception sanitization, concurrent run isolation, run lifecycle integrity and metadata-only trace, verified by a final regression suite (614 tests).

**Key outputs:** tests/test_sec003_regression.py, docs/security/sec003-final-handoff.md

---

## Phase E2-02 — Modular Execution Core

### HERMES-E2P02-01 — Domain Coupling Analysis

**Date:** 2026-12-24
**Status:** COMPLETED
**Capsule:** `.monolith/memory/working/phases/phase-e2-02/stories/story-hermes-e2p02-01.md`

**Summary:** Финализирована ретроактивно 2026-12-24; проверка выполнена на текущей ревизии, а не в момент разработки; Missions и checkpoints тогда не велись. Карта зависимостей в плане Phase 02 (§2) и ratchet-тест связанности ядра с доменом. Позже (`b700b0c`) ratchet ужесточён до нуля доменных импортов. Разработка по Git: 2026-11-28.

**Key outputs:** docs/hermes/phase02/PHASE-02-PLAN.md, tests/test_core_coupling_baseline.py

---

### HERMES-E2P02-02 — Capability Contracts

**Date:** 2026-12-24
**Status:** COMPLETED
**Capsule:** `.monolith/memory/working/phases/phase-e2-02/stories/story-hermes-e2p02-02.md`

**Summary:** Финализирована ретроактивно 2026-12-24; проверка выполнена на текущей ревизии, а не в момент разработки; Missions и checkpoints тогда не велись. Контракты в `src/hermes_core/contracts.py` и `tools.py`, conformance- и immutability-тесты, заморозка контрактов v1 (тег `hermes-core-contracts-v1` на `52f3beb`). Разработка по Git: 2026-11-28. ПРИНЯТО С РАСХОЖДЕНИЕМ (DEC-2026-0006 (`docs/hermes/gov-001/08-DECISION-OTHER-DEVIATIONS.md`), вступает в силу с утверждением digest): нет прямой записи об утверждении контрактов владельцем.

**Key outputs:** src/hermes_core/contracts.py, tests/hermes_core/test_core_conformance.py

---

### HERMES-E2P02-03 — Configurable Capability Registry

**Date:** 2026-12-24
**Status:** COMPLETED
**Capsule:** `.monolith/memory/working/phases/phase-e2-02/stories/story-hermes-e2p02-03.md`

**Summary:** Финализирована ретроактивно 2026-12-24; проверка выполнена на текущей ревизии, а не в момент разработки; Missions и checkpoints тогда не велись. `src/hermes_core/registry.py`: fail-closed сборка профиля без модульных глобалей реестра. Реализована одним commit вместе с контрактами и runtime. Разработка по Git: 2026-11-28.

**Key outputs:** src/hermes_core/registry.py, tests/hermes_core/test_core_registry.py

---

### HERMES-E2P02-04 — Parameterized Execution Runtime

**Date:** 2026-12-24
**Status:** COMPLETED
**Capsule:** `.monolith/memory/working/phases/phase-e2-02/stories/story-hermes-e2p02-04.md`

**Summary:** Финализирована ретроактивно 2026-12-24; проверка выполнена на текущей ревизии, а не в момент разработки; Missions и checkpoints тогда не велись. `src/hermes_core/runtime.py`; `e6e3e6f` — исправление целостности профиля (profile read-only, reconfigure под lock). Разработка по Git: 2026-11-28.

**Key outputs:** src/hermes_core/runtime.py, tests/hermes_core/test_core_profile_integrity.py

---

### HERMES-E2P02-05 — SupportOps Capability Extraction

**Date:** 2026-12-24
**Status:** COMPLETED
**Capsule:** `.monolith/memory/working/phases/phase-e2-02/stories/story-hermes-e2p02-05.md`

**Summary:** Финализирована ретроактивно 2026-12-24; проверка выполнена на текущей ревизии, а не в момент разработки; Missions и checkpoints тогда не велись. Характеризационные тесты и граница извлечения, затем пакет `src/hermes_capabilities/supportops/`; слияние `ed3bf6a`. Разработка по Git: 2026-11-28. ПРИНЯТО С РАСХОЖДЕНИЕМ (DEC-2026-0006 (`docs/hermes/gov-001/08-DECISION-OTHER-DEVIATIONS.md`), вступает в силу с утверждением digest): критерий «тесты без изменений» выполнен не полностью, часть покрытия потеряна.

**Key outputs:** src/hermes_capabilities/supportops/, docs/hermes/phase02/E2P02-05-extraction-boundary.md

---

### HERMES-E2P02-06 — Second Domain Experiment

**Date:** 2026-12-24
**Status:** COMPLETED
**Capsule:** `.monolith/memory/working/phases/phase-e2-02/stories/story-hermes-e2p02-06.md`

**Summary:** Финализирована ретроактивно 2026-12-24; проверка выполнена на текущей ревизии, а не в момент разработки; Missions и checkpoints тогда не велись. Синтетический домен `src/hermes_capabilities/property_maintenance/`, датасет, domain-adapter evaluation, conformance и hostile-capability тесты; слияние `72f04f9`. Разработка по Git: 2026-11-28. Реальное использование домена заблокировано дефектами IDEA-002 и IDEA-006.

**Key outputs:** src/hermes_capabilities/property_maintenance/, evaluation/datasets/property_maintenance.json

---

### HERMES-E2P02-07 — Modular Core Validation

**Date:** 2026-12-24
**Status:** COMPLETED
**Capsule:** `.monolith/memory/working/phases/phase-e2-02/stories/story-hermes-e2p02-07.md`

**Summary:** Финализирована ретроактивно 2026-12-24; проверка выполнена на текущей ревизии, а не в момент разработки; Missions и checkpoints тогда не велись. Удалён глобальный изменяемый реестр инструментов, добавлены G1–G8 на реальной SupportOps capability, оформлены отчёт валидации и предложения к контрактам; слияние `a61849b`, закрытие `6828502`. Разработка по Git: 2026-11-28.

**Key outputs:** docs/hermes/phase02/PHASE-02-VALIDATION.md, tests/test_supportops_conformance_g1_g8.py

---

## Phase E2-03 — Multi-Tenant Orchestration

### HERMES-E2P03-01 — Baseline & Tenancy Contracts

**Date:** 2026-12-24
**Status:** COMPLETED
**Capsule:** `.monolith/memory/working/phases/phase-e2-03/stories/story-hermes-e2p03-01.md`

**Summary:** Финализирована ретроактивно 2026-12-24; проверка выполнена на текущей ревизии, а не в момент разработки; Missions и checkpoints тогда не велись. Пакет `src/hermes_tenancy/`, план и work packages Phase 03, критерии HX-1-MT; тег `hermes-tenancy-contracts-v1` на `354d095`. Разработка по Git: 2026-11-28.

**Key outputs:** src/hermes_tenancy/contracts.py, docs/hermes/phase03/PHASE-03-PLAN.md

---

### HERMES-E2P03-02 — Trusted Tenant Execution Context

**Date:** 2026-12-24
**Status:** COMPLETED
**Capsule:** `.monolith/memory/working/phases/phase-e2-03/stories/story-hermes-e2p03-02.md`

**Summary:** Финализирована ретроактивно 2026-12-24; проверка выполнена на текущей ревизии, а не в момент разработки; Missions и checkpoints тогда не велись. TenantComposer и tenant-bound runtime в `src/hermes_tenancy/composer.py`; реализовано одним commit с E2P03-04. Разработка по Git: 2026-12-02.

**Key outputs:** src/hermes_tenancy/composer.py, tests/tenancy/test_trusted_tenant_context.py

---

### HERMES-E2P03-03 — Tenant Capability Configuration

**Date:** 2026-12-24
**Status:** COMPLETED
**Capsule:** `.monolith/memory/working/phases/phase-e2-03/stories/story-hermes-e2p03-03.md`

**Summary:** Финализирована ретроактивно 2026-12-24; проверка выполнена на текущей ревизии, а не в момент разработки; Missions и checkpoints тогда не велись. Модель (`src/hermes_tenancy/config.py`, из `354d095`), миграция `0002_tenants_and_run_config.sql`, `PgTenantConfigRepository`; commit `aaf7501` общий с E2P03-06. Разработка по Git: 2026-12-02. ПРИНЯТО С ОТКЛОНЕНИЕМ (DEC-2026-0005 (`docs/hermes/gov-001/07-DECISION-E2P03-03.md`)): критерий «миграция откатима на пустой БД» не выполнен.

**Key outputs:** src/hermes_service/db/migrations/0002_tenants_and_run_config.sql, src/hermes_service/repositories/tenant_configs.py

---

### HERMES-E2P03-05 — Tenant Data Isolation

**Date:** 2026-12-24
**Status:** COMPLETED
**Capsule:** `.monolith/memory/working/phases/phase-e2-03/stories/story-hermes-e2p03-05.md`

**Summary:** Финализирована ретроактивно 2026-12-24; проверка выполнена на текущей ревизии, а не в момент разработки; Missions и checkpoints тогда не велись. Tenant-scoped in-memory сторы, привязка handler’ов через partial, фабрики capability, миграция harness и тестов; слияние `71d8ee7`. Разработка по Git: 2026-12-02. ПРИНЯТО С РАСХОЖДЕНИЕМ (DEC-2026-0006 (`docs/hermes/gov-001/08-DECISION-OTHER-DEVIATIONS.md`), вступает в силу с утверждением digest): прежние тесты мигрированы, часть регрессионного покрытия потеряна.

**Key outputs:** src/supportops_agent/business/store.py, src/hermes_capabilities/supportops/factory.py

---

### HERMES-E2P03-04 — Tenant-Specific Composition

**Date:** 2026-12-24
**Status:** COMPLETED
**Capsule:** `.monolith/memory/working/phases/phase-e2-03/stories/story-hermes-e2p03-04.md`

**Summary:** Финализирована ретроактивно 2026-12-24; проверка выполнена на текущей ревизии, а не в момент разработки; Missions и checkpoints тогда не велись. Каталог фабрик и `TenantComposer` с fingerprint профиля; проверено на реальных фабриках в `be81904`. Разработка по Git: 2026-12-02.

**Key outputs:** src/hermes_tenancy/composer.py, src/hermes_tenancy/fingerprint.py

---

### HERMES-E2P03-06 — Service-to-Runtime Bridge

**Date:** 2026-12-24
**Status:** COMPLETED
**Capsule:** `.monolith/memory/working/phases/phase-e2-03/stories/story-hermes-e2p03-06.md`

**Summary:** Финализирована ретроактивно 2026-12-24; проверка выполнена на текущей ревизии, а не в момент разработки; Missions и checkpoints тогда не велись. Claim/fence/complete в PostgreSQL, executor, polling-worker и Demo Mode assembly; слияния `406f9e4`, `c9927e9`. Разработка по Git: 2026-12-02.

**Key outputs:** src/hermes_service/execution/, docs/hermes/phase03/OPERATIONS-C2-EXECUTION-BRIDGE.md

---

### HERMES-E2P03-07 — Multi-Tenant Security Evaluation (SEC-004)

**Date:** 2026-12-24
**Status:** COMPLETED
**Capsule:** `.monolith/memory/working/phases/phase-e2-03/stories/story-hermes-e2p03-07.md`

**Summary:** Финализирована ретроактивно 2026-12-24; проверка выполнена на текущей ревизии, а не в момент разработки; Missions и checkpoints тогда не велись. Каталог, доменный и интегрированный наборы, негативные контроли в `tests/security_eval/`; слияния `71d8ee7`, `283d5fa`; F-1/F-2 исправлены в `c33b974`. Разработка по Git: 2026-12-02. ПРИНЯТО С РАСХОЖДЕНИЕМ (DEC-2026-0006 (`docs/hermes/gov-001/08-DECISION-OTHER-DEVIATIONS.md`), вступает в силу с утверждением digest): пункт T8 «невозможен по сигнатуре» не выполнен.

**Key outputs:** tests/security_eval/catalog.py, tests/security_eval/test_hx1_final_evidence.py

---

### HERMES-E2P03-08 — Multi-Tenant Platform Validation

**Date:** 2026-12-24
**Status:** COMPLETED
**Capsule:** `.monolith/memory/working/phases/phase-e2-03/stories/story-hermes-e2p03-08.md`

**Summary:** Финализирована ретроактивно 2026-12-24; проверка выполнена на текущей ревизии, а не в момент разработки; Missions и checkpoints тогда не велись. Независимая проверка на реальных фабриках и PG, финальные evidence-тесты, пакет доказательств и решения D45–D51; слияние `feddacb`. Разработка по Git: 2026-12-02.

**Key outputs:** docs/hermes/phase03/PHASE-03-FINAL-EVIDENCE.md, tests/tenancy/test_real_stack_hx1.py

---

## Phase E2-04 — AI Dispatcher

### HERMES-VIG-001 — Regression Integrity Restoration

**Date:** 2026-12-25
**Status:** COMPLETED
**Capsule:** `.monolith/memory/working/phases/phase-e2-04/stories/story-hermes-vig-001.md`

**Summary:** Восстановлены регрессионные гарантии бизнес-эффектов и архитектурных границ (IDEA-009, IDEA-008); принято владельцем 2026-12-25 с ограничениями статических проверок.

**Key outputs:** docs/hermes/vig-001/00-REPORT.md, docs/hermes/vig-001/mutation_check.py

---

### HERMES-VER-001 — Outcome Integrity

**Date:** 2026-12-26
**Status:** COMPLETED
**Capsule:** `.monolith/memory/working/phases/phase-e2-04/stories/story-hermes-ver-001.md`

**Summary:** Outcome Integrity (VERITAS I и II): ответ клиенту составляется только из подтверждённых фактов; принято с явными ограничениями. Не заявление о коммерческой готовности: REC-001, IDEA-006 и отсутствие финской локализации остаются блокерами.

**Key outputs:** docs/hermes/ver-002/17-FINAL-CONSOLIDATION.md, docs/adr/ADR-014-outcome-integrity.md, docs/hermes/ver-002/research/16-COMPOSITIONAL-INTEGRITY-ACCEPTANCE.md

---
