---
type: story-capsule
id: story-hermes-e2p03-08
phase: phase-e2-03
title: "Multi-Tenant Platform Validation"
date: 2026-12-24
status: COMPLETED
---

# STORY HERMES-E2P03-08 — Multi-Tenant Platform Validation

## Objective

Финализирована ретроактивно 2026-12-24; проверка выполнена на текущей ревизии, а не в момент разработки; Missions и checkpoints тогда не велись.

Стенд T3, итоговый regression T12, отчёт HX-1-MT, обновление Roadmap.

## Implementation Summary

Независимая проверка на реальных фабриках и PG, финальные evidence-тесты, пакет доказательств и решения D45–D51; слияние `feddacb`.

Разработка по датам Git: 2026-12-02. Коммиты:

- `be81904` 2026-12-02 test(E2P03-08): HX-1-MT independent validation on real factories/stores: T1, T2, T3 (threads + PG claim), T6, T11, T12 historical pins
- `8b0bbd6` 2026-12-02 test(G4): final HX-1-MT evidence on real stack, remove xfail skeletons; docs: D39-D44, fix D25 wording
- `61d4504` 2026-12-02 docs(E2-Phase03): owner acceptance D45-D51, final evidence package, core contract v1.2, Phase 03 closure

Источники:

- `docs/hermes/phase03/HX1-MT-CRITERIA.md`
- `.monolith/context/planned/HERMES-E2P03-08.md`
- `docs/hermes/phase03/PHASE-03-PLAN.md`
- `docs/hermes/phase03/PHASE-03-FINAL-EVIDENCE.md`
- `docs/hermes/phase03/DECISIONS-D45-D51-CLOSURE.md`

Список файлов ниже получен из перечисленных коммитов (без recordings и .monolith); общий commit может относиться к нескольким Stories.

## Files Changed

- tests/integration/test_g2_vertical_pg.py
- tests/integration/test_t3_pg_real_stack.py
- tests/tenancy/hx1_criteria.py
- tests/tenancy/real_stand.py
- tests/tenancy/test_core_neutrality_t11.py
- tests/tenancy/test_hx1_skeleton.py
- tests/tenancy/test_real_stack_hx1.py
- tests/test_t12_historical_evaluation_unchanged.py
- docs/hermes/phase03/DECISIONS-D21-D31.md
- docs/hermes/phase03/DECISIONS-D39-D44-FINAL-INTEGRATION.md
- tests/security_eval/test_hx1_final_evidence.py
- docs/hermes/phase03/CORE-CONTRACT-v1.2.md
- docs/hermes/phase03/DECISIONS-D45-D51-CLOSURE.md
- docs/hermes/phase03/PHASE-03-FINAL-EVIDENCE.md
- docs/hermes/phase03/PHASE-04-READINESS.md

## Tests

Финализирована ретроактивно 2026-12-24; проверка выполнена на текущей ревизии, а не в момент разработки; Missions и checkpoints тогда не велись.

Проверка текущей ревизии `9653d7a292b7a5a7349f37e2cff3113b8416ce46` (monolith evidence run): integrity `EVD-0013` — `env HERMES_REQUIRE_PG=1 uv run --frozen python -m pytest tests -q -p no:cacheprovider`; governance `EVD-0014` — `monolith governance check`. Это подтверждает состояние кода на этой ревизии, а не прошлые прогоны.

Критерии приёмки и чем они проверяются сейчас:

- Вердикт по критериям HX1-MT-CRITERIA.md (в плане указано «§7») — CONFIRMED within declared experimental boundaries (D45); docs/hermes/phase03/PHASE-03-FINAL-EVIDENCE.md.
- Полный pytest на PG — заявлено в docs/hermes/phase03/PHASE-03-FINAL-EVIDENCE.md: 2056 passed на PG 16. Сейчас — полный прогон текущей ревизии, Evidence ниже.

Приёмка: владелец принял результат Phase 03 целиком (D45, `docs/hermes/phase03/DECISIONS-D45-D51-CLOSURE.md`; статусы Stories — D48, commit `61d4504`). Отдельной записи о приёмке именно этой Story в репозитории нет.

Критерии рабочих пакетов и HX1-MT: T3, T12 подтверждены. T11: ядро нейтрально, но ограничение «дифф от v1 только registry.py и runtime.py» буквально не выполнено: изменён также tracing.py (D39, принят D46). T1–T12 приняты владельцем (D45). Agent Commons 72 в EVD не входит (отдельный прогон при аудите: 72 passed).

## Key Decisions

Вердикт ограничен: 3 синтетических tenant, fake LLM, in-memory бизнес-данные, без RLS.

## ADRs Written

None

## Lessons Learned

Ни один результат не является заявлением о коммерческой готовности (D49). Agent Commons (72 теста, часть T12) в текущее Evidence не входит: приняты по прежнему прогону.
