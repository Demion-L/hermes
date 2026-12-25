---
type: context
id: roadmap-index
topology_role: root
authority: authoritative
---

# Roadmap Index — HERMES (бывший SupportOps Agent)

Единственный Roadmap проекта: **статусы фаз записываются только здесь**. Фазы `1`–`7` — Epoch I (SupportOps), фазы
`E2-00`…`E2-10` — Epoch II (HERMES). Подробная декомпозиция Epoch II (без статусов) —
[roadmap-epoch-2-hermes.md](roadmap-epoch-2-hermes.md).

Таблицы Stories в фазах — плановый учёт. `COMPLETED` в таблице означает, что работа выполнена и принята по документам;
факт финализации в MONOLITH фиксирует только [story-index.md](../../memory/working/story-index.md). Структура и порядок
фаз принадлежат владельцу и без согласования не меняются.

---

## Phases

### Phase 1 — Agent Core & Tools

**Status:** COMPLETE
**Goal:** working tool-calling agent loop with validated, registered tools.

Подтверждено ретроспективно (код и тесты, реконструкция 2026-11-04); нативных Stories не было.

- Scope: agent loop, step cap, tool registry, validated arguments, structured tool results.
- Acceptance: multi-step tool loop, step cap, invalid-args handling, tested without a real API.
- Evidence: [phase-1](../retrospective/phase-1-agent-core-and-tools.md).
- Позже ядро цикла перенесено в `src/hermes_core/` (фаза E2-02).

### Phase 2 — Observability & Testing

**Status:** COMPLETE
**Goal:** debuggable runs and a reliable offline test harness.

Подтверждено ретроспективно (код и тесты); нативных Stories не было.

- Scope: `AgentRun` / `AgentStep`, execution trace, timings, token usage, failure steps, pytest suite.
- Acceptance: trace separates debug data from the final answer; failures recorded; suite green.
- Evidence: [phase-2](../retrospective/phase-2-observability-and-testing.md).
- Limitations: in-memory trace only; no cost aggregation.

### Phase 3 — Safety & Policy

**Status:** COMPLETE
**Goal:** the agent cannot act beyond verified authority or policy.

Статус выставлен 2026-12-24 по критериям приёмки фазы, проверенным чтением кода и прогоном тестов на ревизии `1e9e2f8` (отдельной записи Evidence на этой ревизии нет) (это проверка текущей
ревизии, а не прошлого состояния):

| Критерий | Код | Тесты |
| --- | --- | --- |
| deny-by-default gate | `src/hermes_core/authorization.py`, `src/hermes_core/executor.py` | `tests/test_authorization.py` |
| deterministic refund decisions | `src/supportops_agent/business/policy.py`, `refund_evaluation.py` | `tests/test_policy.py`, `tests/test_refund_evaluation.py` |
| ownership on all customer/order tools | `src/supportops_agent/business/support_tools.py`, `refund_evaluation.py` | `tests/test_object_authorization.py`, `tests/test_policy_consolidation.py`, `tests/test_trusted_ticket_binding.py` |
| classification and response failures fail closed | `src/hermes_capabilities/supportops/capability.py`, `src/hermes_core/runtime.py`, `refund_response.py` | `tests/test_classification_fail_closed.py`, `tests/test_sec003_regression.py`, `tests/test_policy_consolidation.py` |
| security regression tests | — | `tests/test_sec003_regression.py`, `tests/security_eval/` |

Решение владельца 2026-12-24: `COMPLETE` принят в первоначальных границах библиотечного `SupportAgent`; последующий
сервисный путь исполнения в эти границы не входит.

**Граница объёма.** Критерии фазы заявлены и проверены для агента SupportOps как библиотечного компонента
(`SupportAgent` с заданными классификатором и оценщиком возврата; сборка — `run_agent.py`). В пути сервиса и worker
(`src/hermes_demo/assembly.py`) `SupportOpsCapabilityFactory` создаётся **без классификатора**: deny-by-default gate и
ownership там действуют, но шага классификации нет, поэтому fail-closed по ошибке классификации и детерминированный
(policy-first) текст о возврате с фильтром ответа LLM в этом пути **не работают**. Worker работает только в Demo Mode с
детерминированной fake-моделью.

Границы (что `COMPLETE` не означает):

- свободный текст LLM фильтруется только по теме возвратов (эвристика по ключевым словам); общий фильтр ответа не
  реализован — решение SEC-003 D1 отнесло широкий анализ к SEC-004;
- связь `ticket_id → customer_id` код не проверяет: идентичность задаёт доверенное приложение;
- SEC-004 как Story не выполнялась и не входит в критерии приёмки фазы.

| Story | Title | Status |
| --- | --- | --- |
| SUPPORTOPS-SEC-003 | Object-Level Authorization & Response Fail-Closed | COMPLETED |
| SUPPORTOPS-SEC-004 | Security Evaluation & Policy Boundary Hardening | PLANNED |

Описания: [SEC-003](../planned/SUPPORTOPS-SEC-003.md), [SEC-004](../planned/SUPPORTOPS-SEC-004.md).
Ретроспектива: [phase-3](../retrospective/phase-3-safety-and-policy.md).

### Phase 4 — Actions & Escalation

**Status:** PLANNED
**Goal:** controlled actions and human handoff.

Объём перенесён в Epoch II: эскалация и work orders — в `E2-04`, human tasks и контроль побочных эффектов — в `E2-07`.
Фаза в Epoch I не выполнялась.

Уже есть в коде (только заделы): идемпотентный `create_support_case` с доверенной привязкой тикета; исход gate
`APPROVAL_REQUIRED` (канала выдачи approval нет, такие инструменты всегда блокируются); исход политики
`HUMAN_REVIEW`; инструмент `escalate_to_human` и аварийный work order в синтетическом домене Property Maintenance
(in-memory). **Не реализованы:** action lifecycle, approval workflow, доставка эскалации человеку, audit trail.

| Story | Title | Status |
| --- | --- | --- |
| SUPPORTOPS-ACT-001 | Ticket Lifecycle & Decision Model | PLANNED |
| SUPPORTOPS-ACT-002 | Human Escalation Workflow | PLANNED |
| SUPPORTOPS-ACT-003 | Action Execution & Approval Workflow | PLANNED |
| SUPPORTOPS-ACT-004 | Audit Trail & Action Accountability | PLANNED |

### Phase 5 — State & Persistence

**Status:** PLANNED
**Goal:** runs and workflow state survive restarts.

Объём перенесён в `E2-07` (Durable Orchestration). Часть сделана по пути в API-004 и `E2-03`: тикеты, runs
(статус, ответ, код отказа, версия конфигурации), идемпотентность создания тикета и claim с fencing хранятся в
PostgreSQL. **Не реализованы:** сохранение trace и шагов агента, состояние workflow, recovery / reclaim и retry
зависших runs, durable бизнес-состояние (бизнес-хранилища in-memory).

| Story | Title | Status |
| --- | --- | --- |
| SUPPORTOPS-STATE-001 | Persistent Agent State | PLANNED |
| SUPPORTOPS-STATE-002 | Run Recovery & Durable Execution | PLANNED |

Out of scope: MONOLITH Durable State не встраивается в Python runtime.

### Phase 6 — Evaluation

**Status:** PLANNED
**Goal:** measurable agent behavior and regression safety.

Объём перенесён в `E2-08` (Outcome Intelligence: live evaluation, метрики результата) и в сквозное направление
Evaluation Harness / Dataset Engineering. Уже реализовано: детерминированный evaluation harness и Record & Replay
(синтетические сценарии двух доменов), наборы SEC-004. **Не реализованы:** оценка реальной модели, отчёты и сравнение
регрессий, датасет по EVAL-004, архитектурное исследование EVAL-003.

| Story | Title | Status |
| --- | --- | --- |
| SUPPORTOPS-EVAL-001 | AI Agent Evaluation Foundation | IN PROGRESS |
| SUPPORTOPS-EVAL-002 | Automated Agent Evaluation | PLANNED |
| SUPPORTOPS-EVAL-003 | Agent Architecture Research (research Story) | PLANNED |
| SUPPORTOPS-EVAL-004 | Agent Evaluation Dataset | PLANNED |

Описания: [EVAL-001](../planned/SUPPORTOPS-EVAL-001.md), [EVAL-004](../planned/SUPPORTOPS-EVAL-004.md).

### Phase 7 — API & Production

**Status:** PLANNED
**Goal:** operable service with production boundaries.

Объём перенесён в `E2-05` (каналы и интеграции) и `E2-10` (Commercial Readiness). Уже реализовано: FastAPI-сервис
(`POST /v1/tickets`, `GET /v1/tickets/{id}`, `/healthz`, `/readyz`), API-ключи со scopes и tenant из credential,
PostgreSQL и миграции, polling-worker в Demo Mode (без шага классификации). **Не реализованы:** готовая точка запуска
HTTP-сервера с `/v1` (`create_app` с репозиторием ключей и роутером тикетов собирают только тесты), live-модель в сервисе, production-конфигурация и
наблюдаемость, deployment, квоты и rate limits, provisioning. Проект **не** production-ready.

| Story | Title | Status |
| --- | --- | --- |
| SUPPORTOPS-API-001 | FastAPI Service Layer | PLANNED |
| SUPPORTOPS-API-002 | Production Configuration & Observability | PLANNED |
| SUPPORTOPS-API-003 | Production Security & Deployment | PLANNED |
| SUPPORTOPS-API-004 | Service API Vertical Slice | IN PROGRESS |

API-001 частично покрыта API-004 M01. Описание: [API-004](../planned/SUPPORTOPS-API-004.md).

### Phase E2-00 — Genesis

**Status:** COMPLETE
**Goal:** identity HERMES, architecture research, independent review, Epoch II Roadmap.

Stories не заводились. Документы: `docs/hermes/00…08`, `docs/hermes/FINAL-REPORT.md` (`f60350a`).

### Phase E2-01 — Engineering Consolidation

**Status:** COMPLETE
**Goal:** verified engineering baseline.

Stories не заводились. API-004 HTTP slice, Evaluation Framework, архив Agent Commons, организация кода и техническая
идентичность. Заявлено в прежнем Roadmap: 1376 passed на PostgreSQL 16.16.

### Phase E2-02 — Modular Execution Core

**Status:** COMPLETE
**Goal:** one domain-neutral execution core for two domains.

Приёмка и границы вердикта HX-1: `docs/hermes/phase02/PHASE-02-VALIDATION.md`. Опубликована в `origin/main` @ `6828502`.

| Story | Title | Status |
| --- | --- | --- |
| HERMES-E2P02-01 | Domain Coupling Analysis | COMPLETED |
| HERMES-E2P02-02 | Capability Contracts | COMPLETED |
| HERMES-E2P02-03 | Configurable Capability Registry | COMPLETED |
| HERMES-E2P02-04 | Parameterized Execution Runtime | COMPLETED |
| HERMES-E2P02-05 | SupportOps Capability Extraction | COMPLETED |
| HERMES-E2P02-06 | Second Domain Experiment | COMPLETED |
| HERMES-E2P02-07 | Modular Core Validation | COMPLETED |

### Phase E2-03 — Multi-Tenant Orchestration

**Status:** COMPLETE
**Goal:** several tenants on one platform with application-level isolation.

Вердикт HX-1-MT — CONFIRMED within declared experimental boundaries (D45, `docs/hermes/phase03/DECISIONS-D45-D51-CLOSURE.md`).
Не заявляются: реальная модель, недоверенные capabilities, production-масштаб, durable business state, RLS, exactly-once.

| Story | Title | Status |
| --- | --- | --- |
| HERMES-E2P03-01 | Baseline & Tenancy Contracts | COMPLETED |
| HERMES-E2P03-02 | Trusted Tenant Execution Context | COMPLETED |
| HERMES-E2P03-03 | Tenant Capability Configuration | COMPLETED |
| HERMES-E2P03-04 | Tenant-Specific Composition | COMPLETED |
| HERMES-E2P03-05 | Tenant Data Isolation | COMPLETED |
| HERMES-E2P03-06 | Service-to-Runtime Bridge | COMPLETED |
| HERMES-E2P03-07 | Multi-Tenant Security Evaluation (SEC-004) | COMPLETED |
| HERMES-E2P03-08 | Multi-Tenant Platform Validation | COMPLETED |

Оговорка по E2P03-03: критерий плана «миграция 0002 откатима на пустой БД» не подтверждён — обратной миграции и теста
отката нет; приёмка относится к фазе в целом (D45). Принятие с отклонением — DEC-2026-0005 (принят 2026-12-24)
(`docs/hermes/gov-001/07-DECISION-E2P03-03.md`).

### Phase E2-04 — AI Dispatcher

**Status:** PLANNED

Не начата; старт — только по решению владельца. Оценка готовности: `docs/hermes/phase03/PHASE-04-READINESS.md`.

Подготовительная инженерная работа (решение владельца 2026-12-25) относится к этой фазе, но саму фазу не начинает.

| Story | Title | Status |
| --- | --- | --- |
| HERMES-VIG-001 | Regression Integrity Restoration (подготовительная) | COMPLETED |
| HERMES-VER-001 | Outcome Integrity (подготовительная; не финализирована, DEC-2026-0007) | IN PROGRESS |

### Phase E2-05 — Communication & Integration

**Status:** PLANNED

Email — высокий внешний риск, не в первый эксперимент.

### Phase E2-06 — Agent Delegation

**Status:** PLANNED

Спецификаций KAIROS в репозитории нет.

### Phase E2-07 — Durable Orchestration

**Status:** PLANNED

Принимает объём Epoch I фаз 4 и 5 (human tasks, side-effect control, durable state, recovery).

### Phase E2-08 — Outcome Intelligence

**Status:** PLANNED

Принимает объём Epoch I фазы 6 (live evaluation, метрики результата).

### Phase E2-09 — STC Compatibility

**Status:** PLANNED

Спецификаций STC в репозитории нет.

### Phase E2-10 — Commercial Readiness

**Status:** PLANNED

Принимает объём Epoch I фазы 7 (deployment, эксплуатационная безопасность); условия коммерческой эксплуатации — D49.

---

## Current Focus

Active Phase: —
Active Story: HERMES-VER-001
