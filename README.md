# HERMES

**Модульная мультитенантная платформа исполнения бизнес-задач** (Latysh Development).
Прежнее название проекта и первого предметного домена — **SupportOps Agent**.

Модель выбирает инструменты, а код решает, что ей разрешено:
**orchestrator owns execution · capabilities own domain behavior · policies own permissions.**

## Состояние на 2026-12-24

| Что | Состояние |
|---|---|
| Ядро | доменно-нейтральное, две capability: SupportOps и синтетическая Property Maintenance |
| Мультитенантность | композиция и изоляция на уровне приложения (без RLS), HX-1-MT подтверждён в объявленных границах |
| Сервис | FastAPI + PostgreSQL, API-ключи, polling-worker; **только Demo Mode** (детерминированная модель) |
| Чего нет | готовой сборки HTTP-сервера с `/v1`, выдачи API-ключей, live-модели в сервисе, recovery, durable бизнес-состояния |
| Финализация в MONOLITH | 16 Stories; 15 из E2-02/E2-03 — ретроактивно 2026-12-24, часть [с принятыми отклонениями](.monolith/memory/long-term/decisions.md) |
| Готовность к production | **не заявляется** |
| Следующее направление | Phase E2-04 (AI Dispatcher) — **не начата**, только по решению владельца |

Границы каждой гарантии — в [guarantees-and-limitations](docs/architecture/guarantees-and-limitations.md).

## С чего читать

1. [Обзор архитектуры](docs/architecture/overview.md)
2. [Roadmap и статусы фаз](.monolith/context/maps/roadmap-index.md)
3. [Решения (ADR)](docs/adr/README.md)
4. [Запуск и тесты](docs/operations/running-and-tests.md)
5. [Индекс всей документации](docs/README.md), включая историю

## Экосистема

HERMES owns business execution. AGORA governs the ecosystem. Intelligent units remain operationally autonomous
([ADR-013](docs/adr/ADR-013-hermes-agora-responsibility-boundary.md)). Интеграции с AGORA и другими проектами
Latysh Development (SPHYNX, STC, KAIROS, FEMIDA, SYMPOSIUM) в репозитории нет. MONOLITH — инструмент разработки,
не runtime-зависимость ([ADR-012](docs/adr/ADR-012-monolith-is-not-a-runtime-dependency.md)).
