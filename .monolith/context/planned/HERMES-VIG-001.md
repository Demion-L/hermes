---
type: context
id: planned-hermes-vig-001
authority: proposal
---

# HERMES-VIG-001 — Regression Integrity Restoration

**Story ID:** HERMES-VIG-001
**Title:** Regression Integrity Restoration
**Phase:** не назначена (долг фаз E2-02 / E2-03; статус и место в Roadmap определяет владелец)
**Status:** IN PROGRESS — работы выполнены, ждут приёмки владельцем (`docs/hermes/vig-001/00-REPORT.md`)
**Authority:** поручение владельца «OPERATION VIGILIA», 2026-12-24

## Purpose
Восстановить регрессионные гарантии, утраченные при переходе к модульной multi-tenant архитектуре.
Цель — способность тестов обнаруживать конкретные нарушения, а не рост числа зелёных тестов.

## Scope
1. IDEA-009 (HIGH, TD-004): проверки бизнес-эффектов, независимости полномочий от классификации, trusted ticket binding.
2. IDEA-008 (MEDIUM, TD-005): архитектурные стражи для `hermes_capabilities/supportops`.

## Out of Scope
Бизнес-логика и production-поведение; миграции и зависимости; исторические критерии приёмки; MCP-сервер и туннель;
Outcome Integrity Principle, IDEA-002, IDEA-006, IDEA-007.

## Acceptance Criteria
- [ ] IDEA-008 и IDEA-009 реализованы в утверждённом объёме.
- [ ] Каждая восстановленная гарантия имеет отрицательный контроль, доходящий до проверяемого участка.
- [ ] Независимый review завершён.
- [ ] Полный regression suite с PostgreSQL проходит.
- [ ] `src/`, миграции и зависимости не изменены.
- [ ] Результаты сохранены локальными commit; Evidence актуальны.

## Missions
M00 координация и интеграция; M01 IDEA-009; M02 IDEA-008; M03 независимый review.

Story не финализируется без решения владельца.
