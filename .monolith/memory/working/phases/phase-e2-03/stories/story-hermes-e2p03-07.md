---
type: story-capsule
id: story-hermes-e2p03-07
phase: phase-e2-03
title: "Multi-Tenant Security Evaluation (SEC-004)"
date: 2026-12-24
status: COMPLETED
---

# STORY HERMES-E2P03-07 — Multi-Tenant Security Evaluation (SEC-004)

## Objective

Финализирована ретроактивно 2026-12-24; проверка выполнена на текущей ревизии, а не в момент разработки; Missions и checkpoints тогда не велись.

Каталог атак и исполняемые наборы T4/T5/T7/T8/T10.

## Implementation Summary

Каталог, доменный и интегрированный наборы, негативные контроли в `tests/security_eval/`; слияния `71d8ee7`, `283d5fa`; F-1/F-2 исправлены в `c33b974`.

Разработка по датам Git: 2026-12-02. Коммиты:

- `9ab8b3c` 2026-12-02 test(E2P03-07): SEC-004 multi-tenant attack catalogue, executable suites, negative controls
- `ecf1fb8` 2026-12-02 test(E2P03-07): SEC-004 on the real integrated stack (G2-01..G2-07), integrated negative controls, preliminary verdicts
- `8031686` 2026-12-02 test(G2,G3): drive SEC-004 through the operational RunWorker, 20 claim repeats by default, structural markers instead of chance-prone substrings; retire preliminary verdict test

Источники:

- `docs/hermes/phase03/WP-CLAUDE-3-domain.md`
- `.monolith/context/planned/HERMES-E2P03-07.md`
- `docs/hermes/phase03/PHASE-03-PLAN.md`
- `docs/hermes/phase03/PHASE-03-FINAL-EVIDENCE.md`
- `docs/hermes/phase03/DECISIONS-D45-D51-CLOSURE.md`

Список файлов ниже получен из перечисленных коммитов (без recordings и .monolith); общий commit может относиться к нескольким Stories.

## Files Changed

- tests/security_eval/__init__.py
- tests/security_eval/catalog.py
- tests/security_eval/checks.py
- tests/security_eval/controls.py
- tests/security_eval/rig.py
- tests/security_eval/test_catalog_integrity.py
- tests/security_eval/test_hx1_mt_domain_verdict.py
- tests/security_eval/test_rig_smoke.py
- tests/security_eval/test_sec004_negative_controls.py
- tests/security_eval/test_sec004_suites.py
- tests/security_eval/verdict.py
- tests/security_eval/checks_integrated.py
- tests/security_eval/conftest.py
- tests/security_eval/controls_integrated.py
- tests/security_eval/integrated.py
- tests/security_eval/test_hx1_mt_integrated_verdict.py (позже удалён или перенесён)
- tests/security_eval/test_sec004_integrated_checks.py
- tests/security_eval/test_sec004_integrated_controls.py
- tests/security_eval/test_sec004_integrated_controls_g2.py
- tests/security_eval/test_sec004_integrated_defense_in_depth.py
- tests/security_eval/test_sec004_integrated_g2.py
- tests/leakcheck.py
- tests/test_leakcheck_helper.py

## Tests

Финализирована ретроактивно 2026-12-24; проверка выполнена на текущей ревизии, а не в момент разработки; Missions и checkpoints тогда не велись.

Проверка текущей ревизии `9653d7a292b7a5a7349f37e2cff3113b8416ce46` (monolith evidence run): integrity `EVD-0013` — `env HERMES_REQUIRE_PG=1 uv run --frozen python -m pytest tests -q -p no:cacheprovider`; governance `EVD-0014` — `monolith governance check`. Это подтверждает состояние кода на этой ревизии, а не прошлые прогоны.

Критерии приёмки и чем они проверяются сейчас:

- Все T-критерии, кроме T3 интеграции — в `tests/security_eval/` отчитываются T1–T5 и T7–T10 (T1/T2 на уровне композиции); T6, T11, T12 проверяются вне этого набора. Реального approval-потока нет (T5).
- 0 нарушений — tests/security_eval/test_hx1_final_evidence.py; итог заявлен в docs/hermes/phase03/PHASE-03-FINAL-EVIDENCE.md.

Приёмка: владелец принял результат Phase 03 целиком (D45, `docs/hermes/phase03/DECISIONS-D45-D51-CLOSURE.md`; статусы Stories — D48, commit `61d4504`). Отдельной записи о приёмке именно этой Story в репозитории нет.

Критерии рабочих пакетов и HX1-MT: T5 подтверждён (approval не выдаётся). T8: HTTP-граница и отказ до мутации подтверждены; пункт «запрос конфигурации чужого tenant невозможен по сигнатуре» буквально НЕ выполняется — репозиторий принимает tenant_id аргументом; поддерживаемых путей получить чужую конфигурацию при проверке 2026-12-24 не найдено (архитектурное отклонение, DEC-2026-0006). T10: подтверждён с остатком P7 (D47). Интегрированный набор выдаёт preliminary_-вердикты (упомянутого им tests/tenancy/final_validation.py нет); итоговое CONFIRMED принято решением D45.

## Key Decisions

Критерий засчитывается только если сценарии чисты и негативный контроль достигнут и обнаружен. ПРИНЯТО С РАСХОЖДЕНИЕМ (DEC-2026-0006 (`docs/hermes/gov-001/08-DECISION-OTHER-DEVIATIONS.md`), вступает в силу с утверждением digest): пункт T8 «невозможен по сигнатуре» не выполнен.

## ADRs Written

None

## Lessons Learned

Это не финализация Story SUPPORTOPS-SEC-004: она остаётся PLANNED. Остаток P7 (ключи trace) — D47.
