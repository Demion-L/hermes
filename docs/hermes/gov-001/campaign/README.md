# Campaign: ретроактивная финализация Stories Phase E2-02 и E2-03

Статус: **применено 2026-12-24** (digest `d5fd67f2…`, результат — [09-FINALIZATION-REPORT.md](../09-FINALIZATION-REPORT.md)). Разделы ниже
описывают подготовку. 15 Stories: `HERMES-E2P02-01…07`, `HERMES-E2P03-01…08`. Каждая капсула прямо
говорит, что финализирована ретроактивно, проверка относится к текущей ревизии, а Missions и checkpoints тогда не велись.

| Файл | Назначение |
| --- | --- |
| `proposals/*.json` | proposal на Story (schema 1) с плейсхолдерами `__HEAD__`, `__EVD_*__`, `__CMD_*__` |
| `manifest.template.json` | порядок, зависимости, группы Evidence (с плейсхолдерами) |
| `render_manifest.py` | подставляет Evidence и пишет финальный manifest вне отслеживаемых файлов |

## Что нужно знать перед утверждением

- Приёмка подтверждается на уровне фазы (E2-02 — `6828502`, E2-03 — D45/D48), не отдельными записями по Stories.
- **E2P03-03:** принимается с известным отклонением — [DEC-2026-0005, принят 2026-12-24](../07-DECISION-E2P03-03.md): критерий
  «миграция откатима на пустой БД» не выполнен. Утверждение digest означает принятие этого решения; после `apply`
  решение записывается в `.monolith/memory/long-term/decisions.md` с датой утверждения.
- **E2P02-02, E2P02-05, E2P03-05, E2P03-07:** расхождения, найденные аудитом, — [DEC-2026-0006, принят 2026-12-24](../08-DECISION-OTHER-DEVIATIONS.md).
  Утверждение digest означает принятие и этого решения.
- **E2P02-06:** в домене есть известный дефект ответа (IDEA-002); оговорка добавлена в капсулу этой Story.
  Подробности по обоим пунктам — [06-PRE-FINALIZATION-REVIEW](../06-PRE-FINALIZATION-REVIEW.md).
- `campaign plan` проверяет только то, что команда Evidence прошла на текущем HEAD; достаточность команды оценивает владелец.

## Порядок

Все команды — в основном репозитории, после интеграции и commit. Дерево должно быть чистым.

1. `monolith state status` — canonical state тот, что ожидается.
2. Временный PostgreSQL (≥ 16) с парольной аутентификацией по TCP; DSN только через окружение:
   `export HERMES_TEST_DATABASE_URL=...` (пароль не писать в файлы и командную строку `evidence run`).
3. Integrity (полный набор, включая PostgreSQL; отсутствие БД — это failure, а не skip):

   ```bash
   monolith evidence run -- env HERMES_REQUIRE_PG=1 uv run --frozen python -m pytest tests -q -p no:cacheprovider
   ```

4. Governance: `monolith evidence run -- monolith governance check`
5. `python3 -I docs/hermes/gov-001/campaign/render_manifest.py --integrity EVD-NNNN --governance EVD-MMMM`
6. `monolith finalize campaign plan --manifest <путь из шага 5>` — показать владельцу digest.
7. Только после утверждения: `monolith finalize campaign apply --manifest <тот же> --approve <digest>`.
8. Commit результата — по разрешению владельца.

## Что меняет digest

Digest зависит от manifest, HEAD, id и содержимого записей Evidence, и текущих целевых документов (`active.md`,
`story-index.md`, `execution-history.md`). От текущей даты не зависит: дата Story (2026-12-24) зафиксирована в proposal.
Поэтому между `plan` и `apply` не делать commit, не переписывать Evidence и эти документы. Коммит записей Evidence
не лишает их статуса VERIFIED, но меняет HEAD и значит digest — повторите `plan`.

## Если apply остановился (`PARTIAL`)

Записанный `execution-history.md` делает дерево грязным, и прежняя Evidence перестаёт быть VERIFIED. Нужно: commit
уже записанного (по разрешению владельца), новая Evidence, затем
`render_manifest.py ... --reuse <старый manifest> --out <новый файл>` (тексты Stories должны остаться прежними),
новый `plan` и новое утверждение.
