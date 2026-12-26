# VERITAS II · 15 — Compositional Integrity (BL-3)

**Дата:** 2026-12-26. **Роль:** Integration Coordinator («Клод 1»). **Mission:** MIS-0032.
**Основание:** `research/14-INDEPENDENT-RE-ACCEPTANCE.md` (REJECTED), решения D117–D124 (`DEC-2026-0014`).
Это отчёт реализатора, не приёмка. HERMES-VER-001 не принята и не финализирована, ADR-014 `proposed`, push не выполнялся.

## 1. Причина

Формулировки «не найдено» и «не получено» в единственном числе («the order number that was checked», «the order
information») выбирались каждым источником только по своим результатам: `_read_messages` — по read-tools,
`_eligibility_messages` — по eligibility-tool, policy-step не выбирал ничего. Заказ, названный другим источником, не
учитывался, и отрицание читалось как относящееся к нему. Внутри одного источника вариант «at least one» уже выбирался.

Тот же дефект имел `order.unavailable` (неудавшееся чтение рядом с названным заказом). Независимый отчёт его не
называл; его нашла эта проверка композиции.

## 2. Воспроизведение до исправления

Production-код не менялся. `compositional/probes_before.out` (`reaccept_probes.py`, 27 из 35 held): все шесть
конфигураций отчёта 14 — library, service, tracking, `Order_008`, policy с заказом из ticket, policy с заказом от
классификатора — и два обратных порядка. `compositional/matrix_before.out`: новая матрица, 32 падения, 6 проходов.
Часть падений `NEGATIVE-KEPT` там означает лишь отсутствие новых предложений; сам дефект показывает `CROSS-SOURCE`.

## 3. Исправление

Только `capability.py` и `templates.py` в `src/hermes_capabilities/supportops/`.

- Вариант отрицания выбирается **один раз, по всему ответу** (`_compositional`): если хоть одна строка называет заказ
  (policy-step, eligibility, lookup, tracking), то `order.not_found`, `refund.order_not_found` и `order.unavailable`
  заменяются на `*_some`. Выбор внутри отдельных источников удалён: правило одно.
- `order.not_found_some` и `refund.order_not_found_some` переписаны: номер, который проверялся, не совпал ни с одним
  заказом; это не меняет подтверждённые сведения о названных в ответе заказах.
- Различие объектов не утверждается, идентификаторы не раскрываются, отрицательный результат не подавляется.
- Semantic engine, verifier, regex-валидатор, новый контракт не вводились. Change Request не потребовался.

## 4. Матрица комбинаций

`tests/outcome_integrity/test_compositional_integrity.py`. Проверяется весь ответ: точный набор предложений и свойства
`CROSS-SOURCE`, `NO-LINK`, `FACTS-KEPT`, `NEGATIVE-KEPT`, `NO-DISCLOSURE`. Отрицательные предложения выписаны в тесте;
подтверждённые берутся из прогона одного этого вызова (их закрепляют тесты одного источника).

| Набор | Объём |
|---|---|
| все достижимые упорядоченные пары из 3 tools × 6 состояний (A, B, missing, foreign, unknown, denied) | 294 |
| три источника, все порядки, состояния A/missing/unknown | 162 |
| несколько заказов с разными решениями и отрицаниями | 4 |
| policy-step (A, B, missing, foreign, без номера, факты недоступны; номер из ticket и от классификатора) × tools | 420 |
| foreign = missing во всех композициях; отозванные context и policy; worker-путь; 7 конфигураций BL-3 | отдельные тесты |

Order status проверяется через `lookup_order`, tracking projection — через `get_order_tracking`.

Исключено как недостижимое: один tool одновременно запрещён и отвечает (allow-list действует на tool, не на вызов);
«denied» для policy-step (это pre-step, не tool за Gate); два заказа в одном policy-step.

Не входят в матрицу: `lookup_customer` и support case — их предложения не говорят о заказе.

## 5. Ответы до и после

Минимальный контрпример (`check(order_001)`, `lookup(order_0001)`):

```
до:
Under our current refund policy, order order_001 does not meet the refund conditions.
For the order number that was checked, we could not find a matching order on your account. This says nothing about any other order number.

после:
Under our current refund policy, order order_001 does not meet the refund conditions.
At least one order number that was checked did not match an order on your account. This does not change the confirmed information about any order named in this reply.
```

Обратный порядок (`lookup(order_001)`, `check(order_0001)`), после:

```
At least one order number that was checked for a refund did not match an order on your account, and that check produced no refund decision. This does not change the confirmed information about any order named in this reply.
Order order_001 has been delivered.
Order order_001 total: 129.99 EUR.
```

Остальные конфигурации: `compositional/probes_before.out` и `probes_after.out`, раздел B. Отрицание без названного
заказа не изменилось.

## 6. Негативные контроли

`compositional/mutants.py`, свидетели — `compositional/MUTATION-WITNESSES.md`. 6/6 убиты (EVD-0098).

| Мутант | Что ломает | Свидетель |
|---|---|---|
| C01 | каждый источник решает только по своим фактам | `CROSS-SOURCE`; тесты одного источника остаются зелёными |
| C02 | вернулась прежняя формулировка | `CROSS-SOURCE` |
| C03 | отрицание названо с подтверждённым заказом | `NO-LINK` |
| C04 | отрицание скрывает подтверждённый результат | `FACTS-KEPT` |
| C05 | refund-отрицание не участвует в композиции | `CROSS-SOURCE` |
| C06 | неудавшееся чтение не участвует в композиции | `CROSS-SOURCE` |

C01 показывает, что проверяется композиция: каждое предложение по отдельности остаётся верным, падает только матрица.

## 7. Результаты на `5467ec2`

| Evidence | Команда | Результат |
|---|---|---|
| EVD-0097 | `integration/suite_pg.sh` (`HERMES_REQUIRE_PG=1`) | 2572 passed, 2 xfailed, 0 skipped |
| EVD-0098 | `compositional/mutation_check.py` | 6/6 |
| EVD-0099 | `remediation/mutation_check.py` (BL-1, BL-2, R12) | 7/7 |
| EVD-0100 | `integration/mutation_matrix.py --workers 4` | 149 = 130 killed + 19 replaced, 0 failing; 7/7 |
| EVD-0101 | `research/experiments/final_mutants.py` | R01–R12 killed |
| EVD-0102 | `i2/evaluation_check.sh` | rc=0, оба домена, fake и replay |
| EVD-0103 | `i3/evaluation_check.sh` | 21/21, 8 passed |
| EVD-0104 | `research/experiments/reaccept_probes.py` | 35/35 |

BL-1, BL-2, policy-step и security-регрессии входят в полный набор. Матрица и R01–R12 повторены, потому что изменён
`capability.py`.

`reaccept_probes.py` завершается с кодом 0 и при BROKEN: EVD-0104 фиксирует запуск, а счёт 35/35 виден только в выводе
(`compositional/probes_after.out`). Его проверки опираются на форму предложений; ответы раздела B нужно перечитать.

Вне Evidence Store, на дереве исправления до commit (`src`, `tests`, `evaluation` те же, что в `5467ec2`):

- `final_probes.py`: 53 из 58 — те же пять, что в отчёте 14.
- Holdout: 13 PASS, 1 FAIL (HE-01[extra_field]); dev: 27 PASS, 3 FAIL (E-02, E-03, M-02). Статусы каждого сценария
  совпадают с повторной приёмкой.

## 8. Frozen-контракты и совместимость

- `hermes_core`, `hermes_tenancy`, `hermes_service` против `d950560`: без изменений.
- `outcomes.py`, `messages.py`, `evaluation/`, `evals`, `pyproject.toml`, `uv.lock` против `ddd003f`: без изменений.
- Против `59605e4` изменены только `capability.py`, `templates.py` и два файла тестов. Refund policy, права,
  инструменты и Property Maintenance не менялись.
- Отпечатки: `property_maintenance.json` `5a19357a…`, `support_cases.json` `dac13361…`, dev `792aad45…`,
  recordings (конкатенация) `b136a437…`; holdout `4d0ea8a1…` до и после.
- Изменено ожидание одного существующего теста: текст `REFUND_NOT_FOUND_SOME` в `test_subject_binding.py`.
- Текст `*_some` изменился и там, где все результаты из одного источника.

## 9. Оставшиеся ограничения

1. **Два отрицания без единого названного заказа** (например `lookup` и `check` двух разных неверных номеров) по-прежнему
   дают два предложения «For the order number that was checked…». Ложного утверждения о заказе из них не следует, но
   читатель может принять их за проверку одного номера. Не менялось: условие приёмки касается названного заказа.
   Решение — за ревьюером и владельцем.
2. Два отрицания рядом с названным заказом повторяют одну и ту же оговорку.
3. «This does not change the confirmed information» верно для фактов на момент их проверки. Если заказ изменился в
   хранилище между вызовами, это не отслеживается.
4. Не менялись рядом с названным заказом: `customer.not_found` (говорит о ссылке на клиента), `refund.unavailable` и
   `refund.no_decision` (неизвестный результат, объект не называют и его не отрицают).
5. Нейтральное «not found» не говорит клиенту, какой номер проверялся.
6. Policy-step подавляет результаты eligibility-tool; идентификаторы вне поддерживаемой формы не получают решения;
   HE-01[extra_field] и испорченное хранилище — приняты D122.
7. Демо-профиль, scripted-модель, in-memory хранилища: реальная модель не проверялась. Коммерческие блокеры D116.
8. TODO из §8 отчёта 14 (форма id на пути прежних записей) не заводился и не реализовывался.

## 10. Статус Evidence

EVD-0097…0104 — OBSERVED для `5467ec2` на чистом дереве. После commit отчёта HEAD уйдёт вперёд, и MONOLITH покажет
их `POTENTIALLY_STALE`; `src` и `tests` в этих commit не меняются.

EVD-0095 сохранён как неуспешный запуск: при повторной приёмке в окружении остался `HERMES_TEST_DATABASE_URL`, три
параллельных полных набора превысили таймаут 600 с. Это не результат о продукте. EVD-0096 — успешный повтор (D123).
Evidence Store руками не редактировался (D103).

## 11. SHA для независимой приёмки

**`5467ec22ba38268c28ad8681cc2a8d5f6fde6725`** (исправление `a363730`, интеграция отчёта 14 — `79c0d23`).

Следующий шаг: Independent Re-Acceptance Gate (D124). Worktree `ver2-final-review` и `ver2-reacceptance` сохранены.
