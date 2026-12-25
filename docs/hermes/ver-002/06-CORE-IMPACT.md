# 06 — Влияние на Core Contract (WP-06)

**Рекомендованный вариант A: `hermes_core` не меняется, нового тега нет, манифест T11 не трогается.**

Ниже — спецификация варианта B на случай, если владелец выберет его или позже сработает условие из 02. Не реализуется.

## API diff (v1.2 → v1.3)

`contracts.py`:
```python
EXECUTIONS_KEY = "core.executions"

@dataclass(frozen=True)
class ExecutionRecord:
    sequence: int
    tool: str                                   # только имя из реестра профиля
    disposition: Literal["returned", "invalid_arguments", "execution_failed",
                         "authorization_denied", "approval_required"]
    reason_code: str | None
    output: Mapping[str, object] | None         # копия; только при "returned"
```
`disposition` повторяет `ToolResult.error_type`; нового словаря нет. Ядро не толкует `output` и не говорит «completed».
`executor.py` не меняется.

`runtime.py`:
```python
# было
answer, extra = composer.compose(dict(self.outcomes), llm_text)
# станет
answer, extra = composer.compose({**self.outcomes, EXECUTIONS_KEY: tuple(self._executions)}, llm_text)
```
плюс сброс списка в `run()` и добавление записи в `execute_function_calls`, только для потока-владельца.

`registry.py`: pre-step с именем `EXECUTIONS_KEY` → `RegistryError`.

`FinalComposer.compose(outcomes, llm_text)` — сигнатура до и после одна и та же.

## Совместимость, версии, миграция

Composer, не читающий ключ, не меняется. Единственное наблюдаемое отличие — новый ключ в `outcomes`. Миграции данных нет.
Тег `hermes-core-contracts-v1.3`; новые пины в `APPROVED_AFTER_V1_1` (`contracts.py`, `runtime.py`, `registry.py`) — как
отдельное решение владельца. Слова из запретного списка T11 (в том числе «order») в ядре недопустимы и в комментариях.

## Conformance tests

Запись на каждый вызов, включая отказанные; порядок; handler не вызван при отказе и disposition это отражает; записи не
переживают run; чужой поток не добавляет; degrade даёт пустой набор; `output` — копия и не меняется capability;
зарезервированное имя отклоняется; аргументы модели в записи отсутствуют; поведение без composer не меняется.

## Что B не решает

Run, упавший после эффекта, по-прежнему не имеет ответа.
