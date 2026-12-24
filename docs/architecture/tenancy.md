# Мультитенантность (`hermes_tenancy`)

Решения — [ADR-001](../adr/ADR-001-tenancy-contracts.md) и [ADR-011](../adr/ADR-011-application-level-tenant-isolation.md). Код — [src/hermes_tenancy](../../src/hermes_tenancy/).

## Конфигурация

`TenantConfig` — неизменяемая версия: `tenant_id`, `version`, статус `active|disabled`, `default_profile`, до 16 профилей, `capability_settings` (только JSON-скаляры), `credential_refs` (непрозрачные ссылки, нигде не разрешаются). Профиль: имя, ровно одна capability, `allowed_tools`, метка модели, `max_steps` 1–50, `enabled` ([config.py](../../src/hermes_tenancy/config.py)). Разбор строгий; `config_hash` — SHA-256 канонического JSON.

В PostgreSQL версии только добавляются, указатель активной версии не движется назад (триггеры миграции [0002](../../src/hermes_service/db/migrations/0002_tenants_and_run_config.sql), [test_tenant_config_repository_pg.py](../../tests/db/test_tenant_config_repository_pg.py)).

Публикация конфигурации — через репозиторий из кода; HTTP API или CLI управления tenant нет (кроме `hermes_demo seed` для демо-tenant).

## Выбор профиля

`POST /v1/tickets` принимает необязательный `profile`. Неизвестный, отключённый или некорректный профиль и отключённый tenant дают один и тот же отказ. Проверка выполняется при приёме и повторно при захвате.

## Композиция

[composer.py](../../src/hermes_tenancy/composer.py):

- активная конфигурация читается на **каждый** compose — отключение действует для ещё не начатых прогонов;
- результат кэшируется по `(tenant, version, hash, profile)`; кэш-объект принадлежит одному tenant;
- каталог фабрик задаётся кодом, конфигурация только выбирает из него;
- `AgentRuntime` — новый на каждый прогон;
- версия конфигурации записывается в run до вызова модели.

Отказы — из закрытого набора: `tenant_config_missing`, `tenant_disabled`, `profile_unavailable`, `composition_error`, `tenant_mismatch`, `agent_execution_error`, `run_not_completed` ([errors.py](../../src/hermes_tenancy/errors.py)).

## Данные

`InMemoryTenantDataProvider` создаёт одно хранилище на (tenant, capability). Оно живёт, пока жив процесс, и **не персистентно** ([data.py](../../src/hermes_tenancy/data.py)).

## Что проверено

[test_composition.py](../../tests/tenancy/test_composition.py) (независимость конфигураций, отсутствие общего состояния), [test_t3_pg_real_stack.py](../../tests/integration/test_t3_pg_real_stack.py) (параллельное исполнение на PostgreSQL), [tests/security_eval](../../tests/security_eval/) (кросс-tenant атаки). Вердикт и его границы — [D45](../hermes/phase03/DECISIONS-D45-D51-CLOSURE.md), [guarantees-and-limitations](guarantees-and-limitations.md).

Демо-tenant: `demo-a` (поддержка), `demo-b` (обслуживание), `demo-c` (оба профиля, другие данные при тех же идентификаторах).
