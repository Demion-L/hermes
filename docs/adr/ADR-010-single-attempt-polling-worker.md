---
type: adr
id: ADR-010
title: Одна попытка на run без reclaim; опрашивающий PostgreSQL воркер
status: accepted
date: 2026-12-24
decision_date: 2026-11-28
---

# ADR-010 — Одна попытка на run без reclaim; опрашивающий PostgreSQL воркер

> **Реконструировано 2026-12-24** (HERMES-GOV-001): в момент принятия решения ADR не создавался. Документ фиксирует только то, что подтверждают источники; мотивы и альтернативы, которых в них нет, не приписываются.

| | |
|---|---|
| Дата исходного решения | 2026-11-28 (D6, план Phase 03); механизм запуска — 2026-12-02 (D35, commit `0072922`) |
| Дата оформления | 2026-12-24 |
| Степень подтверждённости | Высокая: решения, операционный документ, код и PG-тесты. Перечисленные альтернативы взяты из операционного документа. |

## Источники

- [план Phase 03](../hermes/phase03/PHASE-03-PLAN.md) (D6), [D32–D38](../hermes/phase03/DECISIONS-D32-D38-AND-INDEPENDENT-VALIDATION.md) (D35)
- [OPERATIONS-C2-EXECUTION-BRIDGE](../hermes/phase03/OPERATIONS-C2-EXECUTION-BRIDGE.md)
- код: [run_store.py](../../src/hermes_service/repositories/run_store.py), [execution/worker.py](../../src/hermes_service/execution/worker.py)
- тесты: [test_run_store_pg.py](../../tests/db/test_run_store_pg.py)

## Context

Принятые обращения нужно исполнять вне HTTP-запроса. Автоматический повтор бизнес-операций небезопасен без их идемпотентности.

## Decision

Один процесс-воркер опрашивает PostgreSQL (`FOR UPDATE SKIP LOCKED`, fencing при записи итога). Не более одной попытки на run; `running` не перехватывается, даже если lease истекла. Отвергнуто: фоновый поток в API-процессе, `LISTEN/NOTIFY` и внешняя очередь, fork/pool (отнесён к Phase 07).

## Consequences

Упавший run остаётся `running` до ручного разбора. Exactly-once и восстановление после сбоя не заявляются.
