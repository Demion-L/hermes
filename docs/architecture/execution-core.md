# Ядро исполнения (`hermes_core`)

Доменно-нейтрально: не импортирует остальные пакеты и не знает о tenant ([ADR-008](../adr/ADR-008-domain-neutral-core-and-frozen-contracts.md), [test_core_independence.py](../../tests/test_core_independence.py), [test_core_neutrality_t11.py](../../tests/tenancy/test_core_neutrality_t11.py)).

## Модель

| Тип | Что это | Файл |
|---|---|---|
| `ToolSpec` | неизменяемое описание инструмента: имя, модель аргументов, обработчик, `requires_approval`, `trusted_params` | [tools.py](../../src/hermes_core/tools.py) |
| `Capability` | инструменты, pre-steps, composer, словарь trace | [contracts.py](../../src/hermes_core/contracts.py) |
| `AgentProfile` → `ResolvedProfile` | что собрать и что разрешить (`allowed_tools`, модель, `max_steps`) → проверенный результат | [registry.py](../../src/hermes_core/registry.py) |
| `RunRequest`, `TrustedContext` | вход прогона: недоверенный `payload` и доверенные значения приложения | [contracts.py](../../src/hermes_core/contracts.py) |

## Сборка профиля

`CapabilityRegistry.resolve` отказывает (fail-closed) при: неизвестной или повторной capability, некорректном `ToolSpec` или модели аргументов без `extra="forbid"`, необъявленном доверенном ключе, пересечении доверенного параметра с аргументом модели, дублях имён инструментов или pre-steps, недопустимом `on_failure`, `degrade` без ответа деградации, более чем одном composer, `allowed_tools`, не предоставленных ни одной capability. Тесты: [test_core_registry.py](../../tests/hermes_core/test_core_registry.py), [test_core_profile_integrity.py](../../tests/hermes_core/test_core_profile_integrity.py).

## Прогон (`AgentRuntime.run`)

Код — [runtime.py](../../src/hermes_core/runtime.py); проверки G1–G8 — [test_core_conformance.py](../../tests/hermes_core/test_core_conformance.py).

1. Необъявленный доверенный ключ → отказ до изменения состояния.
2. Один активный прогон на экземпляр: второй получает `ConcurrentRunError`.
3. Pre-steps по порядку, до модели. `degrade` при объявленном отказе даёт фиксированный ответ (`COMPLETED`, `degraded`), модель и инструменты не вызываются. `continue` продолжает без контекста шага. Неожиданное исключение проваливает прогон.
4. Первый вызов модели получает схемы инструментов профиля; следующие идут с `previous_response_id`.
5. Для каждого вызова инструмента: валидация аргументов → Gate → подстановка доверенных значений → обработчик ([executor.py](../../src/hermes_core/executor.py)).
6. Composer формирует итоговый ответ; trace запечатывается.

Исходы инструмента:

| Ситуация | Эффект |
|---|---|
| Неверные аргументы известного инструмента | `invalid_arguments` модели, прогон продолжается |
| `DENY` / `APPROVAL_REQUIRED` | отказ модели, обработчик не вызывается, прогон продолжается |
| Исключение обработчика, не-JSON результат | фиксированный `tool_execution_error` без текста исключения |
| Неизвестное имя инструмента | прогон `FAILED` |
| Результат не словарь (например, список) | прогон `FAILED` с `validation_error` (проверено разовым запуском 2026-12-24, отдельного теста не найдено) |

### Лимит шагов

`max_steps` ограничивает итерации цикла; после последней итерации ответ модели уже не проверяется, прогон падает с «maximum number of steps». Поэтому при `max_steps = N` успешный прогон содержит не более N−1 раундов инструментов.

## Trace

Прогон хранится в памяти экземпляра (`last_run`). В нём типы шагов, тайминги, usage, коды из закрытых наборов и количества — без текстов, аргументов и результатов ([tracing.py](../../src/hermes_core/tracing.py), [ADR-004](../adr/ADR-004-metadata-only-trace.md), [test_trace_metadata_only.py](../../tests/test_trace_metadata_only.py)). Trace не сохраняется в БД.

## Контракты и версии

Теги `hermes-core-contracts-v1`, `-v1.1`, `-v1.2`; отличия — [CORE-CONTRACT-v1.2](../hermes/phase03/CORE-CONTRACT-v1.2.md).

LLM-клиент внедряется снаружи и ожидает интерфейс `client.responses.create`.
