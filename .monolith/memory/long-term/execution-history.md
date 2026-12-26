---
type: memory
id: memory-long-term-execution-history
category: long-term
authority: authoritative
append_only: true
---

# Execution History

Append-only log of completed story finalizations.

Each entry is written by the finalize-story skill at story completion.

---

## History

<!-- Entries are appended here. Do not edit or delete existing entries. -->
<!-- Format: ## STORY X.Y — Story Name (YYYY-MM-DD) -->

---

## SUPPORTOPS-SEC-003 — Object-Level Authorization & Response Fail-Closed (2026-11-15)

**Phase:** Phase 3 — Safety & Policy
**Decision:** Owner accepted LOW-1 and LOW-2 as residual risks; no new hardening campaign.
**Build:** 78af152
**Capsule:** `.monolith/memory/working/phases/phase-3/stories/story-supportops-sec-003-finalization.md`

---

## HERMES-E2P02-01 — Domain Coupling Analysis (2026-12-24)

**Phase:** E2-02 — Modular Execution Core
**Decision:** Финализирована ретроактивно 2026-12-24; проверка выполнена на текущей ревизии, а не в момент разработки; Missions и checkpoints тогда не велись. Зафиксировать проверяемо, какие части ядра зависят от SupportOps.
**Build:** Проверено на ревизии 9653d7a292b7a5a7349f37e2cff3113b8416ce46: EVD-0013 (integrity), EVD-0014 (governance).
**Capsule:** `.monolith/memory/working/phases/phase-e2-02/stories/story-hermes-e2p02-01.md`

---

## HERMES-E2P02-02 — Capability Contracts (2026-12-24)

**Phase:** E2-02 — Modular Execution Core
**Decision:** Финализирована ретроактивно 2026-12-24; проверка выполнена на текущей ревизии, а не в момент разработки; Missions и checkpoints тогда не велись. Минимальные контракты Capability/ToolSpec/PreStep/FinalComposer/AgentProfile и conformance-набор G1–G8. ПРИНЯТО С РАСХОЖДЕНИЕМ (DEC-2026-0006 (`docs/hermes/gov-001/08-DECISION-OTHER-DEVIATIONS.md`), вступает в силу с утверждением digest): нет прямой записи об утверждении контрактов владельцем.
**Build:** Проверено на ревизии 9653d7a292b7a5a7349f37e2cff3113b8416ce46: EVD-0013 (integrity), EVD-0014 (governance).
**Capsule:** `.monolith/memory/working/phases/phase-e2-02/stories/story-hermes-e2p02-02.md`

---

## HERMES-E2P02-03 — Configurable Capability Registry (2026-12-24)

**Phase:** E2-02 — Modular Execution Core
**Decision:** Финализирована ретроактивно 2026-12-24; проверка выполнена на текущей ревизии, а не в момент разработки; Missions и checkpoints тогда не велись. Единая точка сборки неизменяемого ResolvedProfile из capability и AgentProfile.
**Build:** Проверено на ревизии 9653d7a292b7a5a7349f37e2cff3113b8416ce46: EVD-0013 (integrity), EVD-0014 (governance).
**Capsule:** `.monolith/memory/working/phases/phase-e2-02/stories/story-hermes-e2p02-03.md`

---

## HERMES-E2P02-04 — Parameterized Execution Runtime (2026-12-24)

**Phase:** E2-02 — Modular Execution Core
**Decision:** Финализирована ретроактивно 2026-12-24; проверка выполнена на текущей ревизии, а не в момент разработки; Missions и checkpoints тогда не велись. AgentRuntime(client, resolved_profile); SupportAgent — оболочка; модель и лимиты из профиля.
**Build:** Проверено на ревизии 9653d7a292b7a5a7349f37e2cff3113b8416ce46: EVD-0013 (integrity), EVD-0014 (governance).
**Capsule:** `.monolith/memory/working/phases/phase-e2-02/stories/story-hermes-e2p02-04.md`

---

## HERMES-E2P02-05 — SupportOps Capability Extraction (2026-12-24)

**Phase:** E2-02 — Modular Execution Core
**Decision:** Финализирована ретроактивно 2026-12-24; проверка выполнена на текущей ревизии, а не в момент разработки; Missions и checkpoints тогда не велись. Оформить домен SupportOps как Capability; ядро не импортирует домен. ПРИНЯТО С РАСХОЖДЕНИЕМ (DEC-2026-0006 (`docs/hermes/gov-001/08-DECISION-OTHER-DEVIATIONS.md`), вступает в силу с утверждением digest): критерий «тесты без изменений» выполнен не полностью, часть покрытия потеряна.
**Build:** Проверено на ревизии 9653d7a292b7a5a7349f37e2cff3113b8416ce46: EVD-0013 (integrity), EVD-0014 (governance).
**Capsule:** `.monolith/memory/working/phases/phase-e2-02/stories/story-hermes-e2p02-05.md`

---

## HERMES-E2P02-06 — Second Domain Experiment (2026-12-24)

**Phase:** E2-02 — Modular Execution Core
**Decision:** Финализирована ретроактивно 2026-12-24; проверка выполнена на текущей ревизии, а не в момент разработки; Missions и checkpoints тогда не велись. Второй домен (Property Maintenance Request Triage) через общее ядро и evaluation.
**Build:** Проверено на ревизии 9653d7a292b7a5a7349f37e2cff3113b8416ce46: EVD-0013 (integrity), EVD-0014 (governance).
**Capsule:** `.monolith/memory/working/phases/phase-e2-02/stories/story-hermes-e2p02-06.md`

---

## HERMES-E2P02-07 — Modular Core Validation (2026-12-24)

**Phase:** E2-02 — Modular Execution Core
**Decision:** Финализирована ретроактивно 2026-12-24; проверка выполнена на текущей ревизии, а не в момент разработки; Missions и checkpoints тогда не велись. Итоговая проверка HX-1 (Phase 02) и финальный regression.
**Build:** Проверено на ревизии 9653d7a292b7a5a7349f37e2cff3113b8416ce46: EVD-0013 (integrity), EVD-0014 (governance).
**Capsule:** `.monolith/memory/working/phases/phase-e2-02/stories/story-hermes-e2p02-07.md`

---

## HERMES-E2P03-01 — Baseline & Tenancy Contracts (2026-12-24)

**Phase:** E2-03 — Multi-Tenant Orchestration
**Decision:** Финализирована ретроактивно 2026-12-24; проверка выполнена на текущей ревизии, а не в момент разработки; Missions и checkpoints тогда не велись. Контракты hermes_tenancy, ADR-001, P3 в ядре (v1.1), критерии T1–T12, общая baseline G0.
**Build:** Проверено на ревизии 9653d7a292b7a5a7349f37e2cff3113b8416ce46: EVD-0013 (integrity), EVD-0014 (governance).
**Capsule:** `.monolith/memory/working/phases/phase-e2-03/stories/story-hermes-e2p03-01.md`

---

## HERMES-E2P03-02 — Trusted Tenant Execution Context (2026-12-24)

**Phase:** E2-03 — Multi-Tenant Orchestration
**Decision:** Финализирована ретроактивно 2026-12-24; проверка выполнена на текущей ревизии, а не в момент разработки; Missions и checkpoints тогда не велись. Tenant как trusted-ключ; runtime-guard с отказом до мутации; статический тест единственного строителя.
**Build:** Проверено на ревизии 9653d7a292b7a5a7349f37e2cff3113b8416ce46: EVD-0013 (integrity), EVD-0014 (governance).
**Capsule:** `.monolith/memory/working/phases/phase-e2-03/stories/story-hermes-e2p03-02.md`

---

## HERMES-E2P03-03 — Tenant Capability Configuration (2026-12-24)

**Phase:** E2-03 — Multi-Tenant Orchestration
**Decision:** Финализирована ретроактивно 2026-12-24; проверка выполнена на текущей ревизии, а не в момент разработки; Missions и checkpoints тогда не велись. Модель и валидация конфигурации; миграция 0002; tenant-scoped репозиторий; сиды A/B/C. ПРИНЯТО С ОТКЛОНЕНИЕМ (DEC-2026-0005 (`docs/hermes/gov-001/07-DECISION-E2P03-03.md`)): критерий «миграция откатима на пустой БД» не выполнен.
**Build:** Проверено на ревизии 9653d7a292b7a5a7349f37e2cff3113b8416ce46: EVD-0013 (integrity), EVD-0014 (governance).
**Capsule:** `.monolith/memory/working/phases/phase-e2-03/stories/story-hermes-e2p03-03.md`

---

## HERMES-E2P03-05 — Tenant Data Isolation (2026-12-24)

**Phase:** E2-03 — Multi-Tenant Orchestration
**Decision:** Финализирована ретроактивно 2026-12-24; проверка выполнена на текущей ревизии, а не в момент разработки; Missions и checkpoints тогда не велись. SupportStore на tenant, фабрики capability, устранение глобального бизнес-состояния (T4/T7). ПРИНЯТО С РАСХОЖДЕНИЕМ (DEC-2026-0006 (`docs/hermes/gov-001/08-DECISION-OTHER-DEVIATIONS.md`), вступает в силу с утверждением digest): прежние тесты мигрированы, часть регрессионного покрытия потеряна.
**Build:** Проверено на ревизии 9653d7a292b7a5a7349f37e2cff3113b8416ce46: EVD-0013 (integrity), EVD-0014 (governance).
**Capsule:** `.monolith/memory/working/phases/phase-e2-03/stories/story-hermes-e2p03-05.md`

---

## HERMES-E2P03-04 — Tenant-Specific Composition (2026-12-24)

**Phase:** E2-03 — Multi-Tenant Orchestration
**Decision:** Финализирована ретроактивно 2026-12-24; проверка выполнена на текущей ревизии, а не в момент разработки; Missions и checkpoints тогда не велись. TenantComposer, кэш по ключу, профили A/B/C, T1/T2/T6.
**Build:** Проверено на ревизии 9653d7a292b7a5a7349f37e2cff3113b8416ce46: EVD-0013 (integrity), EVD-0014 (governance).
**Capsule:** `.monolith/memory/working/phases/phase-e2-03/stories/story-hermes-e2p03-04.md`

---

## HERMES-E2P03-06 — Service-to-Runtime Bridge (2026-12-24)

**Phase:** E2-03 — Multi-Tenant Orchestration
**Decision:** Финализирована ретроактивно 2026-12-24; проверка выполнена на текущей ревизии, а не в момент разработки; Missions и checkpoints тогда не велись. PgRunStore, RunExecutor, поле profile в API, вертикальный сценарий.
**Build:** Проверено на ревизии 9653d7a292b7a5a7349f37e2cff3113b8416ce46: EVD-0013 (integrity), EVD-0014 (governance).
**Capsule:** `.monolith/memory/working/phases/phase-e2-03/stories/story-hermes-e2p03-06.md`

---

## HERMES-E2P03-07 — Multi-Tenant Security Evaluation (SEC-004) (2026-12-24)

**Phase:** E2-03 — Multi-Tenant Orchestration
**Decision:** Финализирована ретроактивно 2026-12-24; проверка выполнена на текущей ревизии, а не в момент разработки; Missions и checkpoints тогда не велись. Каталог атак и исполняемые наборы T4/T5/T7/T8/T10. ПРИНЯТО С РАСХОЖДЕНИЕМ (DEC-2026-0006 (`docs/hermes/gov-001/08-DECISION-OTHER-DEVIATIONS.md`), вступает в силу с утверждением digest): пункт T8 «невозможен по сигнатуре» не выполнен.
**Build:** Проверено на ревизии 9653d7a292b7a5a7349f37e2cff3113b8416ce46: EVD-0013 (integrity), EVD-0014 (governance).
**Capsule:** `.monolith/memory/working/phases/phase-e2-03/stories/story-hermes-e2p03-07.md`

---

## HERMES-E2P03-08 — Multi-Tenant Platform Validation (2026-12-24)

**Phase:** E2-03 — Multi-Tenant Orchestration
**Decision:** Финализирована ретроактивно 2026-12-24; проверка выполнена на текущей ревизии, а не в момент разработки; Missions и checkpoints тогда не велись. Стенд T3, итоговый regression T12, отчёт HX-1-MT, обновление Roadmap.
**Build:** Проверено на ревизии 9653d7a292b7a5a7349f37e2cff3113b8416ce46: EVD-0013 (integrity), EVD-0014 (governance).
**Capsule:** `.monolith/memory/working/phases/phase-e2-03/stories/story-hermes-e2p03-08.md`

---

## HERMES-VIG-001 — Regression Integrity Restoration (2026-12-25)

**Phase:** E2-04 — AI Dispatcher (preparatory engineering)
**Decision:** Владелец принял результаты OPERATION VIGILIA с задокументированными ограничениями; Story отнесена к E2-04 как подготовительная, фаза не начата.
**Build:** PASS — полный pytest с PostgreSQL и governance check, Evidence на ревизии финализации.
**Capsule:** `.monolith/memory/working/phases/phase-e2-04/stories/story-hermes-vig-001.md`

---

## HERMES-VER-001 — Outcome Integrity (2026-12-26)

**Phase:** E2-04 — AI Dispatcher
**Decision:** Outcome Integrity принята с явными ограничениями (D125, D126); ADR-014 proposed.
**Build:** Evidence campaign HERMES-VER-001-CLOSURE.
**Capsule:** `.monolith/memory/working/phases/phase-e2-04/stories/story-hermes-ver-001.md`
