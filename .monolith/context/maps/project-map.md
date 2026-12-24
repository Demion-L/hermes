---
type: context
id: project-map
topology_role: root
authority: authoritative
---

# Project Map — supportops-agent

Navigation guide for the cognitive architecture of this project.

---

## Memory

| Location                                                        | Purpose                 |
| --------------------------------------------------------------- | ----------------------- |
| `.monolith/memory/working/active.md`                    | Active phase and story  |
| `.monolith/memory/working/story-index.md`               | Implementation history  |
| `.monolith/memory/long-term/decisions.md`               | Non-ADR decisions (`DEC-…`) |
| `.monolith/memory/long-term/architecture-principles.md` | Core principles         |
| `.monolith/memory/long-term/tech-debt.md`               | Tech debt registry      |
| `.monolith/memory/long-term/execution-history.md`       | Finalization log        |

---

## Context

| Location                                           | Purpose                |
| -------------------------------------------------- | ---------------------- |
| `.monolith/context/maps/routing-map.md`    | Task type → activation |
| `.monolith/context/maps/roadmap-index.md`  | Phases and progress    |
| `.monolith/context/maps/semantic-map.md`   | Where truth lives      |
| `.monolith/context/maps/dependency-map.md` | Artifact dependencies  |
| `.monolith/context/boot/HANDOFF.md`        | Session transfer       |

---

## Skills

| Skill                                                | Trigger          |
| ---------------------------------------------------- | ---------------- |
| `.monolith/skills/finalize-story/SKILL.md`   | finalize story   |
| `.monolith/skills/current-status/SKILL.md`   | status check     |
| `.monolith/skills/global-status/SKILL.md`    | global overview  |
| `.monolith/skills/self-improvement/SKILL.md` | self improvement |

---

## Protocols

| Protocol                                                      | Purpose               |
| ------------------------------------------------------------- | --------------------- |
| `.monolith/protocols/boot/boot-sequence.md`           | Session startup order |
| `.monolith/protocols/cognition/cognitive-modes.md`    | Behavioral modes      |
| `.monolith/protocols/governance/memory-governance.md` | Memory rules          |
| `.monolith/protocols/governance/core-invariants.md`   | Always-on rules       |

---

## Knowledge Base

| Location | Purpose |
| --- | --- |
| `docs/README.md` | Knowledge base navigation index |
| `docs/adr/`, `docs/adr/README.md` | Architecture Decision Records and their only index |
| `docs/architecture/` | Current system description |
| `docs/operations/` | Running and operating |
| `docs/hermes/`, `docs/design/`, `docs/security/`, `docs/evaluation/` | History, contracts and evidence |

---

## Project Structure

| Directory | Purpose |
| --- | --- |
| `src/hermes_core/` | Domain-neutral execution core: contracts, registry, runtime, Authorization Gate, trace |
| `src/hermes_tenancy/` | Tenant configuration, trusted context, composition |
| `src/hermes_capabilities/` | Capabilities: `supportops`, `property_maintenance` (synthetic experiment) |
| `src/supportops_agent/` | SupportOps domain: business rules, tenant store, classification |
| `src/hermes_service/` | HTTP API, credentials, PostgreSQL, run executor and worker |
| `src/hermes_demo/` | Demo Mode composition root |
| `evaluation/` | Evaluation harness, datasets, recordings |
| `tests/` | Test suite (PostgreSQL tests marked `postgres`) |
| `experiments/` | Isolated experiments, outside the product |
