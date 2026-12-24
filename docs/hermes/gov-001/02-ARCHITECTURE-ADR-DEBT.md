# HERMES-GOV-001 / G1 — архитектурная документация, ADR, техдолг

Пометки как в `01-INVENTORY-AND-HISTORY.md`.

## 1. Architecture Documentation Gap Analysis

| Тема | Есть сейчас | Пробел |
|---|---|---|
| Назначение HERMES | README, `01-identity-and-genesis` | README отстал на две фазы |
| Modular Execution Core | PHASE-02-PLAN §3, HANDOFF-core-contracts, CORE-CONTRACT-v1.2 (дельта) | нет одного актуального описания цикла, Gate, pre-steps, trace |
| Capability architecture | то же + код | нет руководства «как добавить capability» вне handoff |
| Execution Runtime | код `hermes_core/runtime.py` | порядок шагов и отказов не описан |
| Authorization | SEC-003 architecture (Epoch I) | описывает старые модули; нет схемы «Gate → trusted binding → object-level» |
| Tenant composition / configuration / isolation | ADR-001 | хорошее, но написано до реализации (G0) |
| API и service layer | security contract ред. 4 | нет краткого справочника эндпоинтов (`/healthz`, `/readyz`, `POST /v1/tickets`, `GET /v1/tickets/{id}`) [Ф] |
| Run execution, Worker | OPERATIONS-C2 | актуален; не связан с обзором |
| Persistence | design M02, миграции `0001`, `0002` | нет описания текущей схемы |
| SupportOps Capability | разрознено | нет |
| Property Maintenance | HX1-second-domain-report | отчёт об эксперименте, не описание |
| Evaluation Harness | SUPPORTOPS-EVAL-001.md | написан до второго домена и SEC-004 |
| Security guarantees и ограничения | security contract, FINAL-EVIDENCE, D45/D47 | **разбросаны по 6+ документам** |
| Взаимодействие компонентов | — | **главный пробел** |

Принципы, которые нужно сохранить: «orchestrator owns execution · capabilities own domain behavior · policies own permissions» (PHASE-02-PLAN, [Ф]). «AGORA governs the ecosystem; intelligent units remain operationally autonomous» — **в репозитории не зафиксировано** [Ф]; источник — постановка HERMES-GOV-001 от 2026-12-24.

## 2. ADR Inventory

Формальный ADR один: `docs/hermes/phase03/ADR-001-tenancy-contracts.md` (принят, D1–D12). MONOLITH его не видит: ADR ищутся в `docs/adr/`, а `contextGateway.adrDirs` равен `[]` [Ф].

ADR-001 нельзя просто переместить: на путь ссылается комментарий миграции `0002` (применённые миграции неприкосновенны) [Ф]. План: перенести в `docs/adr/`, на старом месте оставить файл-указатель.

Кандидаты на реконструкцию. Каждый получит пометку «реконструировано 2026-12, не создавался в момент решения», дату решения, источник и степень подтверждённости. Номера назначаются после утверждения списка.

| Кандидат | Источник | Подтверждённость |
|---|---|---|
| Идентичность пользователя только из приложения; object-level authorization; «чужое ≡ несуществующее» | SEC-003 architecture §14, капсула | высокая: утверждено и реализовано |
| Authorization Gate deny-by-default; решение политики ≠ авторизация | AUTH-001/002, refund policy owner decision | высокая |
| Metadata-only trace и ограничение ключей | SR-4, D39, D46 | высокая |
| Tenant-asserted customer identity | security contract ред. 3–4, `10-post-genesis-state` §5 | высокая |
| Сервис: PostgreSQL, API-key → tenant, идемпотентность, append-only tickets | API-004 D-3…D-12, M02 | высокая |
| HERMES: модульная эволюция, не fork | `00-owner-decision`, `09` (решение по HX-1) | высокая |
| Доменно-нейтральное ядро, замороженные контракты с тегами | PHASE-02-PLAN, VALIDATION, v1.2 | высокая |
| Миграция технической идентичности, `supportops_agent` остаётся доменом | `11-technical-identity-migration` | высокая |
| Одна попытка на run, без reclaim; polling-worker | D6, D35, OPERATIONS-C2 | высокая |
| Изоляция на уровне приложения, без RLS | D5, D45 | высокая; подлежит пересмотру до коммерции |
| Разделение HERMES / AGORA | только постановка HERMES-GOV-001 | **нужно явное решение владельца** |
| MONOLITH — не runtime-зависимость | README, roadmap-epoch-2 | высокая |

Пересмотрено: отсрочка FK на `tenants` отменена D16; формулировка D25 исправлена D40; approval-набор trace расширен v1.1 → v1.2.
**Не утверждено** (не превращать в ADR): D15, D21, D22, P1, P2, P4, P5, P6, P7, контракты STC/KAIROS/AGORA, альтернативы из `04-…`.
Открыто: durable business state; database isolation; доверенный источник `customer_id` для неаутентифицированных каналов; источник регламентов Dispatcher; политика платных LLM-вызовов.

## 3. Technical Debt Inventory

### 3.1 Подтверждённый технический долг (кандидаты в `tech-debt.md`)
| ID | Описание | Проверка |
|---|---|---|
| TD-001 (есть) | `len(tool_result.output or {})` при не-dict результате | [Ф] `hermes_core/runtime.py:227` |
| TD-002 (есть) | враждебный статус evaluator (LOW-1, принят) | [Д] |
| новый | SupportOps capability импортирует приватный `_failure_code` ядра | [Ф] `capability.py:20`, `agent.py:54` |
| новый | `codebase-layout.md` описывает удалённые пакеты | [Ф] |
| под наблюдением | нестабильная `StorageUnavailable` в PG-прогоне | [Д] `active.md`, roadmap-epoch-2 |

### 3.2 Известные ограничения (в архитектурную документацию, не в долг)
| Ограничение | Статус 2026-12-24 |
|---|---|
| Нет wall-clock таймаута исполнения run | актуально [Ф]; есть только `connect_timeout`/`statement_timeout` БД |
| Нет reclaim/retry зависшего `running` | актуально (D6) |
| Бизнес-данные in-memory | актуально (D43) |
| Нет RLS | актуально (D5) |
| Авто-регистрация tenant | актуально (D34) |
| Live Mode worker не поддерживается | актуально |
| Модели передаются схемы всех инструментов профиля | актуально [Ф] `runtime.py:592` |
| Нет sandbox для capability (G8) | актуально |
| `credential_refs` не разрешаются | актуально |

### 3.3 Отложенные инженерные решения (условия D49)
Durable Business State (Phase 07) · Explicit Tenant Provisioning (10) · Database Isolation Assessment (10) · Execution Timeouts (07) · Recovery & Reconciliation (07/10) · Strict Trace Security, P7 · Credential Isolation (до 05) · Live Evaluation (08). **Все актуальны**, ни одно не реализовано.

### 3.4 Гипотезы и предложения по контрактам
P1 Conditional Approval, P2 Trusted Facts, P4 Unknown Tool Recovery (= D22), P5 Step Semantics, P6 Multi-capability, P7 Strict `_keys`; D15, D21; Harness evolution (mutation/metamorphic/fuzzing); IDEA-001.

### 3.5 Ограничения MCP-интеграции
Agent Transport нельзя отключить сервером; TODO и Transport не проверялись; юниты systemd вне Git; путь CLI привязан к версии Node; Observer читает только основной checkout и только финализированные Stories.

### 3.6 Решено или устарело
P3 (v1.1) · F-1/D39 · глобальные хранилища и `mock_data.CASES` (D30) · flaky `12999` (D23) · tenant FK (0002) · пункты `Todo.md` про persistence/API/ownership/evaluation (в основном) · решение о `customer_id` для API.

## 4. Консолидация в Idea Store

Только после утверждения и только через `monolith idea add`. IDEA-001 уже есть; дубли не создавать. Предлагаемые записи (по одной на тему, со ссылкой на источник):
1. Strict trace key contracts (P7).
2. Фильтрация схем инструментов по `allowed_tools` (D21).
3. Unknown tool recovery (P4/D22).
4. Маркировка недоверенных результатов инструментов (D15).
5. Расширение контрактов: P1, P2, P5, P6 — одной записью.
6. Развитие Evaluation Harness (D18/D19).

Условия D49 — это требования Roadmap, а не идеи: они остаются в Roadmap и списке ограничений. Всё перечисленное — предложения, не обязательный backlog.
