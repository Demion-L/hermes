# Сервис и хранение (`hermes_service`)

Решения — [ADR-006](../adr/ADR-006-service-persistence-and-api-credentials.md), [ADR-010](../adr/ADR-010-single-attempt-polling-worker.md). Готовой сборки HTTP-сервера и выдачи ключей нет — см. [overview](overview.md#что-в-репозитории-собрано-а-что-нет).

## Эндпоинты

| Метод и путь | Scope | Поведение |
|---|---|---|
| `GET /healthz` | — | процесс жив |
| `GET /readyz` | — | конфигурация загружена, `llm_mode`; БД не проверяется |
| `POST /v1/tickets` | `tickets:write` | 202 и `Location` для нового; 200 и `Idempotent-Replayed: true` для повтора; 409 при другом теле с тем же ключом |
| `GET /v1/tickets/{ticket_id}` | `tickets:read` | статус; ответ только у `completed`, код отказа только у `failed`; единый 404 |

`POST`: `Idempotency-Key` обязателен (`[A-Za-z0-9._:-]{8,100}`), тело `application/json` до 16 KiB: `customer_id` (1–100), `message` (1–4000), `order_id?`, `profile?`. Порядок отказов: 401 → 403 → 400 → 413 → 415 → 422. Scope `trace:read` объявлен, но эндпоинта trace нет.

Код: [routers/tickets.py](../../src/hermes_service/routers/tickets.py), [routers/health.py](../../src/hermes_service/routers/health.py). Тесты: [test_tickets_post_http.py](../../tests/service/test_tickets_post_http.py), [test_tickets_http.py](../../tests/service/test_tickets_http.py), [test_app_skeleton.py](../../tests/service/test_app_skeleton.py).

## Аутентификация

Ключ вида `sok1.<идентификатор>.<секрет>`; хранится HMAC-SHA256 с pepper (не короче 32 байт, с идентификатором версии). Одновременных проверок не больше трёх, при ожидании дольше секунды — 503 с `Retry-After`. Ограничения частоты запросов нет.

## Конфигурация

Переменные `HERMES_*` (устаревший префикс `SUPPORTOPS_*` принимается; различающиеся значения — ошибка, [ADR-009](../adr/ADR-009-technical-identity-migration.md)). `HERMES_DEMO_MODE` по умолчанию `true`; Live Mode требует `HERMES_LLM_API_KEY`, но сервис LLM-клиента не создаёт, а воркер вне Demo Mode не запускается. Пул по умолчанию до 4 соединений с таймаутами запроса, блокировки и простоя в транзакции ([config.py](../../src/hermes_service/config.py), [db/pool.py](../../src/hermes_service/db/pool.py)).

## Схема

Миграции: [0001_initial.sql](../../src/hermes_service/db/migrations/0001_initial.sql), [0002_tenants_and_run_config.sql](../../src/hermes_service/db/migrations/0002_tenants_and_run_config.sql). Применяются только командой `python -m hermes_service.db migrate` (checksum, advisory lock); применённые файлы не изменяются.

| Таблица | Содержимое | Ограничения |
|---|---|---|
| `tenants` | tenant, активная версия | не удаляется; версия не назад |
| `tenant_configs` | версии конфигурации (jsonb, hash) | неизменяемы |
| `api_credentials` | префикс, HMAC, pepper id, scopes, сроки, отзыв | префикс уникален |
| `tickets` | `tkt_…`, tenant, customer, message, order, ключ идемпотентности, hash | `UNIQUE (tenant_id, idempotency_key)`; `UPDATE` запрещён триггером (`DELETE` — нет) |
| `runs` | `run_…`, ticket, статус `accepted/running/completed/failed`, попытка, lease, профиль, версия конфигурации, ответ, код отказа | один run на тикет; составные FK по `tenant_id`; триггер переходов |
| `schema_migrations` | применённые версии | создаёт runner |

Тесты: [test_schema_pg.py](../../tests/db/test_schema_pg.py), [test_migrations_pg.py](../../tests/db/test_migrations_pg.py), [test_migration_0002_pg.py](../../tests/db/test_migration_0002_pg.py).

Приём тикета в той же транзакции регистрирует отсутствующий tenant и проверяет запрошенный профиль.

## Исполнение

`claim_next` (только `accepted`, `FOR UPDATE SKIP LOCKED`) → compose → запись версии конфигурации → прогон → `complete`/`fail` по fence. Соединение на время работы модели не удерживается. Одна попытка; `running` не перехватывается даже после истечения lease (300 с по умолчанию). Подробности, коды выхода, остановка и разбор зависших run — [OPERATIONS-C2](../hermes/phase03/OPERATIONS-C2-EXECUTION-BRIDGE.md).

Тесты: [test_run_store_pg.py](../../tests/db/test_run_store_pg.py), [test_worker_process_pg.py](../../tests/integration/test_worker_process_pg.py), [test_c2_executor_pg.py](../../tests/integration/test_c2_executor_pg.py).

PG-тесты требуют `HERMES_TEST_DATABASE_URL`; с `HERMES_REQUIRE_PG=1` его отсутствие — ошибка, а не пропуск.
