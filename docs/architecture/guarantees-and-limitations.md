# Гарантии и ограничения

Единственное место, где формулируются гарантии. Остальные документы описывают устройство и ссылаются сюда.

## Общие границы

Всё ниже действительно **только** в таких условиях ([D45](../hermes/phase03/DECISIONS-D45-D51-CLOSURE.md)):

- модель — детерминированный fake; на реальных моделях ничего не измерялось;
- capability и код приложения — доверенные;
- синтетические данные и три синтетических tenant; production-масштаб не проверялся;
- изоляция tenant — на уровне приложения;
- готовность к коммерческой эксплуатации не заявляется (D49).

«Проверяется тестом» означает, что тест есть в репозитории, а не что он запускался на конкретной ревизии; результаты запусков фиксируются в Evidence. PG-тесты без базы пропускаются.

## Гарантии

| Гарантия | Граница | Тесты |
|---|---|---|
| Обработчик инструмента вызывается только при `ALLOW` Gate | защищает от модели, не от Python-кода в процессе | [test_core_conformance.py](../../tests/hermes_core/test_core_conformance.py), [test_authorization.py](../../tests/test_authorization.py) |
| Модель не может задать или заменить доверенные параметры | только для параметров, объявленных в `trusted_params` | [test_core_conformance.py](../../tests/hermes_core/test_core_conformance.py), [test_trusted_ticket_binding.py](../../tests/test_trusted_ticket_binding.py) |
| SupportOps: чужой объект неотличим от несуществующего | по форме и тексту; тайминг не оценивался | [test_object_authorization.py](../../tests/test_object_authorization.py) |
| Тексты исключений не выходят в модель, trace и ответы | коды из закрытых наборов | [test_exception_sanitization.py](../../tests/test_exception_sanitization.py) |
| Trace не содержит сообщений, аргументов и результатов | остаточный риск по ключам — ниже | [test_trace_metadata_only.py](../../tests/test_trace_metadata_only.py), [test_core_trace_keys.py](../../tests/hermes_core/test_core_trace_keys.py) |
| Один прогон на экземпляр runtime | в пределах процесса | [test_agent_concurrency.py](../../tests/test_agent_concurrency.py) |
| Ядро не зависит от доменов и tenant | статические проверки импортов и словаря | [test_core_independence.py](../../tests/test_core_independence.py), [test_core_neutrality_t11.py](../../tests/tenancy/test_core_neutrality_t11.py) |
| Tenant берётся из credential и строки run | компрометация ключа даёт доступ ко всему этому tenant | [test_tickets_post_http.py](../../tests/service/test_tickets_post_http.py), [test_trusted_tenant_context.py](../../tests/tenancy/test_trusted_tenant_context.py) |
| Конфигурации и исполнение разных tenant независимы | HX-1-MT «CONFIRMED within declared experimental boundaries» | [test_composition.py](../../tests/tenancy/test_composition.py), [test_t3_pg_real_stack.py](../../tests/integration/test_t3_pg_real_stack.py) |
| Повтор с тем же ключом идемпотентности не создаёт второй run | пока существует тикет; в пределах tenant | [test_tickets_pg.py](../../tests/db/test_tickets_pg.py) |
| Не более **одной попытки** на run; чужой итог не перезаписывается | это не exactly-once | [test_run_store_pg.py](../../tests/db/test_run_store_pg.py) |
| `completed` только при успешном trace и непустом ответе | не говорит о правильности ответа | [test_executor.py](../../tests/service/test_executor.py) |

## Ограничения

**Исполнение**
- Нет таймаута прогона, вызова модели и инструментов; таймауты есть только у БД.
- Нет retry и reclaim: прогон упавшего воркера навсегда остаётся `running` (D6).
- Нет канала подтверждения: инструменты `requires_approval` не исполняются.
- Неизвестное имя инструмента проваливает весь прогон.
- Модель получает схемы всех инструментов профиля, включая те, что Gate не разрешит.
- `max_steps = N` допускает не более N−1 раундов инструментов для успеха.

**Данные и изоляция**
- Бизнес-данные и побочные эффекты (case, work order) — в памяти процесса, теряются при перезапуске (D43).
- Нет RLS, одна роль БД (D5). Статический guard SQL не равен изоляции на уровне БД.
- Нет проверенной идентичности конечного пользователя.
- Незнакомый tenant регистрируется в БД при первом приёме тикета (D25/D34).
- Нет sandbox для capability.
- `message` и `answer` хранятся в БД без утверждённой политики retention; триггер не запрещает `DELETE` тикета.
- Отключение tenant или отзыв ключа не прерывают начатый прогон (D29).
- `config_hash` выявляет расхождение, но не доказывает подлинность конфигурации.

**Наблюдаемость и эксплуатация**
- Trace не сохраняется; эндпоинта trace нет.
- Ключ trace в форме идентификатора проходит, если capability не объявила `_keys`; ни одна из двух не объявляет (D47, P7).
- Нет rate limiting, мониторинга и supervision; `/readyz` не проверяет БД.
- Нет готовой сборки HTTP-сервера и выдачи API-ключей.

**Модель и домены**
- Воркер работает только в Demo Mode; Live Mode per tenant не реализован; `credential_refs` не разрешаются.
- В пути воркера нет классификации и policy-first ответа о возврате ([capabilities](capabilities.md)).
- Property Maintenance: правило о холоде недостижимо через сервис; свободный текст модели пользователю не показывается.
- Достоверность результатов ([ADR-014](../adr/ADR-014-outcome-integrity.md), статус accepted): в обоих доменах ответ
  собирается из шаблонов, текст модели клиенту не показывается; свободный текст system of record (перевозчик, здание) не
  выводится; прежние записи читаются только по праву, действующему в момент чтения. «Подтверждено» значит «так ответил
  handler, и запись прошла проверки»; эффект при упавшем run клиенту не сообщается (TD-009); повтор после частичного
  сбоя может создать второй эффект (HERMES-REC-001).

Учтённый технический долг — [tech-debt](../../.monolith/memory/long-term/tech-debt.md).

## Конфигурация tenant

`get_active(tenant_id)` принимает любой идентификатор ([contracts.py](../../src/hermes_tenancy/contracts.py)): изоляцию
конфигурации обеспечивает вызывающий код, а не сигнатура. Пункт T8 HX-1-MT «невозможен по сигнатуре» буквально не выполнен.
Поддерживаемых путей получить чужую конфигурацию не найдено; код внутри процесса с объектом репозитория ограничением не
связан, row-level security нет ([разбор](../hermes/gov-001/08-DECISION-OTHER-DEVIATIONS.md)).

## Миграции только вперёд

Обратных миграций нет ([migrate.py](../../src/hermes_service/db/migrate.py)): схему после 0002 нельзя вернуть средствами
проекта, процедура восстановления из копии не описана и не проверялась. Критерий E2P03-03 «миграция откатима на пустой
БД» не выполнен ([DEC-2026-0005](../hermes/gov-001/07-DECISION-E2P03-03.md), принят 2026-12-24).

## Блокер реального использования Property Maintenance

Домен **нельзя использовать с настоящими жильцами**, пока не устранён IDEA-006 (опасные ситуации не распознаются).
Ложное обещание направить техника (IDEA-002) устранено в HERMES-VER-001 (принято с ограничениями, DEC-2026-0016): ответ заявляет только
подтверждённые записи. `escalate_to_human` по-прежнему пишет только в список в памяти и никого не уведомляет.

## Зарегистрированные пробелы (TODO)

Нет сборки HTTP API —
[IDEA-003](../../.monolith/memory/long-term/ideas/IDEA-003.md); нет выдачи API-ключей — [IDEA-004](../../.monolith/memory/long-term/ideas/IDEA-004.md); worker-путь без классификации —
[IDEA-005](../../.monolith/memory/long-term/ideas/IDEA-005.md).
Распознавание опасных ситуаций — [IDEA-006](../../.monolith/memory/long-term/ideas/IDEA-006.md); реализация Outcome Integrity —
[IDEA-007](../../.monolith/memory/long-term/ideas/IDEA-007.md) (IDEA-002 и IDEA-007 реализованы в HERMES-VER-001 и приняты с ограничениями).
Лишняя просьба о номере заказа — [IDEA-010](../../.monolith/memory/long-term/ideas/IDEA-010.md).
