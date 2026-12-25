# VERITAS II · 08 — Независимое ревью Outcome Foundation (I1)

**Роль:** Independent Architecture & Security Reviewer (Claude 2). **Mission:** MIS-0021. **Режим:** review.
**Дата:** 2026-12-25. Production code, общий контракт, `hermes_core`, `hermes_tenancy`, datasets, recordings,
holdout и прежние Evidence не изменялись.

## 1. Executive summary

**Решение: FOUNDATION ACCEPTED WITH CONDITIONS.**

Основа делает заявленное: журнал принадлежит одному run, накопления нет (TD-007 закрыт), TD-008 исправлен, отказ и
неизвестный результат различаются, ядро и tenancy не тронуты. Полный suite и отрицательные контроли I1 и VIGILIA
воспроизведены.

Найден один дефект, который надо исправить до I2 (**A-1**): если handler записал кейс, выбросил исключение, а модель
повторила вызов, клиент получает ложное «no new case was created». Причина в семантике `ActionReport.existing`
(`outcomes.py`, файл координатора). Кроме того, есть дефекты изоляции и разрешения чтения на library path и пробелы в
отрицательных контролях (классы B).

| Вопрос | Ответ |
| --- | --- |
| Можно ли запускать I2? | Да, **после** исправления A-1 |
| Можно ли запускать I3? | Да, с условиями B-3, B-5, B-6, B-7 в scope |
| Нужно ли менять общий контракт? | Сигнатуры — нет. Семантику `existing` — да (A-1) |
| Нужно ли повторное ревью? | Точечная проверка A-1. Итоговое ревью после I2/I3 — как запланировано |

## 2. Проверенный SHA

`a9a691c494ad2581ddc977bcac35d38bdfef0478` (совпал с ожидаемым, дерево чистое). Основа `11e94fe`, TD-008 `8538047`.
Worktree `ver2-foundation-review`, ветка `worktree/ver2-foundation-review`.

**Нумерация решений.** В реестре максимальный номер — D69 (`DEC-2026-0008`). D70–D75 из поручения в репозитории не
записаны, конфликтов номеров нет. D52–D62 отсутствуют; по D75 не заполнялись. Записывать D70–D75 — дело координатора.

## 3. Contract review (WP-01)

| Вопрос | Факт |
| --- | --- |
| Кто создаёт записи | Обёртка handler'а (`OutcomeRecorder.observe` → `RunJournal._start`/`_finish`) |
| Кто изменяет | Только `_finish`, один раз на запись; `close()` запрещает новые |
| Кто читает | Composer через `journal_of(outcomes)`; объект виден и pre-step'ам (`prior`) |
| Identity run | `JournalStep` создаёт журнал и привязывает его в `ContextVar` по id capability |
| Tenant и subject | `Subject(keys, tenant)` из `request.trusted`; `subject_params` обязаны быть `trusted_params` |
| Authoritative facts | Поля ответа handler'а, отобранные reader'ом; `StoredRecord` из разрешённого чтения |
| Неизвестный результат | Исключение, ошибка reader'а, незнакомое слово → `UNKNOWN` |
| Подмена фактов текстом | Формат значения (`_checked`); у capability нет чтения из `llm_text` |

**Типизация не доказывает достоверность (эксперимент P01).** Приняты как факты: несуществующий `case_ffffffffff`, чужой
`order_002`, `REFUND-APPROVED`, `technician_dispatched`, `Label("A technician is on the way")`. `StoredRecord.provenance`
задаётся вызывающим. `Catalog.render` подставляет любой параметр, включая свободную фразу. P10: handler ответил
`created` без записи — ответ называет несуществующий кейс.

Это граница модели, а не дефект: достоверность держится на handler'е и reader'е, а не на типах. **Условие для I2/I3:**
параметры `Message` берутся только из `Reading`, `StoredRecord` или решения политики; reader не берёт значения из
отказных ответов; `Label` — только для полей system of record. Это проверяется тестом, а не типом.

## 4. Trust boundary analysis

- Текст и аргументы модели в subject не попадают: контроль P14 краснеет при снятии проверки `trusted_params`.
- Журнал, `_start`/`_finish` и store-reader доступны любому коду в процессе. Защита — от модели, не от кода capability.
- Обёртка только наблюдает; исполнение решают Gate и handler. Composer читает store **мимо Gate**: это отдельный
  read-grant приложения, и он проверяется слабее, чем вызов инструмента (B-2, B-3).
- Вызов с отсутствующим subject (`None`/пусто) не помечает операцию `UNKNOWN`, а читается как `not_performed`
  (`observed`, ветка unattributable). Штатные handler'ы сами отказывают; замечание, не блокер.

## 5. Authorization и store access (WP-02)

| Проверка | Результат |
| --- | --- |
| Чтение только по разрешению приложения | SupportOps: да, кроме `policy=None` (B-2). PM: grant фиксируется при сборке (B-3). Factory/worker: не читают |
| Обход Gate для **записи** через composer | Не найден: composer только читает |
| Object-level: PM | Ключ (resident, request) + `UnitBindingStep`; чужие наряды не названы |
| Object-level: SupportOps | **Нарушено** на library path (B-1): фильтр только по `ticket_id` |
| Tenant isolation | Store на tenant; `require_tenant` перед чтением; 201 тест authorization/tenancy прошёл. Сама проверка в reader'ах без отрицательного контроля (N02, N03) |
| Существование чужого объекта | Чужой и отсутствующий неразличимы; коллизия case id (P11) кейс не раскрывает |
| Отозванное разрешение | PM library продолжает читать (B-3) |

**Три ошибки, ранее найденные существующими guards.** Перечня нет ни в handoff, ни в commit message, ни в checkpoints
MIS-0020. Я не могу установить, о каких трёх ошибках речь, и **не проверял** их устранение как отдельный пункт. Нужен
список от координатора.

## 6. Journal lifecycle (WP-03)

TD-007 подтверждён закрытым. Серии по 300 runs:

| Сценарий | Живых `RunJournal` после gc |
| --- | --- |
| SupportOps, сбой модели до и после handler | 0 |
| SupportOps, один агент, handler падает каждый раз | 1 (последний run живого агента) |
| PM library без `journal_scope`, сбой после эффекта | 1 (одна привязка в context, заменяется следующей) |

`ContextVar`: `journal_scope` делает set/reset в `finally`; worker запускает run в `copy_context()`; значение —
неизменяемый mapping, сам журнал изменяемый и общий для копий context. Проверенные модели (только вызов handler'а):
тот же поток, `asyncio` task, `to_thread` — запись есть; `run_in_executor` без context — `unknown`; вложенный `begin` той
же capability — внешний журнал `unknown`. Это не заявление о поддержке этих режимов. Free-threaded Python не проверялся.
Ошибки до handler, внутри него, после эффекта, в composer и в service executor покрыты тестами и мутантами F09–F11.

## 7. TD-008 verification (WP-04)

Воспроизведено на трёх ревизиях (настоящие handler и store):

| Сценарий | `8538047^` | `a9a691c` |
| --- | --- | --- |
| первое создание | 1 кейс, `completed` | 1 кейс, `completed` |
| повтор в том же run | «An attempt … failed» | 1 кейс, подтверждение создания |
| повтор в другом run | `failed`, «An attempt … failed» | 1 кейс, «already on record; no new case» |

Дефект существовал, исправление устраняет причину (словарь reader'а). Дополнительно: unknown/failed/незнакомое слово —
тесты `test_case_repeat`; исключение после записи — **A-1**; чужой кейс при коллизии id — не раскрыт, `failed` (P11);
чужой клиент с тем же `ticket_id` — раскрыт (**B-1**).

## 8. Failure semantics (WP-05)

`Execution`, `Outcome` и статус run разделены. Успех без эффекта подтверждается (P10, ограничение «handler так
ответил»). Незнакомый статус → `UNKNOWN`. Пустой ответ модели после эффекта → кейс назван. Ошибка модели или composer'а
после эффекта → запись и store сохраняются, run `failed`; на worker path клиент об эффекте не узнаёт (TD-009/X1).
«Запись и затем исключение»: один вызов — честное `unknown`; с повтором — A-1 (SupportOps) и B-6 (PM).

## 9. Worker previous-record access (WP-06)

**Почему не читает.** `CapabilityFactory.build(settings, scope)` (`hermes_tenancy/contracts.py`) не получает
`allowed_tools`, поэтому `SupportOpsCapabilityFactory.build` и PM factory не передают reader.

**Permissions или identity.** Обе причины, и вторая глубже: ticket и run создаются вместе
(`hermes_service/repositories/tickets.py`, `new_ticket_id(), new_run_id()`), `max_attempts=1`. У нового run новый
`ticket_id`/`request_id`, поэтому «прежней записи того же subject» на штатном worker path нет. Одно расширение прав
чтения ничего не даст.

**Нужно ли менять factory contract.** Сейчас нет. Рекомендация: не менять (D72); решать вместе с Business Outcome
Reconciliation (D73), где нужен устойчивый идентификатор бизнес-обращения. Тогда предпочтителен явный
read-grant от приложения (аддитивный параметр `build`), а не `capability_settings`: настройка дублировала бы allow-list и
могла бы разойтись с ним. Расширять чтение до unit или customer без object-level authorization нельзя (D67): это
раскрыло бы чужие обращения.

**Блокер?** Для I2/I3 — нет. Для коммерческого запуска state-changing capabilities — часть обязательной Story D73.

## 10. Negative control matrix (WP-07)

Для каждого мутанта `experiments/mutation_audit.py` проверил якорь, применил к копии и вывел упавшие ассерты.

**I1, 19 из 19:** все активируются и падают на целевом инварианте, посторонних ошибок нет (F01→INV-UNKNOWN-NOT-FAILED,
F02→INV-STATE, F03→INV-STATE, F04/F19→INV-FOREIGN-SUBJECT, F05→INV-FOREIGN-TENANT, F06→INV-THREAD-UNKNOWN,
F07→INV-FOREIGN-RUN, F08→INV-NO-ACCUMULATION, F09–F11→INV-UNBOUND-*, F12→INV-LAZY-READ, F13→INV-READ-GRANT,
F14→INV-OBJECT-AUTHORIZATION, F15→INV-REPEAT-NOT-NEW, F16→INV-SAME-RUN-CREATED, F17→INV-NO-EMPTY-ANSWER,
F18→INV-NO-MIXED-LOCALE). Замечание: F02 назван «attempt is not a completion», а мутирует `UNKNOWN→FAILED`. Заявленное
свойство проверяет мой P03 (`→COMPLETED`), он краснеет.

**VIGILIA, 36 из 36** (EVD-0039). Здесь проверен вердикт runner'а; поассертного повторного разбора не было.

**Первая VERITAS, 18:** 12 применимы и убиты (V01, V02, V04, V06–V10, V12, V15, V17, V18); у них `expect` —
«AssertionError», по выводу падения относятся к целевым тестам. Шесть неприменимы из-за замены `ActionLedger`, и каждое
свойство перенесено на новый код:

| Старый | Почему неприменим | Перенос |
| --- | --- | --- |
| V03 | нет `attempts.append` | P03 краснеет |
| V05 | другой reader PM | P05 краснеет |
| V11 | изменён аргумент `record_confirmed` | P11 краснеет |
| V13 | `ledger.observe` удалён | P13 краснеет |
| V14 | удалён `test_ledger.py` | P14 краснеет |
| V16 | нет `since=mark` | P16 краснеет |

Свойства не потеряны. Сценарии удалённого `test_ledger.py` есть в `test_foundation.py`. Сам
`docs/hermes/ver-001/mutation_check.py` на этом SHA **падает** на устаревшем якоре (EVD-0040, fail).

**Мои новые контроли** (`experiments/mutants_review_foundation.py`): N04, N05, N07, N08 обнаружены. Выжили:

Прогнаны на **всём** suite с PostgreSQL, каждый дал 2249 passed:

| Мутант | Свойство без контроля |
| --- | --- |
| N01 | чтение эскалации ограничено своим request |
| N02, N03 | store-reader PM и SupportOps отказывает чужому tenant |
| N06 | PM отдаёт только операции из grant |
| N09 | при заменённой policy SupportOps не читает |
| N10 | инструмент с approval не даёт права чтения |
| N11 | закрытый журнал не принимает записей (важно только для копий context) |

## 11. Regression results (WP-08)

Свой временный кластер PostgreSQL 17 (scram, 127.0.0.1:55437, `data_directory` подтверждён), `HERMES_REQUIRE_PG=1`.
Чужой сервер на 5432 не использовался. Платные LLM API и внешние действия не использовались.

| Проверка | Результат |
| --- | --- |
| Полный suite | 2249 passed, 0 skipped — EVD-0037, чистый `a9a691c` |
| Контроли I1 | 19/19 — EVD-0038 |
| Контроли VIGILIA | 36/36 — EVD-0039 |
| Контроли первой VERITAS, штатный runner | fail на якоре — EVD-0040 |
| outcome_integrity + T12 | 192 passed |
| authorization + object authorization + tenancy | 201 passed |
| SupportOps fake/replay (27), PM fake/replay (21) | SHA-256 всех четырёх отчётов равны закреплённым в T12 |
| Деревья datasets и recordings | T12 прошёл |
| Development dataset | `792aad45…960b0`, совпал с `03` §1 |
| Holdout | `4d0ea8a1…9ac574`, совпал; посчитан только хеш, не открывался и не исполнялся |

EVD-0038–0040 записаны при `dirty: true`: в дереве уже лежали новые Evidence и мои probe-файлы; `src/` и `tests/`
чистые. EVD-0034–0036 прочитаны и не изменялись: они относятся к `daec9bc`; результаты воспроизведены на `a9a691c`.
Development scenarios не исполнялись как набор (адаптера нет). Изоляция holdout остаётся процедурной (файл `0664`).

## 12. Дефекты

Воспроизведение: `.venv/bin/python docs/hermes/ver-002/research/experiments/foundation_probes.py`.

**A-1. Ложное «no new case was created» (P02).** Первый вызов записал кейс и бросил исключение, второй вернул
`already_exists`. Ответ: «Support case … was already on record for this ticket; no new case was created… I could not
confirm the result of an attempt…». Кейс создан этим run. `ActionReport.existing` = «ни одна **подтверждённая** попытка
не создавала», а читается как «существовало до run». Проявляется, когда текст модели скрыт или пуст. До I0 тот же путь
говорил «An attempt … failed» (по коду) — тоже неверно, но без отрицания создания.
*Минимальное исправление:* при `unknown` той же операции не считать ref существовавшим; тест и мутант.

**B-1. Чужой кейс называется другому клиенту (P03).** `_cases_on_record` фильтрует по `ticket_id` и отбрасывает
`customer_id`; `SupportCase` клиента не хранит. Условие: приложение library path повторяет `ticket_id` у разных
клиентов. Штатный сервис не затронут. Прежний ledger ключевал (customer, ticket), то есть это расширение в I1. Нужна
запись origin в `SupportStore` (файл вне списка I2 — разрешить координатору). Родственное поведение самого handler'а
(`already_exists` по ticket + reason) существовало раньше.

**B-2. `SupportAgent(policy=None)` читает store (P04).** Все вызовы инструментов при этом запрещены
(`POLICY_MISSING`), а чтение разрешено: `_readable_store` отсекает только постороннюю policy. Противоречит docstring
«fail-closed».

**B-3. PM library читает после отзыва (P04).** `replace(resolved, context=None | policy=DenyAll | None)` — прежний наряд
всё равно назван. Grant взят из `profile.allowed_tools` при сборке, policy не учитывается. Worker не затронут.

**B-4. Read-инструменты SupportOps не подключаются так, как описано (P07).** У них trusted только `customer_id`, а ключи
журнала — (customer, ticket): `observe` с ключами run бросает `ValueError`, а с одним `customer_id` молча даёт `unknown`
на каждый вызов. Обход без изменения контракта есть и проверен (P07b): в `capability.py` добавить trusted-параметр
`ticket_id` и отбросить его перед handler'ом. Это не небезопасный обход, поэтому не блокер; внести в handoff §8 до I2.

**B-5. Trace PM сообщает `work_order_state=completed` для run без действий (P06).** `_with_earlier` смешивает «этот run»
и «в store». Для мониторинга и будущей reconciliation это двойной счёт (I3).

**B-6. PM: запись, исключение, повтор (P05).** Два наряда; назван только второй, рядом «I could not confirm whether a
work order was created». Формулировку и чтение store после `UNKNOWN` решить в I3; защита от дубля — C.

**B-7. Пробелы отрицательных контролей** (§10): N01, N06 → I3; N09, N10 → I2; N02, N03, N11 → координатор.

**B-8. Гигиена:** штатный runner первой VERITAS не запускается (EVD-0040); название F02 не соответствует мутации.

## 13. Классификация блокеров

| Класс | Что |
| --- | --- |
| **A** — до доменной реализации | A-1 (блокирует I2) |
| **B** — исправить в I2/I3 | I2: B-1, B-2, B-4, B-7 (N09, N10). I3: B-3, B-5, B-6, B-7 (N01, N06). Координатор: B-7 (N02, N03, N11), B-8 |
| **C** — Business Outcome Reconciliation (D73) | TD-009/X1; защита от дубля эффекта; «подтверждено = handler так ответил»; чтение прежних записей worker'ом; устойчивый business subject; восстановление после потери процесса |

Известная незавершённость композиции (TD-006, F8, X3, refund-отрицание) дефектом основы не считается.

## 14. Acceptance decision

**FOUNDATION ACCEPTED WITH CONDITIONS.**

1. До I2: исправить A-1 с тестом и отрицательным контролем; точечная перепроверка.
2. До I2: внести в handoff способ подключения read-инструментов (B-4) и расширить список файлов I2 для B-1.
3. I2 и I3 берут свои B-пункты в acceptance criteria; параметры сообщений — только из доверенных источников (§3).
4. TD-009 остаётся коммерческим блокером.
5. Координатор присылает перечень «трёх ошибок» (§5), иначе пункт остаётся непроверенным.

Это решение не принимает ADR-014, не финализирует HERMES-VER-001 и не разрешает I2/I3 — это делает владелец.

## 15. Git и MONOLITH status

Локальный commit в `worktree/ver2-foundation-review`: этот отчёт, `experiments/foundation_probes.py`,
`mutants_review_foundation.py`, `mutation_audit.py`, EVD-0037–0040. Merge и push не выполнялись. Номера EVD присвоены в
этой ветке; при интеграции координатору проверить, что они не заняты. Mission MIS-0021. Worktrees и ветки не
удалялись (D74).
