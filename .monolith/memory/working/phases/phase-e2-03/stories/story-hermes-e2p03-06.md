---
type: story-capsule
id: story-hermes-e2p03-06
phase: phase-e2-03
title: "Service-to-Runtime Bridge"
date: 2026-12-24
status: COMPLETED
---

# STORY HERMES-E2P03-06 — Service-to-Runtime Bridge

## Objective

Финализирована ретроактивно 2026-12-24; проверка выполнена на текущей ревизии, а не в момент разработки; Missions и checkpoints тогда не велись.

PgRunStore, RunExecutor, поле profile в API, вертикальный сценарий.

## Implementation Summary

Claim/fence/complete в PostgreSQL, executor, polling-worker и Demo Mode assembly; слияния `406f9e4`, `c9927e9`.

Разработка по датам Git: 2026-12-02. Коммиты:

- `aaf7501` 2026-12-02 feat(E2P03-03,E2P03-06): migration 0002, tenant config repo, PgRunStore, MinimalRunExecutor, profile API (G1)
- `0072922` 2026-12-02 feat(E2P03-06): operational execution bridge — polling worker, Demo Mode assembly, process-level PG tests

Источники:

- `docs/hermes/phase03/WP-CLAUDE-2-service.md`
- `.monolith/context/planned/HERMES-E2P03-06.md`
- `docs/hermes/phase03/PHASE-03-PLAN.md`
- `docs/hermes/phase03/PHASE-03-FINAL-EVIDENCE.md`
- `docs/hermes/phase03/DECISIONS-D45-D51-CLOSURE.md`

Список файлов ниже получен из перечисленных коммитов (без recordings и .monolith); общий commit может относиться к нескольким Stories.

## Files Changed

- docs/hermes/phase03/HANDOFF-C2-G1.md
- src/hermes_service/db/errors.py
- src/hermes_service/db/migrations/0002_tenants_and_run_config.sql
- src/hermes_service/execution/__init__.py
- src/hermes_service/execution/executor.py
- src/hermes_service/repositories/_inputs.py
- src/hermes_service/repositories/fakes.py
- src/hermes_service/repositories/protocols.py
- src/hermes_service/repositories/run_store.py
- src/hermes_service/repositories/tenant_configs.py
- src/hermes_service/repositories/tickets.py
- src/hermes_service/routers/tickets.py
- src/hermes_service/schemas.py
- tests/c2_support/__init__.py
- tests/c2_support/pg.py
- tests/db/conftest.py
- tests/db/pg_test_helpers.py
- tests/db/test_migration_0002_pg.py
- tests/db/test_migrations_pg.py
- tests/db/test_run_store_pg.py
- tests/db/test_schema_pg.py
- tests/db/test_tenant_config_repository_pg.py
- tests/db/test_tickets_pg.py
- tests/integration/test_alpha_beta_integration_pg.py
- tests/integration/test_c2_executor_pg.py
- tests/integration/test_c2_profile_pg.py
- tests/repositories/test_sql_tenant_guard.py
- tests/repositories/test_static_boundaries.py
- tests/security_pg/test_credential_repository_pg.py
- tests/service/test_executor.py
- tests/service/test_service_layering_c2.py
- tests/service/test_tickets_profile_http.py
- docs/hermes/phase03/HANDOFF-C2-BRIDGE.md
- docs/hermes/phase03/OPERATIONS-C2-EXECUTION-BRIDGE.md
- src/hermes_demo/__init__.py
- src/hermes_demo/__main__.py
- src/hermes_demo/assembly.py
- src/hermes_demo/llm.py
- src/hermes_demo/worker.py
- src/hermes_service/db/__main__.py
- src/hermes_service/execution/worker.py
- src/hermes_service/worker.py
- tests/integration/test_worker_process_pg.py
- tests/integration/test_worker_storage_pg.py
- tests/service/test_demo_client.py
- tests/service/test_worker_loop.py

## Tests

Финализирована ретроактивно 2026-12-24; проверка выполнена на текущей ревизии, а не в момент разработки; Missions и checkpoints тогда не велись.

Проверка текущей ревизии `9653d7a292b7a5a7349f37e2cff3113b8416ce46` (monolith evidence run): integrity `EVD-0013` — `env HERMES_REQUIRE_PG=1 uv run --frozen python -m pytest tests -q -p no:cacheprovider`; governance `EVD-0014` — `monolith governance check`. Это подтверждает состояние кода на этой ревизии, а не прошлые прогоны.

Критерии приёмки и чем они проверяются сейчас:

- Authenticated request — run completed — ответ и эффект только в своём tenant — tests/integration/test_g2_vertical_pg.py, test_c2_executor_pg.py, test_worker_process_pg.py.
- Идемпотентность не нарушена — tests/integration/test_tickets_post_pg.py.

Приёмка: владелец принял результат Phase 03 целиком (D45, `docs/hermes/phase03/DECISIONS-D45-D51-CLOSURE.md`; статусы Stories — D48, commit `61d4504`). Отдельной записи о приёмке именно этой Story в репозитории нет.

Критерии рабочих пакетов и HX1-MT: Критерии WP-CLAUDE-2 (service) подтверждены по тестам; T9 подтверждён.

## Key Decisions

Одна попытка на run без reclaim (D6); worker опрашивает PostgreSQL, брокера нет; только Demo Mode.

## ADRs Written

None

## Lessons Learned

Exactly-once, таймауты исполнения и восстановление после сбоя не заявляются. Границы пути сервиса: готовой сборки HTTP-сервера с /v1 нет (create_app собирают только тесты); src/hermes_demo/assembly.py создаёт SupportOps без классификатора, поэтому классификация и policy-first ответ о возврате в пути worker не выполняются.
