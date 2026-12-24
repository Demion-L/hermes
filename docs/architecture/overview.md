# HERMES: обзор архитектуры

HERMES (ранее SupportOps Agent) — платформа исполнения бизнес-задач интеллектуальными юнитами: модель выбирает инструменты, а код решает, что ей разрешено. SupportOps — первый предметный домен, Property Maintenance — второй, синтетический.

Принцип: **orchestrator owns execution · capabilities own domain behavior · policies own permissions** ([hermes_core/__init__.py](../../src/hermes_core/__init__.py)).

Состояние реализации — экспериментальная платформа, проверенная на детерминированных fake LLM. Границы гарантий собраны только в [guarantees-and-limitations](guarantees-and-limitations.md).

## Компоненты

| Пакет (`src/`) | Владеет | Подробно |
|---|---|---|
| `hermes_core` | цикл исполнения, реестр capability, Authorization Gate, trace | [execution-core](execution-core.md) |
| `hermes_tenancy` | конфигурация tenant, выбор профиля, композиция, data scopes | [tenancy](tenancy.md) |
| `hermes_service` | HTTP, аутентификация, PostgreSQL, исполнитель и цикл воркера | [service-and-persistence](service-and-persistence.md) |
| `hermes_capabilities` | две capability: `supportops`, `property_maintenance` | [capabilities](capabilities.md) |
| `supportops_agent` | предметная модель SupportOps: модели, классификация, бизнес-правила | [capabilities](capabilities.md) |
| `hermes_demo` | composition root Demo Mode, детерминированная модель, CLI | этот документ |
| `evaluation/` (в корне) | офлайн-оценка сценариев | [evaluation](evaluation.md) |

Разрешённые зависимости между пакетами заданы матрицей в [test_architecture_boundaries_d41.py](../../tests/test_architecture_boundaries_d41.py): ядро не импортирует никого; `tenancy` и `supportops_agent` — только ядро; `service` — ядро и tenancy; capability — ядро и `supportops_agent`; всё вместе соединяет только `hermes_demo`, который никто не импортирует.

## Путь запроса

```text
backend tenant
  │ POST /v1/tickets  (Bearer API key, Idempotency-Key)
  ▼
hermes_service: authentication → scope → валидация
  │ одна транзакция: tickets + runs(status=accepted)
  ▼
PostgreSQL  ◄──── claim (FOR UPDATE SKIP LOCKED) ──── worker: python -m hermes_demo.worker
                                                       │ MinimalRunExecutor
                                                       ▼
                         composition root (hermes_demo/assembly.py)
                         DefaultTenantComposer: активная конфигурация tenant → профиль → capability
                                                       │ record_config_version (до вызова модели)
                                                       ▼
                         AgentRuntime: pre-steps → модель → [Gate → инструмент]* → composer
                                                       │ trace (только метаданные, в памяти)
                                                       ▼
                         UPDATE runs ... WHERE tenant, run, attempt, lease_owner, status='running'
  ▲
  │ GET /v1/tickets/{id}
backend tenant
```

По шагам:

1. **Приём.** `tenant_id` берётся только из проверенного API-ключа; тело — `customer_id`, `message`, опционально `order_id`, `profile`; лишние поля отклоняются ([routers/tickets.py](../../src/hermes_service/routers/tickets.py)).
2. **Сохранение.** Тикет и run создаются одной транзакцией; повтор с тем же ключом идемпотентности не создаёт новый run ([repositories/tickets.py](../../src/hermes_service/repositories/tickets.py)).
3. **Захват.** Воркер забирает один `accepted` run и помечает его `running` ([run_store.py](../../src/hermes_service/repositories/run_store.py)).
4. **Композиция.** Исполнитель просит composer собрать профиль по конфигурации именно этого tenant; отказ композиции завершает run кодом из закрытого набора, модель не вызывается ([execution/executor.py](../../src/hermes_service/execution/executor.py), [composer.py](../../src/hermes_tenancy/composer.py)).
5. **Исполнение.** Новый `AgentRuntime` на каждый run; каждый вызов инструмента проходит Gate, доверенные значения подставляет исполнитель, а не модель ([runtime.py](../../src/hermes_core/runtime.py), [executor.py](../../src/hermes_core/executor.py)).
6. **Итог.** `completed` — только при trace в статусе COMPLETED и непустом ответе; иначе `failed`. Запись условная по fence.

Сквозной тест пути на PostgreSQL — [test_g2_vertical_pg.py](../../tests/integration/test_g2_vertical_pg.py).

## Что в репозитории собрано, а что нет

- **Воркер** имеет точку входа (`python -m hermes_demo.worker`) и работает только в Demo Mode.
- **HTTP-сервер** как готовая сборка **отсутствует**: `create_app` подключает `/v1` только если вызывающий передаст репозиторий учётных данных, pepper и роутер тикетов, а это делают только тесты. Запуск фабрики без аргументов даёт лишь `/healthz` и `/readyz` ([app.py](../../src/hermes_service/app.py)).
- **Выдачи API-ключей** (CLI или API) нет.
- Для демонстрации без HTTP есть `python -m hermes_demo seed|submit|show` — он пишет в БД напрямую, в обход аутентификации ([hermes_demo/__main__.py](../../src/hermes_demo/__main__.py)). Команды запуска — в [OPERATIONS-C2](../hermes/phase03/OPERATIONS-C2-EXECUTION-BRIDGE.md).

## Дальше читать

- [authorization-and-trust](authorization-and-trust.md) — кто кому доверяет
- [guarantees-and-limitations](guarantees-and-limitations.md) — что гарантируется и что нет
- [glossary](glossary.md), [codebase-layout](codebase-layout.md), [индекс ADR](../adr/README.md)
