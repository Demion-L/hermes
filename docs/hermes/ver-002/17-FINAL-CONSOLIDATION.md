# VERITAS II · 17 — Consolidatio Finalis

**Дата:** 2026-12-26. **Роль:** Integration Coordinator. **Mission:** MIS-0034. **Story:** HERMES-VER-001.
**Состояние:** остановка на **Formal Closure Gate**. Story не финализирована, ADR-014 `proposed`, push не выполнялся.

## 1. Решения владельца

D125–D134 записаны в `.monolith/memory/long-term/decisions.md`, `DEC-2026-0015`. Независимый вердикт
ACCEPTED WITH EXPLICIT LIMITATIONS утверждён, production implementation принята в проверенных границах.

## 2. Интеграция независимого ревью

Ветка `worktree/ver2-compositional-acceptance` (`e708ccb`) влита в `main` merge-commit'ом `ce5d7d6`: отчёт 16, probes,
мутанты и их выводы, EVD-0105…0112. Commits ревьюера не переписывались. Production-изменений в ветке не было.

## 3. Выживший мутант J1

**Воспроизведение** на `ce5d7d6` (`research/experiments/judicium3_mutants.py`): `tests/outcome_integrity` —
502 passed, 2 xfailed, то есть J1 выжил; probes ревьюера — 156 нарушений.

**Тесты:** `tests/outcome_integrity/test_named_unknown_composition.py`, 80 случаев. Production-код не менялся,
production-дефект не найден.

- оба источника: `refund.no_decision_order` (ошибка policy engine и недоступные факты) и `refund.differs`;
- рядом: отсутствующий и чужой заказ (lookup, tracking, eligibility), упавшие чтения и проверка, их сочетания, оба
  порядка, policy-step, worker-путь;
- сравнивается весь ответ клиенту; чужой и отсутствующий заказ дают одинаковый ответ.

**Witness** (`consolidation/MUTATION-WITNESSES.md`, `mutation_check.py`): N01 (J1), N02 (только `differs`), N03 (только
`no_decision_order`) убиты с `INV-NAMED-CROSS-SOURCE`, при этом 13 прежних файлов остаются зелёными. Минимальный
случай N01:

```
We could not make a final refund decision automatically for order order_001, and this assistant has not issued a refund.
For the order number that was checked, we could not find a matching order on your account. This says nothing about any other order number.
```

Тот же скрипт ревьюера после добавления тестов: J1 — 40 failed, J2 — 57 failed.

## 4. Покрытие CROSS-SOURCE

| Уровень | Что проверяется |
|---|---|
| структурированные факты | неизвестный результат с названным заказом считается названным; подтверждённый заказ сохраняется рядом с ним |
| выбранные шаблоны | каждый шаблон с `{order}` включает композицию; у каждого прочего сообщения о заказах объявлена судьба, новый шаблон без неё уронит тест |
| итоговый ответ | рядом с названным заказом предложение без номера должно быть из явного списка, а не «не из трёх запрещённых»; весь ответ сравнивается с ожидаемым |

Проверки детерминированы, LLM не используется. Они фиксируют тексты одного английского каталога и **не доказывают
корректность произвольных переформулировок**. Прежняя матрица и её контроли не менялись. Probes ревьюера и их выводы
сохранены.

## 5. Проверки

Все прогоны ниже — мои, `monolith evidence run`, ревизия `fe245c1`, чистое дерево, `OPENAI_API_KEY` снят.

| Evidence | Что | Результат |
|---|---|---|
| EVD-0113 | полный набор, изолированный PostgreSQL 17 (`suite_pg.sh`) | 2652 passed, 2 xfailed, 0 skipped |
| EVD-0114 | `tests/outcome_integrity` (матрица, BL-1, BL-2, BL-3, новые) | 582 passed, 2 xfailed |
| EVD-0115 | новые mutation controls | 3/3 |
| EVD-0116 | compositional controls | 6/6 |
| EVD-0117 | remediation controls (BL-1, BL-2) | 7/7 |
| EVD-0118 | мутанты ревьюера J1, J2 (pass = скрипт отработал; убиты оба — по выводу) | J1, J2 убиты |
| EVD-0119 | probes ревьюера | все свойства держатся |
| EVD-0120 | probes повторной приёмки | 35/35 |
| EVD-0121 | fake/replay обоих доменов | rc=0 |
| EVD-0122 | Property Maintenance, historical evaluation | 21 сценарий, 8 passed |
| EVD-0123 | идентичность production (§6) | пустой diff |
| EVD-0124 | frozen-пакеты (§7) | пустой diff |
| EVD-0125 | окружение соответствует lock | изменений нет |

2652 = 2572 ревьюера + 80 новых. Два strict xfail — E-02 и E-03.

**Не повторялись** (код не менялся): матрица 149 мутантов (EVD-0100) и R01–R12 (EVD-0101), записанные исполнителем на
`5467ec2`; ревьюер их тоже не перепроверял. `final_probes.py`, dev и holdout сценарии заново не запускались: их
результаты — из отчётов 15 и 16.

## 6. Идентичность production

`git rev-parse 92878f0:<p>` и `fe245c1:<p>` совпадают: `src` `ea5f220c…`, `pyproject.toml` `9e4a6660…`,
`uv.lock` `70648f9e…`, `evaluation` `cf4c3d79…`, `evals` `eedd00aa…`. `package.json`, `package-lock.json`,
`monolith.config.json` без изменений (EVD-0123). Прежние тестовые файлы не менялись, добавлен один.

## 7. Контракты и данные

- `hermes_core`, `hermes_tenancy` против тега `hermes-core-contracts-v1.2`: без изменений (EVD-0124). `hermes_service`
  против `d950560`: без изменений.
- SHA-256: `property_maintenance.json` `5a19357a…`, `support_cases.json` `dac13361…`, dev `792aad45…`, recordings
  (конкатенация) `b136a437…`, holdout `4d0ea8a1…` — совпадают с отчётом 16. Holdout не запускался и не менялся.

## 8. Принятые ограничения

Не исправлялись.

1. L2: единственное число при нескольких проверках без названного заказа (D129).
2. Нестандартные идентификаторы имеют ограниченную полезность.
3. Повреждённые записи — вне принятой модели доверия (D122).
4. HE-01: исторический FAIL сохранён, нарушением текущего контракта не признан.
5. Три неуспешных development-сценария.
6. Раскрытый holdout не является независимым unseen dataset (D113).
7. Реальные LLM не проверялись; хранилища in-memory.
8. REC-001 не реализован; два strict xfail.
9. IDEA-006 открыта.
10. Финской локализации нет.

Прочие пункты отчёта 16 §10 (L1, L3, L4, L5) действуют. J1 (часть L6) закрыт; вторая часть L6 — проверки фиксируют
текст, а не смысл — остаётся.

**Наблюдение, не входящее в список владельца:** «To check refund eligibility we need your order number» может стоять
рядом с названным заказом (lookup нашёл заказ, а policy-step номера не получил). Утверждение не ложно, поведение
прежнее и ожидается матрицей; это неудобство того же класса, что L4.

## 9. Коммерческие блокеры

HERMES **не объявляется коммерчески готовым**. HERMES-REC-001 (повторный эффект после сбоя, TD-009), IDEA-006,
отсутствие финской локализации (D116). Перед использованием реальной модели — отдельная проверка.

## 10. Evidence

- EVD-0105…0112 сохранены с provenance ревьюера.
- EVD-0095 (FAIL) и EVD-0096 сохранены (D123, D132); прочие failed — EVD-0020, 0022, 0040 — тоже.
- D103 в силе: Store руками не редактировался.
- Старые записи `POTENTIALLY_STALE`: это свежесть, а не результат; история не удалялась.
- Commit только записей (`323bd50`) оставил EVD-0113…0125 `VERIFIED`. Commit этого отчёта сделает их stale. Поэтому
  после него те же ключевые проверки повторяются: EVD-0126 (полный набор), 0127 (новые controls), 0128 (идентичность
  production), 0129 (governance). Их результат — в самих записях и в `monolith evidence list`; на момент написания
  отчёта они не выполнены.

## 11. ADR-014

Редакция 4 описывает реализованную архитектуру: trusted execution outcomes, Outcome Journal, authorized fact
projection, deterministic composition, semantic subject binding, compositional integrity, explicit uncertainty,
разделение execution status и business outcome, deferred reconciliation. Эвристический фильтр перенесён в историю
редакций. Статус `proposed`; принятие — решение владельца, finalization его не принимает.

## 12. Готовность к финализации

- Manifest: `consolidation/finalization/manifest.json`, proposal — `HERMES-VER-001.json`.
- Digest выдаёт `monolith finalize campaign plan --manifest docs/hermes/ver-002/consolidation/finalization/manifest.json`.
  Он строится после записей §10 и потому сообщается владельцу в итоговом сообщении, а не здесь.
- `apply` не выполнялся: нужен отдельный явный approve.
- Roadmap финализация не обновляет (`finalization.allowedDocs` не задан): строки о VER-001 в
  `context/maps/roadmap-index.md` придётся обновить после apply.

## 13. Уборка worktrees

Для каждого: чистое дерево, нет ignored-файлов кроме кэшей и `.venv`, 0 commits вне `main`, открытых файлов и чужих
активных Missions нет. Удаление без force.

| Удалено | Head |
|---|---|
| worktree + ветка `ver2-compositional-acceptance` | `e708ccb` |
| worktree + ветка `ver2-consolidation` | `3176004` |
| worktree + ветка `ver2-final-review` | `a5fa819` |
| worktree + ветка `ver2-reacceptance` | `fb0ffa8` |
| ветка `worktree/ver-outcome` | `1646790` |
| ветка `worktree/ver2-subject-binding` | `d72d55b` |

Несвязанные ветки (включая `worktree/gov-*`) не трогались.

## 14. Git

Проверенная ревизия кода и тестов — `fe245c1c9d2fe6b69ea8c19e446a2fd6249550d2`; записи Evidence — `323bd50`.
Отчёт не может содержать hash собственного commit: итоговый HEAD — в сообщении координатора. `main` опережает
`origin/main`; push запрещён (D134).

## 15. Digest

См. §12.
