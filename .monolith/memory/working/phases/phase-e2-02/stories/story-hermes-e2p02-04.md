---
type: story-capsule
id: story-hermes-e2p02-04
phase: phase-e2-02
title: "Parameterized Execution Runtime"
date: 2026-12-24
status: COMPLETED
---

# STORY HERMES-E2P02-04 — Parameterized Execution Runtime

## Objective

Финализирована ретроактивно 2026-12-24; проверка выполнена на текущей ревизии, а не в момент разработки; Missions и checkpoints тогда не велись.

AgentRuntime(client, resolved_profile); SupportAgent — оболочка; модель и лимиты из профиля.

## Implementation Summary

`src/hermes_core/runtime.py`; `e6e3e6f` — исправление целостности профиля (profile read-only, reconfigure под lock).

Разработка по датам Git: 2026-11-28. Коммиты:

- `da81715` 2026-11-28 feat(E2-Phase02): hermes_core contracts, registry and parameterized runtime (E2P02-02/03/04)
- `e6e3e6f` 2026-11-28 fix(hermes_core): read-only AgentRuntime.profile, guarded reconfigure (Execution Profile Integrity)

Источники:

- `.monolith/context/planned/HERMES-E2P02-04.md`
- `docs/hermes/phase02/PHASE-02-PLAN.md`
- `docs/hermes/phase02/PHASE-02-VALIDATION.md`

Список файлов ниже получен из перечисленных коммитов (без recordings и .monolith); общий commit может относиться к нескольким Stories.

## Files Changed

- docs/hermes/phase02/HANDOFF-core-contracts.md
- src/hermes_core/__init__.py
- src/hermes_core/authorization.py
- src/hermes_core/contracts.py
- src/hermes_core/executor.py
- src/hermes_core/registry.py
- src/hermes_core/runtime.py
- src/hermes_core/tools.py
- src/hermes_core/trace.py
- src/hermes_core/tracing.py
- src/supportops_agent/models.py
- src/supportops_agent/runtime/agent.py (позже удалён или перенесён)
- src/supportops_agent/runtime/agent_state.py (позже удалён или перенесён)
- src/supportops_agent/runtime/run_manager.py (позже удалён или перенесён)
- src/supportops_agent/tools/authorization.py (позже удалён или перенесён)
- src/supportops_agent/tools/definitions.py (позже удалён или перенесён)
- src/supportops_agent/tools/executor.py (позже удалён или перенесён)
- tests/hermes_core/core_toy_domain.py
- tests/hermes_core/test_core_conformance.py
- tests/hermes_core/test_core_registry.py
- tests/test_core_coupling_baseline.py
- tests/test_core_independence.py
- src/supportops_agent/runtime/__init__.py (позже удалён или перенесён)
- src/supportops_agent/tools/__init__.py (позже удалён или перенесён)
- tests/hermes_core/test_core_profile_integrity.py

## Tests

Финализирована ретроактивно 2026-12-24; проверка выполнена на текущей ревизии, а не в момент разработки; Missions и checkpoints тогда не велись.

Проверка текущей ревизии `9653d7a292b7a5a7349f37e2cff3113b8416ce46` (monolith evidence run): integrity `EVD-0013` — `env HERMES_REQUIRE_PG=1 uv run --frozen python -m pytest tests -q -p no:cacheprovider`; governance `EVD-0014` — `monolith governance check`. Это подтверждает состояние кода на этой ревизии, а не прошлые прогоны.

Критерии приёмки и чем они проверяются сейчас:

- Полный regression SupportOps без правки ожиданий (не менее 1376 passed, PG 16) — по git в `da81715` из существующих тестов изменён только ratchet связанности (потолок `runtime/agent_state.py` 6→8, `executor.py` 16→12, `authorization.py` 18→15); 1533 passed и структурная миграция тестов — заявлено в docs/hermes/phase02/PHASE-02-VALIDATION.md. Текущий полный прогон — Evidence ниже.
- Константы `MODEL_NAME/MAX_STEPS` берутся из профиля — `src/hermes_core/runtime.py` (проверено чтением; отдельный тест именно на это не найден).
- Replay 27 сценариев идентичен — tests/test_t12_historical_evaluation_unchanged.py, tests/evaluation/test_record_replay.py.
- HTTP/persistence контракты неизменны — на момент Phase 02 — заявлено в docs/hermes/phase02/PHASE-02-VALIDATION.md (0 изменённых файлов hermes_service); позже контракты расширены аддитивно в Phase 03.

Приёмка: статус COMPLETED проставлен в planning-документе commit `6828502` (Phase 02 closure), фаза опубликована в `origin/main`. Отдельной записи о приёмке владельцем именно этой Story в репозитории нет.

## Key Decisions

Семантика lock/owner/seal/fail-closed перенесена в ядро без изменения.

## ADRs Written

None

## Lessons Learned

Ревью безопасности нашло возможность подмены профиля во время жизни runtime; исправлено в `e6e3e6f`.
