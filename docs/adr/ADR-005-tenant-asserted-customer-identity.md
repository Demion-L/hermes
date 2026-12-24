---
type: adr
id: ADR-005
title: customer_id — заявленная tenant идентичность, не проверенная
status: accepted
date: 2026-12-24
decision_date: 2026-11-27
---

# ADR-005 — customer_id — заявленная tenant идентичность, не проверенная

> **Реконструировано 2026-12-24** (HERMES-GOV-001): в момент принятия решения ADR не создавался. Документ фиксирует только то, что подтверждают источники; мотивы и альтернативы, которых в них нет, не приписываются.

| | |
|---|---|
| Дата исходного решения | 2026-11-27 (редакция 4 security contract, HERMES E2-Phase 01; commit `18a0cfb`) |
| Дата оформления | 2026-12-24 |
| Степень подтверждённости | Высокая: явная формулировка решения владельца в контракте, код и HTTP-тесты. |

## Источники

- [API-004 security contract, §2a](../security/api-004-security-contract.md)
- код: [routers/tickets.py](../../src/hermes_service/routers/tickets.py)
- тесты: [test_tickets_post_http.py](../../tests/service/test_tickets_post_http.py)

## Context

API принимает запросы от backend tenant, а не от конечных пользователей.

## Decision

Различаются tenant identity (только из credential), tenant-asserted customer identity (`customer_id` из тела, доказывает лишь утверждение tenant) и verified customer identity (в системе отсутствует). `customer_id` сам по себе не авторизует чувствительные операции.

## Consequences

Скомпрометированный ключ tenant даёт доступ ко всем клиентам этого tenant, но не других (R-ID-1). Раскрытие персональных данных клиента в ответах требует отдельного решения (R-ID-2).
