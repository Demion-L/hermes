# IDEA-008 — статические стражи для перенесённого SupportOps (VIG-M02)

Базовая ревизия старых тестов: `6e5e366`. Мутанты: `mutants_idea008.py`, запуск `mutation_check.py`.
«Старый» — результат тех же node id с `--tests-rev 6e5e366`, «новый» — с восстановленными тестами.

| Гарантия | Почему потеряна | Восстановленный тест | Мутант | Старый | Новый |
|---|---|---|---|---|---|
| executor/tools не импортируют agent и верхние слои | `tools`, `runtime` убраны из слоёв (`b700b0c`, `b4d9a57`) | `test_dependencies_point_only_downwards` | 008-L1, L2, L5 | SURVIVED | KILLED |
| То же через относительный и литеральный динамический импорт | перенесённый код вне сканера | тот же | 008-L3, L4 | SURVIVED | KILLED |
| Домен не импортирует capability | в этом тесте capability не считалась слоем | тот же | 008-L6 | SURVIVED (\*) | KILLED |
| `__init__` capability не импортирует слои | вне сканера | тот же | 008-L8 | SURVIVED | KILLED |
| Новый модуль обязан иметь слой | проверялся только `supportops_agent` | `test_every_top_level_module_and_package_has_a_declared_layer` | 008-L7 | SURVIVED | KILLED |
| Нет импорта service-слоя из capability | вне сканера | `test_agent_core_does_not_import_service_layer` | 008-S1 | SURVIVED (\*) | KILLED |
| Числа окна возврата только в политике | 9 перенесённых файлов не сканировались | `test_only_policy_engine_holds_refund_day_limits` | 008-P1, P3 | SURVIVED | KILLED |
| Освобождён один файл политики | исключение по имени `policy.py` | тот же | 008-P2 | SURVIVED | KILLED |
| Правило возврата не переписано и не переконфигурировано вне политики (только перечисленные прямые формы, см. «После review») | раньше проверялись только литералы (усиление) | тот же | 008-P4, P5 | SURVIVED | KILLED |

(\*) Свойство не было без защиты во всём наборе: его ловят
`test_core_coupling_baseline.py::test_domain_layer_does_not_depend_on_the_capability_package` (L6) и
`test_architecture_boundaries_d41.py` (S1). SURVIVED здесь относится только к перечисленному node id.

Постоянные негативные контроли детекторов: `test_negative_controls_the_layer_detector`,
`test_negative_controls_the_refund_policy_detector`.

## Карта слоёв (зависимость только строго вниз)

| Ранг | Модули |
|---|---|
| 0 | `supportops_agent.models`, `hermes_capabilities.errors` |
| 1 | `supportops_agent.classification` |
| 2 | `supportops_agent.business` |
| 3 | `...supportops.authorization`, `...supportops.tools` |
| 4 | `...supportops.executor` |
| 5 | `...supportops.agent_state`, `...supportops.run_manager` |
| 6 | `...supportops.capability` |
| 7 | `...supportops.factory`, `...supportops.agent` |

`...` = `hermes_capabilities`. Корни пакетов (`__init__`) не импортируют ни один слой. `hermes_core` ниже всех и
этой картой не ранжируется. Порядок выведен из исторического
`models <- classification <- business <- tools <- runtime` и фактических импортов на 2026-12-24.
Модули одного ранга друг друга не импортируют.

## Ограничения (что статика не видит)

- Динамический импорт с вычисляемым именем, `sys.modules`, `getattr` по пакету, `exec`/`eval`.
- Внедрение объекта верхнего слоя параметром (зависимость без импорта).
- Порядок внутри `supportops_agent.business` не задан (исторически его тоже не было).
- Изоляция `property_maintenance` от `supportops` проверяется только в направлении из SupportOps.
- Константы, полученные выражением (`6*5`, `int("40")`), и срок прописью или без слова «день/day».
  Числа 30/40/45 запрещены в любом смысле (как и раньше), grace-период 5 отдельно не ищется.
- Сравнение дней через переименованную переменную (`d = x.days_since_delivery; d <= n`) и дата доставки,
  переложенная в другую переменную.
- Стражи политики сканируют `supportops_agent` и `hermes_capabilities/supportops`; `hermes_demo`, `hermes_tenancy`,
  `hermes_service`, `run_agent.py`, `evaluation` не сканируются.

## После review (MIS-0014)

Усилено по F2, N2, N3 (мутанты `R-F2*`, `R-N2`, `R-N3` в `mutants_review.py`): запись в `.config`,
`setattr(..., 'config', ...)`, псевдоним `Engine = RefundPolicyEngine`, имена полей политики строками,
русское «календарных дней», `import_module(name=...)`.

Страж статический и ловит только эти формы. Остаются обходы: сравнение через локальную переменную,
`timedelta(weeks=6)`, `from importlib import import_module as im`, прочие динамические конструкции.
Возможны ложные срабатывания (N1): `30.0`, `45` или сравнение `days_since_delivery <= 1` в легитимном коде
домена или capability сделают тест красным; тогда исключение добавляется осознанно.

Из повторной проверки (MIS-0014): N8 — любое присваивание `.config` (например, обычное `self.config = config` в
новом классе домена или capability) сделает стража красным; сейчас такого кода нет. N9 —
`object.__setattr__(engine, 'config', x)` страж не ловит, а чтение `store._cases.copy()` при отказе не видит spy.
