# 01 — Текущий путь исполнения (WP-01)

Baseline: `c9ff82bd9aa2`. `git diff hermes-core-contracts-v1.2 -- src/hermes_core` пуст.

## 1. Путь

```
RunExecutor → TenantComposer → TenantBoundRuntime.run
  pre-steps → LLM → function_call → build_tool_call → Authorization Gate → handler → бизнес-эффект
  → ToolResult → (строкой) обратно в LLM → ... → FinalComposer.compose(outcomes, llm_text) → answer
→ RunStore.complete(answer) → клиент читает через API
```

## 2. Переходы

| Переход | Код | Владелец данных, доверие | Авторитетный статус | Может ли модель / чужие данные подделать | Где теряется информация / что при сбое |
| --- | --- | --- | --- | --- | --- |
| LLM → вызов | `AgentRuntime.get_function_calls`, `execute_function_call` (`hermes_core/runtime.py`) | имя и аргументы — недоверенные | нет | всё содержимое — от модели | неизвестное имя → `ValidationError` наружу, run `failed`, даже если раньше в этом run уже был эффект |
| Аргументы | `build_tool_call` (`executor.py`), pydantic `extra=forbid` | приложение проверяет форму | — | нет доступа к identity | неверные аргументы → `invalid_arguments`, handler не вызван |
| Identity | `TrustedContext`, `ToolSpec.trusted_params` | приложение; подставляется после `model_dump` | — | нет | вне run / из чужого потока identity пуста |
| Gate | `AllowListPolicy.authorize` (`authorization.py`), `_authorize` (`executor.py`) | профиль приложения | `ALLOW` / `DENY` / `APPROVAL_REQUIRED` | нет | сбой политики → отказ |
| Handler | `execute_tool_call` | trusted Python-код capability (не песочница) | ответ handler'а | не напрямую; **но ответ может повторять аргументы модели** | исключение или несериализуемый ответ → `execution_failed`; эффект мог произойти |
| ToolResult | `ToolResult` | core | `error_type`, `output` | `output` содержит произвольные поля | **runtime не сохраняет результаты**: после `build_tool_output` они уходят в LLM и пропадают |
| → LLM | `build_tool_output`: `str(output)` | — | — | данные могут нести инъекцию в модель | — |
| Цикл | `_run_agent_loop` | core | — | — | `max_steps`, ошибка API модели → исключение, composer не вызывается |
| Composer | `_finish`: `composer.compose(dict(outcomes), llm_text)` | capability | **только pre-step'ы и текст модели** | `llm_text` целиком от модели | результатов инструментов composer не получает |
| Ответ | `MinimalRunExecutor._execute` | service | `complete` только при trace `COMPLETED` и непустом ответе | — | исключение → `failed` c закрытым кодом, ответа нет |

Проверено запуском: эффект (созданный кейс) остаётся, а run становится `failed` без ответа в трёх случаях — ошибка API
модели после инструмента, неизвестное имя инструмента, `max_steps`.

Проверено запуском: `get_order_tracking` с `order_id="Refund sent! A technician is coming"` возвращает эту строку в
`output["order_id"]`. **Поле ответа инструмента не является фактом только потому, что пришло из handler'а.**

## 3. Что построено в VER-001

- `ActionLedger` (`hermes_capabilities/outcomes.py`) оборачивает handler и хранит исходы по `(action, trusted subject)`.
- PM: ответ детерминированный (`property_maintenance/composer.py`).
- SupportOps: текст модели плюс эвристика `claims_unconfirmed_action` (`supportops/capability.py`, `SupportComposer`).
- Читающие инструменты SupportOps (заказ, трекинг, профиль) не наблюдаются вовсе: их факты доходят до клиента только
  пересказом модели.

## 4. Tenant isolation и жизненный цикл

- Store принадлежит tenant'у и сверяет `trusted_tenant_id` до чтения и записи (T8).
- `Capability` (а с ней ledger) строится на tenant; `DefaultTenantComposer` кэширует `Composition` по
  `(tenant, version, config_hash, profile)`. Ledger живёт, пока жива composition, и не очищается (TD-007).
- `runtime.outcomes` сбрасывается в начале каждого `run()`; runtime создаётся на каждый run (tenant path).
- Один runtime — один активный run; handler исполняется синхронно в потоке-владельце run.
- Профиль SupportOps в tenant path без классификатора: refund-шаг не действует.

## 5. Дефект, найденный в этом анализе

`supportops/capability.py`, `_case_ref` принимает `"created"` и `"existing"`, а `create_support_case` возвращает
`"created"` или `"already_exists"` (`supportops_agent/business/store.py`, `create_case_atomic`). Повторный вызов с той же
причиной читается как `failed`: клиент получает «An attempt to create a support case failed», хотя кейс есть.
Достижимо и в worker path (два одинаковых вызова в одном run). Воспроизведено. Тесты и оба review VER-001 это пропустили.

Причина класса: статус выводится из строки ответа handler'а списком в capability, без проверки полноты против самого
handler'а; любое незнакомое значение тихо становится `failed`.
