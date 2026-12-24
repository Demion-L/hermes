---
type: story-capsule
id: story-hermes-e2p03-01
phase: phase-e2-03
title: "Baseline & Tenancy Contracts"
date: 2026-12-24
status: COMPLETED
---

# STORY HERMES-E2P03-01 — Baseline & Tenancy Contracts

## Objective

Финализирована ретроактивно 2026-12-24; проверка выполнена на текущей ревизии, а не в момент разработки; Missions и checkpoints тогда не велись.

Контракты hermes_tenancy, ADR-001, P3 в ядре (v1.1), критерии T1–T12, общая baseline G0.

## Implementation Summary

Пакет `src/hermes_tenancy/`, план и work packages Phase 03, критерии HX-1-MT; тег `hermes-tenancy-contracts-v1` на `354d095`.

Разработка по датам Git: 2026-11-28. Коммиты:

- `354d095` 2026-11-28 feat(E2P03-01): G0 contract freeze — tenancy contracts v1, core trace namespace (P3, v1.1), Phase 03 plan and work packages

Источники:

- `.monolith/context/planned/HERMES-E2P03-01.md`
- `docs/hermes/phase03/PHASE-03-PLAN.md`
- `docs/hermes/phase03/PHASE-03-FINAL-EVIDENCE.md`
- `docs/hermes/phase03/DECISIONS-D45-D51-CLOSURE.md`

Список файлов ниже получен из перечисленных коммитов (без recordings и .monolith); общий commit может относиться к нескольким Stories.

## Files Changed

- docs/hermes/phase02/CONTRACT-PROPOSALS-v1.1.md
- docs/hermes/phase03/ADR-001-tenancy-contracts.md
- docs/hermes/phase03/HX1-MT-CRITERIA.md
- docs/hermes/phase03/PHASE-03-PLAN.md
- docs/hermes/phase03/WP-CLAUDE-2-service.md
- docs/hermes/phase03/WP-CLAUDE-3-domain.md
- src/hermes_core/registry.py
- src/hermes_core/runtime.py
- src/hermes_tenancy/__init__.py
- src/hermes_tenancy/config.py
- src/hermes_tenancy/contracts.py
- src/hermes_tenancy/data.py
- src/hermes_tenancy/errors.py
- src/hermes_tenancy/trusted.py
- tests/hermes_core/test_core_trace_namespace.py
- tests/tenancy/__init__.py
- tests/tenancy/hx1_criteria.py
- tests/tenancy/test_hx1_skeleton.py
- tests/tenancy/test_tenancy_layering.py
- tests/tenancy/test_tenant_config.py
- tests/tenancy/test_trusted_and_data.py
- tests/test_core_independence.py

## Tests

Финализирована ретроактивно 2026-12-24; проверка выполнена на текущей ревизии, а не в момент разработки; Missions и checkpoints тогда не велись.

Проверка текущей ревизии `9653d7a292b7a5a7349f37e2cff3113b8416ce46` (monolith evidence run): integrity `EVD-0013` — `env HERMES_REQUIRE_PG=1 uv run --frozen python -m pytest tests -q -p no:cacheprovider`; governance `EVD-0014` — `monolith governance check`. Это подтверждает состояние кода на этой ревизии, а не прошлые прогоны.

Критерии приёмки и чем они проверяются сейчас:

- Типы и ADR в docs/, тег hermes-tenancy-contracts-v1 — docs/adr/ADR-001-tenancy-contracts.md (перенесён в HERMES-GOV-001); тег присутствует.
- Каркас тестов T1–T12 collect-only (xfail) — историческое состояние G0; позже xfail заменены исполняемыми проверками (`8b0bbd6`), tests/tenancy/test_hx1_skeleton.py.

Приёмка: владелец принял результат Phase 03 целиком (D45, `docs/hermes/phase03/DECISIONS-D45-D51-CLOSURE.md`; статусы Stories — D48, commit `61d4504`). Отдельной записи о приёмке именно этой Story в репозитории нет.

## Key Decisions

Решения D1–D12: профили без combined, аддитивный P3, RLS отложен, application-level изоляция.

## ADRs Written

None

## Lessons Learned

Контракты заморожены до параллельной реализации. Фикстур синтетических tenant A/B/C, названных в цели плана, в `354d095` ещё нет; стенд появился в `ab690ec`.
