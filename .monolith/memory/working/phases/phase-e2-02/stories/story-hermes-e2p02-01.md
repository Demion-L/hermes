---
type: story-capsule
id: story-hermes-e2p02-01
phase: phase-e2-02
title: "Domain Coupling Analysis"
date: 2026-12-24
status: COMPLETED
---

# STORY HERMES-E2P02-01 — Domain Coupling Analysis

## Objective

Финализирована ретроактивно 2026-12-24; проверка выполнена на текущей ревизии, а не в момент разработки; Missions и checkpoints тогда не велись.

Зафиксировать проверяемо, какие части ядра зависят от SupportOps.

## Implementation Summary

Карта зависимостей в плане Phase 02 (§2) и ratchet-тест связанности ядра с доменом. Позже (`b700b0c`) ratchet ужесточён до нуля доменных импортов.

Разработка по датам Git: 2026-11-28. Коммиты:

- `a060b2c` 2026-11-28 docs(E2-Phase02): plan, Stories HERMES-E2P02-01..07, work packages, coupling ratchet

Источники:

- `.monolith/context/planned/HERMES-E2P02-01.md`
- `docs/hermes/phase02/PHASE-02-PLAN.md`
- `docs/hermes/phase02/PHASE-02-VALIDATION.md`

Список файлов ниже получен из перечисленных коммитов (без recordings и .monolith); общий commit может относиться к нескольким Stories.

## Files Changed

- docs/hermes/phase02/PHASE-02-PLAN.md
- docs/hermes/phase02/WP-CLAUDE-2-supportops-capability.md
- docs/hermes/phase02/WP-CLAUDE-3-second-domain.md
- tests/test_core_coupling_baseline.py

## Tests

Финализирована ретроактивно 2026-12-24; проверка выполнена на текущей ревизии, а не в момент разработки; Missions и checkpoints тогда не велись.

Проверка текущей ревизии `9653d7a292b7a5a7349f37e2cff3113b8416ce46` (monolith evidence run): integrity `EVD-0013` — `env HERMES_REQUIRE_PG=1 uv run --frozen python -m pytest tests -q -p no:cacheprovider`; governance `EVD-0014` — `monolith governance check`. Это подтверждает состояние кода на этой ревизии, а не прошлые прогоны.

Критерии приёмки и чем они проверяются сейчас:

- Карта зависимостей в docs/hermes/phase02/PHASE-02-PLAN.md §2 — документ присутствует.
- tests/test_core_coupling_baseline.py (ratchet) проходит — входит в полный прогон.

Приёмка: статус COMPLETED проставлен в planning-документе commit `6828502` (Phase 02 closure), фаза опубликована в `origin/main`. Отдельной записи о приёмке владельцем именно этой Story в репозитории нет.

## Key Decisions

Ratchet вместо разовой проверки связанности. По git: в `da81715` один потолок был поднят (`runtime/agent_state.py` 6→8), другие снижены; позже тест переписан и доведён до нулей, остаток `classif*` в ядре — 10 вхождений.

## ADRs Written

None

## Lessons Learned

В planning-документе чек-боксы критериев этой Story исторически не отмечены.
