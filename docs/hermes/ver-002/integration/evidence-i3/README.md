# I3 Evidence originals (byte-identical)

I2 (`worktree/ver2-supportops`) and I3 (`worktree/ver2-property`) both allocated `EVD-0065`…`EVD-0069`, because
MONOLITH 0.2.0 allocates the next id from the files of one worktree and offers no command to reconcile two of them.
The evidence store keeps the I2 records under these ids. The files here are the I3 records, unchanged (same Git blobs as
at `a1804ad`). They are **not** read by `monolith evidence list` or `handover check`. No new ids were assigned:
that is an owner decision (`docs/hermes/ver-002/11-DOMAIN-INTEGRATION.md` §10).

| Original id | Domain | Archived file | Store file under the same id | Tested revision | Recorded (UTC) | Result | Check |
|---|---|---|---|---|---|---|---|
| EVD-0065 | I3 | `EVD-0065.json` | I2 | `0f507e7` | 2026-12-26 06:48:53 | pass | suite without PostgreSQL |
| EVD-0066 | I3 | `EVD-0066.json` | I2 | `0f507e7` | 2026-12-26 06:51:21 | pass | `i3/mutation_check.py` |
| EVD-0067 | I3 | `EVD-0067.json` | I2 | `0f507e7` | 2026-12-26 06:57:28 | pass | `i3/shared_controls.py` |
| EVD-0068 | I3 | `EVD-0068.json` | I2 | `0f507e7` | 2026-12-26 06:57:35 | pass | `i3/evaluation_check.sh` |
| EVD-0069 | I3 | `EVD-0069.json` | I2 | `0f507e7` | 2026-12-26 07:05:07 | pass | suite with PostgreSQL |

I2 records in the store keep their ids: tested revision `b9dc023`, recorded 2026-12-26 05:28:51 … 05:36:07 UTC, all
`pass`, the same five kinds of check for I2.
