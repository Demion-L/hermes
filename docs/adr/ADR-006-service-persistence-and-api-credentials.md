---
type: adr
id: ADR-006
title: Service API: PostgreSQL, ключ определяет tenant, идемпотентность, неизменяемые tickets
status: accepted
date: 2026-12-24
decision_date: 2026-11-15
---

# ADR-006 — Service API: PostgreSQL, ключ определяет tenant, идемпотентность, неизменяемые tickets

> **Реконструировано 2026-12-24** (HERMES-GOV-001): в момент принятия решения ADR не создавался. Документ фиксирует только то, что подтверждают источники; мотивы и альтернативы, которых в них нет, не приписываются.

| | |
|---|---|
| Дата исходного решения | 2026-11-15 (D-2, D-3 в дизайне API-003); реализация и интеграционный gate — 2026-11-16 … 2026-11-17 |
| Дата оформления | 2026-12-24 |
| Степень подтверждённости | Высокая для PostgreSQL и backend-to-backend (помечены «Утверждено»). Для деталей схемы и идемпотентности источник — контракт, дизайн и код; отдельного решения владельца по каждой детали нет. |

## Источники

- [дизайн API-003](../design/api-003-product-track.md) (D-2, D-3)
- [security contract](../security/api-004-security-contract.md) §3
- [дизайн M02](../design/api-004-m02-persistence-foundation.md) §3–§5
- gate `5afdf2d` (2026-11-17)
- [0001_initial.sql](../../src/hermes_service/db/migrations/0001_initial.sql)
- тесты: [test_schema_pg.py](../../tests/db/test_schema_pg.py), [test_tickets_pg.py](../../tests/db/test_tickets_pg.py)

## Context

Обращения должны переживать рестарт и повтор запроса клиентом без дублирования.

## Decision

Хранилище — PostgreSQL (psycopg 3, без ORM). Tenant определяется только проверенным API-ключом. Повтор с тем же `Idempotency-Key` в пределах tenant возвращает тот же тикет, другое тело — конфликт. `tickets` не изменяется после вставки; `tickets` и `runs` связаны составными ключами с `tenant_id`. Автоматический replay бизнес-операций запрещён, пока не решена их стабильная идемпотентность.

## Consequences

SQLite допустим только как тестовая подмена. Триггер запрещает `UPDATE` тикета, но не `DELETE`; политика retention не утверждена. Исполнение — [ADR-010](ADR-010-single-attempt-polling-worker.md). Устройство — [service-and-persistence](../architecture/service-and-persistence.md).
