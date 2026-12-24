---
type: story-capsule
id: story-hermes-e2p03-03
phase: phase-e2-03
title: "Tenant Capability Configuration"
date: 2026-12-24
status: COMPLETED
---

# STORY HERMES-E2P03-03 — Tenant Capability Configuration

## Objective

Финализирована ретроактивно 2026-12-24; проверка выполнена на текущей ревизии, а не в момент разработки; Missions и checkpoints тогда не велись.

Модель и валидация конфигурации; миграция 0002; tenant-scoped репозиторий; сиды A/B/C.

## Implementation Summary

Модель (`src/hermes_tenancy/config.py`, из `354d095`), миграция `0002_tenants_and_run_config.sql`, `PgTenantConfigRepository`; commit `aaf7501` общий с E2P03-06.

Разработка по датам Git: 2026-12-02. Коммиты:

- `aaf7501` 2026-12-02 feat(E2P03-03,E2P03-06): migration 0002, tenant config repo, PgRunStore, MinimalRunExecutor, profile API (G1)

Источники:

- `docs/hermes/phase03/WP-CLAUDE-2-service.md`
- `.monolith/context/planned/HERMES-E2P03-03.md`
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

## Tests

Финализирована ретроактивно 2026-12-24; проверка выполнена на текущей ревизии, а не в момент разработки; Missions и checkpoints тогда не велись.

Проверка текущей ревизии `9653d7a292b7a5a7349f37e2cff3113b8416ce46` (monolith evidence run): integrity `EVD-0013` — `env HERMES_REQUIRE_PG=1 uv run --frozen python -m pytest tests -q -p no:cacheprovider`; governance `EVD-0014` — `monolith governance check`. Это подтверждает состояние кода на этой ревизии, а не прошлые прогоны.

Критерии приёмки и чем они проверяются сейчас:

- Невалидная/отсутствующая/disabled конфигурация — fail-closed — tests/tenancy/test_tenant_config.py, tests/db/test_tenant_config_repository_pg.py, tests/integration/test_g2_vertical_pg.py.
- Версия конфигурации неизменяема — tests/db/test_migration_0002_pg.py.
- Миграция откатима на пустой БД — НЕ ПОДТВЕРЖДЕНО буквально: обратной (down) миграции нет и теста отката 0002 нет. Подтверждена только атомарность применения, причём на синтетических файлах, а не на 0002: tests/db/test_migrations_pg.py::test_failed_migration_rolls_back_everything.

Приёмка: владелец принял результат Phase 03 целиком (D45, `docs/hermes/phase03/DECISIONS-D45-D51-CLOSURE.md`; статусы Stories — D48, commit `61d4504`). Отдельной записи о приёмке именно этой Story в репозитории нет.

Критерии рабочих пакетов и HX1-MT: Критерии WP-CLAUDE-2 (service) подтверждены по тестам.

## Key Decisions

Откат конфигурации — публикация новой версии (D27); FK на tenants с backfill, без каскадов (D16). Принятие с известным отклонением по DEC-2026-0005 (`docs/hermes/gov-001/07-DECISION-E2P03-03.md`): вступает в силу с утверждением владельцем digest этой campaign. Первоначальный критерий (PHASE-03-PLAN.md, `354d095`, 2026-11-28): «миграция откатима на пустой БД» — сохранён без изменений и НЕ выполнен: обратной миграции нет, доказательств отката нет.

## ADRs Written

None

## Lessons Learned

Story принята с известным отклонением, а не по выполнению всех критериев. Миграции идут только вперёд; схему после 0002 средствами проекта не вернуть, процедура восстановления не описана и не проверялась. Сиды A/B/C из цели Story появились в других commit (бизнес-сиды — `6a0dbdd`, demo-конфигурации — `0072922`).
