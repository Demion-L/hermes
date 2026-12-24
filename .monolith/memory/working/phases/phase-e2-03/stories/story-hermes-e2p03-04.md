---
type: story-capsule
id: story-hermes-e2p03-04
phase: phase-e2-03
title: "Tenant-Specific Composition"
date: 2026-12-24
status: COMPLETED
---

# STORY HERMES-E2P03-04 — Tenant-Specific Composition

## Objective

Финализирована ретроактивно 2026-12-24; проверка выполнена на текущей ревизии, а не в момент разработки; Missions и checkpoints тогда не велись.

TenantComposer, кэш по ключу, профили A/B/C, T1/T2/T6.

## Implementation Summary

Каталог фабрик и `TenantComposer` с fingerprint профиля; проверено на реальных фабриках в `be81904`.

Разработка по датам Git: 2026-12-02. Коммиты:

- `ab690ec` 2026-12-02 feat(E2P03-02,04): TenantComposer, tenant-bound runtime, HX-1-MT stand (T1/T2/T6 at composition level)

Источники:

- `docs/hermes/phase03/HX1-MT-CRITERIA.md`
- `.monolith/context/planned/HERMES-E2P03-04.md`
- `docs/hermes/phase03/PHASE-03-PLAN.md`
- `docs/hermes/phase03/PHASE-03-FINAL-EVIDENCE.md`
- `docs/hermes/phase03/DECISIONS-D45-D51-CLOSURE.md`

Список файлов ниже получен из перечисленных коммитов (без recordings и .monolith); общий commit может относиться к нескольким Stories.

## Files Changed

- src/hermes_tenancy/composer.py
- src/hermes_tenancy/fingerprint.py
- src/hermes_tenancy/memory.py
- tests/tenancy/graph.py
- tests/tenancy/hx1_criteria.py
- tests/tenancy/stand.py
- tests/tenancy/test_composition.py
- tests/tenancy/test_hx1_skeleton.py
- tests/tenancy/test_stand_concurrency.py
- tests/tenancy/test_trusted_tenant_context.py

## Tests

Финализирована ретроактивно 2026-12-24; проверка выполнена на текущей ревизии, а не в момент разработки; Missions и checkpoints тогда не велись.

Проверка текущей ревизии `9653d7a292b7a5a7349f37e2cff3113b8416ce46` (monolith evidence run): integrity `EVD-0013` — `env HERMES_REQUIRE_PG=1 uv run --frozen python -m pytest tests -q -p no:cacheprovider`; governance `EVD-0014` — `monolith governance check`. Это подтверждает состояние кода на этой ревизии, а не прошлые прогоны.

Критерии приёмки и чем они проверяются сейчас:

- Изменение конфигурации A не меняет ResolvedProfile B/C — tests/tenancy/test_real_stack_hx1.py (T1), test_composition.py.
- Combined-profile даёт документированный отказ — tests/tenancy/test_tenant_config.py (D1).

Приёмка: владелец принял результат Phase 03 целиком (D45, `docs/hermes/phase03/DECISIONS-D45-D51-CLOSURE.md`; статусы Stories — D48, commit `61d4504`). Отдельной записи о приёмке именно этой Story в репозитории нет.

Критерии рабочих пакетов и HX1-MT: Собственных пунктов в WP-пакетах нет; T1, T2, T6 подтверждены.

## Key Decisions

Отдельные профили вместо combined (D1).

## ADRs Written

None

## Lessons Learned

Отдельного commit для этой Story нет: `ab690ec` общий с E2P03-02.
