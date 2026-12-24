# Авторизация и доверие

## Кому доверяем

| Источник | Доверие | Что из этого следует |
|---|---|---|
| API-ключ (после проверки) | доверенный | единственный источник `tenant_id` и scopes |
| `customer_id` от backend tenant | заявленный | не доказывает личность пользователя ([ADR-005](../adr/ADR-005-tenant-asserted-customer-identity.md)) |
| Текст обращения, `payload` | недоверенный | не может задать tenant, клиента или права |
| Вывод модели, включая tool calls | недоверенный | проходит валидацию и Gate; доверенные параметры подставляются поверх |
| Результаты инструментов | уходят в модель как данные | защита от инъекций через них опирается на то, что права не зависят от текста |
| Код capability и приложения | доверенный | изоляции от злонамеренного кода нет |

## Цепочка

`API key → TenantContext → строка run (tenant, неизменяем) → конфигурация этого tenant → TrustedContext {tenant_id + доменные id} → обработчики на хранилище этого tenant → запись по fence` ([ADR-001](../adr/ADR-001-tenancy-contracts.md) §2).

## Уровни проверок

1. **HTTP:** аутентификация `Authorization: Bearer` → scope (`tickets:write` / `tickets:read`). Ответ 401 одинаков для всех причин; чужой и несуществующий тикет — одинаковый 404. Ключи хранятся как HMAC-SHA256 с версионированным pepper ([security/](../../src/hermes_service/security/), [tests/service/security](../../tests/service/security/)).
2. **Инструмент (Gate):** `AllowListPolicy`: не в `allowed_tools` → `DENY`; `requires_approval` → `APPROVAL_REQUIRED`; иначе `ALLOW`. Отсутствие контекста или политики, исключение политики, неверный результат → `DENY` ([authorization.py](../../src/hermes_core/authorization.py), [ADR-003](../adr/ADR-003-deny-by-default-authorization-gate.md), [test_authorization.py](../../tests/test_authorization.py)). Решение принимается только по `ToolSpec` и `ExecutionContext`.
3. **Объект:** проверка владения внутри обработчика ([ADR-002](../adr/ADR-002-application-owned-identity-and-object-authorization.md)).
4. **Tenant:** ключ `tenant_id` строит только composer; runtime отказывает при несовпадении tenant до изменения состояния; хранилище проверяет его повторно ([test_trusted_tenant_context.py](../../tests/tenancy/test_trusted_tenant_context.py)).

**Бизнес-политика — не авторизация.** `PolicyDecision` refund-политики говорит, положен ли возврат; он не разрешает действие и не заменяет Gate.

## Конфиденциальность диагностики

Тексты исключений не попадают в модель, trace, логи исполнения и ответы API: используются коды из закрытых наборов ([test_exception_sanitization.py](../../tests/test_exception_sanitization.py)). Ошибки валидации HTTP не отражают присланные значения.

Ограничения — [guarantees-and-limitations](guarantees-and-limitations.md). Security contract сервиса — [api-004-security-contract](../security/api-004-security-contract.md).
