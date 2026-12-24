# Запуск и тесты

Python ≥ 3.11, зависимости зафиксированы в `uv.lock`.

## Тесты

```bash
uv run --frozen python -m pytest tests -q -m "not postgres"     # без PostgreSQL и сети
```

Полный набор требует PostgreSQL ≥ 16. DSN передаётся только через `HERMES_TEST_DATABASE_URL`;
`HERMES_REQUIRE_PG=1` превращает отсутствие БД из skip в failure:

```bash
HERMES_REQUIRE_PG=1 uv run --frozen python -m pytest tests -q
```

Временный кластер без системных прав (путь к бинарникам зависит от системы):

```bash
PGDIR=$(mktemp -d)
initdb -D "$PGDIR/data" -U hermes --auth=trust
pg_ctl -D "$PGDIR/data" -o "-k $PGDIR -h ''" -l "$PGDIR/log" -w start
export HERMES_DATABASE_URL="host=$PGDIR user=hermes dbname=postgres"
# после работы: pg_ctl -D "$PGDIR/data" -w stop
```

Для полного набора тестов тот же DSN задаётся в `HERMES_TEST_DATABASE_URL`.

## Демонстрация исполнения (Demo Mode)

Нужен `HERMES_DATABASE_URL` (пустая БД; значение не коммитить).

```bash
uv run --frozen python -m hermes_service.db migrate
uv run --frozen python -m hermes_demo seed
uv run --frozen python -m hermes_demo submit demo-a "Where is order_001? It arrived damaged" --order order_001
uv run --frozen python -m hermes_demo.worker --drain
uv run --frozen python -m hermes_demo show demo-a <ticket_id>
```

`submit` и `show` работают с БД напрямую, минуя HTTP-аутентификацию. Режимы воркера, остановка и поведение при
сбоях — в [OPERATIONS-C2](../hermes/phase03/OPERATIONS-C2-EXECUTION-BRIDGE.md).

## HTTP-сервис

```bash
uv run --frozen python -m uvicorn --factory hermes_service.app:create_app
```

Так поднимаются только `/healthz` и `/readyz`. Маршруты `/v1` подключаются, лишь когда вызывающий код передаёт
репозиторий учётных данных, pepper и роутер тикетов; готовой сборки и выдачи API-ключей в репозитории нет.

Настройки аутентификации читаются из `HERMES_PEPPER` (не короче 32 байт), `HERMES_PEPPER_ID` и
`HERMES_PREVIOUS_PEPPERS` ([config.py](../../src/hermes_service/config.py)). Значения не коммитить.

## Прочие точки входа

- `python -m evaluation.runner` — офлайн-оценка сценариев без сети и LLM ([evaluation](../architecture/evaluation.md)).
- `python run_agent.py` — пример библиотечного `SupportAgent` с **реальной моделью OpenAI**: нужен ключ, вызовы
  платные и уходят во внешний сервис. Только синтетические данные.
