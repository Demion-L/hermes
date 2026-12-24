---
type: adr
id: ADR-002
title: Идентичность только из приложения и проверка владения объектом
status: accepted
date: 2026-12-24
decision_date: 2026-11-11
---

# ADR-002 — Идентичность только из приложения и проверка владения объектом

> **Реконструировано 2026-12-24** (HERMES-GOV-001): в момент принятия решения ADR не создавался. Документ фиксирует только то, что подтверждают источники; мотивы и альтернативы, которых в них нет, не приписываются.

| | |
|---|---|
| Дата исходного решения | 2026-11-11 (утверждение владельцем K1–K5 и D1–D4) |
| Дата оформления | 2026-12-24 |
| Степень подтверждённости | Высокая: письменное решение владельца, код и тесты. В самом источнике сказано «ADR не создаётся». |

## Источники

- [SUPPORTOPS-SEC-003, §14 Owner Decision Record](../../.monolith/context/planned/SUPPORTOPS-SEC-003-security-architecture.md) — K2, K3, K5 (APPROVED)
- commit `314a10f` (утверждение), завершение Story — `78af152` (2026-11-15)
- код: [object-level authorization](../../src/supportops_agent/business/support_tools.py), [executor](../../src/hermes_core/executor.py)
- тесты: [test_object_authorization.py](../../tests/test_object_authorization.py), [test_trusted_ticket_binding.py](../../tests/test_trusted_ticket_binding.py)

## Context

Authorization Gate решает, можно ли вызвать инструмент, но не чей объект запрашивается. Три lookup-инструмента возвращали данные без проверки владельца (finding F-4 исходного документа).

## Decision

Идентичность (`customer_id`, привязка к тикету) поставляет только доверенное приложение; модель не может передать или заменить её. Отсутствие идентичности — отказ. Владение объектом проверяется внутри обработчиков инструментов через общий helper; контракт Gate не меняется. Чужой объект неотличим от несуществующего по форме и тексту ответа.

## Consequences

Новые инструменты, читающие клиентские объекты, обязаны объявлять `trusted_params` и проверять владение. Staff/admin-роли не вводились (K4). Тайминговый канал не оценивался. Расширено на tenant — [ADR-001](ADR-001-tenancy-contracts.md); происхождение `customer_id` в API — [ADR-005](ADR-005-tenant-asserted-customer-identity.md).
