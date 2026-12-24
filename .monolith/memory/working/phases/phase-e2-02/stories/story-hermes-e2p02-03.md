---
type: story-capsule
id: story-hermes-e2p02-03
phase: phase-e2-02
title: "Configurable Capability Registry"
date: 2026-12-24
status: COMPLETED
---

# STORY HERMES-E2P02-03 — Configurable Capability Registry

## Objective

Финализирована ретроактивно 2026-12-24; проверка выполнена на текущей ревизии, а не в момент разработки; Missions и checkpoints тогда не велись.

Единая точка сборки неизменяемого ResolvedProfile из capability и AgentProfile.

## Implementation Summary

`src/hermes_core/registry.py`: fail-closed сборка профиля без модульных глобалей реестра. Реализована одним commit вместе с контрактами и runtime.

Разработка по датам Git: 2026-11-28. Коммиты:

- `da81715` 2026-11-28 feat(E2-Phase02): hermes_core contracts, registry and parameterized runtime (E2P02-02/03/04)

Источники:

- `.monolith/context/planned/HERMES-E2P02-03.md`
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

## Tests

Финализирована ретроактивно 2026-12-24; проверка выполнена на текущей ревизии, а не в момент разработки; Missions и checkpoints тогда не велись.

Проверка текущей ревизии `9653d7a292b7a5a7349f37e2cff3113b8416ce46` (monolith evidence run): integrity `EVD-0013` — `env HERMES_REQUIRE_PG=1 uv run --frozen python -m pytest tests -q -p no:cacheprovider`; governance `EVD-0014` — `monolith governance check`. Это подтверждает состояние кода на этой ревизии, а не прошлые прогоны.

Критерии приёмки и чем они проверяются сейчас:

- Fail-closed проверки сборки покрыты тестами — tests/hermes_core/test_core_registry.py.
- Нет модульных глобалей реестра — проверено чтением кода: в src/hermes_core/registry.py нет изменяемых реестров на уровне модуля (там классы, функция проверки и неизменяемые значения); отдельного теста именно на это нет (tests/test_no_global_business_state.py покрывает домены).
- Права только из AgentProfile.allowed_tools — tests/hermes_core/test_core_registry.py::test_resolves_and_exposes_only_declared_tools, test_capability_has_no_authority_fields.

Приёмка: статус COMPLETED проставлен в planning-документе commit `6828502` (Phase 02 closure), фаза опубликована в `origin/main`. Отдельной записи о приёмке владельцем именно этой Story в репозитории нет.

## Key Decisions

Реестр — объект, а не глобальная таблица.

## ADRs Written

None

## Lessons Learned

Отдельного commit для этой Story нет: `da81715` общий с E2P02-02 и E2P02-04. Глобальный `TOOL_REGISTRY` SupportOps удалён позже, в `b4d9a57`.
