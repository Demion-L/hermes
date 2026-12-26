# Architecture Decision Records

Единственный индекс ADR проекта HERMES. Формат файлов: `ADR-NNN-<slug>.md` с YAML frontmatter (`id`, `status`).

«Дата решения» — когда решение было принято по источникам; «реконструирован» означает, что сам ADR оформлен 2026-12-24 (HERMES-GOV-001), а в момент решения не создавался. Статус `accepted` отражает принятость решения, а не коммерческую готовность реализации.

| ADR | Решение | Статус | Дата решения | Происхождение |
|---|---|---|---|---|
| [ADR-001](ADR-001-tenancy-contracts.md) | Tenancy contracts v1 | accepted | 2026-11-28 | оригинальный (перенесён) |
| [ADR-002](ADR-002-application-owned-identity-and-object-authorization.md) | Идентичность только из приложения и проверка владения объектом | accepted | 2026-11-11 | реконструирован |
| [ADR-003](ADR-003-deny-by-default-authorization-gate.md) | Authorization Gate с запретом по умолчанию; бизнес-политика не является авторизацией | accepted | 2026-11-02 | реконструирован |
| [ADR-004](ADR-004-metadata-only-trace.md) | Trace содержит только метаданные; ключи и значения ограничены | accepted | 2026-11-15 | реконструирован |
| [ADR-005](ADR-005-tenant-asserted-customer-identity.md) | customer_id — заявленная tenant идентичность, не проверенная | accepted | 2026-11-27 | реконструирован |
| [ADR-006](ADR-006-service-persistence-and-api-credentials.md) | Service API: PostgreSQL, ключ определяет tenant, идемпотентность, неизменяемые tickets | accepted | 2026-11-15 | реконструирован |
| [ADR-007](ADR-007-modular-evolution-of-existing-core.md) | Модульная эволюция существующего ядра, а не fork и не новое ядро | accepted | 2026-11-27 | реконструирован |
| [ADR-008](ADR-008-domain-neutral-core-and-frozen-contracts.md) | Доменно-нейтральное ядро с замороженными тегированными контрактами | accepted | 2026-11-28 | реконструирован |
| [ADR-009](ADR-009-technical-identity-migration.md) | Технические идентификаторы платформы — HERMES; supportops_agent остаётся доменом | accepted | 2026-11-28 | реконструирован |
| [ADR-010](ADR-010-single-attempt-polling-worker.md) | Одна попытка на run без reclaim; опрашивающий PostgreSQL воркер | accepted | 2026-11-28 | реконструирован |
| [ADR-011](ADR-011-application-level-tenant-isolation.md) | Изоляция tenant на уровне приложения, без RLS | accepted | 2026-11-28 | реконструирован |
| [ADR-012](ADR-012-monolith-is-not-a-runtime-dependency.md) | MONOLITH — инструмент разработки, не runtime-зависимость HERMES | accepted | 2026-11-27 | реконструирован |
| [ADR-013](ADR-013-hermes-agora-responsibility-boundary.md) | Граница ответственности HERMES и AGORA | accepted | 2026-12-24 | новое решение |
| [ADR-014](ADR-014-outcome-integrity.md) | Outcome Integrity: ответ заявляет только подтверждённый исполнением результат | accepted | 2026-12-26 | новое решение |

Следующий свободный номер: ADR-015. Описание текущего устройства системы — [docs/architecture/overview.md](../architecture/overview.md).
