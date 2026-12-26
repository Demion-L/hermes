#!/bin/sh
# The full suite against an isolated PostgreSQL. A skipped test is a failure: nothing is left out silently.
# Run from the project root with HERMES_TEST_DATABASE_URL set (password authentication).
set -eu
: "${HERMES_TEST_DATABASE_URL:?set it to an isolated PostgreSQL where the user may create databases and roles}"
log=$(mktemp); trap 'rm -f "$log"' EXIT
status=0
.venv/bin/python -m pytest -q -p no:cacheprovider -rsx > "$log" 2>&1 || status=$?
grep -E "^(FAILED|ERROR|SKIPPED|XFAIL|XPASS)|[0-9]+ passed" "$log" || true
[ "$status" -eq 0 ] || exit "$status"
! tail -n 1 "$log" | grep -q "skipped"
