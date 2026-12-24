---
type: adr
id: ADR-013
title: Граница ответственности HERMES и AGORA
status: accepted
date: 2026-12-24
decision_date: 2026-12-24
---

# ADR-013 — Граница ответственности HERMES и AGORA

> Новое решение владельца; оформлено в день принятия.

| | |
|---|---|
| Дата исходного решения | 2026-12-24 (решение владельца, HERMES-GOV-001) |
| Дата оформления | 2026-12-24 |
| Степень подтверждённости | Решение владельца от 2026-12-24. Это не реконструкция и не описание реализованной интеграции. |

## Источники

- [GOV-001 Execution Brief](../hermes/gov-001/04-EXECUTION-BRIEF.md)

## Context

Проектам экосистемы нужна зафиксированная граница ответственности. Интеграции с AGORA в репозитории HERMES нет: ни кода, ни схем, ни протокола.

## Decision

HERMES owns business execution.

AGORA governs the ecosystem.

Intelligent units remain operationally autonomous.

## Consequences

Этот ADR не определяет интеграционных контрактов, API или протоколов AGORA. Любая будущая интеграция требует отдельного решения.
