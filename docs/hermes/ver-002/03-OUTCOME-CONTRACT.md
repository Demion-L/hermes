# 03 — Trusted Execution Outcome (WP-03), предлагаемая спецификация

Место: `hermes_capabilities/outcomes.py` (заменяет `ActionLedger`). Ядро не меняется.

## 1. Типы

```python
class Outcome(StrEnum):            # без изменений
    NOT_PERFORMED, FAILED, UNKNOWN, COMPLETED

@dataclass(frozen=True)
class Reading:                     # что reader инструмента понял из ответа handler'а
    status: Outcome                # FAILED | UNKNOWN | COMPLETED
    fact: object | None            # frozen-dataclass домена; обязателен при COMPLETED

@dataclass(frozen=True)
class ToolOutcome:
    tool: str                      # имя из реестра профиля
    status: Outcome
    fact: object | None

class RunJournal:                  # один на run
    subject: tuple[str, ...]       # только из TrustedContext
    def of(self, tool: str) -> tuple[ToolOutcome, ...]: ...

class OutcomeRecorder:             # один на capability; данных run не хранит
    def open(self, subject) -> RunJournal                       # первый pre-step
    def observe(self, spec, reader, subject_params) -> ToolSpec
```

## 2. Правила reader'а

1. Значения `outcome`, означающие успех, и значения, означающие отказ, перечислены явно.
2. **Любое другое значение, отсутствие поля, исключение reader'а → `UNKNOWN`**, а не `FAILED` (Unknown ≠ Failed).
3. Факт строится из перечисленных полей с проверкой: enum, целое, дата, идентификатор по шаблону. Поле, повторяющее
   аргумент модели (`order_id` при «не найдено», `case.reason`), в факт не берётся.
4. Для каждого инструмента есть conformance-тест: каждый ответ, который реальный handler умеет вернуть, вызывается на
   настоящем store и классифицируется ожидаемо. Это закрывает класс дефекта `already_exists`.

## 3. Состояния

| Ситуация | Видно в A | Утверждение клиенту |
| --- | --- | --- |
| модель только предложила / не вызвала | записи нет | действие не подтверждено |
| запрещено / требуется approval / неверные аргументы | записи нет (различие — в trace) | то же |
| выполнение начато, ответа нет (исключение) | `UNKNOWN` | не могу подтвердить ни да, ни нет |
| handler отказал | `FAILED` | попытка не удалась |
| запись подтверждена (в т.ч. уже существовала) | `COMPLETED` + факт | запись есть; о назначении, уведомлении, сроках — ничего |

Не вводятся сейчас: «запрос принят внешней системой» (внешних интеграций нет; появится вместе с первой как отдельный
статус, который **не** является `COMPLETED`) и «бизнес-результат достигнут» (в HERMES нечем его подтверждать).

## 4. Кандидаты полей WP-03

| Кандидат | Решение |
| --- | --- |
| execution identity, run correlation | объект журнала; отдельные id без потребителя не нужны |
| capability identity | recorder, которому принадлежит журнал |
| tool identity | `ToolOutcome.tool` |
| authorization decision | не в A: handler вызывается только после `ALLOW`, отказ виден в trace |
| attempt status / business status | один `Outcome`; «попытка» = наличие записи |
| typed facts | `ToolOutcome.fact` |
| evidence provenance | неявная: писать в журнал может только обёртка handler'а |
| failure / uncertainty | `FAILED` / `UNKNOWN`, правило 2 |

## 5. Почему текст модели не может стать исходом

Единственный писатель — обёртка handler'а; она берёт subject из `trusted_params`, а статус — из возвращаемого значения.
У модели есть только аргументы вызова, и они до факта не доходят (правило 3). Это свойство поддерживаемого пути, а не
изоляция: capability — доверенный Python-код и может записать что угодно.

## 6. Capability → инструменты и факты

| Инструмент | Факт |
| --- | --- |
| `create_support_case` | `CaseFact(case_id, priority)`; успех: `created`, `already_exists`; отказ: `identity_verification_required`, `ticket_context_required` |
| `lookup_order` | `OrderFact(order_id, status, amount_cents, currency, created_at)`; `None` → не найден |
| `get_order_tracking` | `TrackingFact(order_id?, result, order_status?, carrier?, tracking_number?, shipment_status?)` |
| `lookup_customer` | `ProfileFact(found)` — персональные поля в ответ не переносятся |
| `check_refund_eligibility` | решение политики (существующие тексты) |
| `get_unit_details` | `UnitFact(unit_id, building)` |
| `list_open_work_orders` | `WorkOrdersFact(tuple[(work_order_id, category, urgency, status)])` — без `description` |
| `create_work_order`, `create_emergency_work_order` | `WorkOrderFact(work_order_id)`; отказ: `rejected`, `not_found` |
| `escalate_to_human` | `EscalationFact()`; успех: `escalated`; отказ: `not_found` |

Читающие инструменты: `None` у `lookup_*` — явный ответ «не найдено», а не `UNKNOWN`.
У успешного `lookup_order` и `lookup_customer` нет поля `outcome`: reader узнаёт успех по полному набору обязательных
полей; `identity_verification_required` — отказ; всё прочее — `UNKNOWN`.
