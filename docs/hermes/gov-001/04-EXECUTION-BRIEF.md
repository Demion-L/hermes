# HERMES-GOV-001 — задание на выполнение (gate G-A)

Дата: 2026-12-24. Основание: решения владельца по пунктам 4–10 плана `03-RECOVERY-PLAN.md`
(«AUTONOMOUS EXECUTION AUTHORIZED»). Здесь то, что заморожено до начала параллельной работы.

## Решения владельца

- Ретроактивная финализация 15 Stories: подготовить и проверить на клоне; `campaign apply` — только после отдельного
  утверждения digest.
- Epoch I: Phase 3 — `COMPLETE` только при подтверждении всех критериев приёмки. Фазы 4–7 — `PLANNED`, с явным указанием
  переноса объёма в Epoch II и уже реализованных частей; не выдавать весь перенесённый объём за реализованный.
- ADR: перенести ADR-001 с сохранением навигации, реконструировать 11 ADR; различать дату решения и дату оформления.
- HERMES / AGORA — отдельный ADR: «HERMES owns business execution. AGORA governs the ecosystem. Intelligent units remain
  operationally autonomous.» Интеграционных контрактов не добавлять.
- API-004 — `IN PROGRESS` с актуальным описанием. SEC-004 — `PLANNED`, часть требований покрыта E2P03-07.
  `SUPPORTOPS-EVAL-001` — реализованный evaluation harness; запланированный датасет — новый `SUPPORTOPS-EVAL-004`.
- Managed Execution не включать. Push не выполнять. Бизнес-код, MONOLITH и Phase 04 не трогать.

## Замороженные идентификаторы

**Фазы.** Epoch I: `1`–`7`. Epoch II: `E2-00`…`E2-10` (по `roadmap-epoch-2-hermes.md`).

**Stories кампании.** `HERMES-E2P02-01`…`07` — фаза `E2-02`; `HERMES-E2P03-01`…`08` — фаза `E2-03`.

**ADR** (`docs/adr/`):

| № | Тема | Вид |
|---|---|---|
| ADR-001 | Tenancy contracts | существующий, перенос |
| ADR-002 | Идентичность пользователя только из приложения; object-level authorization | реконструкция |
| ADR-003 | Authorization Gate deny-by-default; решение политики ≠ авторизация | реконструкция |
| ADR-004 | Metadata-only trace и ограничение ключей | реконструкция |
| ADR-005 | Tenant-asserted customer identity | реконструкция |
| ADR-006 | Сервис: PostgreSQL, API-key → tenant, идемпотентность, append-only tickets | реконструкция |
| ADR-007 | HERMES как модульная эволюция, не fork | реконструкция |
| ADR-008 | Доменно-нейтральное ядро, замороженные контракты | реконструкция |
| ADR-009 | Миграция технической идентичности; `supportops_agent` остаётся доменом | реконструкция |
| ADR-010 | Одна попытка на run без reclaim; polling-worker | реконструкция |
| ADR-011 | Изоляция tenant на уровне приложения, без RLS | реконструкция |
| ADR-012 | MONOLITH не является runtime-зависимостью | реконструкция |
| ADR-013 | Разделение ответственности HERMES / AGORA | новое решение, 2026-12-24 |

Если реконструкция не подтверждается источниками, номер остаётся пустым, а причина указывается в отчёте.

## Зоны записи

| Исполнитель | Пишет | Не трогает |
|---|---|---|
| C2 | `.monolith/context/maps/`, `.monolith/memory/working/active.md`, `.monolith/context/boot/HANDOFF.md`, `.monolith/context/planned/`, `monolith.config.json`, `docs/hermes/gov-001/campaign/`, `docs/hermes/gov-001/ACTIVE-LOG-ARCHIVE.md` | `docs/architecture`, `docs/adr`, `story-index.md` |
| C3 | `docs/architecture/`, `docs/adr/`, файл-указатель на старом месте ADR-001, `.monolith/memory/long-term/{tech-debt,architecture-principles,decisions}.md` | roadmap, `active.md`, код, прочие исторические документы |
| C1 | `README.md`, `AGENTS.md`, `docs/README.md`, `docs/operations/`, отчёты, интеграция, все операции записи MONOLITH | зоны C2/C3 до интеграции |

`src/`, `tests/`, `experiments/`, `pyproject.toml`, `uv.lock` не изменяет никто.
Команды MONOLITH, меняющие общий state (`mission`, `evidence`, `finalize apply`, `state`), выполняет только C1,
последовательно.

Порядок интеграции: C2 → C3 → C1. Gates G-A…G-F — по `03-RECOVERY-PLAN.md` §6.
