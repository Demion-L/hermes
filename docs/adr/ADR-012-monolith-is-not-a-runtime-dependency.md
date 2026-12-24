---
type: adr
id: ADR-012
title: MONOLITH — инструмент разработки, не runtime-зависимость HERMES
status: accepted
date: 2026-12-24
decision_date: 2026-11-27
---

# ADR-012 — MONOLITH — инструмент разработки, не runtime-зависимость HERMES

> **Реконструировано 2026-12-24** (HERMES-GOV-001): в момент принятия решения ADR не создавался. Документ фиксирует только то, что подтверждают источники; мотивы и альтернативы, которых в них нет, не приписываются.

| | |
|---|---|
| Дата исходного решения | 2026-11-27 (зафиксировано в README и roadmap Epoch II; commits `f60350a`, `f3a319e`) |
| Дата оформления | 2026-12-24 |
| Степень подтверждённости | Средняя-высокая: прямое утверждение в двух документах и отсутствие зависимости в коде; отдельной записи решения владельца с номером нет. |

## Источники

- [README](../../README.md)
- [roadmap Epoch II](../../.monolith/context/maps/roadmap-epoch-2-hermes.md)
- [05-stc-and-ecosystem](../hermes/05-stc-and-ecosystem.md)
- [pyproject.toml](../../pyproject.toml) — зависимости не содержат MONOLITH

## Context

`.monolith/` и CLI MONOLITH лежат в одном репозитории с кодом HERMES.

## Decision

MONOLITH управляет процессом разработки и проектной памятью. Код `src/` не импортирует MONOLITH и не зависит от его состояния.

## Consequences

Состояние разработки и состояние runtime не смешиваются; durable state HERMES проектируется отдельно.
