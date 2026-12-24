# Evaluation

Офлайн-проверка поведения на сценариях, пакет [evaluation/](../../evaluation/).

```
python -m evaluation.runner [--dataset ...] [--output ...] [--fail-on-mismatch]
                            [--mode fake|replay|synthetic-record] [--recordings ...]
```

| Режим | Что делает |
|---|---|
| `fake` | сценарный детерминированный клиент |
| `replay` | воспроизведение записанных ответов |
| `synthetic-record` | запись через **синтетический** источник |

Реального LLM нет ни в одном режиме (live-источник отклоняется), сеть блокируется.

- **Домены:** [domains/supportops.py](../../evaluation/domains/supportops.py), [domains/property_maintenance.py](../../evaluation/domains/property_maintenance.py).
- **Датасеты:** [support_cases.json](../../evaluation/datasets/support_cases.json) (27 сценариев), [property_maintenance.json](../../evaluation/datasets/property_maintenance.json) (21 сценарий).
- **Инварианты и метрики:** [invariants.py](../../evaluation/invariants.py), [metrics.py](../../evaluation/metrics.py).
- **Тесты:** [tests/evaluation](../../tests/evaluation/), pin исторических результатов — [test_t12_historical_evaluation_unchanged.py](../../tests/test_t12_historical_evaluation_unchanged.py).

**Что это не измеряет:** качество реальной модели и путь через сервис и PostgreSQL. Атаки на изоляцию, включая интегрированный стек, — отдельный набор [tests/security_eval](../../tests/security_eval/) (SEC-004).

Отдельный `evals/` с [scripts/eval_classification.py](../../scripts/eval_classification.py) относится к классификатору и требует реальной модели.

[SUPPORTOPS-EVAL-001](../evaluation/SUPPORTOPS-EVAL-001.md) — исторический документ Epoch I; имена модулей и объёмы в нём устарели.
