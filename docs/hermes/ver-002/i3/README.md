# VERITAS II · I3 — Property Maintenance Outcome Composition

**Story:** HERMES-VER-001 (не финализирована). **Mission:** MIS-0027. **Ветка:** `worktree/ver2-property` от `ddd003f`.
**Статус:** Domain Integration Gate — с I2 не объединялась.

## 1. Реализованные исправления

| Требование | Реализация |
|---|---|
| PM-01 | состояние «этот run», «уже было», «есть, когда создано — неизвестно», «неизвестно» различаются; `ActionReport.existing` не менялся |
| PM-02 (B-3) | в `build_runtime` право чтения вычисляется в момент чтения из текущего профиля runtime и только во время его run; `resolve()` без явного разрешения не читает |
| PM-03 (F8) | атрибуты наряда берутся из записи store; при аварийном triage обычный наряд назван обычным, с приоритетом и категорией записи |
| PM-04 (X3) | degraded-ответ не утверждает «ничего не создано»; «не подтверждено» не стоит рядом с известной записью; неудачная новая эскалация не отрицает прежнюю |
| PM-05 (B-5) | состояния в trace относятся только к этому run; запись из store не делает их `completed` |
| PM-06 (B-6) | после неподтверждённой попытки composer читает разрешённый store и называет найденное; дедупликации нет |
| PM-07 | пустой ответ модели не влияет; упавший run не превращается в успех (§7) |
| PM-08 | §9 |
| PM-09 | все предложения в `property_maintenance/templates.py` (EN); `PropertyComposer(locale=…)`; FI/SV добавляются локалями каталога, переводов нет |

## 2. Authoritative fact sources

| Факт | Источник |
|---|---|
| Срочность | решение pre-step `urgency_triage` |
| Юнит и здание | проверенный юнит pre-step `unit_binding`; ответ инструмента только решает, показывать ли его (id должен совпасть) |
| Создание наряда | ответ `created` от авторизованного handler'а **и** наличие записи в store; иначе `unknown` |
| Приоритет, категория, вид наряда | поля записи store, не аргументы модели |
| Эскалация | ответ handler'а этого run; для прежних — разрешённое чтение store |
| Прежние записи | store, только (resident, request) этого run |

Текст модели в ответ не входит.

## 3. Authorization behavior

Чтение прежних записей разрешено, только если в момент чтения: runtime из `build_runtime` исполняет этот run в этом
потоке; context есть; policy — ровно `AllowListPolicy`; Gate ответил бы `ALLOW` для инструмента, пишущего такие записи.
Отсутствующая, запрещающая или заменённая policy, отозванный context или allow-list: store не читается. Инструмент с
approval права чтения не даёт (то же правило, что N10 в SupportOps). Сначала всегда проверяется tenant store.

Следствия и границы:

- Прежний **аварийный** наряд в library path больше не называется: его инструмент требует approval. Если других записей
  нет, выводится «No work order is confirmed for this request.» — это утверждение о том, что известно этому ответу, а не
  об отсутствии наряда.
- `_read_grant` вызывается из closure, которая спрашивает у ядра `AgentRuntime._trusted_state()` — приватный метод
  замороженного `hermes_core`. Публичного способа узнать «этот поток внутри run этого runtime» нет.
- **Остаток B-3, открыт.** `build_capability(readable=frozenset(...))` остаётся постоянным разрешением приложения: замена
  профиля его не отзывает. Проба ревьюера `P04-property-*` строит capability именно так и по-прежнему печатает
  `earlier_order_disclosed=True`. Ни один production-путь так не делает (factory не передаёт `readable`, `build_runtime`
  передаёт функцию). Форму использует `tests/outcome_integrity/test_foundation.py::test_a_work_order_of_another_request_is_not_disclosed`
  (файл I2), поэтому I3 её не убрал. Change request — §15.
- Worker и factory path прежние записи не читают (handoff §6), без изменений.
- Открытые наряды юнита (`list_open_work_orders`) клиенту не выводятся (D67).

## 4. Ordinary / emergency work order

- «Emergency work order …» — только если urgency **записи** `emergency`.
- При аварийном triage и обычной записи: «Work order X is an ordinary work order, not an emergency work order.» плюс
  приоритет и категория записи.
- «Recorded for escalation» — запись запроса; подтверждённой эскалации в домене нет, уведомление всегда отрицается как
  неподтверждённое.
- Техник, выезд, время, устранение не утверждаются ни на одном пути. IDEA-006 не реализована и остаётся коммерческим
  блокером.

## 5. Trace integrity

`work_order_state`, `emergency_work_order_state`, `escalation_state` строятся из журнала этого run. Run без действий —
`not_performed`; неподтверждённая попытка — `unknown`, даже если запись найдена в store. Контракт trace не менялся.
Статус run (`COMPLETED`) означает завершение исполнения, не бизнес-эффект. Если в одном run одна попытка подтверждена, а
другая нет, метка — `completed` (самая информативная, `ActionReport.state`).

## 6. Repeated execution

«Запись → исключение → повтор» по-прежнему даёт **два наряда**. Ответ называет оба (если чтение разрешено), говорит, что
одна попытка не подтверждена, и просит проверить дубль. Без права чтения называется второй и сказано, что первый мог быть
записан. Два запрошенных наряда без сбоев не называются дублями.

Предотвратить эффект в I3 нельзя: обёртка только наблюдает, а дедупликация по содержимому подавила бы законный второй
наряд. **HERMES-REC-001:** operation identity, idempotency, reconciliation. Exactly-once не заявляется.

## 7. Unknown outcome и пустой ответ

- Исключение, незнакомое слово, `created` без записи в store — `unknown`.
- Найденная после этого запись называется существующей, но не «созданной сейчас» и не «прежней».
- Если runtime упал до composer (ошибка модели, `max_steps`), клиент ответа не получает, status `failed`, эффект остаётся
  в store (D68, D73; TD-009). Следующий run того же request в library path называет запись. Strict xfail:
  `test_e03_the_failed_run_itself_reports_that_an_effect_exists`.

## 8. Information preservation

Прежние полезные сведения сохранены: триаж, юнит и здание, номера нарядов, эскалация, советы безопасности. Добавлены:
прежние записи помечены как прежние, атрибуты при расхождении с triage, совет проверить дубль. Убрано: прежний аварийный
наряд в library path (§3); название здания недопустимой формы (показывается только id юнита).

## 9. Trusted field content

| Поле | Защита |
|---|---|
| urgency, category | закрытые перечисления, отдельный шаблон на значение |
| work order id | `WO-` и 4–8 цифр, запись должна существовать |
| unit id | из проверенного юнита, формат идентификатора `Reading` |
| building | свободный текст system of record: не более 4 слов и 40 символов, без знаков препинания, управляющих символов и переводов строк; выводится в кавычках |

**Контрпример, открыт:** `building = "Technician has been sent"` проходит по форме и попадает в ответ в кавычках.
Проверка формы не доказывает, что короткая фраза — название. Strict xfail:
`test_a_short_phrase_in_the_building_field_is_not_shown`. Change request — §15.

Ограничение: reader проверяет существование наряда, но не его владельца; принадлежность следует из ответа
авторизованного handler'а.

## 10. Test migration inventory

Изменён только `test_property_outcomes.py`.

| Тест | Что проверялось | Причина изменения | Что проверяется теперь | Инвариант |
|---|---|---|---|---|
| `test_unknown_outcome_after_a_write_…` | после записи и исключения не заявлено ни «сделано», ни «не сделано» | разрешённый store теперь читается (handoff §9.8) | точный ответ: запись названа существующей, попытка не подтверждена | INV-V04 |
| `test_degraded_run_claims_nothing_was_passed_on` | degraded ничего не обещает | «nothing has been created» ложно при прежней записи (X3) | точный degraded-ответ | INV-V09 |
| `test_unit_facts_come_from_the_tool_result_only` | юнит виден только после чтения | здание выводится в кавычках | то же с новым форматом | не изменён |
| `test_a_rebuilt_capability_states_what_the_store_holds` | прежняя эскалация читается из store | прежняя запись отличается от записи этого run | «already recorded» | не изменён |
| `test_outcomes_do_not_cross_residents_…` | исход не переносится между жильцами | подстрока перестала ловить V08 (чтение store маскировало мутант) | точный ответ первого run | INV-V08, усилен |

Новые: `test_property_composition.py`, `test_property_dev_scenarios.py` (16 PM-сценариев development set; датасет не
менялся).

## 11. Negative controls

`mutation_check.py`: 28/28, свидетели — `WITNESSES.md`. N01 и N06 — дословно по определению ревьюера.

- **N01** (эскалация своего request): `test_an_escalation_of_another_request_is_not_disclosed`,
  `INV-ESCALATION-OWN-REQUEST`: в ответе REQ-2 появляется «already recorded for escalation».
- **N06** (только операции из grant): `test_an_emergency_record_is_hidden_without_the_emergency_grant`,
  `INV-GRANTED-OPERATIONS-ONLY`: возвращён `create_emergency_work_order WO-0001`.

`shared_controls.py`: 73/73 применимых убиты. Неприменимы после I3 (якорь переехал), общие наборы не менялись:

| Неприменим | Эквивалент I3 |
|---|---|
| V01, V04, V06, V07, V09 | E-V01, E-V04, E-V06, E-V07, E-V09 |
| V02 | I3-model-text-as-fact |

## 12. Evaluation compatibility

Datasets, recordings и pin'ы T12 не менялись. PM fake `e52b0d4b…` и replay `ec9402d9…` равны pin'ам. `scenarios.json` и
`test_evaluation_fake_replay.py` не менялись и проходят. Расхождений нет, новый baseline не нужен.

## 13–14. Git и MONOLITH

- Проверенная ревизия кода: `0f507e7` (`a09ed5d` — реализация, `0f507e7` — контроли). Следующий коммит добавляет только
  этот отчёт и Evidence, поэтому `handover check` может пометить записи устаревшими: `src/` и `tests/` те же.
- Merge и push не выполнялись. HERMES-VER-001 не финализирована.
- Mission MIS-0027, checkpoint `MIS-0027-CKPT-0001`.

## 15. Integration requirements

Пересечение с I2 по файлам `src/`, `tests/`, `docs/hermes/`: **нет**. Пересекаются governance-файлы:

- **Номера Evidence.** Обе ветки от `ddd003f` выдали `EVD-0065+`: при слиянии файлы конфликтуют. Перенумеровать
  I3 (или I2) средствами координатора; содержимое не менять.
- `.monolith/memory/working/active.md`: изменён I2; I3 его не менял.

Порядок: (1) слить I2; (2) слить I3; (3) разрешить номера Evidence; (4) полный набор с PostgreSQL; (5) контроли обоих
доменов и общие наборы.

Для координатора:

1. Общие наборы мутантов: заменить якоря V01, V02, V04, V06, V07, V09 эквивалентами §11.
2. `test_foundation.py` (после слияния I2): перевести `test_a_work_order_of_another_request_is_not_disclosed` на
   `build_runtime`, затем убрать статическую форму `readable` в `capability.py` (закрывает остаток B-3).
3. Building: реестр зданий как закрытый набор или поле типа «проверенное название» (изменение модели данных или
   `outcomes.py`).
4. ADR-014 (`proposed`): редакция 2 для PM реализована; дописать live read grant, чтение store после `unknown`,
   проверку подтверждения по записи, правило approval-инструментов. Матрица состояний редакции 1 устарела.
5. `docs/architecture/{capabilities,guarantees-and-limitations}.md`: правки I2 и факты этого отчёта.
6. `test_security_concurrency.py::test_interleaved_requests_never_cross_tenants_or_scopes` нестабилен уже на `ddd003f`
   (503 вместо 403, 4 из 20 запусков на baseline при load average около 12). I3 его не менял.
7. `test_sec004_…[disabled_tenant_not_refused]` нестабилен (см. ниже).

### Проверки (Evidence, чистое дерево, `0f507e7`)

| Evidence | Команда | Результат |
|---|---|---|
| EVD-0065 | весь набор без PostgreSQL | 1995 passed, 351 skipped, 2 xfailed |
| EVD-0066 | `i3/mutation_check.py` | 28/28 killed |
| EVD-0067 | `i3/shared_controls.py` | 73/73 применимых |
| EVD-0068 | `i3/evaluation_check.sh` | PM fake и replay, pin'ы T12, outcome scenarios |
| EVD-0069 | весь набор с PostgreSQL 17 (scram, свой временный кластер, 127.0.0.1:55443) | 2346 passed, 2 xfailed |

Evidence хранит команду и код возврата, не вывод; числа записаны из вывода тех же запусков. Общие PG-тесты изменений
под I3 не требуют.

**Нестабильный тест, увиденный вне Evidence.** Первый прогон с PostgreSQL: 2345 passed, 1 failed —
`test_sec004_integrated_controls_g2.py::test_defect_is_reached_and_detected[disabled_tenant_not_refused]`. Отдельно: по
1 падению из 30 и на I3, и на `ddd003f`, с одной и той же assertion. EVD-0069 — следующий полный прогон.

## 16. Remaining risks

1. TD-009: эффект есть, run упал — клиенту не сообщается.
2. Дубли после частичного сбоя (HERMES-REC-001).
3. Остаток B-3 (статический `readable`) и контрпример building.
4. Зависимость от приватного `_trusted_state`.
5. Прежний аварийный наряд не читается без approval-канала.
6. Параллельные run одного request могут называть записи друг друга как прежние.
7. Подряд идущий request с тем же id для другого юнита того же жильца назовёт прежний наряд «for your unit».
8. PM library без `journal_scope`: после упавшего run в context остаётся одна привязка до следующего.
9. IDEA-006: опасности распознаются по ограниченному списку фраз.
10. FI/SV не переведены (FI обязателен до коммерческого запуска, D65).

## 17. Integration readiness

**Готово к интеграции** на Domain Integration Gate при условиях §15: перенумерация Evidence и обновление общих наборов
мутантов координатором. Решения владельца ждут остаток B-3 (§3) и контрпример building (§9): принять как ограничения
или поручить change request. До решения B-3 закрыт только для `build_runtime` и `resolve`.
