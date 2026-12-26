---
type: context
id: context-boot-handoff
category: boot
stability: volatile
authority: authoritative
---

# Session Handoff

Transfer capsule for the next AI session. Состояние на 2026-12-26.

---

## Active Story

Нет. Активной фазы нет (`context/maps/roadmap-index.md`).

---

## Completed

HERMES-VER-001 — Outcome Integrity (операция VERITAS II): финализирована campaign `HERMES-VER-001-CLOSURE`, ADR-014
`accepted`. Отчёт: `docs/hermes/ver-002/18-FORMAL-CLOSURE.md`. Принятые ограничения —
`docs/hermes/ver-002/17-FINAL-CONSOLIDATION.md` §8.

---

## Constraints

- Push запрещён до Publication Security Audit и явного разрешения владельца.
- HERMES не объявляется коммерчески готовым: HERMES-REC-001 (TD-009), IDEA-006, нет финской локализации, нет проверки
  с реальной LLM.
- HERMES-REC-001, IDEA-006 и фазу E2-04 не начинать без решения владельца.
- Не выполнять `monolith state adopt` на архивных файлах `.git/monolith/legacy/`.
- `campaign apply` — только с разрешения владельца на конкретный digest.

---

## Next Step

Решение владельца о Publication Security Audit и публикации.
