---
type: context
id: planned-hermes-ver-001
authority: proposal
---

# HERMES-VER-001 — Outcome Integrity

**Story ID:** HERMES-VER-001
**Title:** Outcome Integrity
**Phase:** E2-04, подготовительная работа (решение владельца 2026-12-25, DEC-2026-0007)
**Status:** COMPLETED 2026-12-26 — принята с явными ограничениями, операция VERITAS II завершена (`docs/hermes/ver-002/18-FORMAL-CLOSURE.md`)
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

### Независимое ревью основы и remediation (DEC-2026-0009, DEC-2026-0010)

Ревью I1: FOUNDATION ACCEPTED WITH CONDITIONS (`docs/hermes/ver-002/research/08-FOUNDATION-INDEPENDENT-REVIEW.md`).
A-1 исправлен; **Targeted Independent Review Gate** (D84) — до его прохождения I2 и I3 не начинаются.

Условия ревью и их состояние:

- [ ] A-1 исправлен с тестом и отрицательным контролем — сделано координатором, ждёт точечной перепроверки.
- [x] Способ подключения read-инструментов и список файлов I2 внесены в handoff.
- [ ] I2: B-1, B-2, B-4, мутанты N09, N10. I3: B-3, B-5, B-6, мутанты N01, N06.
- [ ] TD-009 — отдельная Story HERMES-REC-001, коммерческий блокер.
- [x] Перечень ошибок первой версии I1 (`docs/hermes/ver-002/09-REMEDIATION.md`).

Перед финальной приёмкой добавить новые независимые holdout-сценарии (D70).

### Интеграция I2 и I3 (G2, DEC-2026-0012)

Отчёт: `docs/hermes/ver-002/11-DOMAIN-INTEGRATION.md`. Отмечать критерии выполненными может только приёмка; состояние:

- Условия ревью B-1…B-6 и мутанты N01, N06, N09, N10 — реализованы и обнаруживаются на объединённом коде (матрица
  `docs/hermes/ver-002/integration/MUTATION-MATRIX.md`).
- Ответ не зависит от текста модели; утверждения относятся к своему run, прежние записи — из business store: реализовано.
- Эффект не теряется и не превращается в отказ из-за композиции; разрыв при аварийном run описан (TD-009): реализовано.
- **Не выполнено:** независимое ревью итоговой ревизии и однократный holdout.

### Состояние на Formal Closure Gate (DEC-2026-0015)

Списки и отметки выше — записи своего времени и не переписываются. Что произошло после них:

- Holdout запущен не автором реализации (`research/12`), после этого раскрыт и хранится как регрессионный набор (D113).
- Три независимые приёмки: REJECTED (BL-1, BL-2), REJECTED (BL-3), ACCEPTED WITH EXPLICIT LIMITATIONS (`research/16`).
- Вердикт утверждён, production implementation принята в проверенных границах (D125, D126).
- Мутант J1 закрыт тестами (D127, D128): `docs/hermes/ver-002/17-FINAL-CONSOLIDATION.md`.
- Финализация Story и принятие ADR-014 — отдельные решения владельца; пока не приняты.
