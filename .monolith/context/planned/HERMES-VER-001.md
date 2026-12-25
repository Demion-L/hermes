---
type: context
id: planned-hermes-ver-001
authority: proposal
---

# HERMES-VER-001 — Outcome Integrity

**Story ID:** HERMES-VER-001
**Title:** Outcome Integrity
**Phase:** E2-04, подготовительная работа (решение владельца 2026-12-25, DEC-2026-0007)
**Status:** IN PROGRESS — работы выполнены, ждут приёмки владельцем (`docs/hermes/ver-001/00-REPORT.md`)
**Authority:** поручение владельца «OPERATION VERITAS», 2026-12-25

## Purpose
Утверждения агента о бизнес-действиях соответствуют фактическому исполнению:
*An agent must never claim an outcome that has not been achieved or verified.*

## Scope
1. IDEA-002: ложное обещание направить техника (Property Maintenance) и однотипные обещания в этом домене.
2. IDEA-007: минимальный переиспользуемый механизм; SupportOps — в ограниченном, явно описанном объёме.
3. Проверки library и worker paths, отрицательные контроли, fake/replay evaluation.

## Out of Scope
IDEA-006; approval workflow; реальные уведомления и направление техников; durable business state; внешние
интеграции; изменение замороженных контрактов `hermes_core` / `hermes_tenancy` без отдельного решения владельца.

## Acceptance Criteria
- [x] Ни один ответ Property Maintenance не заявляет неподтверждённое действие, уведомление или срок.
- [x] Статус «выполнено» происходит только из доверенного execution path.
- [x] Обязательные сценарии поручения (раздел 7) покрыты тестами в library и worker paths.
- [x] Отрицательные контроли обнаруживают ложные утверждения.
- [x] Исторические recordings и datasets не изменены.
- [x] Независимый review завершён; полный regression suite с PostgreSQL проходит.
- [x] Границы гарантии описаны.

## Missions
VER-M00 координация и реализация; VER-M01 независимый review.

Story не финализируется без приёмки владельцем.

## VERITAS II — продолжение этой Story (D69, DEC-2026-0008)

Критерии выше — история первой операции и не меняются. По D69 отмеченное выполнение первого критерия означает только
исправление ложного обещания IDEA-002, а не Outcome Integrity в целом (`docs/hermes/ver-002/research/`).

Этапы: G1 интеграция исследований; I0 TD-008; I1 общая основа; **Contract Integration Gate**; I2 SupportOps и I3
Property Maintenance — только после отдельного разрешения; затем независимое review и запуск holdout.

Дополнительные критерии (предложены в `docs/hermes/ver-002/research/05-ACCEPTANCE-CRITERIA.md`):

- [ ] Ответ не зависит от текста модели во всех трёх путях (library, worker, evaluation).
- [ ] Утверждения относятся только к своему run; прежние записи берутся из business store.
- [ ] Эффект не теряется и не превращается в отказ из-за композиции; разрыв при аварийном run описан.
- [ ] Независимое review итоговой ревизии и однократный holdout не автором реализации.
