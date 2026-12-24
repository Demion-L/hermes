---
type: adr
id: ADR-003
title: Authorization Gate с запретом по умолчанию; бизнес-политика не является авторизацией
status: accepted
date: 2026-12-24
decision_date: 2026-11-02
---

# ADR-003 — Authorization Gate с запретом по умолчанию; бизнес-политика не является авторизацией

> **Реконструировано 2026-12-24** (HERMES-GOV-001): в момент принятия решения ADR не создавался. Документ фиксирует только то, что подтверждают источники; мотивы и альтернативы, которых в них нет, не приписываются.

| | |
|---|---|
| Дата исходного решения | 2026-11-02 (commit `8150f1e`); разделение с refund-политикой — 2026-11-04 |
| Дата оформления | 2026-12-24 |
| Степень подтверждённости | Частичная: поведение подтверждено кодом, тестами и ретроспективой; отдельной записи решения владельца о самом Gate в репозитории нет. Для refund-политики есть решение владельца от 2026-11-04. |

## Источники

- commit `8150f1e` (AUTH-001/002), checkpoint `b5f866c`
- [ретроспектива Phase 3](../../.monolith/context/retrospective/phase-3-safety-and-policy.md)
- [решение владельца о refund-политике v1](../../.monolith/context/retrospective/owner-decision-refund-policy-v1.md) (само помечено «Not an ADR»)
- код: [authorization.py](../../src/hermes_core/authorization.py), [policy.py](../../src/supportops_agent/business/policy.py)
- тесты: [test_authorization.py](../../tests/test_authorization.py)

## Context

Модель сама выбирает инструменты и аргументы; её текст не может быть основанием для выполнения действия.

## Decision

Каждое исполнение инструмента проходит Gate. Обработчик вызывается только при явном `ALLOW`; отсутствие контекста или политики, ошибка политики, неизвестный инструмент — `DENY`; инструмент с `requires_approval` — `APPROVAL_REQUIRED`. Бизнес-решение (`PolicyDecision` refund-политики) не является авторизацией исполнения и не заменяет Gate.

## Consequences

Канала подтверждения (approval) нет, поэтому инструменты с `requires_approval` не исполняются никогда. Права задаются на уровне инструмента (allow-list профиля); объектный уровень — [ADR-002](ADR-002-application-owned-identity-and-object-authorization.md).
