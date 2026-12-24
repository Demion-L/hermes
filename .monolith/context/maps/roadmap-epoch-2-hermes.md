---
type: context
id: roadmap-epoch-2-hermes
topology_role: node
authority: reference
---

# Epoch II — HERMES: приложение к Roadmap

Подробная декомпозиция фаз `E2-00`…`E2-10`. **Статусы здесь не ведутся** — единственный источник статусов фаз и Stories
[roadmap-index.md](roadmap-index.md). Прежняя редакция с таблицей статусов доступна в Git.

**Зарегистрировано:** 2026-11-27 по директиве владельца («HERMES — Epoch II: Roadmap Registration & Implementation Launch»).
**Идентичность:** HERMES — Modular Multi-Tenant Business Orchestration Platform. Наследует SupportOps Agent (код, Git
history, архитектурные решения, тесты): модульная эволюция существующего ядра, не новая система. Идентификаторы Stories
`SUPPORTOPS-*` не переименовываются. MONOLITH — инструмент разработки, не runtime-зависимость HERMES.

Состав фаз, для которых работа не начата, — **предварительная декомпозиция**, а не утверждённые технические решения.
Будущие гипотезы (путь II, Capability Registry как продукт и т. п.) решениями не являются.

## Состав по фазам (из директивы)

- **E2-00 Genesis:** Project Identity Transition; Architecture Research; Independent Architecture Review; Repository Hygiene; Epoch II Roadmap.
- **E2-01 Engineering Consolidation:** Git & Worktree Consolidation; API-004 Completion; Evaluation Framework Integration; Security Regression;
  PostgreSQL Regression; Codebase Organization; Technical Identity Migration; Verified Engineering Baseline.
- **E2-02 Modular Execution Core:** Domain Coupling Analysis; Capability Contracts; Configurable Capability Registry; Parameterized Agent Runtime;
  SupportOps Domain Separation; Second Domain Experiment; Architectural Validation. План: `docs/hermes/phase02/`.
- **E2-03 Multi-Tenant Orchestration:** Trusted Execution Context; Tenant Capability Configuration; Tenant-Scoped Data Access; Tenant-Scoped Authorization;
  Service-to-Runtime Bridge; Cross-Tenant Security Evaluation; Multi-Tenant Architecture Validation. План: `docs/hermes/phase03/`.
- **E2-04 AI Dispatcher:** Property Maintenance Domain; Request Classification; Information Collection; Urgency & Business Policies;
  Work Order Management; Contractor Routing; Human Escalation; Dispatcher Evaluation; Commercial Demonstrator.
  Домен Property Maintenance в `E2-02` — только синтетический эксперимент, не выполнение этой фазы.
- **E2-05 Communication & Integration:** Channel Abstraction; Integration Contracts; Email Inbound; Email Outbound; Reliable Delivery & Idempotency;
  Email Deliverability; Bounce & Complaint Handling; Webhook Integration; Integration Evaluation.
- **E2-06 Agent Delegation:** Agent Invocation Contracts; Delegated Authorization; Shared Execution Budgets; Specialized Sub-Agent Experiment;
  External Agent Integration; KAIROS Integration Experiment; Delegation Security Evaluation.
- **E2-07 Durable Orchestration:** Durable Execution State; Worker Architecture; Pause & Resume; Human Tasks; Sequential Execution; Parallel Execution;
  Partial Failure Recovery; Cancellation & Timeouts; Side-Effect Control; Orchestration Reliability Evaluation.
- **E2-08 Outcome Intelligence:** Domain Evaluation Profiles; Business Outcome Metrics; Token Accounting; Financial Cost Accounting;
  Execution Strategy Comparison; Live Evaluation; AGORA Compatibility; FEMIDA Compatibility.
- **E2-09 STC Compatibility:** Capability Metadata; Business Configuration Contract; Configuration Validation; Declarative Execution;
  STC Integration Experiment; End-to-End Business Composition.
- **E2-10 Commercial Readiness:** Tenant Provisioning; Secrets Management; Operational Security; Resource Limits & Quotas; Data Retention & Privacy;
  Deployment; Operational Monitoring; Backup & Recovery; Commercial Pilot.

## Сквозные направления (D13, D17–D20) — предложения, не фазы

Не создают фаз и Stories и не расширяют scope текущих. Подробности — `docs/hermes/phase03/DECISIONS-D13-D20.md`.

- **Secure Tool Execution (D13/D14/D15/D17):** решение по Untrusted Tool Results — не позже `E2-05`; Credential Isolation —
  предусловие реальных интеграций (`E2-05`), полный Secrets Management — `E2-10`.
- **Evaluation Harness Evolution и Dataset Engineering (D18/D19):** сквозные; Live Evaluation (EVAL-002) — `E2-08` (D20).

## Сопоставление Stories Epoch I с Epoch II

| Story (Epoch I) | Фазы Epoch II | Что перенесено / сделано |
| --- | --- | --- |
| SUPPORTOPS-SEC-003 | E2-01, база для E2-03 | Object-level authorization и fail-closed; регрессия входит в общий набор |
| SUPPORTOPS-SEC-004 | E2-03 | Multi-tenant каталог и интегрированный набор реализованы в `HERMES-E2P03-07`; остальной объём — в самой Story |
| SUPPORTOPS-API-004 | E2-01, E2-03 | HTTP slice (`030c45d`), worker и интеграция capability (`HERMES-E2P03-06`, Demo Mode) |
| SUPPORTOPS-API-001…003 | E2-05, E2-10 | API-001 частично покрыта API-004 M01 |
| SUPPORTOPS-EVAL-001 | E2-01, основа E2-08 | Deterministic harness и Record & Replay (`6af9bfb`); метрики синтетические |
| SUPPORTOPS-EVAL-002 | E2-08 | Дизайн: `docs/evaluation/eval-m02-wp2-live-evaluation-design.md`; реализация не начата |
| SUPPORTOPS-EVAL-003 | E2-02 (смежно) | Пересекается с Genesis; судьбу решает владелец |
| SUPPORTOPS-EVAL-004 | E2-08, D19 | Датасет ожидаемого поведения (ранее значился под ID EVAL-001) |
| SUPPORTOPS-ACT-001…004 | E2-04, E2-07 | Пересмотр scope — решение владельца |
| SUPPORTOPS-STATE-001/002 | E2-07 | Пересмотр scope — решение владельца |

## Зависимости будущих фаз

- E2-04 ← E2-02 + E2-03; E2-05 ← E2-02 и модель доверия каналов; E2-07 ← швы запуска из E2-02.

Исторические сведения о governance-ограничениях на 2026-11-27: `docs/hermes/governance-reconciliation-2026-11-27.md`.
