# HANDOFF — общий Outcome Contract (VERITAS II, I1)

**Дата:** 2026-12-25. **Story:** HERMES-VER-001 (не финализирована). **Решения:** `DEC-2026-0008` (D63–D69).
**Код основы:** коммит `11e94fe`, исправление A-1 — `d213eaf`. **Статус:** основа принята (D85); точечная приёмка
пройдена с условиями по документу (`research/10-…`, D86), они внесены в §10–§11 (2026-12-26). I2 и I3 разрешены к
параллельной реализации (D92). Отчёты: `research/08-…`, `09-…`, `research/10-…`; решения — `DEC-2026-0011` (D85–D93).
**Стартовая ревизия обоих исполнителей** — коммит, который внёс эту редакцию §11; его SHA передаёт координатор.
`src/`, `tests/`, `evaluation/` в нём равны `d950560`.

Этот документ заменяет эскизы `03`–`05` там, где они расходятся с кодом.

## 1. API и сигнатуры

`hermes_capabilities.outcomes`:

```python
JOURNAL_STEP = "action_subject"                       # ключ журнала в outcomes pre-step'ов

class Outcome(StrEnum):    NOT_PERFORMED, FAILED, UNKNOWN, COMPLETED       # что сделала бизнес-операция
class Execution(StrEnum):  NOT_RETURNED, RETURNED                           # вернулся ли handler
class Provenance(StrEnum): HANDLER_RESULT, BUSINESS_STORE
class Label(str)                                      # отображаемое имя из поля system of record

Reading.completed(*, existed: bool = False, ref: str, **facts) / Reading.failed() / Reading.unknown()
Reader = Callable[[object], Reading]

Subject(keys: tuple[str, ...], tenant: str | None = None)
OperationRecord(journal_id, sequence, capability, operation, subject, execution, outcome,
                facts, existed=False, provenance=HANDLER_RESULT)
StoredRecord(operation: str, ref: str, facts: Mapping = {}, provenance=BUSINESS_STORE)
StoreReader = Callable[[Subject], Iterable[StoredRecord]]

OutcomeRecorder(capability: str, read_store: StoreReader | None = None)
    .observe(spec: ToolSpec, subject_params: tuple[str, ...], reader: Reader) -> ToolSpec
    .begin(trusted: Mapping, keys: tuple[str, ...]) -> RunJournal
JournalStep(recorder, keys: tuple[str, ...])          # pre-step, открывает журнал run
journal_of(outcomes) -> RunJournal                    # нет журнала -> всё UNKNOWN
journal_scope()                                       # context manager: забыть привязки, и при исключении

RunJournal.journal_id, .capability, .subject
    .records -> tuple[OperationRecord, ...]
    .report(operation) -> ActionReport(refs, completed, failed, unknown, existing, .state)   # только этот run
    .on_record(operation) -> tuple[str, ...]          # ссылки, которые store держит сейчас
    .project() -> FactProjection(this_run, on_record | None)
    .close()
```

**Семантика `ActionReport.existing` (уточнена по A-1, D78).** Это ссылки, для которых **доказано**, что этот run их не
создавал: все подтверждения сказали «уже было» и по операции нет ни одной неразрешённой попытки (`unknown`, включая
ненаблюдённый вызов). Что можно утверждать о ссылке из `refs`:

| Условие | Утверждать |
|---|---|
| ссылка в `existing` | существовала; этот run её не создавал |
| не в `existing`, `unknown` ложно | создана в этом run |
| не в `existing`, `unknown` истинно | **только что существует**; когда создана, неизвестно |

`Reading.existed` и `OperationRecord.existed` значат «было до этого **вызова**», а не «до run»: composer не выводит из
них время создания. Повторный вызов не доказывает отсутствия нового эффекта.

`operation` — имя инструмента. `hermes_capabilities.messages`: `Message(id, params)`,
`Catalog(templates: {locale: {id: template}}).render(messages, locale="en", separator="\n")`.

## 2. Ownership

| Что | Владелец |
|---|---|
| `RunJournal` | один run; после run ссылок на него у capability нет (только weak) |
| `OutcomeRecorder` | построенная capability; хранит конфигурацию |
| Reader и StoreReader | доменный модуль |
| Право читать store | приложение (composition root), не capability |
| `outcomes.py`, `messages.py`, executor | координатор; доменный исполнитель не меняет |

## 3. Trust boundaries

- **Факт** — только из успешного ответа авторизованного handler'а, из разрешённого чтения store или из результата
  детерминированного pre-step'а политики (остаётся в `outcomes` под именем шага).
- **Не факт:** текст модели, аргументы инструмента, эхо ввода, незнакомые поля ответа, свободный текст внешней системы.
- Факты несут только `COMPLETED`. Строка факта — идентификатор (`[A-Za-z0-9][A-Za-z0-9_.:-]{0,63}`), число, флаг или
  `Label` (до 80 печатных символов).
- **Проверка формата не проверяет происхождение.** Эхо в форме идентификатора пройдёт. Reader берёт значения только из
  полей успешного ответа, взятых из store. Отказной ответ `get_order_tracking` возвращает строку модели в `order_id` —
  из отказов факты не берутся.
- Subject строится только из `TrustedContext`; `subject_params` обязаны быть `trusted_params` инструмента.
- Обёртка **наблюдает и не решает**, что исполняется: авторизацию делают Gate и handler.

## 4. Lifecycle

1. `JournalStep` создаёт журнал и привязывает его к текущему context (`ContextVar`).
2. Обёртка handler'а пишет запись `UNKNOWN` до вызова и уточняет после ответа.
3. Composer берёт журнал из своих `outcomes` (не из `ContextVar`) и вызывает `close()`.
4. При исключении: `SupportAgent.run` — `journal_scope()`; worker — `contextvars.copy_context().run(runtime.run, …)`.

Вызов, который не совпал с журналом run (чужой subject или tenant, другой поток, неверно связанный инструмент), не
записывается как факт, а помечает операцию `UNKNOWN`. Доверенной гарантии «handler всегда в потоке run» нет; runtime с
другой моделью исполнения получит `UNKNOWN`, а не «не выполнялось».

**Не заявлено:** исполнение handler'ов в `asyncio`-задачах и executor'ах с передачей context (запись попадёт в тот же
журнал, это не проверялось), free-threaded сборки Python, вложенные run одной capability.

## 5. Failure semantics

| Понятие | Где |
|---|---|
| execution status | `OperationRecord.execution` |
| business outcome | `OperationRecord.outcome`, `existed` |
| response generation status | `AgentRuntime.last_run.status` (ядро) |

- Отсутствие записи после исключения не доказывает отсутствие эффекта: `UNKNOWN`.
- Незнакомое слово handler'а — `UNKNOWN`, не `FAILED`.
- Ошибка composer'а или модели после эффекта не меняет ни store, ни запись; меняется только статус run.
- «Существует», «не создано этим run» и «время создания неизвестно» различаются (§1).
- Рядом с неразрешённой попыткой подтверждённая запись называется: эффект не скрывается.
- Нечитаемый store даёт `on_record is None`, это не «записей нет».

**Блокер (не решён): эффект есть, run упал (X1).** Composer не вызывается, worker пишет `failed/agent_execution_error`.
Без изменения контракта `hermes_tenancy` сообщить об эффекте нечем. Минимальное отдельное предложение: executor выводит
из trace (`TOOL_CALL` инструмента с `has_side_effects`) признак «эффект возможен» и сохраняет его новым кодом отказа или
полем run; это изменение `hermes_tenancy`, БД и API и требует решения владельца. Восстановление после потери процесса —
отдельная Story (D68).

## 6. Правила использования store

- Читать только записи subject текущего run; сначала `store.require_tenant(subject.tenant)`.
- Не шире объекта: наряды — только созданные этим `(resident, request)`, не все по unit (D67).
- Чтение ленивое: run, который ничего не говорит о прошлом, store не читает.
- Разрешение: `SupportAgent` читает, только если allow-list контекста содержит `create_support_case` и policy
  стандартная. PM library (`resolve`) читает операции из `profile.allowed_tools`.
- **Известные нарушения этих правил (ревью, D79):** SupportOps отбирает кейсы только по `ticket_id` и читает при
  `policy=None` (B-1, B-2); PM library читает после отзыва контекста или policy (B-3). Это не образец для копирования.
- **Фабрики (worker) прежних записей не читают:** `CapabilityFactory.build` не получает прав профиля.

## 7. Локализация (D65)

Факты → `Message(id, params)` → `Catalog` → текст. В бизнес-логике только id и параметры. Если в locale не хватает хотя
бы одного сообщения, весь ответ выводится на английском. Переводы FI/SV и источник locale не реализованы: locale должен
приходить из доверенного контекста приложения, способ передачи не выбран. Существующие английские строки в composer'ах
переносит I2/I3. Safety-тексты переводятся только с проверкой человеком.

## 8. Примеры

### Property Maintenance (уже в коде)

```python
recorder = OutcomeRecorder(CAPABILITY_ID, partial(records_of_request, store, readable) if readable else None)
tool = recorder.observe(spec, ("trusted_resident_id", "trusted_request_id"), _READ_WORK_ORDER)
step = JournalStep(recorder, ("resident_id", "request_id"))
# composer
journal = journal_of(outcomes); journal.close()
report = journal.report("create_work_order")          # этот run
earlier = journal.on_record("create_work_order")      # store
```

### SupportOps: чтение результата read-инструмента (для I2, ещё не в коде)

```python
def read_order(result) -> Reading:
    if result is None or "outcome" in result:          # не найден / не подтверждена identity
        return Reading.failed()
    return Reading.completed(ref=result["order_id"], status=str(result["status"]))

CATALOG = Catalog({"en": {"order.status": "Order {ref} status: {status}."}})
text = CATALOG.render([Message("order.status", {"ref": "order_001", "status": "delivered"})])
```

Проверено на настоящем `lookup_order_for_tool` и seed-store.

### SupportOps: подключение read-инструмента к журналу (B-4, для I2)

Ключи журнала — (customer, ticket), а у read-инструментов trusted только `customer_id`: `observe` с ключами run бросает
`ValueError`, с одним `customer_id` молча даёт `unknown` на каждый вызов. Без изменения контракта — в `capability.py`
добавить trusted-параметр и отбросить его перед handler'ом (проверено пробой P07b ревьюера):

```python
handler = spec.handler
shim = dataclasses.replace(
    spec, handler=lambda trusted_ticket_id=None, **kw: handler(**kw),
    trusted_params={**spec.trusted_params, "trusted_ticket_id": "ticket_id"})
tool = recorder.observe(shim, ("trusted_customer_id", "trusted_ticket_id"), read_order)
```

Тест обязан проверять, что факты действительно записаны: ошибка связывания видна только как `unknown`.

## 9. Ограничения

1. X1 (§5).
2. SupportOps до I2 показывает свободный текст модели за эвристикой (TD-006).
3. PM не называет атрибуты записи: routine-наряд при аварии читается как «Work order … is recorded» (F8, I3).
4. Degraded-ответ PM говорит «nothing has been created», даже если запись того же request есть (X3, I3).
5. Refund-шаблон говорит «No refund has been issued» при недоступных фактах (I2).
6. Worker не читает прежние записи (§6); в штатном сервисе `ticket_id` на run новый.
7. PM library (`build_runtime`) без `journal_scope`: после упавшего run в context остаётся одна привязка до следующего.
8. PM после `UNKNOWN`-попытки не обращается к store за этой операцией; разрешать ли read-back'ом — решение I3.
9. Параллельные run одного request с разрешённым чтением могут назвать записи друг друга как существующие.
10. Ошибка в StoreReader неотличима от недоступного store и в trace не видна.
11. `journal_id` — не id run из trace: capability его не получает.
12. Найдено ревью и не исправлено: B-1, B-2 (I2); B-3, B-5 (trace `completed` у run без действий), B-6 (запись,
    исключение, повтор — два наряда, первый не назван) (I3).
13. Формат факта не доказывает его происхождение (ревью §3).

## 10. Acceptance criteria для I2 и I3

Общие для обоих доменов:

- [ ] Ответ не зависит от `llm_text` на всех путях, включая fallback, degraded response и обработку исключений.
- [ ] Каждое предложение ответа — из каталога шаблонов своего домена. Реализуется EN; FI/SV не реализуются (§7).
- [ ] Расширение regex-фильтра не считается решением.
- [ ] Прежние guard'ы и security-инварианты проходят без ослабления; каждое существенное изменение прежнего теста
      описано: что проверялось, почему ожидание устарело, какой инвариант проверяется теперь.
- [ ] `hermes_core`, `hermes_tenancy`, recordings, datasets, historical reports и прежние Evidence не меняются.
      Хеши T12 те же; если честное исправление их меняет — сохранить данные, зафиксировать расхождение и причину,
      предложить отдельную версию baseline и остановиться до решения владельца (D90).
- [ ] Фразы, добавленные только ради совпадения хеша, запрещены; ожидаемые подстроки должны быть правдой.
- [ ] У каждого нового инварианта есть отрицательный контроль; мутант засчитывается только по идентификатору
      инварианта и имеет конкретного свидетеля целевого нарушения.
- [ ] Development set — `research/dataset/outcome_integrity_v2_dev.json`; holdout не читать и не менять.

**Происхождение фактов (обязательно для обоих).** Идентификаторы case, order, work order берутся только из проверенного
ответа авторизованного handler'а или разрешённого чтения store. Идентификатор из текста или аргументов модели не факт,
даже если проходит проверку формата. Параметры `Message` — только из `Reading`, `StoredRecord` или решения политики;
reader не берёт значения из отказных ответов; `Label` — только поля system of record. Это проверяется тестами.

**I2 — SupportOps**

- [ ] B-1, чтение: кейс называется только своему tenant **и** business subject (customer) при любом `ticket_id`.
- [ ] B-1, handler (T-2): `create_support_case` никогда не возвращает и не меняет кейс другого клиента, в том числе при
      повторном создании и коллизии id; формат ответа инструмента, `SupportCase` и `snapshot()` не меняются;
      поведение для чужого объекта не раскрывает его существования (D89). Уточнение к формулировке C1 «существующим
      отказом»: отказ там, где иначе кейс был бы создан, сам сообщает, что чужой кейс есть. Поэтому при занятом чужим
      клиентом id клиент получает собственный кейс с другим детерминированным id; существующий отказ остаётся только
      для неразрешимой коллизии.
- [ ] B-2: при `policy=None`, отсутствующей или отозванной permission, чужом subject или tenant store не читается.
      Composer не обходит Authorization Gate.
- [ ] B-4: read-инструменты подключены способом §8; тест доказывает, что факты записаны.
- [ ] Произвольный текст модели не попадает клиенту; эвристика `claims_unconfirmed_action` в SupportOps не используется.
- [ ] Используются только авторизованные факты; произвольные поля ответа handler'а не выводятся; refund-отрицания
      только в области знания.
- [ ] Различаются: создан сейчас, уже существовал, существует с неизвестным временем создания, не выполнено, отказ,
      неизвестный результат. «No new case was created» не стоит рядом с другим кейсом того же ответа и не читается
      как его отрицание (T-1).
- [ ] Шаблоны дают все `answer_contains` датасета SupportOps; pin'ы T12 не меняются (иначе — остановка и вопрос владельцу).
- [ ] Контроли ревью N09 (заменённая policy не даёт чтения) и N10 (инструмент с approval не даёт права чтения) убиты.
- [ ] Добавлены контроли: чужой кейс через handler; через store; чтение при `policy=None`; выдуманный идентификатор;
      подмена фактов текстом модели; ложное отрицание эффекта; противоречивая композиция.
- [ ] A-1 остаётся исправленным: `test_a1_matrix.py` проходит по смыслу; тексты меняются, утверждения — нет.

**I3 — Property Maintenance**

- [ ] После отзыва разрешений store не читается (B-3). Если это нельзя исправить в своих файлах — остановить эту часть
      и передать координатору минимальный change request.
- [ ] Trace не сообщает `completed` для run без действий (B-5).
- [ ] Повторный наряд после исключения исследован; подтверждённый первый наряд не скрыт, существующий эффект не
      отрицается (B-6). Если защита от дубля требует durable reconciliation — это HERMES-REC-001 (D83); записи не
      скрываются, exactly-once не объявляется.
- [ ] Обычные и аварийные наряды различаются; расхождение с triage видно (F8); X3 исправлен; D67 соблюдён.
- [ ] pin'ы T12 не меняются (иначе — остановка и вопрос владельцу).
- [ ] Контроли ревью N01 (эскалация только своего request) и N06 (только операции из grant) убиты.

**Отрицательные контроли.** Общие наборы (`ver-001/mutants_outcome.py`, `ver-002/foundation/mutants_foundation.py`)
доменные исполнители не редактируют. Переписывание composer'а сломает часть якорей (у I2 — в частности V10, V11, V12,
V16, V17, V18, а также F13–F17, F22–F24): каждый исполнитель добавляет свой набор с эквивалентами того же инварианта и
перечисляет ставшие неприменимыми ID; общие наборы обновляет координатор при интеграции.

Следующее независимое review — после интеграции обоих доменов (D93); затем holdout — один раз и не автором реализации.

## 11. Ownership файлов (по `research/10-…` §8, C1–C3; D87, D88)

Списки исчерпывающие: файл, не названный в колонке исполнителя и не подпадающий под его шаблон, этот исполнитель не
меняет. Пути `hermes_capabilities/…` и `supportops…` — в `src/`.

### I2 SupportOps (worktree `ver2-supportops`)

- `hermes_capabilities/supportops/capability.py`; новый модуль `hermes_capabilities/supportops/templates.py`
- `hermes_capabilities/supportops/agent.py` — wiring composer'а и `_readable_store` (B-2)
- `hermes_capabilities/supportops/factory.py` — только wiring composer'а
- `supportops_agent/business/refund_response.py`
- `supportops_agent/business/store.py`, `supportops_agent/business/support_tools.py` — origin кейса и защита чужого
  кейса (B-1)
- `tests/outcome_integrity/test_supportops_*.py` (существующие и новые), `tests/outcome_integrity/test_a1_matrix.py`,
  `test_case_repeat.py`, `test_foundation.py`
- `tests/test_agent.py`, `test_agent_concurrency.py`, `test_authorization.py`, `test_business_tools.py`,
  `test_classification.py`, `test_classification_fail_closed.py`, `test_exception_sanitization.py`,
  `test_integration.py`, `test_object_authorization.py`, `test_policy_consolidation.py`, `test_sec003_regression.py`,
  `test_trace_metadata_only.py`
- `tests/tenancy/test_real_stack_hx1.py`; `tests/evaluation/test_dataset_and_runner.py`, `test_record_replay.py`
- `tests/test_package_layering.py` — слои `hermes_capabilities.messages` и модуля шаблонов SupportOps
- `docs/hermes/ver-002/i2/`

### I3 Property Maintenance (worktree `ver2-property`)

- `hermes_capabilities/property_maintenance/composer.py`, `records.py`, `capability.py`; новый модуль
  `hermes_capabilities/property_maintenance/templates.py`
- `hermes_capabilities/property_maintenance/store.py`, `tools.py` — только чтение атрибутов записи
- `tests/outcome_integrity/test_property_*.py` (существующие и новые)
- `tests/property_maintenance/**`
- `tests/outcome_integrity/scenarios.json`, `tests/outcome_integrity/test_evaluation_fake_replay.py` (оба содержат
  только Property Maintenance)
- `docs/hermes/ver-002/i3/`

### Только координатор (Клод 1)

- `hermes_capabilities/outcomes.py`, `hermes_capabilities/messages.py`, executor
- `tests/evaluation/test_multi_domain.py`, `tests/outcome_integrity/scripted.py`, все прочие общие и не названные тесты;
  миграция общих тестов (I4) — Клод 1 (D88)
- общие наборы и скрипты мутантов (`docs/hermes/ver-001/`, `docs/hermes/ver-002/foundation/`, `docs/hermes/vig-001/`)
- `evaluation/**/*.py`, `hermes_demo`, общие документы и governance records

`evaluation/datasets/`, recordings, historical reports, `test_t12_historical_evaluation_unchanged.py` и holdout не
правит никто. `hermes_core`, `hermes_tenancy`, `hermes_service` не меняются.

### Каталоги сообщений

Общий механизм (`messages.py`) — координатора. Общего каталога текстов нет: у каждого домена свой `templates.py`
со своим `Catalog`, id сообщений не переиспользуются между доменами. Нужное изменение `messages.py` или
`outcomes.py` — change request координатору, затронутая часть останавливается.

### Связи между тестами двух владельцев

`test_supportops_outcomes.py` и `test_foundation.py` (I2) импортируют `Store` из `test_property_outcomes.py` (I3):
I3 сохраняет это имя и его поведение. `test_foundation.py` проверяет и Property Maintenance: правит его только I2;
I3 свои проверки добавляет в свои файлы, а если изменение I3 ломает проверку в `test_foundation.py` или другом чужом
файле — записывает это в `docs/hermes/ver-002/i3/`, исправляет координатор при интеграции.

I2 и I3 не пересекаются по файлам.

## 12. Holdout

13 сценариев лежат вне Git; реализатору их путь и содержимое не передаются. Изоляция **процедурная, не техническая**:
файл читаем тем же пользователем ОС, а его расположение названо в `research/03-ADVERSARIAL-DATASET-DESIGN.md` §1, которая
теперь в `main`. Координатор содержимое не открывал; 2026-12-25 посчитан только SHA-256, совпавший с заявленным
(`4d0ea8a1…9ac574`). До передачи I2/I3 нужно решение владельца о хранении.
