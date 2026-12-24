---
type: context
id: planned-supportops-eval-001
authority: proposal
---

# SUPPORTOPS-EVAL-001 — AI Agent Evaluation Foundation

**Story ID:** SUPPORTOPS-EVAL-001  
**Title:** AI Agent Evaluation Foundation  
**Phase:** Phase 6 — Evaluation ([roadmap](../maps/roadmap-index.md))  
**Status:** IN PROGRESS  
**Authority:** reference

Не финализирована; записи в `story-index.md` нет, Missions не регистрировались.

Описание объёма, метрик и ограничений: [`docs/evaluation/SUPPORTOPS-EVAL-001.md`](../../../docs/evaluation/SUPPORTOPS-EVAL-001.md).

## Реализовано

- EVAL-M01/M02 WP1: детерминированный harness и Record & Replay (`7375918`, `3bcdfb9`; интеграция `6af9bfb`); код —
  `evaluation/`, тесты — `tests/evaluation/`.
- Позже расширено в `E2-02` на два домена (`322f724`).

## Не реализовано

- EVAL-M03 (Security & Behavioral) и EVAL-M04 (Reports) как этапы этой Story.
- Оценка реальной модели (Live Evaluation — `SUPPORTOPS-EVAL-002`, `E2-08`). Метрики синтетические.

## Про ID

Прежний план «Agent Evaluation Dataset», значившийся под этим ID, перенесён в
[SUPPORTOPS-EVAL-004](SUPPORTOPS-EVAL-004.md). Ссылки на «EVAL-001» в смысле датасета в исторических документах
относятся к EVAL-004.
