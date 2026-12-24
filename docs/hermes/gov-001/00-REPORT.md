# HERMES-GOV-001 — итоговый отчёт G0/G1

Дата: 2026-12-24 · HEAD `ba83d87970850a02a76107434645f831c79bc426` · Автор: Клод 1 · Статус: **ожидает решения владельца**.

Приложения: [инвентаризация, противоречия, история, матрица фаз и Stories](01-INVENTORY-AND-HISTORY.md) · [архитектура, ADR, техдолг](02-ARCHITECTURE-ADR-DEBT.md) · [governance, документация, план трёх агентов, gates, риски, решения](03-RECOVERY-PLAN.md).

## 1. G0 — MCP-интеграция: подготовлена к завершению

| Проверка | Результат | Происхождение |
|---|---|---|
| `hermes-mcp`, `hermes-tunnel` | active, enabled; tunnel `readyz` 200 | проверено |
| Локально: 4 read-инструмента, instance id `861baf89a069`, отказ без/с чужим токеном, изоляция :8787/:8788 | PASS | EVD-0002 |
| Read-операции из ChatGPT (13:27 UTC) | PASS | **сообщено Курамой**, из репозитория не воспроизводится |
| Секреты | файлы 0600 вне Git | проверено |
| Задачи Agent Transport | 0; задания не отправлялись | проверено |
| TODO-запись, Agent Transport | не проверялись | |

**EVD-0001 недостаточен.** Его команда — два файла во временном каталоге другой сессии. Они пока существуют, но пропадут при очистке. Добавлены воспроизводимый read-only скрипт `scripts/ops/hermes-mcp-verify.py` и раздел «Verify» в операционном документе. EVD-0001 сохранён без изменений.

Остаётся вне Git: systemd-юниты и профиль туннеля (профиль и юнит туннеля создаёт setup-скрипт; юнит `hermes-mcp` описан только словами).

MIS-0006 **не завершена**: нужен commit, затем повторный запуск проверки на чистом дереве (пока все Evidence имеют статус `UNKNOWN`).

## 2. Фактическое состояние проекта

- Код: `hermes_core`, `hermes_tenancy`, `hermes_capabilities` (SupportOps, Property Maintenance), `hermes_service`, `hermes_demo`, домен `supportops_agent`; миграции `0001`, `0002`.
- Epoch II: фазы 00–03 выполнены и влиты; 04–10 не начаты.
- Полный набор на временном PostgreSQL 17 на текущем HEAD: **2056 passed** (EVD-0004); без PostgreSQL: 1701 passed (EVD-0003); Agent Commons: 72 passed (без записи Evidence). Дерево было dirty, но `src/` и `tests/` не отличаются от HEAD.
- Бизнес-код, тесты и MONOLITH не изменялись.

## 3. Главные выводы

1. **Observer видит одну Story по структурной причине:** он читает только финализированные Stories; Phases 02–03 (15 Stories) не финализировались. Есть штатный путь — `monolith finalize campaign`.
2. **Epoch II невидима для MONOLITH:** читается только `roadmap-index.md`.
3. **Split-brain безопасно устраним:** старые state-файлы — точное подмножество общего. Подсказку `state adopt` выполнять нельзя.
4. **MIS-0005 можно корректно завершить:** работа влита, уникальных изменений нет.
5. **Архитектурной документации взаимодействия компонентов нет**, README отстал на две фазы, 1 ADR лежит вне зоны видимости.
6. Один ID `SUPPORTOPS-EVAL-001` обозначает два разных объёма работ.

## 4. Актуальные проверки

- `governance check`: **0 errors, 5 warnings, 4 info** — `ACTIVE_PHASE_UNMATCHED`, 3× `PHASE_STATUS_UNRECOGNIZED`, `STATE_SPLIT_BRAIN`.
- `handover check`: **INCOMPLETE (`ADR_UNAVAILABLE`)**.

Ничего из этого на этапе аудита не исправлялось; способы исправления проверены на клоне (`03`, §1).

## 5. Подтверждено, заявлено, выведено, неизвестно

- **Подтверждено мной:** §2, состояние Git и MONOLITH, сравнение state-файлов, наличие тегов на origin, причины warnings (по коду CLI и клону).
- **Историческое заявление:** прежние прогоны 1376/1533, результаты AC-EXP-001, приёмка владельцем по директивам, ChatGPT-проверка.
- **Мои выводы:** соответствие API-004 M03 работе E2P03-06 (только Demo Mode); выбор 15 Stories для финализации; план и зоны агентов.
- **Неизвестно:** причина нестабильной `StorageUnavailable`; поведение на реальной модели; приёмка фаз 1–2 Epoch I; статус разделения HERMES/AGORA как решения.

## 6. Что изменено в этом сеансе

- Репозиторий: скрипт проверки MCP, дополнение операционного документа, 4 отчёта `docs/hermes/gov-001/`, Evidence EVD-0002…0004. Commit и push не выполнялись.
- MONOLITH state (штатными командами): checkpoint MIS-0006, новая миссия MIS-0007 и её checkpoint.

## 7. Действия, требующие разрешения

Commit 1 (G0), в `main`:
`.gitignore`, `docs/operations/monolith-mcp-connection.md`, `scripts/ops/hermes-mcp-tunnel-setup.sh`, `scripts/ops/hermes-mcp-verify.py`, `.monolith/memory/long-term/verification/EVD-0001.json`, `EVD-0002.json`.
Сообщение: `chore(ops): add HERMES MONOLITH MCP connection tooling and verification`.

Commit 2 (G1), в `main`:
`docs/hermes/gov-001/`, `.monolith/memory/long-term/verification/EVD-0003.json`, `EVD-0004.json`.
Сообщение: `docs(HERMES-GOV-001): record G0/G1 documentation and governance audit`.

После них: повторить `hermes-mcp-verify.py` на чистом дереве (новая запись Evidence, войдёт в следующий commit) и `monolith mission finish MIS-0006 --result completed`. Push в `origin/main` — отдельно.

Остальные решения — `03-RECOVERY-PLAN.md`, §8. Реализация основного плана не начата.
