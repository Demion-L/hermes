# Документация HERMES

Один факт — одно место. Если документ из «истории» расходится с «текущим», верно текущее.

## Текущее

| Вопрос | Где |
|---|---|
| Что это и в каком состоянии | [README](../README.md) |
| Как устроено | [architecture/](architecture/overview.md) |
| Гарантии и ограничения | [guarantees-and-limitations](architecture/guarantees-and-limitations.md) |
| Термины | [glossary](architecture/glossary.md) |
| Почему так решено | [adr/](adr/README.md) |
| Статусы фаз и плановые Stories | [roadmap-index](../.monolith/context/maps/roadmap-index.md) |
| Что финализировано | [story-index](../.monolith/memory/working/story-index.md) |
| Текущая работа | [active](../.monolith/memory/working/active.md) |
| Технический долг | [tech-debt](../.monolith/memory/long-term/tech-debt.md) |
| Запуск, тесты, эксплуатация | [operations/](operations/running-and-tests.md), [MCP-коннектор](operations/monolith-mcp-connection.md) |

## История (не переписывается)

| Период | Где |
|---|---|
| Epoch I: дизайн и безопасность SupportOps | [design/](design/), [security/](security/), [ретроспектива](../.monolith/context/retrospective/) |
| Genesis и Phase E2-01 | [hermes/](hermes/FINAL-REPORT.md) (`00`…`11`, FINAL-REPORT) |
| Phase E2-02 | [hermes/phase02/](hermes/phase02/PHASE-02-PLAN.md) |
| Phase E2-03 | [hermes/phase03/](hermes/phase03/PHASE-03-PLAN.md) |
| Восстановление документации (2026-12) | [hermes/gov-001/](hermes/gov-001/) |
| Оценка (evaluation) | [evaluation/](evaluation/) |

Пути и имена пакетов в исторических документах относятся к моменту их написания (например, `supportops_service` —
нынешний `hermes_service`).

## Доказательства

Записи проверок MONOLITH — `../.monolith/memory/long-term/verification/`. Запись подтверждает состояние ревизии,
на которой выполнена, и не переносится на более поздние.
