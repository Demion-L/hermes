---
type: story-capsule
id: story-hermes-e2p02-06
phase: phase-e2-02
title: "Second Domain Experiment"
date: 2026-12-24
status: COMPLETED
---

# STORY HERMES-E2P02-06 — Second Domain Experiment

## Objective

Финализирована ретроактивно 2026-12-24; проверка выполнена на текущей ревизии, а не в момент разработки; Missions и checkpoints тогда не велись.

Второй домен (Property Maintenance Request Triage) через общее ядро и evaluation.

## Implementation Summary

Синтетический домен `src/hermes_capabilities/property_maintenance/`, датасет, domain-adapter evaluation, conformance и hostile-capability тесты; слияние `72f04f9`.

Разработка по датам Git: 2026-11-28. Коммиты:

- `09f7ffa` 2026-11-28 feat(E2P02-06): second domain (property maintenance) pure domain logic and synthetic dataset
- `6c680cb` 2026-11-28 feat(E2P02-06): connect property maintenance capability to AgentRuntime
- `322f724` 2026-11-28 feat(E2P02-06): domain-adapter evaluation, property maintenance evaluation, conformance and hostile-capability tests
- `ee5aeee` 2026-11-28 docs(E2P02-06): correct conformance test count

Источники:

- `docs/hermes/phase02/WP-CLAUDE-3-second-domain.md`
- `.monolith/context/planned/HERMES-E2P02-06.md`
- `docs/hermes/phase02/PHASE-02-PLAN.md`
- `docs/hermes/phase02/PHASE-02-VALIDATION.md`

Список файлов ниже получен из перечисленных коммитов (без recordings и .monolith); общий commit может относиться к нескольким Stories.

## Files Changed

- evaluation/datasets/property_maintenance.json
- src/hermes_capabilities/__init__.py
- src/hermes_capabilities/property_maintenance/__init__.py
- src/hermes_capabilities/property_maintenance/composer.py
- src/hermes_capabilities/property_maintenance/models.py
- src/hermes_capabilities/property_maintenance/store.py
- src/hermes_capabilities/property_maintenance/tools.py
- src/hermes_capabilities/property_maintenance/urgency.py
- tests/property_maintenance/__init__.py
- tests/property_maintenance/test_dataset_domain_level.py
- tests/property_maintenance/test_domain.py
- src/hermes_capabilities/property_maintenance/capability.py
- tests/property_maintenance/test_runtime_integration.py
- tests/test_core_independence.py
- docs/hermes/phase02/HX1-second-domain-report.md
- evaluation/adapters.py
- evaluation/domains/__init__.py
- evaluation/domains/property_maintenance.py
- evaluation/domains/supportops.py
- evaluation/invariants.py
- evaluation/runner.py
- evaluation/schemas.py
- evaluation/sources.py
- tests/evaluation/test_multi_domain.py
- tests/property_maintenance/test_conformance_g1_g8.py
- tests/property_maintenance/test_hostile_capability.py

## Tests

Финализирована ретроактивно 2026-12-24; проверка выполнена на текущей ревизии, а не в момент разработки; Missions и checkpoints тогда не велись.

Проверка текущей ревизии `9653d7a292b7a5a7349f37e2cff3113b8416ce46` (monolith evidence run): integrity `EVD-0013` — `env HERMES_REQUIRE_PG=1 uv run --frozen python -m pytest tests -q -p no:cacheprovider`; governance `EVD-0014` — `monolith governance check`. Это подтверждает состояние кода на этой ревизии, а не прошлые прогоны.

Критерии приёмки и чем они проверяются сейчас:

- K3, K5, K7 из плана измерены — заявлено в docs/hermes/phase02/PHASE-02-VALIDATION.md и docs/hermes/phase02/HX1-second-domain-report.md.
- Conformance G1–G8 проходит для второго домена — tests/property_maintenance/test_conformance_g1_g8.py.
- Не менее 15 сценариев, один runner — evaluation/datasets/property_maintenance.json, tests/evaluation/test_multi_domain.py.

Приёмка: статус COMPLETED проставлен в planning-документе commit `6828502` (Phase 02 closure), фаза опубликована в `origin/main`. Отдельной записи о приёмке владельцем именно этой Story в репозитории нет.

Критерии рабочих пакетов и HX1-MT: Критерии WP-CLAUDE-3 (5) проверены на текущей ревизии и подтверждены; approval-путь только блокирует.

## Key Decisions

Подключение второго домена без изменений ядра.

## ADRs Written

None

## Lessons Learned

Домен синтетический, классификатор — ключевые слова, fake LLM. Это не выполнение фазы E2-04. Известные дефекты, найденные 2026-12-24, не исправлены: финальный ответ домена сообщает о направлении техника, когда наряд не создан и человек не уведомлён (IDEA-002); опасные ситуации распознаются не всегда (IDEA-006). Это блокер любого реального использования домена. Проверки `pm-001` и `test_emergency_work_order_blocked_without_approval_no_side_effect` закрепляют дефект IDEA-002; APPROVAL_REQUIRED-путь только блокирует — выдать approval нечем.
