---
type: story-capsule
id: story-hermes-e2p02-05
phase: phase-e2-02
title: "SupportOps Capability Extraction"
date: 2026-12-24
status: COMPLETED
---

# STORY HERMES-E2P02-05 — SupportOps Capability Extraction

## Objective

Финализирована ретроактивно 2026-12-24; проверка выполнена на текущей ревизии, а не в момент разработки; Missions и checkpoints тогда не велись.

Оформить домен SupportOps как Capability; ядро не импортирует домен.

## Implementation Summary

Характеризационные тесты и граница извлечения, затем пакет `src/hermes_capabilities/supportops/`; слияние `ed3bf6a`.

Разработка по датам Git: 2026-11-28. Коммиты:

- `28c6ecf` 2026-11-28 test(E2P02-05): characterize domain models; document SupportOps extraction boundary
- `b700b0c` 2026-11-28 refactor(E2P02-05): extract SupportOps into hermes_capabilities.supportops

Источники:

- `docs/hermes/phase02/WP-CLAUDE-2-supportops-capability.md`
- `.monolith/context/planned/HERMES-E2P02-05.md`
- `docs/hermes/phase02/PHASE-02-PLAN.md`
- `docs/hermes/phase02/PHASE-02-VALIDATION.md`

Список файлов ниже получен из перечисленных коммитов (без recordings и .monolith); общий commit может относиться к нескольким Stories.

## Files Changed

- docs/hermes/phase02/E2P02-05-extraction-boundary.md
- tests/test_domain_models_characterization.py
- docs/hermes/phase02/E2P02-05-migration-handoff-claude3.md
- run_agent.py
- src/hermes_capabilities/__init__.py
- src/hermes_capabilities/supportops/__init__.py
- src/hermes_capabilities/supportops/agent.py
- src/hermes_capabilities/supportops/agent_state.py
- src/hermes_capabilities/supportops/authorization.py
- src/hermes_capabilities/supportops/capability.py
- src/hermes_capabilities/supportops/executor.py
- src/hermes_capabilities/supportops/run_manager.py
- src/hermes_capabilities/supportops/tools.py
- src/supportops_agent/runtime/agent.py (позже удалён или перенесён)
- src/supportops_agent/runtime/agent_state.py (позже удалён или перенесён)
- src/supportops_agent/runtime/run_manager.py (позже удалён или перенесён)
- src/supportops_agent/tools/authorization.py (позже удалён или перенесён)
- src/supportops_agent/tools/definitions.py (позже удалён или перенесён)
- src/supportops_agent/tools/executor.py (позже удалён или перенесён)
- tests/test_agent.py
- tests/test_agent_concurrency.py
- tests/test_authorization.py
- tests/test_business_tools.py
- tests/test_classification.py
- tests/test_classification_fail_closed.py
- tests/test_core_coupling_baseline.py
- tests/test_core_independence.py
- tests/test_exception_sanitization.py
- tests/test_integration.py
- tests/test_object_authorization.py
- tests/test_policy_consolidation.py
- tests/test_refund_evaluation.py
- tests/test_run_manager.py
- tests/test_sec003_regression.py
- tests/test_stale_trusted_context.py
- tests/test_tool_executor.py
- tests/test_trace_metadata_only.py
- tests/test_trusted_ticket_binding.py

## Tests

Финализирована ретроактивно 2026-12-24; проверка выполнена на текущей ревизии, а не в момент разработки; Missions и checkpoints тогда не велись.

Проверка текущей ревизии `9653d7a292b7a5a7349f37e2cff3113b8416ce46` (monolith evidence run): integrity `EVD-0013` — `env HERMES_REQUIRE_PG=1 uv run --frozen python -m pytest tests -q -p no:cacheprovider`; governance `EVD-0014` — `monolith governance check`. Это подтверждает состояние кода на этой ревизии, а не прошлые прогоны.

Критерии приёмки и чем они проверяются сейчас:

- Ratchet 01: доменные импорты core-файлов = 0 — tests/test_core_coupling_baseline.py, tests/test_core_independence.py.
- Поведение SupportOps и security-тесты не изменены — security-тесты входят в полный прогон; выполнено НЕ буквально: тесты мигрированы структурно.
- Доменные тесты проходят без изменения ожиданий — выполнено НЕ буквально: по git `f1e1476..6828502` ни одна тестовая функция не удалена и ни в одной не стало меньше проверок; `TOOL_REGISTRY` заменён локальными `ToolSpec`, пороги-стражи `>10` стали `>=8`, из теста слоёв убраны `tools` и `runtime`, проверка лимитов возврата не видит перенесённые файлы (IDEA-008). Раскрыто и в PHASE-02-VALIDATION.md.

Приёмка: статус COMPLETED проставлен в planning-документе commit `6828502` (Phase 02 closure), фаза опубликована в `origin/main`. Отдельной записи о приёмке владельцем именно этой Story в репозитории нет.

Критерии рабочих пакетов и HX1-MT: Критерии WP-CLAUDE-2 №3–5 подтверждены. №1 выполнен не буквально: тесты мигрированы структурно, пороги-стражи >10 → >=8, тестовые функции не удалялись. №2 частично: recordings не менялись, fake и replay совпадают; записи сравнения trace того времени нет; сравнение 2026-12-24 (`docs/hermes/gov-001/campaign/compare_traces.py`): последовательности `f1e1476` и `6828502` идентичны, кроме переименования `ticket_id` → `subject_id`.

## Key Decisions

Композиция домена и ядра — только через composition roots. ПРИНЯТО С РАСХОЖДЕНИЕМ (DEC-2026-0006 (`docs/hermes/gov-001/08-DECISION-OTHER-DEVIATIONS.md`), вступает в силу с утверждением digest): критерий «тесты без изменений» выполнен не полностью, часть покрытия потеряна.

## ADRs Written

None

## Lessons Learned

Часть модулей supportops_agent перенесена или удалена; тесты мигрированы структурно.
