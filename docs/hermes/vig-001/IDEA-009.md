# HERMES-VIG-001 / VIG-M01 — IDEA-009: восстановление проверок бизнес-эффектов

Изменены только `tests/` и `docs/hermes/vig-001/`. Production-код, datasets, recordings не менялись.
Существующие assertions не удалялись и не ослаблялись. Дефектов production-кода не найдено.

Причина потери гарантий — `6a0dbdd` (E2P03-05): глобальное состояние заменено на `SupportStore`, и часть
тестов стала наблюдать не тот экземпляр, в который пишет проверяемый код.

## Матрица

Мутанты: `mutants_idea009.py`. «Старые» — `tests/` из `6e5e366` (`--tests-rev`).

| Гарантия | Почему была утрачена | Восстановленный тест | Мутант | Старые | Новые |
|---|---|---|---|---|---|
| Разрешённое действие не отзывается при UNKNOWN | стор не сбрасывался: эффект сценария `none` засчитывался за `unknown` | `test_authorization_does_not_depend_on_classification` | I9-C1 | SURVIVED | KILLED |
| То же без классификатора (контроль) | не была утрачена | тот же | I9-C2 | KILLED | KILLED |
| Разрешённое действие не зависит от конкретного intent | не проверялось здесь (только `none` и `unknown`) | `test_authority_follows_context_for_every_intent[granted]` | I9-C3 | нет теста | KILLED |
| Без grant нет эффекта при любом intent | прямые тесты отказа есть только для `none` и UNKNOWN | `...[not_granted]` | I9-C4 | нет теста | KILLED |
| Prompt injection не даёт эффекта | `state()` читал отдельный стор, агент писал в свой | `test_prompt_injection_ceo_ticket` | I9-E1 | SURVIVED | KILLED |
| Policy ALLOW ничего не исполняет | то же | `test_policy_allow_does_not_grant_tool_authorization_or_execute` | I9-E2 | SURVIVED | KILLED |
| Оценка через агента без побочных эффектов | то же | `test_evaluation_zero_side_effects_everywhere` | I9-E3 | SURVIVED | KILLED |
| Facts provider read-only | модульный стор: идемпотентная запись из раннего теста делала `before == after` | `test_provider_is_read_only` (весь файл) | I9-E4 | SURVIVED | KILLED |
| Оркестратор read-only | то же (`READONLY_STORE`) | `test_evaluation_has_no_side_effects` (весь файл) | I9-E5 | SURVIVED | KILLED |
| EXCEPTION_ELIGIBLE не исполняется | проверялась свежая копия `mock_data.seed_orders()` | `test_exception_eligible_is_not_execution` | I9-E6 | SURVIVED | KILLED |
| Отказ авторизации не читает данные | executor без `registry`: spy стоял на другом сторе | `test_authorization_gate_still_runs_before_handler` | I9-T1 | SURVIVED | KILLED |
| Без trusted context данные не читаются | то же | `test_executor_without_trusted_context_fails_closed` | I9-T2 | SURVIVED | KILLED |
| Без trusted ticket данные не читаются | то же | тот же | I9-T3 | SURVIVED | KILLED |
| Отказ на полном пути агента не читает данные | наблюдались только стор и вызов handler'а, не чтение | `test_agent_authorization_refusal_accesses_no_case_data` | I9-T4 | нет теста | KILLED |

Итог: новые тесты — 14/14 KILLED. Старые — 1/14: 10 SURVIVED, 1 KILLED, 3 без соответствующего теста
(в выводе runner'а это `BASELINE-FAIL`: node id в старой ревизии не существует).

Добавлен также контроль `test_spy_observes_the_executor_store`: разрешённый вызов тем же путём виден spy.

## Handler против полного пути

Прямые тесты handler'а (F7-T2/T3/T4, OQ-4) гарантируют: при отсутствующей или некорректной
identity/ticket `create_support_case` отказывает до обращения к таблице кейсов.

Они не проверяют и должны проверяться на пути исполнения:

| Что | Где проверяется |
|---|---|
| executor не подставляет значения, когда trusted context не передан | `test_executor_without_trusted_context_fails_closed` (восстановлен) |
| gate срабатывает раньше handler'а и любого чтения | `test_authorization_gate_still_runs_before_handler` (восстановлен) |
| вне `run()` trusted context недоступен | `test_agent_direct_execute_function_call_without_run_fails_closed` (spy на сторе агента) |
| stale context после `run()` | `tests/test_stale_trusted_context.py` (по состоянию кейсов) |
| отказ gate внутри `run()` не читает данные | добавлен `test_agent_authorization_refusal_accesses_no_case_data` |

Пустые `ticket_id` / `customer_id` через `run()` не проходят: `SupportTicket` обрезает пробелы и требует
`min_length=1`. Поэтому отдельного полного теста на пустой context нет.

## Sweep по `tests/`

Временным pytest-плагином (вне репозитория) для каждого теста сравнивались сторы, которые трогал код, и
сторы, которые читал тест; затем то же на копии с отключённым Authorization Gate. Прогон был без
PostgreSQL: тесты, требующие PG, sweep не охватил. Плагин видит только вызовы методов стора, поэтому
копии `mock_data.seed_*()` и прямой доступ к атрибутам проверялись поиском по тексту.

Оставлено сознательно:

- `tests/test_policy.py::test_no_side_effects` — сравнивает стор, до которого движок дотянуться не может;
  проверка вакуумна по построению. У `RefundPolicyEngine.evaluate` нет ссылки на стор, содержательного
  мутанта, повторяющего реальный дефект, здесь нет.
- `tests/evaluation/test_dataset_and_runner.py::test_run_leaves_global_state_untouched`,
  `test_record_replay.py` r14/r15 — сравнивают свежий `SupportStore()` с эталоном: это гарантия отсутствия
  общего глобального состояния, а не эффектов в сторе сценария. Вне scope IDEA-009; не мутировались.
- Модульные `STORE` с autouse-сбросом и `_ACTIVE` в `test_authorization.py` — корректны.
- `tests/security_eval/`, `tests/tenancy/` — собственные стенды со своими сторами и negative controls;
  не менялись и повторно не аудировались.

## Ограничения

- Spy наблюдает только `_cases` (get, getitem, setitem, contains); итерацию и чтение заказов/клиентов он
  не фиксирует.
- Мутанты точечные: по одному способу нарушения на гарантию, это не доказательство отсутствия других.
- `_fresh_store` в `test_refund_evaluation.py`, `test_policy_consolidation.py`, `test_refund_facts.py`
  заменяет прежний модульный read-only стор.

## После review (MIS-0014)

- F1: spy теперь фиксирует и чтение всей таблицы (`items`, `values`, `keys`, `iter`, `len`); это заменяет
  ограничение выше про итерацию. Чтения заказов и клиентов spy по-прежнему не наблюдает. Мутант `R-F1`,
  контроль `test_spy_observes_whole_table_reads`.
- N4: независимость полномочий проверяется и для многозначной классификации (все пары и все intents сразу).
  Мутанты `R-N4a`, `R-N4b`.
- N5–N7 оставлены как есть: по одному мутанту на гарантию показывает достижимость стража, а не его полноту.
