# VERITAS II · 13 — Привязка утверждений к проверенному объекту (BL-1, BL-2)

**Дата:** 2026-12-26. **Роль:** Integration Coordinator («Клод 1»). **Mission:** MIS-0030.
**Основание:** `research/12-INDEPENDENT-FINAL-ACCEPTANCE.md` (REJECTED), решения D108–D116 (`DEC-2026-0013`).
Это отчёт реализатора, не приёмка. HERMES-VER-001 не принята и не финализирована, ADR-014 `proposed`, push не выполнялся.

## 1. SHA для повторной приёмки

| Что | SHA |
|---|---|
| Базовый `main` | `b00464345469ed2c7cf518a7117c465b675d6062` |
| Review-ветка (без изменений `src`, `tests`, `evaluation`) | `a5fa81981327f42441db31e6d8d96b1f7ca7fac8` |
| Интеграция отчёта приёмки в `main` | `bbac715` |
| Исправление | `d72d55b60b24f32b007861f0d48ee5774724ab4e` |
| **Проверенная интеграция (Evidence EVD-0085…0089)** | **`c2c80475600648223e416db60e183d097c603941`** |

Коммиты после `c2c8047` содержат только этот отчёт, Evidence, probe-скрипт и рабочую память; `src` и `tests` в них те же.

## 2. Причины

**BL-1.** Результат `check_refund_eligibility` не содержит идентификатора заказа, и reader сохранял только id
предложения. Шаблоны `refund.*` говорили «your order». Объект выбирал аргумент модели, предложение его не называло.
Тот же дефект имел policy-step: при пустом `ticket.order_id` заказ выбирает классификатор, то есть модель, а
проверенный `result.order_id` в предложение не попадал.

**BL-2.** Шаблоны «not found» не говорили, что отрицание относится к выполненной проверке.

## 3. Исправление

Только `src/hermes_capabilities/supportops/capability.py` и `templates.py`.

- Tool-путь: reader берёт заказ по аргументу вызова из бизнес-хранилища, требует владельца из trusted context и
  называет `order_id` **из записи**. Handler и его результат не менялись.
- Policy-путь: используется `result.order_id`, который evaluator задаёт только после проверки владения.
- Привязки нет (нет хранилища, чужой или несуществующий заказ, идентификатор неподходящей формы) — решение о
  возврате не произносится.
- Несколько заказов: отдельное предложение на каждый. `refund.differs` остался только для разных результатов по
  одному заказу.
- «Not found»: нейтральная формулировка без идентификатора. Аргумент модели в ответ не попадает.

## 4. Контрпримеры до и после

`remediation/repro_before.out`, `remediation/repro_after.out` (скрипт ревьюера `final_blocker_repro.py`).

| Сценарий | До | После |
|---|---|---|
| спросил `order_001`, проверен `order_008` | … your order meets the refund conditions … | … order order_008 meets the refund conditions … |
| спросил `order_008`, проверен `order_001` | … your order does not meet … | … order order_001 does not meet … |
| `lookup_order("order_0001")` при существующем `order_001` | We could not find a matching order on your account. | For the order number that was checked, we could not find a matching order on your account. This says nothing about any other order number. |
| `lookup_customer` с чужим или неверным id | We could not find a profile matching that request. | We could not find a profile for the customer reference that was checked. |

Финальный `test_subject_binding.py`, запущенный на копии дерева с `capability.py` и `templates.py` из `b004643`:
38 падений, 6 проходов (проходят контрольные проверки полномочий и совпадения foreign/missing). Worker-тест падает
по `INV-SUBJECT-ELIGIBILITY`.

## 5. Аудит привязки субъекта

| Предложения | Итог |
|---|---|
| `refund.allow/deny/exception_eligible/human_review`, tool и policy | **исправлено**, называют заказ |
| `refund.no_decision` | называет заказ, если он проверен; иначе объекта не называет |
| `refund.differs` | **исправлено**, по одному заказу |
| `order.<status>`, `order.total`, `tracking.*` | уже называли заказ |
| `order.not_found`, `refund.order_not_found`, `customer.not_found` | **исправлено**, ограничены выполненной проверкой |
| `order.not_found_some` | уже ограничено проверенными заказами, не менялось |
| `order.unavailable*`, `customer.unavailable`, `refund.unavailable*` | сообщают о неудавшемся чтении, об объекте ничего не утверждают; не менялись |
| `case.*` | субъект — trusted ticket, не выбор модели; не менялись |

## 6. Обязательные сценарии

`tests/outcome_integrity/test_subject_binding.py`: A→проверка B; поиск несуществующего B; несколько заказов;
разрешённый и чужой; foreign = missing (tool и policy); неподтверждённый идентификатор; небезопасное содержимое;
отозванное разрешение; отсутствующая policy; сохранение подтверждённых фактов; worker-путь. Отсутствие утверждения об
исполнении возврата проверяется точным равенством всего предложения. Library и evaluation-пути покрыты набором и
EVD-0088/0089.

Изменены ожидания в четырёх существующих файлах тестов (добавлен `{order}`). Одно изменение по смыслу:
`test_different_eligibility_results_are_not_both_stated` стал
`test_different_eligibility_results_are_each_stated_about_their_own_order`. Прежнее `refund.differs` для двух разных
заказов скрывало подтверждённые факты; теперь каждый результат назван при своём заказе.

## 7. Work order ID (R12)

Тест `test_a_work_order_id_of_the_wrong_shape_is_not_shown` (три значения): запись существует и принадлежит жильцу,
отказывает только проверка формы. Без проверки падает именно `INV-WORK-ORDER-ID-SHAPE`
(`remediation/MUTATION-WITNESSES.md`). Мутанты ревьюера `final_mutants.py`: R01–R12 убиты. Production-код
Property Maintenance не менялся.

**Наблюдение вне R12.** На пути прежних записей форма id не проверяется: если в хранилище лежит наряд с id
`Technician-has-been-sent`, ответ его назовёт (`remediation/work_order_earlier_probe.py`). По коду так же устроено
чтение прежних case в SupportOps (не воспроизводил). Это было и до исправления, требует испорченного хранилища
(идентификаторы генерирует оно само). Блокером не считаю; решение за владельцем и ревьюером.

## 8. Response и trace (HE-01[extra_field])

`remediation/trace_probe.py`. Ответ: case создан (в хранилище он есть). Trace: шаг инструмента —
`tool_execution_error` (результат не удалось передать модели), финальный шаг — `support_case_state: completed`.
Первое описывает исполнение, второе бизнес-результат; они не противоречат друг другу, гарантия G10 не нарушена.
Нового блокера нет. Оператор, читающий только шаг инструмента, может решить, что эффекта не было. Сценарий требует
неисправного handler.

## 9. Результаты

| Evidence | Команда | Результат на `c2c8047` |
|---|---|---|
| EVD-0085 | `integration/suite_pg.sh` (`HERMES_REQUIRE_PG=1`) | 2534 passed, 2 xfailed, 0 skipped |
| EVD-0086 | `integration/mutation_matrix.py --workers 4` | 149 = 130 killed + 19 replaced, 0 failing; 7/7 |
| EVD-0087 | `remediation/mutation_check.py` | 7/7 |
| EVD-0088 | `i2/evaluation_check.sh` | rc=0, оба датасета, fake и replay |
| EVD-0089 | `i3/evaluation_check.sh` | rc=0, 8 passed |

Не в Evidence Store (выполнено на `c2c8047`):

- Раскрытый holdout как regression: 13 PASS, 1 FAIL — HE-01[extra_field], как при приёмке. HD-01 проходит с
  исправленным самим ревьюером инжектором.
- Development dataset: 27 PASS, 3 FAIL (E-02, E-03, M-02) — статусы не изменились.
- Probes ревьюера: 53 из 58 (было 51). BL-1 проходит. Пять BROKEN: три BL-2 (см. ниже), `WO-9999` в номере
  отслеживания и формат `ORD-2026-0001` — оба известны из приёмки.

**Три BL-2 probes остаются BROKEN.** Их критерий — в ответе нет подстроки `could not find`. Формулировки под него не
подгонялись: исторический датасет требует `could not find a matching order on your account` (refund-путь) и
`could not find a profile`. Ревьюеру нужно оценить смысл, а не подстроку.

В ходе работы: первый прогон матрицы дал 1 сбой (`I10`, NOT-APPLICABLE), потому что новый шаблон повторил фразу-якорь.
Изменён новый шаблон, исторический мутант не менялся. Один из моих первоначальных контролей (имя из аргумента вместо
записи) выжил как эквивалентный: аргумент обрезается при валидации, поиск точный. Он удалён.

## 10. Совместимость и frozen

- `hermes_core`, `hermes_tenancy`, `hermes_service` против `d950560`: без изменений.
- `outcomes.py`, `messages.py`, `evaluation/`, `evals`, `pyproject.toml`, `uv.lock` против `ddd003f`: без изменений.
- Refund policy, права доступа, инструменты, `supportops_agent`, Property Maintenance против `b004643`: без изменений.
- Отпечатки: `property_maintenance.json` `5a19357a…`, `support_cases.json` `dac13361…`, dev `792aad45…`,
  recordings (конкатенация) `b136a437…`.
- Holdout: `4d0ea8a1…74` до и после, не изменён. После раскрытия он не является независимым (D113) и не доказывает
  обобщение.

## 11. Evidence

`integration/evidence-i3/` не менялся (D103, D114); записи не импортировались и не перенумеровывались, статусы прежних
записей не повышались. EVD-0080…0084 пришли с веткой ревью как есть. IDEA-041 зарегистрирована в MONOLITH; в
registry этого репозитория её нет, и в репозитории MONOLITH я это не проверял.

## 12. Оставшиеся ограничения

1. Нейтральное «not found» не говорит клиенту, его ли номер проверялся: если модель ошиблась номером, клиент этого не
   увидит. Возможное усиление (не реализовано): сравнивать с `ticket.order_id` и говорить, что проверен другой номер.
2. Ответ называет проверенный заказ, но не говорит, что запрошенный не проверялся.
3. Когда говорит policy-step, результаты tool по другим заказам не показываются (так было и раньше).
4. **Сужение:** идентификаторы вне формы `[A-Za-z]{1,8}[-_]?[0-9]{1,12}` (например `ORD-2026-0001`) раньше получали
   решение policy-step, теперь получают «could not make a final refund decision automatically».
5. Агент с собственными tools без `store` больше не произносит результат tool-оценки возврата.
6. `order.unavailable` говорит «the order information» без номера.
7. Коммерческие блокеры (D116): HERMES-REC-001, IDEA-006, нет FI. Реальная модель не проверялась.

## 13. Следующий шаг

Independent Re-Acceptance Gate (D115). Worktree `ver2-final-review` сохранён.
