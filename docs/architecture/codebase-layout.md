# Структура кодовой базы

Текущая раскладка. Устройство и взаимодействие компонентов — [overview](overview.md).

```
src/
  hermes_core/                 доменно-нейтральное ядро
    runtime.py                 AgentRuntime: цикл прогона
    registry.py                Capability Registry, ResolvedProfile
    contracts.py               Capability, PreStep, RunRequest, TrustedContext
    authorization.py           Authorization Gate (deny-by-default)
    executor.py                исполнение вызова инструмента
    tools.py                   ToolSpec
    trace.py, tracing.py       модели trace и фильтрация метаданных
  hermes_tenancy/              TenantConfig, composer, trusted tenant id, data scopes, контракты исполнителя
  hermes_capabilities/
    supportops/                адаптация SupportOps к ядру, SupportAgent
    property_maintenance/      второй (синтетический) домен
  supportops_agent/            предметная часть SupportOps
    models.py, classification.py
    business/                  заказы и кейсы, object-level проверки, refund-политика, demo seed
  hermes_service/              HTTP (routers/, security/), PostgreSQL (db/, repositories/), исполнение (execution/)
  hermes_demo/                 composition root Demo Mode, DemoClient, CLI
evaluation/                    офлайн-оценка сценариев
evals/, scripts/               оценка классификатора на реальной модели
tests/                         в т.ч. hermes_core, tenancy, service, db, integration, security_eval, property_maintenance, evaluation
experiments/agent_commons/     изолированный эксперимент, не часть платформы
docs/                          architecture/, adr/, security/, design/ (исторические), hermes/ (исторические записи Epoch II)
```

## Зависимости пакетов

| Пакет | Может импортировать из `src/` |
|---|---|
| `hermes_core` | — |
| `hermes_tenancy` | `hermes_core` |
| `supportops_agent` | `hermes_core` |
| `hermes_capabilities` | `hermes_core`, `supportops_agent` |
| `hermes_service` | `hermes_core`, `hermes_tenancy` |
| `hermes_demo` | все перечисленные; его не импортирует никто |

Проверяется [test_architecture_boundaries_d41.py](../../tests/test_architecture_boundaries_d41.py). Внутри `supportops_agent` порядок `models ← classification ← business` проверяет [test_package_layering.py](../../tests/test_package_layering.py).

## Старые пути

Пакеты `supportops_agent.runtime` и `supportops_agent.tools` удалены в E2-Phase 02, `supportops_service` переименован в `hermes_service` в E2-Phase 01 ([миграция идентификаторов](../hermes/11-technical-identity-migration.md)). Документы `docs/design`, `docs/security`, `docs/hermes/0*`, ретроспектива и планы в `.monolith/context` описывают состояние на момент написания и сохраняют старые пути (roadmap в `.monolith/context/maps/` — текущий).

| Было (Epoch I) | Стало |
|---|---|
| `supportops_agent.agent`, `agent_state`, `run_manager` | `hermes_capabilities.supportops.*`; цикл прогона — `hermes_core.runtime` |
| `supportops_agent.tool_definitions`, `authorization`, `tool_executor` | `hermes_capabilities.supportops.tools` / `authorization` / `executor` поверх `hermes_core` |
| `supportops_agent.tools` (бизнес-функции) | `supportops_agent.business.support_tools` |
| `supportops_agent.mock_data`, `policy`, `refund_*` | `supportops_agent.business.*` |
| `supportops_service` | `hermes_service` |
