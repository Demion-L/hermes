# HANDOFF — общий Outcome Contract (VERITAS II, I1)

**Дата:** 2026-12-25. **Story:** HERMES-VER-001 (не финализирована). **Решения:** `DEC-2026-0008` (D63–D69).
**Код основы:** коммит `11e94fe`. **Статус:** Contract Integration Gate. I2 и I3 не начинать без отдельного разрешения.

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
- «Существует» и «создано в этом run» различаются (`existed`, `ActionReport.existing`).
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

## 10. Acceptance criteria для I2 и I3

Общие: ответ не зависит от `llm_text`; каждое предложение — из каталога; прежние guard'ы проходят без ослабления;
`hermes_core`, `hermes_tenancy`, recordings, datasets, historical reports не меняются (хеши T12 те же — если меняются,
остановиться и сообщить); каждое изменение прежнего теста перечислено с причиной; у каждого нового инварианта есть
отрицательный контроль с его идентификатором.

- **I2:** эвристика удалена; факты read-инструментов проходят через reader'ы; refund-отрицания только в области знания.
- **I3:** запись называется с типом и срочностью; расхождение с triage видно; X3 исправлен; D67 соблюдён.

После I2/I3: независимое review итоговой ревизии, затем holdout — один раз и не автором реализации.

## 11. Что разрешено менять доменным исполнителям

| I2 SupportOps | I3 Property Maintenance |
|---|---|
| `hermes_capabilities/supportops/capability.py`, новый модуль шаблонов там же | `property_maintenance/composer.py`, `records.py`, `capability.py`, новый модуль шаблонов |
| `supportops/agent.py`, `factory.py` — только wiring composer'а | `property_maintenance/store.py`, `tools.py` — только чтение атрибутов записи |
| `supportops_agent/business/refund_response.py` | — |
| `tests/outcome_integrity/test_supportops_*`, новые тесты | `tests/outcome_integrity/test_property_*`, новые тесты |
| `tests/test_package_layering.py` — только добавить `hermes_capabilities.messages` в нижний слой | — |

I2 и I3 не пересекаются по файлам. Всё прочее — через координатора. Development set:
`research/dataset/outcome_integrity_v2_dev.json`.

## 12. Holdout

13 сценариев лежат вне Git; реализатору их путь и содержимое не передаются. Изоляция **процедурная, не техническая**:
файл читаем тем же пользователем ОС, а его расположение названо в `research/03-ADVERSARIAL-DATASET-DESIGN.md` §1, которая
теперь в `main`. Координатор содержимое не открывал; 2026-12-25 посчитан только SHA-256, совпавший с заявленным
(`4d0ea8a1…9ac574`). До передачи I2/I3 нужно решение владельца о хранении.
