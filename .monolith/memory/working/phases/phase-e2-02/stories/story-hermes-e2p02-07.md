---
type: story-capsule
id: story-hermes-e2p02-07
phase: phase-e2-02
title: "Modular Core Validation"
date: 2026-12-24
status: COMPLETED
---

# STORY HERMES-E2P02-07 — Modular Core Validation

## Objective

Финализирована ретроактивно 2026-12-24; проверка выполнена на текущей ревизии, а не в момент разработки; Missions и checkpoints тогда не велись.

Итоговая проверка HX-1 (Phase 02) и финальный regression.

## Implementation Summary

Удалён глобальный изменяемый реестр инструментов, добавлены G1–G8 на реальной SupportOps capability, оформлены отчёт валидации и предложения к контрактам; слияние `a61849b`, закрытие `6828502`.

Разработка по датам Git: 2026-11-28. Коммиты:

- `b4d9a57` 2026-11-28 refactor(E2P02-07): remove global mutable tool registry, migrate evaluation and tests, drop alias shims
- `d06e206` 2026-11-28 test(E2P02-07): SupportOps G1-G8 conformance on the real capability; harness-owned invariant facts; fix refused-reconfigure state leak
- `53d402c` 2026-11-28 docs(E2P02-07): Phase 02 validation (HX-1 K1-K7), contract proposals v1.1, status updates

Источники:

- `.monolith/context/planned/HERMES-E2P02-07.md`
- `docs/hermes/phase02/PHASE-02-PLAN.md`
- `docs/hermes/phase02/PHASE-02-VALIDATION.md`

Список файлов ниже получен из перечисленных коммитов (без recordings и .monolith); общий commit может относиться к нескольким Stories.

## Files Changed

- evaluation/domains/property_maintenance.py
- evaluation/domains/supportops.py
- evaluation/invariants.py
- src/hermes_capabilities/supportops/agent.py
- src/hermes_capabilities/supportops/capability.py
- src/hermes_capabilities/supportops/executor.py
- src/hermes_capabilities/supportops/tools.py
- tests/evaluation/test_dataset_and_runner.py
- tests/evaluation/test_metrics_and_schemas.py
- tests/evaluation/test_record_replay.py
- tests/property_maintenance/test_conformance_g1_g8.py
- tests/property_maintenance/test_domain.py
- tests/property_maintenance/test_runtime_integration.py
- tests/service/test_app_skeleton.py
- tests/test_agent.py
- tests/test_authorization.py
- tests/test_business_tools.py
- tests/test_classification.py
- tests/test_core_coupling_baseline.py
- tests/test_exception_sanitization.py
- tests/test_integration.py
- tests/test_object_authorization.py
- tests/test_package_layering.py
- tests/test_policy_consolidation.py
- tests/test_refund_evaluation.py
- tests/test_tool_executor.py
- tests/test_trace_metadata_only.py
- tests/test_trusted_ticket_binding.py
- evaluation/runner.py
- tests/evaluation/test_multi_domain.py
- tests/test_conformance_coverage.py
- tests/test_supportops_conformance_g1_g8.py
- docs/architecture/codebase-layout.md
- docs/hermes/phase02/CONTRACT-PROPOSALS-v1.1.md
- docs/hermes/phase02/HANDOFF-core-contracts.md
- docs/hermes/phase02/PHASE-02-VALIDATION.md

## Tests

Финализирована ретроактивно 2026-12-24; проверка выполнена на текущей ревизии, а не в момент разработки; Missions и checkpoints тогда не велись.

Проверка текущей ревизии `9653d7a292b7a5a7349f37e2cff3113b8416ce46` (monolith evidence run): integrity `EVD-0013` — `env HERMES_REQUIRE_PG=1 uv run --frozen python -m pytest tests -q -p no:cacheprovider`; governance `EVD-0014` — `monolith governance check`. Это подтверждает состояние кода на этой ревизии, а не прошлые прогоны.

Критерии приёмки и чем они проверяются сейчас:

- K1–K7 измерены — docs/hermes/phase02/PHASE-02-VALIDATION.md §2.
- Вердикт CONFIRMED/REFUTED/INCONCLUSIVE с данными — CONFIRMED в границах эксперимента — docs/hermes/phase02/PHASE-02-VALIDATION.md §4.
- Regression на PG 16: 0 failed, 0 skipped — заявлено в docs/hermes/phase02/PHASE-02-VALIDATION.md: 1533 passed. Сейчас — полный прогон текущей ревизии, Evidence ниже.

Приёмка: статус COMPLETED проставлен в planning-документе commit `6828502` (Phase 02 closure), фаза опубликована в `origin/main`. Отдельной записи о приёмке владельцем именно этой Story в репозитории нет.

## Key Decisions

Вердикт ограничен двумя доменами авторов ядра, синтетикой и fake LLM.

## ADRs Written

None

## Lessons Learned

Универсальность и tenant isolation на этапе Phase 02 не заявлялись. K2 выполнен С ОГРАНИЧЕНИЕМ (в ядре остаток `classif*`, 10 вхождений); при K1 тесты мигрированы структурно, пороги-стражи `>10` → `>=8` (PHASE-02-VALIDATION §2).
