---
type: story-capsule
id: story-hermes-e2p03-05
phase: phase-e2-03
title: "Tenant Data Isolation"
date: 2026-12-24
status: COMPLETED
---

# STORY HERMES-E2P03-05 — Tenant Data Isolation

## Objective

Финализирована ретроактивно 2026-12-24; проверка выполнена на текущей ревизии, а не в момент разработки; Missions и checkpoints тогда не велись.

SupportStore на tenant, фабрики capability, устранение глобального бизнес-состояния (T4/T7).

## Implementation Summary

Tenant-scoped in-memory сторы, привязка handler’ов через partial, фабрики capability, миграция harness и тестов; слияние `71d8ee7`.

Разработка по датам Git: 2026-12-02. Коммиты:

- `6a0dbdd` 2026-12-02 feat(E2P03-05): tenant-scoped business stores, capability factories, global state removed

Источники:

- `docs/hermes/phase03/WP-CLAUDE-3-domain.md`
- `.monolith/context/planned/HERMES-E2P03-05.md`
- `docs/hermes/phase03/PHASE-03-PLAN.md`
- `docs/hermes/phase03/PHASE-03-FINAL-EVIDENCE.md`
- `docs/hermes/phase03/DECISIONS-D45-D51-CLOSURE.md`

Список файлов ниже получен из перечисленных коммитов (без recordings и .monolith); общий commit может относиться к нескольким Stories.

## Files Changed

- evaluation/domains/supportops.py
- evaluation/runner.py
- src/hermes_capabilities/errors.py
- src/hermes_capabilities/property_maintenance/capability.py
- src/hermes_capabilities/property_maintenance/composer.py
- src/hermes_capabilities/property_maintenance/factory.py
- src/hermes_capabilities/property_maintenance/store.py
- src/hermes_capabilities/property_maintenance/tools.py
- src/hermes_capabilities/property_maintenance/urgency.py
- src/hermes_capabilities/supportops/agent.py
- src/hermes_capabilities/supportops/capability.py
- src/hermes_capabilities/supportops/executor.py
- src/hermes_capabilities/supportops/factory.py
- src/hermes_capabilities/supportops/tools.py
- src/supportops_agent/business/mock_data.py
- src/supportops_agent/business/refund_evaluation.py
- src/supportops_agent/business/refund_facts.py
- src/supportops_agent/business/refund_response.py
- src/supportops_agent/business/store.py
- src/supportops_agent/business/support_tools.py
- src/supportops_agent/business/tenant_seed.py
- tests/evaluation/test_dataset_and_runner.py
- tests/evaluation/test_record_replay.py
- tests/property_maintenance/test_property_store_tenant.py
- tests/test_agent.py
- tests/test_agent_concurrency.py
- tests/test_authorization.py
- tests/test_business_tools.py
- tests/test_capability_factories.py
- tests/test_classification.py
- tests/test_classification_fail_closed.py
- tests/test_exception_sanitization.py
- tests/test_integration.py
- tests/test_no_global_business_state.py
- tests/test_object_authorization.py
- tests/test_policy.py
- tests/test_policy_consolidation.py
- tests/test_refund_evaluation.py
- tests/test_refund_facts.py
- tests/test_sec003_regression.py
- tests/test_stale_trusted_context.py
- tests/test_support_store.py
- tests/test_supportops_conformance_g1_g8.py
- tests/test_tool_executor.py
- tests/test_tools.py
- tests/test_trace_metadata_only.py
- tests/test_trusted_ticket_binding.py

## Tests

Финализирована ретроактивно 2026-12-24; проверка выполнена на текущей ревизии, а не в момент разработки; Missions и checkpoints тогда не велись.

Проверка текущей ревизии `9653d7a292b7a5a7349f37e2cff3113b8416ce46` (monolith evidence run): integrity `EVD-0013` — `env HERMES_REQUIRE_PG=1 uv run --frozen python -m pytest tests -q -p no:cacheprovider`; governance `EVD-0014` — `monolith governance check`. Это подтверждает состояние кода на этой ревизии, а не прошлые прогоны.

Критерии приёмки и чем они проверяются сейчас:

- 0 изменяемых module-globals в доменах — tests/test_no_global_business_state.py.
- Одинаковые идентификаторы в двух tenant дают разные результаты — tests/test_support_store.py, tests/property_maintenance/test_property_store_tenant.py, tests/test_capability_factories.py.
- Прежние тесты зелёные, recordings неизменны — полный прогон; tests/test_t12_historical_evaluation_unchanged.py.

Приёмка: владелец принял результат Phase 03 целиком (D45, `docs/hermes/phase03/DECISIONS-D45-D51-CLOSURE.md`; статусы Stories — D48, commit `61d4504`). Отдельной записи о приёмке именно этой Story в репозитории нет.

Критерии рабочих пакетов и HX1-MT: Критерии WP-CLAUDE-3 №2–3 и T4, T7 подтверждены; replay 27+21 и recordings неизменны. Прежние тесты не побитно прежние: мигрированы с глобального состояния на tenant-store. Часть проверок бизнес-эффектов после этого стала вакуумной — покрытие частично потеряно (IDEA-009); дефекта поведения не найдено.

## Key Decisions

Изоляция на уровне приложения; бизнес-данные in-memory и не переживают перезапуск (D4). ПРИНЯТО С РАСХОЖДЕНИЕМ (DEC-2026-0006 (`docs/hermes/gov-001/08-DECISION-OTHER-DEVIATIONS.md`), вступает в силу с утверждением digest): прежние тесты мигрированы, часть регрессионного покрытия потеряна.

## ADRs Written

None

## Lessons Learned

Database-level isolation (RLS) не реализована.
