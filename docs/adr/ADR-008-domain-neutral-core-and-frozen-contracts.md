---
type: adr
id: ADR-008
title: Доменно-нейтральное ядро с замороженными тегированными контрактами
status: accepted
date: 2026-12-24
decision_date: 2026-11-28
---

# ADR-008 — Доменно-нейтральное ядро с замороженными тегированными контрактами

> **Реконструировано 2026-12-24** (HERMES-GOV-001): в момент принятия решения ADR не создавался. Документ фиксирует только то, что подтверждают источники; мотивы и альтернативы, которых в них нет, не приписываются.

| | |
|---|---|
| Дата исходного решения | 2026-11-28 (E2-Phase 02, заморозка `hermes-core-contracts-v1`); v1.1 — 2026-11-28, v1.2 — 2026-12-02 |
| Дата оформления | 2026-12-24 |
| Степень подтверждённости | Высокая: валидация Phase 02, теги git, D2/D10/D38/D46 и статические тесты. План Phase 02 имеет статус «предложение»; факт принятия подтверждается валидацией и тегами. |

## Источники

- [план Phase 02](../hermes/phase02/PHASE-02-PLAN.md), [валидация](../hermes/phase02/PHASE-02-VALIDATION.md)
- [CORE-CONTRACT-v1.2](../hermes/phase03/CORE-CONTRACT-v1.2.md)
- теги `hermes-core-contracts-v1` (`52f3beb`), `-v1.1` (`354d095`), `-v1.2` (`8b0bbd6`)
- тесты: [test_core_independence.py](../../tests/test_core_independence.py), [test_architecture_boundaries_d41.py](../../tests/test_architecture_boundaries_d41.py), [test_core_neutrality_t11.py](../../tests/tenancy/test_core_neutrality_t11.py)

## Context

Исходный агент совмещал цикл исполнения и домен поддержки.

## Decision

`hermes_core` не знает о доменах. Принцип: orchestrator owns execution, capabilities own domain behavior, policies own permissions. Контракты ядра помечаются тегами; существующие теги не перемещаются, изменения ядра утверждаются и фиксируются новой версией; байтовый манифест ядра закреплён тестом.

## Consequences

Изменение `src/hermes_core` требует решения владельца и обновления манифеста. Известные ограничения контрактов (условное approval, доверенные факты, мягкий отказ для неизвестного инструмента) перечислены в валидации Phase 02.
