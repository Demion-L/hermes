---
type: context
id: context-boot-handoff
category: boot
stability: volatile
authority: authoritative
---

# Session Handoff

Transfer capsule for the next AI session. Состояние на 2026-12-24.

---

## Active Story

Нет. Активной фазы нет (`context/maps/roadmap-index.md`).

---

## Objective

HERMES-GOV-001 — восстановление документации и governance (без изменения бизнес-кода, без Phase 04).
Задание и замороженные идентификаторы: `docs/hermes/gov-001/04-EXECUTION-BRIEF.md`.

---

## Current State

- Фазы Epoch II E2-00…E2-03 завершены; E2-04…E2-10 — PLANNED.
- Путь сервиса неполон: нет готовой сборки HTTP-сервера с `/v1`; worker собирает SupportOps без классификатора
  (`context/planned/SUPPORTOPS-API-004.md`).
- Открытые Stories Epoch I: API-004 (IN PROGRESS), EVAL-001 (IN PROGRESS), SEC-004 и остальные — PLANNED.
- Ретроактивная финализация 15 Stories `HERMES-E2P02-01…07`, `E2P03-01…08` подготовлена:
  `docs/hermes/gov-001/campaign/README.md`. `apply` — только после утверждения digest владельцем. Выполнена ли она —
  проверять по `memory/working/story-index.md`.
- Планы: `context/planned/`. Решения и отчёты операции: `docs/hermes/gov-001/`.

---

## Constraints

- Не выполнять `monolith state adopt` на архивных файлах `.git/monolith/legacy/`: он заменяет общий state меньшим набором
  (`docs/hermes/gov-001/03-RECOVERY-PLAN.md` §3). Общий state — `<git-common-dir>/monolith/state.json`.
- `campaign apply` и push — только с разрешения владельца.
- Ретроактивные записи не выдавать за историю разработки: Missions и checkpoints для Phase 02/03 тогда не велись.
- Phase 04 не начинать без решения владельца.

---

## Next Step

Результаты HERMES-GOV-001 интегрированы в `main` (не опубликованы). Ожидается утверждение владельцем digest campaign
(`docs/hermes/gov-001/campaign/README.md`). Текущие Missions —
`monolith mission list`.
