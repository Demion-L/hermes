"""The outcome scenarios through the Evaluation Harness: fake, then synthetic recording, then replay.

The dataset lives here, not in ``evaluation/datasets``: the historical datasets, recordings and report
hashes (T12) stay byte for byte as they were.
"""

from __future__ import annotations

import json
from pathlib import Path

from evaluation.runner import main

DATASET = Path(__file__).with_name("scenarios.json")


def _report(tmp_path, mode, recordings):
    out = tmp_path / f"{mode}.json"
    rc = main(["--dataset", str(DATASET), "--mode", mode, "--recordings", str(recordings),
               "--output", str(out), "--fail-on-mismatch"])
    assert rc == 0, mode
    return json.loads(out.read_text())


def test_fake_and_replay_agree_and_pass(tmp_path):
    recordings = tmp_path / "recordings"
    fake = _report(tmp_path, "fake", recordings)
    _report(tmp_path, "synthetic-record", recordings)
    replay = _report(tmp_path, "replay", recordings)
    assert fake["scenario_count"] == replay["scenario_count"] == 3
    assert fake["scenarios"] == replay["scenarios"]
