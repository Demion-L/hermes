# VERITAS II · 09 — Remediation основы по независимому ревью

**Дата:** 2026-12-25. **Story:** HERMES-VER-001 (не финализирована). **Mission:** MIS-0022.
**Решения:** `DEC-2026-0009` (D70–D75), `DEC-2026-0010` (D76–D84). **Вход:** `research/08-…` (не изменялся).
**Статус:** Targeted Independent Review Gate. I2 и I3 не начаты.

## 1. A-1

**Дефект.** Handler записал кейс и бросил исключение, повтор вернул `already_exists`; ответ говорил «no new case was
created», хотя кейс создан этим run.

**Причина.** `ActionReport.existing` означал «нет подтверждённой попытки, создавшей ссылку», а читался как «существовала
до run». Отсутствие подтверждения принималось за доказательство.

**Исправление** (`d213eaf`). `existing` пуст, пока по операции есть неразрешённая попытка (`unknown` или ненаблюдённый
вызов). Тогда о записи утверждается только существование. Рядом с такой попыткой подтверждённая запись называется и при
показанном тексте модели. Сигнатуры не менялись (D78).

**Проверки.** `tests/outcome_integrity/test_a1_matrix.py`; на неисправленном коде 7 из 17 падали. Мутанты F20 (A-1,
`INV-NO-FALSE-DENIAL`), F21, F22.

| Сценарий | Store | Что утверждает ответ | Запрещено |
|---|---|---|---|
| первое создание | 1 кейс | подтверждённый текст модели | «уже было», «не удалось» |
| повтор в том же run | 1 | то же | «уже было» |
| повтор в другом run; кейс до run | 1 | «was already on record…; no new case was created» | заявление о создании |
| запись, исключение | 1 | только «не удалось подтвердить» | отрицание эффекта |
| запись, исключение, повтор (пустой, скрытый, показанный текст) | 1 | кейс записан + результат попытки не подтверждён | «no new case», «already on record», «failed» |
| незнакомый ответ handler'а (и с повтором) | 1 | unknown; после повтора — ещё и существование | отрицание эффекта |
| время создания недоказуемо; ненаблюдённый вызов | 1 | только существование | «до run» |
| записи нет | 0 | ничего не подтверждено | ссылка на запись |
| другой tenant; другой ticket | 1 чужой | чужой кейс не назван | чужая ссылка |

Повторяющийся `ticket_id` у разных клиентов (B-1) матрица не покрывает: это I2.

## 2. Семь выживших мутантов

| Мутант ревью | Кому | Состояние |
|---|---|---|
| N02, N03 (store-reader отказывает чужому tenant) | основа | убиты: F24, F23 |
| N11 (закрытый журнал не принимает записей) | основа | убит: F25 |
| N09, N10 (grant чтения SupportOps) | I2 | acceptance criteria, ещё выживают |
| N01, N06 (отбор записей PM) | I3 | acceptance criteria, ещё выживают |

Название F02 приведено к тому, что он мутирует (B-8).

## 3. Контроли первой VERITAS

12 applicable, 6 replaced, 0 obsolete: `docs/hermes/ver-001/MUTATION-CONTROLS.md`. EVD-0040 сохранён.

## 4. Ошибки первой версии I1, найденные прежними guards

Сообщение после I1 называло три. В сохранившемся выводе прогонов их пять: три названные, порядок pre-step'ов и чтение
policy. Промежуточный код не коммитился, поэтому **воспроизведения из Git нет и Evidence этих падений нет**. Источник —
вывод pytest в локальной истории сессии реализации (вне репозитория): прогоны `11 failed, 2235 passed` и
`7 failed, 2241 passed`, затем `2248 passed`.

| # | Нарушенный инвариант | Где | Проверка, обнаружившая | Исправление (в `11e94fe`) |
|---|---|---|---|---|
| 1 | Без права на инструмент и при отказе данные кейсов не читаются | store читался при открытии журнала (`outcomes.py`, `RunJournal`) | `tests/test_trusted_ticket_binding.py`: `test_agent_authorization_refusal_accesses_no_case_data`, `test_f7_t1_…` | ленивое `RunJournal._load`; grant `SupportAgent._readable_store` (`supportops/agent.py`) |
| 2 | Security-контроли обнаруживают отключённый tenant guard и проигнорированный approval | обёртка `OutcomeRecorder.observe` отказывала handler'у вне run | `tests/security_eval/test_sec004_*`: `MT-04`, `AC-04` | обёртка только наблюдает |
| 3 | Capability не знает о tenant | `property_maintenance/capability.py` | `tests/tenancy/test_trusted_tenant_context.py::test_trusted_context_construction_sites_are_known_and_tenant_free` | чтение перенесено в `property_maintenance/records.py` |
| 4 | Порядок pre-step'ов | `support_capability`, `build_capability` | `tests/test_capability_factories.py::test_support_refund_evaluation_setting_toggles_the_step`, `tests/test_supportops_conformance_g1_g8.py` | прежний порядок, шаг журнала добавлен без перестановки |
| 5 | Ошибка policy не меняет fail-closed поведение и не выносит секреты | `_readable_store` вызывал `policy.authorize` | `tests/test_authorization.py`, `test_sec003_regression.py`, `test_trace_metadata_only.py` (7 тестов) | policy не вызывается, используется только allow-list |

В первом из этих прогонов упали также `HX1` T5 и T8; сохранившийся вывод не показывает, к какой причине они относятся.

## 5. Не изменялось

`hermes_core`, `hermes_tenancy`, datasets, recordings, holdout, прежние Evidence.

## 6. Что проверить в точечном ревью

1. A-1: правило `existing` и утверждения при `unknown`.
2. Достаточность контролей F20–F25.
3. Эквивалентность замен V03, V05, V11, V13, V14, V16; сообщения, добавленные в прежние тесты.

Известное поведение вне A-1: в SupportOps до I2 показанный текст модели может сам отрицать эффект (TD-006).

## 7. Проверки (на `0e279aa`)

PostgreSQL 17, отдельный кластер, scram, 127.0.0.1:55439, `HERMES_REQUIRE_PG=1`.

| Проверка | Результат | Evidence |
|---|---|---|
| полный suite | 2269 passed | EVD-0041 |
| outcome_integrity и T12 | 212 passed | EVD-0042 |
| authorization, trusted binding, tenancy, security_eval | 252 passed | EVD-0043 |
| контроли основы | 25/25 | EVD-0044 |
| контроли VIGILIA | 36/36 | EVD-0045 |
| контроли первой VERITAS | 18/18 | EVD-0046 |
| fake/replay SupportOps и PM | отчёты равны закреплённым в T12 | EVD-0047–0050 |

EVD-0042–0050 записаны при `dirty: true`: в дереве лежали только новые файлы Evidence.

## 8. Дополнение 2026-12-26 (после точечной приёмки, `research/10-…` §6)

Текст выше не менялся. Уточнения к §7:

- Фраза «EVD-0042–0050 записаны при `dirty: true`» неверна: во всех этих записях `dirty: false`, `gitHead` —
  `0e279aa`.
- На коммите `1a4b606` после §7 записаны EVD-0051–0058 (`dirty: false`): полный набор pytest (0051), три набора
  мутантов (0052–0054), fake/replay SupportOps и PM (0055–0058). Приёмка добавила EVD-0059–0064 на `d950560`.
- Записи Evidence содержат команду, ревизию, флаг `dirty`, код выхода и длительность, но не вывод и не переменные
  окружения. Числа в таблице §7 («2269 passed», «25/25» и т. п.) и наличие PostgreSQL — из вывода прогонов, из
  Evidence они не проверяются.
