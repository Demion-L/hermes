#!/bin/sh
# Property Maintenance through the Evaluation Harness: historical dataset and outcome scenarios,
# fake and replay. Recordings and datasets are read only. Run from the project root.
set -eu
out=$(mktemp -d)
trap 'rm -rf "$out"' EXIT
for mode in fake replay; do
  .venv/bin/python -m evaluation.runner --dataset evaluation/datasets/property_maintenance.json \
    --mode "$mode" --output "$out/$mode.json" --fail-on-mismatch
  sha256sum "$out/$mode.json" | cut -d' ' -f1
done
.venv/bin/python -m pytest -q -p no:cacheprovider tests/test_t12_historical_evaluation_unchanged.py \
  tests/outcome_integrity/test_evaluation_fake_replay.py
git diff --quiet ddd003f -- evaluation
