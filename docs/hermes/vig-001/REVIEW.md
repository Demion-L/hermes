# HERMES-VIG-001 — независимый review (VIG-M03, MIS-0014)

Объект: `git diff 7de9b91 -- tests docs` (HEAD `5480279`). Ревьюер в реализации не участвовал.
`src/`, зависимости и тесты не менялись.

## Вердикт

**Принять с замечаниями.** Блокеров нет. Заявленные пункты IDEA-008 и IDEA-009 выполнены, негативные
контроли воспроизводятся и достигают целевых участков. Два замечания should-fix: в обоих случаях
формулировка гарантии в матрице шире того, что тест реально ловит. Их нужно либо усилить, либо сузить
формулировки до приёмки.

## Проверено самостоятельно

- `mutation_check.py`: 28/28 KILLED. С `-v` просмотрены `E`-строки и имена упавших тестов: каждый мутант
  падает на целевом assertion целевого теста, посторонних ошибок нет (в E4/E5 тоже падает нужный тест файла).
- `--tests-rev 6e5e366`: 1/28 (убит только I9-C2; C3, C4, T4 — `BASELINE-FAIL`, тестов не было). Совпадает с матрицами.
- Diff тестов: существующие assertions не удалены и не ослаблены; новый страж политики — надмножество старого.
- `src/`, `pyproject.toml`, `uv.lock`, `package.json`, `evals/`, `evaluation/` относительно `7de9b91` не менялись.
- 6 изменённых файлов в обратном порядке: 176 passed (зависимости от порядка не найдено).
- Изоляция runner'а: копия во временном каталоге, `pythonpath = ["src", "."]` берётся из скопированного
  `pyproject.toml`; якоря проверяются на единственность. Ложного KILLED или импорта немутированного пакета не найдено.
- Свои мутанты: 18 нарушений и 4 легитимные конструкции (см. ниже).

## Не проверено

- Полный regression с PostgreSQL (`HERMES_TEST_DATABASE_URL` не задан). Мои полные прогоны: 1712 passed, 350 skipped.
- Sweep по `tests/`, описанный в `IDEA-009.md`, заново не проводился (только точечный поиск).
- Ссылки `(*)` в `IDEA-008.md` на другие стражи (L6, S1) проверены чтением, не мутацией.
- Recordings, Governance, Handover, Evidence — вне этого review.

## Как воспроизвести свои мутанты

Каждый фрагмент добавляется в копию проекта (не в рабочее дерево): `make_copy()` из `mutation_check.py`,
затем `python -m pytest -q tests` в копии с `PYTHONPATH=<копия>/src`. «Выжил» = набор зелёный.

## Should-fix

### F1. Spy не видит чтение таблицы кейсов через публичный API стора

`CasesSpy` перехватывает только `get`, `[]`, `[]=`, `in`. `SupportStore.cases_snapshot()` читает через
`_cases.items()`, поэтому самый естественный способ прочитать кейсы при отказе не наблюдается.
Это противоречит строкам матрицы «отказ ... не читает данные» (T1–T4).

Воспроизведение: `src/hermes_capabilities/supportops/agent.py`, в `_execute_tool` перед
`return execute_tool_call(`:

```python
        if self.profile.context is not None and tool_call.name not in self.profile.context.allowed_tools:
            self.store.cases_snapshot()
```

Результат: **выжил** на полном наборе (1712 passed, 350 skipped).

То же на уровне executor (`src/hermes_core/executor.py`, после `refusal = _authorize(...)`, чтение
`cases_snapshot()` или `list(_cases.values())` при отказе или без trusted ticket): целевые файлы зелёные.
На полном наборе эти варианты падают только на постороннем страже (frozen manifest / словарь core), не на
гарантии отказа.

Ограничение «итерацию не фиксирует» в `IDEA-009.md` указано, но цена исправления мала: добавить в spy
`items`, `values`, `keys`, `__iter__`, `__len__` (с поправкой на `dict(spy) == {}` в самих assertions).

### F2. «Окно не переконфигурируется вне политики» ловится только в простых формах

Воспроизведение: в `src/hermes_capabilities/supportops/tools.py` после
`from hermes_core.tools import ToolSpec` добавить любой из фрагментов. Все три **выжили** на полном наборе.

```python
def _m(engine):
    engine.config = engine.config.model_copy(update={'standard_window_days': 90})
```
```python
def _m(engine):
    setattr(engine, 'config', type(engine.config)(**{**engine.config.model_dump(), 'grace_period_days': 20}))
```
```python
def _m(cfg):
    from supportops_agent.business.policy import RefundPolicyEngine
    Engine = RefundPolicyEngine
    return Engine(cfg)
```

Причина: имена `_POLICY_ONLY` ищутся среди идентификаторов и keyword, но не среди строковых ключей;
присваивание `.config` и псевдоним класса не проверяются. Варианты: запретить строковые константы из
`_POLICY_ONLY` и запись в `.config`, либо сузить строку матрицы до «прямой импорт/конструирование».

## Note

- **N1. Ложные срабатывания стража политики** (набор красный на легитимном коде; тот же файл и место):
  `HTTP_TIMEOUT_SECONDS = 30.0`; `_MAX_CARRIER_LEN = 45`;
  `def _m(d): return 'day' if d.days_since_delivery <= 1 else 'days'`. Целые 30/45 запрещались и раньше,
  но теперь запрет действует и на capability, и на float.
- **N2. Обходы литералов и правила окна** (все выжили): `'Возврат в течение 40 календарных дней.'`
  (regex знает только `calendar`); `timedelta(weeks=6)`; `n = d.days_since_delivery; return n <= limit`
  (последний описан в ограничениях, русский «календарных» — нет).
- **N3. Обходы стража слоёв** (выжили): `importlib.import_module(name='hermes_capabilities.supportops.agent')`;
  `from importlib import import_module as im; im('...agent')`. Первый дёшево закрыть чтением keyword `name`.
  Обратная сторона: импорт под `if TYPE_CHECKING:` из `executor.py` отклоняется.
- **N4. Независимость полномочий проверена только для одиночных intent.** Выжили на полном наборе:
  отзыв grant при `len(intents) > 1` и выдача grant при `complaint` + `exception_requested` + два intent
  (подмена `context` в `SupportAgent._execute_tool`). Матрица честно говорит «intent», но многозначная
  классификация не покрыта.
- **N5.** `mutation_check.py` ищет `expect` во всём выводе, а не в секции конкретного теста; для мутантов с
  целым файлом (E4, E5) это теоретически допускает чужое совпадение. Сейчас такого нет.
- **N6.** В `test_exception_eligible_is_not_execution` осталась вакуумная строка про
  `mock_data.seed_orders()` (свежая копия); рядом уже есть содержательная проверка, вреда нет.
- **N7.** На каждую гарантию приходится один мутант; `28/28` подтверждает достижимость стража, а не полноту.

## Повторная проверка (`b0230d6`, diff `HEAD~1`)

**Итоговый вердикт: принять.** Блокеров и открытых should-fix нет; остаются note.

Проверено самостоятельно:

- `mutation_check.py`: 36/36 KILLED. Для 8 мутантов `R-*` просмотрен вывод `-v`: каждый падает на целевом
  assertion целевого теста, посторонних ошибок нет.
- Свои мутанты теперь убиты: чтение `cases_snapshot()` / итерация при отказе (F1, на уровне agent и
  executor), `model_copy` / `setattr` / псевдоним движка (F2), «40 календарных дней» (N2),
  `import_module(name=...)` (N3), оба мутанта многозначных intents (N4).
- Diff тестов только добавляет проверки; существующие не удалены и не ослаблены. `dict(spy) == {}` остаётся
  содержательным при переопределённых `keys`/`__iter__` (непустой spy даёт непустой dict). `src/`,
  зависимости, `evals/`, `evaluation/` не менялись.
- Полный набор с PostgreSQL (`HERMES_REQUIRE_PG=1`): **2063 passed**, 3 warnings.

Оставшиеся note (не блокируют):

- **N8 (новое ложное срабатывание).** Любое присваивание атрибута `.config`, включая обычное
  `self.config = config` в новом классе домена или capability, делает страж политики красным
  (`assignment to .config`). Сейчас такого кода нет; в оговорке про ложные срабатывания в `IDEA-008.md`
  этот случай не назван.
- **N9.** Выживают `object.__setattr__(engine, 'config', other)` и чтение `store._cases.copy()` при отказе
  (приватный обход; публичный API стора наблюдается).
- N1, остаток N2/N3 и N5–N7 в силе; формулировка матрицы F2 сужена соответственно.

Не проверялось: `--tests-rev` для мутантов `R-*`, sweep по `tests/`, Governance, Handover, Evidence.
