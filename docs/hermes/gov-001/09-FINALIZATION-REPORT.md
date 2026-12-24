# HERMES-GOV-001 — финализация (2026-12-24)

## Результат

Владелец утвердил DEC-2026-0005, DEC-2026-0006, Core Contracts Phase 02 (тег `hermes-core-contracts-v1`, ретроактивно,
без утверждения о согласовании в прошлом) и digest `d5fd67f2b6cfbcb9179c965aea5822997c47c4f19d244dae9cc28f441a33f88e`.
`monolith finalize campaign apply` выполнен один раз на `9653d7a` и завершился `FINALIZED`: 15 Stories
(`HERMES-E2P02-01…07`, `HERMES-E2P03-01…08`). Всего в [story-index](../../../.monolith/memory/working/story-index.md) 16
завершённых. Evidence на момент `apply`: EVD-0013 (2056 passed с PostgreSQL), EVD-0014 (governance). Проверки после
финализации — более поздние записи в `.monolith/memory/long-term/verification/`.

`COMPLETED` здесь означает принятый исторический объём, а не выполнение всех критериев буквально. Отклонения:
[DEC-2026-0005](07-DECISION-E2P03-03.md), [DEC-2026-0006](08-DECISION-OTHER-DEVIATIONS.md).

## Не сделано и остаётся

- IDEA-009 — приоритетно, до изменений полномочий и бизнес-сторов; IDEA-008 — отдельно (TD-004, TD-005).
- IDEA-002, IDEA-006 блокируют реальное использование Property Maintenance; IDEA-007 — Outcome Integrity Principle.
- Нет обратной миграции и проверенной процедуры восстановления БД.
- Бизнес-код, тесты, миграции и зависимости не менялись. Push не выполнялся. Production-готовность не заявляется.
