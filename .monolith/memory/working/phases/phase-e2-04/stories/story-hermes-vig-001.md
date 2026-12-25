---
type: story-capsule
id: story-hermes-vig-001
phase: phase-e2-04
title: "Regression Integrity Restoration"
date: 2026-12-25
status: COMPLETED
---

# STORY HERMES-VIG-001 — Regression Integrity Restoration

## Objective

Восстановить регрессионные гарантии, утраченные при переходе к модульной multi-tenant архитектуре (IDEA-008, IDEA-009; TD-004, TD-005). Подготовительная инженерная работа фазы E2-04; саму фазу не начинает.

## Implementation Summary

IDEA-009: отдельный стор на сценарий, проверки наблюдают стор, в который пишет агент, независимость полномочий от классификации, trusted ticket binding. IDEA-008: единая карта слоёв и страж политики возвратов над capability SupportOps. Независимый review: принять, открытых blocker и should-fix нет. `src/`, миграции и зависимости не менялись.

## Files Changed

- tests/
- docs/hermes/vig-001/00-REPORT.md
- docs/hermes/vig-001/IDEA-008.md
- docs/hermes/vig-001/IDEA-009.md
- docs/hermes/vig-001/REVIEW.md
- docs/hermes/vig-001/mutation_check.py

## Tests

Полный набор с PostgreSQL на ревизии работ: 2063 passed; 36 из 36 мутантов убиты. Повторная проверка на ревизии финализации записана в memory/working/integrity-result.md и Evidence.

## Key Decisions

Приёмка владельца 2026-12-25 с задокументированными ограничениями. Стражи архитектуры статические и не ловят непрямые формы (отчёт, раздел 9).

## ADRs Written

None

## Lessons Learned

Проверка должна наблюдать тот стор, в который пишет код: после смены изоляции данных тесты остаются зелёными, но становятся вакуумными. Один мутант на гарантию показывает достижимость стража, а не его полноту.
