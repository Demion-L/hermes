# Capabilities

Capability владеет предметным поведением: инструментами, pre-steps, composer ответа и словарём trace. Права она не выдаёт: объявление инструмента ничего не разрешает, это делает `allowed_tools` профиля и Gate.

## SupportOps (`hermes_capabilities/supportops`)

Домен — в [supportops_agent](../../src/supportops_agent/); адаптация к ядру — в [hermes_capabilities/supportops](../../src/hermes_capabilities/supportops/).

| Инструмент | Доверенные значения | Заметка |
|---|---|---|
| `lookup_order`, `lookup_customer`, `get_order_tracking` | `customer_id` | чужой объект неотличим от несуществующего |
| `check_refund_eligibility` | `customer_id` | решение через `RefundPolicyEngine` |
| `create_support_case` | `customer_id`, `ticket_id` | побочный эффект; один case на тикет |

В tenant-композиции дополнительно подставляется `tenant_id`, и обработчики отказывают при несовпадении с хранилищем.

- **Pre-steps:** классификация (`degrade`) — только если передан классификатор; оценка возврата (`continue`) — только если есть evaluator.
- **Composer:** весь ответ собирается из шаблонов ([templates.py](../../src/hermes_capabilities/supportops/templates.py)) по проверенным результатам handler'ов, разрешённого чтения store и решения политики; текст модели клиенту не показывается. Сообщение о возврате выбирает [refund_response.py](../../src/supportops_agent/business/refund_response.py).
- **Политика:** окно 40 дней и ещё 5 дней для исключения, `refund-policy-v1` ([policy.py](../../src/supportops_agent/business/policy.py), [test_policy.py](../../tests/test_policy.py)). Это демонстрационная политика.

**Отличие пути воркера.** [assembly.py](../../src/hermes_demo/assembly.py) создаёт `SupportOpsCapabilityFactory()` без классификатора. Поэтому в сервисном пути шага классификации нет, оценка возврата не получает намерения и policy-first ответ о возврате не формируется; demo-профиль разрешает только `lookup_order` и `create_support_case`. Классификация и refund-цепочка работают в `SupportAgent` ([agent.py](../../src/hermes_capabilities/supportops/agent.py)) — библиотечной сборке, которую используют тесты и evaluation.

Проверки: [test_object_authorization.py](../../tests/test_object_authorization.py), [test_trusted_ticket_binding.py](../../tests/test_trusted_ticket_binding.py), [test_refund_evaluation.py](../../tests/test_refund_evaluation.py), [test_supportops_conformance_g1_g8.py](../../tests/test_supportops_conformance_g1_g8.py).

## Property Maintenance (`hermes_capabilities/property_maintenance`)

Синтетический второй домен, проверяющий, что ядро подключает новую предметную область ([валидация Phase 02](../hermes/phase02/PHASE-02-VALIDATION.md)). Это не законченный диспетчер.

| Инструмент | Поведение |
|---|---|
| `get_unit_details`, `list_open_work_orders` | чтение |
| `create_work_order` | отклоняет аварийные заявки и смету выше лимита 500 |
| `create_emergency_work_order` | `requires_approval`: **всегда блокируется**, канала подтверждения нет |
| `escalate_to_human` | запись об эскалации |

Pre-steps: привязка к помещению (`degrade`) и триаж срочности по ключевым словам ([urgency.py](../../src/hermes_capabilities/property_maintenance/urgency.py)).

Известные особенности:
- Для аварийной срочности composer добавляет фразу о том, что техник будет направлен в заданный срок, хотя аварийный наряд заблокирован и никто не направляется.
- В сервисном пути температура на улице не передаётся, поэтому правило «нет отопления в холод» недостижимо.
- Фабрика читает `customer_id` как жильца, `order_id` как помещение ([ADR-001](../adr/ADR-001-tenancy-contracts.md), L-1).

Тесты: [tests/property_maintenance](../../tests/property_maintenance/).

## Как добавить capability

1. Реализовать `Capability`: инструменты с моделями аргументов `extra="forbid"`; идентификаторы субъекта — через `trusted_params`, не аргументами модели; pre-steps, composer, `trace_vocabulary` (лучше с `_keys`), `degraded_response` при наличии `degrade`.
2. Проверять владение объектом внутри обработчиков.
3. Реализовать фабрику (`capability_id`, `trusted_keys` без `tenant_id`, `build(settings, scope)`, `prepare(ticket)`): на каждый `build` — новые объекты, только собственное хранилище из `scope`.
4. Зарегистрировать фабрику и фабрику хранилища в composition root ([assembly.py](../../src/hermes_demo/assembly.py)) и добавить профиль в `TenantConfig`. Один профиль — одна capability.
5. Не импортировать `hermes_tenancy` из capability ([test_tenancy_layering.py](../../tests/tenancy/test_tenancy_layering.py)); не менять ядро без решения владельца ([ADR-008](../adr/ADR-008-domain-neutral-core-and-frozen-contracts.md)).
6. Добавить conformance-тесты G1–G8 и адаптер с датасетом в [evaluation](evaluation.md).

Capability — доверенный код в том же процессе: sandbox отсутствует.
