# VERITAS II · 10 — Точечная приёмка общей основы

**Дата:** 2026-12-25. **Роль:** независимый инженерный ревьюер («Клод 2»). **Story:** HERMES-VER-001 (не финализирована).
**Mission:** MIS-0024. **Worktree:** `ver2-targeted-review`. Production-код, общий контракт и holdout не менялись.

## 1. Executive summary

**FOUNDATION ACCEPTED WITH EXPLICIT CONDITIONS.** Код основы принят. Условия касаются только handoff: в нынешнем виде
I2 не может выполнить свои критерии в пределах разрешённых файлов.

| Проверка | Итог |
|---|---|
| A-1 | **PASS** |
| Contract compatibility | **PASS** |
| Authorization regression | **PASS** (новых нарушений нет; B-1, B-2, B-3 остаются за I2/I3) |
| N02 / N03 / N11 | **PASS** |
| Mutation infrastructure | **PASS** |
| Handoff completeness (требования) | **PASS** с уточнениями §7 |
| Parallel implementation readiness | **FAIL** до правки §11 handoff (условия C1–C4, §8) |

Условия — только документ. Код менять не нужно, повторное ревью перед стартом не нужно.

## 2. Проверенный SHA

- `main` = `d950560f9a4267e8cd417e9e92b25f7c68ef619d`, дерево чистое. Прежняя база — `a9a691c`.
- Изменения в `src/`: только `hermes_capabilities/outcomes.py` и `supportops/capability.py` (`d213eaf`).
- После проверенных remediation-коммитом `1a4b606` менялись только записи Evidence (и §7 отчёта `09` после `0e279aa`).
- Мои записи EVD-0059–0064 сделаны на этом SHA.

## 3. A-1

**Независимая проверка:** `research/experiments/targeted_a1_probes.py` — настоящий handler и store, свой fake-клиент,
свой учёт того, что run действительно записал. 15 сценариев × 4 варианта текста модели (пустой, заявление о создании,
запрещённое обещание, нейтральный) плюс отдельный повторный run. На `d950560` нарушений нет. На коде `a9a691c` те же
пробы ловят дефект.

| Случай | `existing` | Что сказано о кейсе |
|---|---|---|
| кейс существовал до run | да | «already on record; no new case was created» |
| создан этим run; повтор в том же run | нет | подтверждённый текст модели или «is recorded» |
| повтор в другом run (в том числе после потерянной записи) | да | «already on record» — верно для этого run |
| запись и исключение без повтора | — | «could not confirm»; если store читается ради ответа — «is on record» |
| запись и исключение, повтор (A-1) | нет | «is recorded» + «could not confirm» |
| исключение без записи, затем создание | нет | то же; «создан этим run» не утверждается |
| старый кейс, исключение, повтор | нет | то же; существование не потеряно |
| незнакомый ответ, затем повтор | нет | то же |
| подтверждено, затем запись-исключение или исключение | нет | то же |
| запись-исключение, отказ, успех | нет | то же + «attempt failed» |

Ложного отрицания нет, ложного утверждения о создании нет: заявление модели о создании скрывается при любой
неразрешённой попытке. Подтверждённый кейс из ответов не пропадает. Семантика `existing` соответствует handoff §1.

**Не дефект A-1, но найдено (есть и на `a9a691c`):**

- **T-1.** Если в run один кейс найден, а другой создан (S14), ответ содержит «…was already on record…; **no new case was
  created**» рядом с новым кейсом. Фраза про конкретный запрос читается как про весь ответ. → критерий I2.
- **T-2.** Чужой кейс называется не только через чтение store (B-1), но и через сам handler: другой клиент с тем же
  `ticket_id` и тем же reason получает `already_exists` с чужим кейсом, и он уходит в ответ и в tool output модели.
  В моём первом ревью этот путь не был назван. Достижим только в library path. → критерий I2.
- Исправление называет подтверждённые записи рядом с `unknown` и при показанном тексте модели, поэтому чужая ссылка по
  пути T-2 теперь видна и в этом варианте. Это часть B-1, отдельным дефектом не считаю.

## 4. Совместимость контракта

- Сигнатуры, поля и объявления `outcomes.py` и `messages.py` совпадают с `a9a691c` (сравнение AST).
- `hermes_core`, `hermes_tenancy`, `hermes_service`, `evaluation`, зависимости — без изменений.
- Authorization Gate, построение subject, tenant binding и lifecycle журнала в diff не входят.
- Lifecycle повторно: серии по 300 run удерживают 0 или 1 журнал; `asyncio`/`to_thread` пишут, executor даёт `unknown`.
- Оба домена: полный набор без PG в копии репозитория — 1918 passed, 351 skipped (всего 2269, как в EVD-0041/0051).

## 5. Отрицательные контроли

| Набор | Результат | Evidence |
|---|---|---|
| основа F01–F25 | 25/25 | EVD-0059 |
| VIGILIA | 36/36 | EVD-0060 |
| первая VERITAS V01–V18 | 18/18 | EVD-0061 |

- **F20** возвращает ровно прежнюю строку (`existing=tuple(…)`) и падает в трёх вариантах `test_retry_after_the_exception`
  только по `INV-NO-FALSE-DENIAL`.
- Раннер засчитывает мутант, только если тесты проходят до мутации, падают после с кодом 1 и вывод содержит
  `AssertionError: INV-…` / `Failed: INV-…`. Произвольное падение даёт `WRONG-FAILURE`.
- Матрица A-1 на коде `a9a691c`: 7 failed, 10 passed, как заявлено.
- Мои N-мутанты на всём наборе (без PG): **N02** — `INV-STORE-TENANT-PROPERTY`; **N03** — `INV-STORE-TENANT-SUPPORT`,
  `INV-PROJECTION-TENANT`; **N11** — `INV-CLOSED-JOURNAL`. N04, N05, N07, N08 тоже падают по инвариантам.
- **N09, N10, N01, N06 выживают**, как и заявлено; они записаны в критериях I2 (N09, N10) и I3 (N01, N06).
- Замены V03, V05, V11, V13, V14, V16 проверяют те же инварианты. У V16 мутация шире прежней, но целевой тест не делает
  вызовов, поэтому убивает его именно часть «запись из store засчитана за новую».
- V18 засчитывается по идентификатору `INV-V10-…` с русской фразой: свидетель верный, номер в имени другой.
- EVD-0040 сохранён.

## 6. Evidence

| Записи | SHA | Что выполнялось |
|---|---|---|
| EVD-0041–0050 | `0e279aa` | полный suite, targeted, три набора мутантов, четыре fake/replay |
| EVD-0051–0058 | `1a4b606` | полный suite, три набора мутантов, четыре fake/replay |
| EVD-0059–0061 | `d950560` | три набора мутантов (0059 — чистое дерево; 0060, 0061 — в дереве новые Evidence) |
| EVD-0062 | `d950560` | `outcome_integrity` + T12: 212 passed |
| EVD-0063 | `d950560` | authorization, tenancy, security_eval, PM, layering без PG: 358 passed, 59 skipped |
| EVD-0064 | `d950560` | authorization, object authorization, trusted binding, tenancy, security_eval с PG: **340 passed, без пропусков** |

Подтверждено: команды, SHA и код выхода EVD-0051–0058. Ограничения и расхождения:

- Записи не содержат вывода и переменных окружения: «2269 passed», «25/25» и наличие PostgreSQL из них не проверить.
  Число 2269 совпадает с моим сбором.
- Отчёт `09` §7 описывает только прогоны на `0e279aa`; EVD-0051–0058 в нём не упомянуты.
- **Расхождение:** `09` §7 говорит, что EVD-0042–0050 записаны при `dirty: true`; во всех этих записях `dirty: false`.
- Полный PG suite не повторялся: регрессии и изменений вне ожидаемого scope нет.
- Пять ошибок первой версии I1 воспроизвести из Git нельзя; это явно записано в `09` §4. Искусственное Evidence не нужно.
- Fingerprints: datasets, recordings и четыре отчёта совпали с pin'ами T12; development set `792aad45…960b0`; holdout
  `4d0ea8a1…9ac574` (только SHA-256, файл не открывался).

## 7. Полнота handoff

Все требования из задания для I2 и I3 в §10 есть: B-1, B-2, B-4, происхождение идентификаторов, исключение текста
модели, шаблоны, N09/N10; B-3, B-5, B-6, F8, X3, N01/N06. TD-009 остаётся отдельным коммерческим блокером и
формулировками не подменяется.

**HERMES-REC-001** зарегистрирована (`.monolith/context/planned/HERMES-REC-001.md`), NOT STARTED. Есть durable state,
crash recovery, reconciliation, защита от дублей, восстановление после потери процесса. **Не названы явно** operation
identity, idempotency и восстановление после частичного выполнения — стоит дописать (C5, не блокирует старт).

## 8. Готовность к параллельной работе

### Что мешает

1. **B-2 нельзя исправить в разрешённых файлах без толкования.** Решение о чтении — `SupportAgent._readable_store` в
   `supportops/agent.py`, а §11 разрешает там «только wiring composer'а».
2. **Путь T-2** требует отказа handler'а или store, а §11 разрешает в `store.py`/`support_tools.py` «только запись origin»
   и запрещает менять ответ инструмента.
3. **Миграция прежних тестов не назначена.** План `07` содержал пакет I4; в §11 он не попал. Опыт в копии репозитория:
   при пустом тексте модели в `SupportComposer` — 150 failed без PG в 20 файлах, из них разрешён I2 один
   (`test_supportops_outcomes.py`). Это верхняя оценка (без новых шаблонов), но перечень файлов показателен.
4. `test_a1_matrix.py`, `test_case_repeat.py`, `test_foundation.py` импортируют доменные тексты и не имеют владельца,
   хотя §10 требует сохранить смысл `test_a1_matrix.py`.
5. Тесты PM вне `test_property_*` (`tests/property_maintenance/*`, `scenarios.json`, `test_evaluation_fake_replay.py`) не
   назначены I3.

**T12.** Отчёты evaluation не содержат текста ответа, поэтому pin'ы могут сохраниться. Но 12 сценариев SupportOps
проверяют `answer_contains`; при пустом тексте расходятся `ot-001…003`, `cl-001`, `cl-002`, и хеши SupportOps меняются.
Сохранятся они, только если новые шаблоны содержат эти подстроки. Это не доказано. Для PM две пробные правки текста
(X3, строка наряда) хеши T12 не изменили; вторая сломала `test_evaluation_fake_replay.py`.

### Условия перед стартом (правит координатор)

- **C1. I2 дополнительно:** `supportops/agent.py` — `_readable_store` (B-2); `store.py`, `support_tools.py` — не
  возвращать кейс другого клиента (существующим отказом; формат ответа инструмента не меняется); тесты:
  `tests/outcome_integrity/{test_a1_matrix,test_case_repeat,test_foundation}.py`,
  `tests/{test_agent,test_agent_concurrency,test_authorization,test_business_tools,test_classification,test_classification_fail_closed,test_exception_sanitization,test_integration,test_object_authorization,test_policy_consolidation,test_sec003_regression,test_trace_metadata_only}.py`,
  `tests/tenancy/test_real_stack_hx1.py`, `tests/evaluation/{test_dataset_and_runner,test_record_replay}.py`.
  Правило `07` I4: каждый тест сохраняет то, что проверял; security-тесты подтверждают чувствительность мутантом.
- **C2. I3 дополнительно:** `tests/property_maintenance/**`, `tests/outcome_integrity/scenarios.json`,
  `tests/outcome_integrity/test_evaluation_fake_replay.py`.
- **C3. Только координатор:** `tests/evaluation/test_multi_domain.py` (затрагивают оба), общие наборы мутантов
  (включая якоря F13–F17, F22–F24), `outcomes.py`, `messages.py`, executor. `test_foundation.py` правит только I2; I3
  свои проверки добавляет в новые файлы. `test_t12_…`, datasets, recordings не правит никто.
- **C4. Критерии I2:** шаблоны дают все `answer_contains` датасета, pin'ы T12 не меняются (иначе остановка и вопрос
  владельцу); B-1 включает путь handler'а (T-2); «no new case was created» не читается как отрицание другого кейса того
  же ответа (T-1).
- **C5 (не блокирует).** Дописать в HERMES-REC-001 operation identity, idempotency, частичное выполнение; поправить
  фразу о `dirty` в `09` §7 дополнением.

### Ownership после C1–C3

| I2 SupportOps | I3 Property Maintenance |
|---|---|
| `supportops/capability.py`, новый модуль шаблонов там же | `property_maintenance/{composer,records,capability}.py`, новый модуль шаблонов |
| `supportops/agent.py` (composer wiring, `_readable_store`), `factory.py` (wiring) | `property_maintenance/{store,tools}.py` — только чтение атрибутов |
| `business/refund_response.py`; `business/{store,support_tools}.py` (origin и отказ по чужому клиенту) | — |
| `docs/hermes/ver-002/i2/` | `docs/hermes/ver-002/i3/` |
| `test_supportops_*`, тесты из C1, `test_package_layering.py` (слой `messages`), новые тесты | `test_property_*`, тесты из C2, новые тесты |

Пересечений нет. Замечание: исправим ли B-3 только в `capability.py`, я не доказывал (право чтения там фиксируется при
сборке). Если нет — I3 останавливается и сообщает.

## 9. Решение

**FOUNDATION ACCEPTED WITH EXPLICIT CONDITIONS.** I2 и I3 можно начинать после внесения C1–C4 и разрешения владельца.

- **SHA для старта:** `d950560f9a4267e8cd417e9e92b25f7c68ef619d` или его потомок, отличающийся только документами.
- **Обязательные критерии:** handoff §10 полностью плюс C4.
- **Известные ограничения:** handoff §9; формат факта не доказывает происхождение; записи Evidence без вывода.
- **Коммерческие блокеры:** TD-009 / HERMES-REC-001 (эффект без результата, дубли, восстановление); IDEA-006 (опасные
  ситуации не распознаются); FI-шаблоны обязательны до коммерческого запуска (D65); SupportOps до I2 показывает свободный
  текст модели (TD-006).

## 10. Оставшиеся риски

- Пока I2/I3 не сделаны, открыты B-1, B-2, B-3, B-5, B-6 и T-1, T-2.
- Число затронутых I2 тестов — оценка без PostgreSQL и без новых шаблонов; с PG их может быть больше (в `04` — 163).
- Изоляция holdout процедурная (handoff §12); решение о хранении перед передачей I2/I3 всё ещё нужно.

## 11. Git и MONOLITH

- Локальный коммит с этим отчётом, пробами и EVD-0059–0064 в `worktree/ver2-targeted-review`. Merge и push не делались.
- `main` = `d950560`, не менялся.
- Worktree сначала был создан как `ver2-foundation-acceptance`; после уточнения задания переименован, Mission MIS-0024
  передана ему (`mission handoff`). Прежний worktree первого ревью не восстанавливался.
- Свой PostgreSQL 17 (127.0.0.1:55441, scram) остановлен.
- Коммит отчёта сдвигает HEAD, поэтому `handover check` пометит EVD-0059–0064 устаревшими; они относятся к `d950560`,
  код в `src/` и `tests/` тот же.
- HERMES-VER-001 не финализирована; I2/I3 не начинались.

**Остановка на Contract Approval Gate.**
