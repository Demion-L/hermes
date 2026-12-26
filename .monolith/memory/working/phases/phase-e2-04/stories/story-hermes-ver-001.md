---
type: story-capsule
id: story-hermes-ver-001
phase: phase-e2-04
title: "Outcome Integrity"
date: 2026-12-26
status: COMPLETED
---

# STORY HERMES-VER-001 — Outcome Integrity

## Objective

Утверждения агента о бизнес-действиях соответствуют фактическому исполнению и не складываются в необоснованный вывод.

## Implementation Summary

Trusted execution outcomes, run-scoped Outcome Journal, authorized fact projection, deterministic composition, semantic subject binding, compositional integrity, explicit uncertainty. Production implementation принята в проверенных границах (D125, D126); ревизия кода совпадает с 92878f0.

## Files Changed

- src/hermes_capabilities/outcomes.py
- src/hermes_capabilities/messages.py
- src/hermes_capabilities/supportops/capability.py
- src/hermes_capabilities/supportops/templates.py
- tests/outcome_integrity
- docs/adr/ADR-014-outcome-integrity.md
- docs/hermes/ver-002

## Tests

Полный набор с изолированным PostgreSQL, mutation controls, fake/replay обоих доменов: Evidence названы в campaign manifest и в docs/hermes/ver-002/17-FINAL-CONSOLIDATION.md. Три независимые приёмки: REJECTED, REJECTED, ACCEPTED WITH EXPLICIT LIMITATIONS.

## Key Decisions

DEC-2026-0007…0015. L2 принято как usability limitation (D129). ADR-014 остаётся proposed.

## ADRs Written

- ADR-014

## Lessons Learned

Проверять надо весь ответ, а не отдельный шаблон; «названный объект» — любой названный, а не только подтверждённый.
