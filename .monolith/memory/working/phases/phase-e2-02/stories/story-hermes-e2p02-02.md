---
type: story-capsule
id: story-hermes-e2p02-02
phase: phase-e2-02
title: "Capability Contracts"
date: 2026-12-24
status: COMPLETED
---

# STORY HERMES-E2P02-02 — Capability Contracts

## Objective

Финализирована ретроактивно 2026-12-24; проверка выполнена на текущей ревизии, а не в момент разработки; Missions и checkpoints тогда не велись.

Минимальные контракты Capability/ToolSpec/PreStep/FinalComposer/AgentProfile и conformance-набор G1–G8.

## Implementation Summary

Контракты в `src/hermes_core/contracts.py` и `tools.py`, conformance- и immutability-тесты, заморозка контрактов v1 (тег `hermes-core-contracts-v1` на `52f3beb`).

Разработка по датам Git: 2026-11-28. Коммиты:

- `da81715` 2026-11-28 feat(E2-Phase02): hermes_core contracts, registry and parameterized runtime (E2P02-02/03/04)
- `52f3beb` 2026-11-28 docs(E2-Phase02): contract freeze v1, handoff clarification, G8 immutability tests

Источники:

- `.monolith/context/planned/HERMES-E2P02-02.md`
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
- tests/hermes_core/test_core_immutability.py

## Tests

Финализирована ретроактивно 2026-12-24; проверка выполнена на текущей ревизии, а не в момент разработки; Missions и checkpoints тогда не велись.

Проверка текущей ревизии `9653d7a292b7a5a7349f37e2cff3113b8416ce46` (monolith evidence run): integrity `EVD-0013` — `env HERMES_REQUIRE_PG=1 uv run --frozen python -m pytest tests -q -p no:cacheprovider`; governance `EVD-0014` — `monolith governance check`. Это подтверждает состояние кода на этой ревизии, а не прошлые прогоны.

Критерии приёмки и чем они проверяются сейчас:

- Контракты утверждены владельцем — ПРЯМОЙ ЗАПИСИ ОБ УТВЕРЖДЕНИИ (D1) в репозитории НЕТ; статус PHASE-02-PLAN так и остался «ПРЕДЛОЖЕНИЕ». Косвенные признаки: отметка [x] в planning-документе, «CONTRACT FREEZE v1» в HANDOFF-core-contracts, тег v1, D10 (о публикации тега). DEC-2026-0006 содержит новое ретроактивное утверждение контрактов владельцем датой принятия; согласования того времени оно не подтверждает.
- Типы неизменяемы; сборочные проверки описаны — tests/hermes_core/test_core_immutability.py.
- Conformance-набор и negative-набор враждебной capability — tests/hermes_core/test_core_conformance.py, tests/property_maintenance/test_hostile_capability.py.

Приёмка: статус COMPLETED проставлен в planning-документе commit `6828502` (Phase 02 closure), фаза опубликована в `origin/main`. Отдельной записи о приёмке владельцем именно этой Story в репозитории нет.

## Key Decisions

Права только из профиля владельца приложения; capability не получает ExecutionContext и policy (G8). Защита — от ошибок и LLM, не от злонамеренного Python в доверенном процессе. ПРИНЯТО С РАСХОЖДЕНИЕМ (DEC-2026-0006 (`docs/hermes/gov-001/08-DECISION-OTHER-DEVIATIONS.md`), вступает в силу с утверждением digest): нет прямой записи об утверждении контрактов владельцем.

## ADRs Written

None

## Lessons Learned

Отложенные предложения к контрактам: docs/hermes/phase02/CONTRACT-PROPOSALS-v1.1.md (P3 реализован позже, в Phase 03).
