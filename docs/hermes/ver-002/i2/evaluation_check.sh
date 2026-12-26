#!/usr/bin/env bash
# VERITAS II, I2: both development datasets in fake and replay mode. Run from the project root.
set -euo pipefail
out=$(mktemp -d); trap 'rm -rf "$out"' EXIT
for d in support_cases property_maintenance; do
  for mode in fake replay; do
    PYTHONPATH=src:. .venv/bin/python -m evaluation.runner --dataset "evaluation/datasets/$d.json" \
      --mode "$mode" --output "$out/$d-$mode.json" --fail-on-mismatch >/dev/null
    .venv/bin/python -c 'import json,sys; r=json.load(open(sys.argv[1])); print(sys.argv[2], sys.argv[3], "rc=0", {k: v for k, v in r.items() if k in ("summary", "totals")} or sorted(r))' "$out/$d-$mode.json" "$d" "$mode"
  done
done
