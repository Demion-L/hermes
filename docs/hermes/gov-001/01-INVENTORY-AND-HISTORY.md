# HERMES-GOV-001 / G1 — инвентаризация документации и инженерная история

Дата: 2026-12-24 · HEAD `ba83d87` · Автор: Клод 1.
Пометки: **[Ф]** проверено мной по коду, Git или командой; **[Д]** утверждение документа, не перепроверялось; **[В]** мой вывод; **[?]** неизвестно.

## 1. Documentation Inventory

Авторитетность: **А** — читается MONOLITH или объявлен источником истины; **Т** — описывает текущее; **И** — исторический (сохранять без правок); **Ш** — шаблон MONOLITH.

| Источник | Назначение | Авт. | Актуальность |
|---|---|---|---|
| `README.md` | вход для человека | Т | **устарел**: эпоха Genesis, «однодоменное, однотенантное», «оркестрация не реализована» |
| `AGENTS.md` | вход для агентов | А | частично: пустое описание проекта; Missions якобы в `.monolith/state.json` |
| `CLAUDE.md`, `.monolith/AGENT.md` | инструкции агентам | А | актуальны |
| `Todo.md` | чек-лист Epoch I | И | **устарел**: persistence, API, evaluation, ownership отмечены как не сделанные |
| `.monolith/context/maps/roadmap-index.md` | единственный Roadmap, который читает MONOLITH | А | **противоречив** (§2); Epoch II отсутствует |
| `…/roadmap-epoch-2-hermes.md` | Roadmap Epoch II | Т | в основном верен; MONOLITH его не читает |
| `.monolith/memory/working/active.md` | текущее состояние | А | накопительный журнал; заголовок говорит «G0 Contract Freeze» |
| `…/story-index.md`, `…/phases/…finalization.md` | финализированные Stories | А | верны, но только 1 Story |
| `…/long-term/execution-history.md` | журнал финализаций | А | верен, 1 запись |
| `…/long-term/decisions.md`, `architecture-principles.md` | решения, принципы | А | **пустые шаблоны** |
| `…/long-term/tech-debt.md` | техдолг | А | 2 записи; путь в TD-001 устарел |
| `…/ideas/IDEA-001.md` | идея | А | актуальна, inbox |
| `.monolith/context/planned/` (35 файлов) | планы Stories | И/Т | E2P02/E2P03 верны; статусы `SUPPORTOPS-*` частично устарели |
| `.monolith/context/retrospective/` | реконструкция фаз 1–3 | И | корректно помечена как реконструкция |
| `.monolith/context/boot/HANDOFF.md` | передача сессии | А | **сильно устарел** (SEC-003 M01) |
| `…/WORK_SESSION.md`, `execution/current-state.md`, `maps/dependency-map.md` | служебные | Ш | не заполнены |
| `…/maps/project-map.md`, `semantic-map.md` | навигация | А | **битые ссылки**: `MANIFESTO.md`, `docs/README.md`, `docs/DOCUMENTATION_PRINCIPLES.md`, `docs/adr/` [Ф] |
| `.monolith/protocols`, `skills`, `tests`, `governance`, `learning`, `memory/errors` | механика MONOLITH | Ш | не предмет реконструкции |
| `docs/architecture/codebase-layout.md` | структура кода | Т | **основной текст описывает удалённые** `runtime/`, `tools/`; исправлено только припиской в конце |
| `docs/design/` (9) | дизайн API-003/004 | И | пути `supportops_service` исторические |
| `docs/security/` (4 + патчи) | контракты и handoff | И; `api-004-security-contract.md` — нормативный [Д] | сохранять |
| `docs/evaluation/` (9) | harness, SEC-004, предложения | Т/И | в основном актуальны |
| `docs/hermes/00…11`, `FINAL-REPORT`, `PHASE-01-PLAN`, reconciliation | Genesis и Phase 01 | И | фиксируют состояние на момент написания |
| `docs/hermes/09-epoch-ii-roadmap.md` | копия Roadmap | И | статусы фаз устарели |
| `docs/hermes/phase02/`, `phase03/` | планы, решения, доказательства | Т/И | основной источник по Phase 02/03 |
| `phase03/OPERATIONS-C2-EXECUTION-BRIDGE.md` | эксплуатация worker | Т | актуален |
| `experiments/agent_commons/*.md` | эксперимент AC-EXP-001 | И | изолирован |
| `docs/operations/monolith-mcp-connection.md` | MCP (G0) | Т | не закоммичен |

Отсутствуют: описание текущей архитектуры, индекс документации, `docs/adr/`, единый список ограничений, инструкция по запуску HTTP-сервиса и тестов в точке входа.

## 2. Противоречия и устаревшие утверждения

| # | Где | Утверждение | Факт |
|---|---|---|---|
| C1 | roadmap-index | Phase 3 `IN PROGRESS`, она же Active Phase | SEC-003 финализирована; работа давно идёт в Epoch II [Ф] |
| C2 | roadmap-index, Story Backlog | API-004 `IN PROGRESS`, «SupportAgent integration not started» | worker и интеграция capability влиты (E2P03-06); `GET /v1/tickets/{id}` отдаёт `answer` [Ф] |
| C3 | `planned/SUPPORTOPS-API-004.md`, `EVAL-001.md` | `PLANNED` | код в `main` [Ф] |
| C4 | `planned/SUPPORTOPS-SEC-003.md` | `ACTIVE (not finalized)` | финализирована 2026-11-15 [Ф] |
| C5 | **EVAL-001: один ID — два объёма** | план: «Agent Evaluation Dataset» (зависит от ACT-001/002) | реализовано: «AI Agent Evaluation Foundation» (harness, record/replay) [Ф] |
| C6 | roadmap-epoch-2 | SEC-003 «не финализирована» | финализирована |
| C7 | README | см. §1 | Phase 02/03 влиты [Ф] |
| C8 | HANDOFF | Active Story SEC-003 | активной Story нет |
| C9 | active.md | теги `v1.1`, `tenancy-v1` не опубликованы | все 4 тега есть на origin [Ф] |
| C10 | AGENTS.md | state в `.monolith/state.json` | `.git/monolith/state.json` [Ф] |
| C11 | tech-debt TD-001 | `agent.py` | теперь `src/hermes_core/runtime.py:227` [Ф] |
| C12 | Подсказка CLI при split-brain | предлагает `state adopt <file>` | **опасно здесь**: заменит общий state (7 миссий) старым (4–5) [Ф, по коду `adopt.js`] |
| C13 | «D1…D12» | — | независимые нумерации решений: Genesis, Phase 03, API-004 (`D-3…`), SEC-003 [Ф] |

## 3. Реконструированная инженерная история

Даты — по Git [Ф].

**Epoch I — SupportOps Agent (2026-08-08 … 2026-11-17)**
1. 08-08 … 10-20: агентный цикл, инструменты, trace, lifecycle (Phases 1–2).
2. 11-02 … 11-04: классификация, Authorization Gate, refund policy (`b042e1c`, `8150f1e`, `b5f866c`); подключение MONOLITH, ретроспектива фаз 1–3.
3. 11-12 … 11-15: SEC-003, 4 Missions, финализация (`78af152`).
4. 11-15 … 11-17: API-004 M01/M02 — FastAPI, PostgreSQL, credentials, тикеты; INTEGRATION-GATE-01 (`5afdf2d`).

**Epoch II — HERMES (с 2026-11-27)**
5. 11-27: Genesis (`f60350a`), Roadmap (`f3a319e`), архив AC-EXP-001, EVAL (`6af9bfb`), HTTP slice (`030c45d`).
6. 11-28: организация кода и техническая идентичность (`0609905`, `4ab2e12`); Phase 02 (`6828502`).
7. 12-02: Phase 03 (`feddacb`), закрытие решениями D45–D51.
8. 12-24: MONOLITH 0.2.0 (`ba83d87`), MCP-коннектор (не закоммичен).

## 4. Матрица фаз и Stories

`✔` подтверждено · `◐` частично · `—` нет. Колонки: Impl(emented), Ver(ified), Merged, Acc(epted), Fin(alized в MONOLITH).

| Фаза / Story | Impl | Ver | Merged | Acc | Fin | Источник |
|---|---|---|---|---|---|---|
| E1 P1 Agent Core | ✔ | ◐ ретроспективно | ✔ | [?] | — | retrospective, код |
| E1 P2 Observability & Testing | ✔ | ◐ ретроспективно | ✔ | [?] | — | то же |
| E1 P3: classification, AUTH-001/002, POLICY-001…003 | ✔ | ◐ | ✔ `b5f866c` | ◐ (refund policy — решение владельца) | — | retrospective; не нативные ID |
| SUPPORTOPS-SEC-003 | ✔ | ✔ | ✔ | ✔ | **✔** | капсула, `78af152` |
| SUPPORTOPS-SEC-004 | ◐ через E2P03-07 | ◐ | ✔ | — | — | `tests/security_eval` |
| SUPPORTOPS-API-001 | ◐ покрыта API-004 M01 | — | ◐ | — | — | roadmap-epoch-2 [Д] |
| SUPPORTOPS-API-002/003 | — | — | — | — | — | |
| SUPPORTOPS-API-004 | ◐ M01, M02, M03 (только Demo Mode) | ◐ тесты есть, приёмка Story не проводилась | ✔ | ◐ M01/M02 | — | GATE-01, `030c45d`, E2P03-06 |
| SUPPORTOPS-EVAL-001 (объём harness) | ✔ WP1 | ✔ тесты | ✔ | ◐ интеграция | — | `6af9bfb`; см. C5 |
| SUPPORTOPS-EVAL-002/003 | — | — | — | — | — | дизайн Live-eval не утверждён |
| SUPPORTOPS-ACT-001…004, STATE-001/002 | — | — | — | — | — | только заделы |
| **E2-00 Genesis** | ✔ | н/п | ✔ | ✔ решение владельца | — | Stories не было |
| **E2-01 Consolidation** | ✔ | ◐ 1376 [Д] | ✔ | ✔ | — | Stories не было |
| **E2-02** `E2P02-01…07` (7) | ✔ | ✔ 1533 [Д]; HX-1 CONFIRMED | ✔ | ✔ `6828502` | — | PHASE-02-VALIDATION |
| **E2-03** `E2P03-01…08` (8) | ✔ | ✔ 2056 [Д] + §6 | ✔ `feddacb` | ✔ D45 | — | FINAL-EVIDENCE |
| E2-04 … E2-10 | — | — | — | — | — | PLANNED |

Missions для Phase 01–03 не регистрировались, и восстанавливать их задним числом не следует.

## 5. Эксперименты

| Эксперимент | Вердикт | Границы |
|---|---|---|
| HX-1 (Phase 02) | CONFIRMED | 2 домена авторов ядра, синтетика, fake LLM |
| HX-1-MT (Phase 03) | CONFIRMED within declared boundaries (D45), T1–T12 | 3 синтетических tenant; fake LLM; in-memory бизнес-данные; изоляция на уровне приложения, без RLS; нет exactly-once, таймаутов исполнения, защиты от недоверенных capability |
| AC-EXP-001 | преимущество обмена опытом **не доказано** (+0.346 к baseline, −0.043 к локальному playbook) [Д] | изолированный симулятор |

Ни один результат не является заявлением о коммерческой готовности (условия — D49).

## 6. Проверки, выполненные в этом аудите [Ф]

- `pytest tests -m "not postgres"`: 1701 passed, 355 deselected (EVD-0003).
- Сбор тестов: 2056, совпадает с заявленным.
- `experiments/agent_commons`: 72 passed (без записи Evidence).
- Полный прогон на временном PostgreSQL 17: результат — в `00-REPORT.md`.
