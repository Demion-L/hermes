#!/usr/bin/env python3
"""Compare SupportOps agent traces before and after the capability extraction (E2P02-05).

Runs the 27 SupportOps scenarios (fake and replay) on two revisions unpacked into a temporary
directory and compares the recorded traces. Ids, timestamps and latencies are dropped; the only
tolerated difference is the field rename ``ticket_id`` -> ``subject_id``.

Run from the repository root with the project interpreter:
    .venv/bin/python docs/hermes/gov-001/campaign/compare_traces.py
This is a check made on today's date, not a record of a comparison made during Phase 02.
"""
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

BEFORE, AFTER = "f1e1476", "6828502"
VOLATILE = {"run_id", "step_id", "started_at", "finished_at", "created_at", "timestamp", "latency_ms", "duration_ms"}

DUMP = r"""
import importlib, json, sys, pathlib
root, mode, out, volatile = pathlib.Path(sys.argv[1]), sys.argv[2], sys.argv[3], set(json.loads(sys.argv[4]))
sys.path[:0] = [str(root / "src"), str(root)]
try:
    am = importlib.import_module("hermes_capabilities.supportops.agent")
except ModuleNotFoundError:
    am = importlib.import_module("supportops_agent.runtime.agent")
assert str(root) in am.__file__, am.__file__
traces, original = [], am.SupportAgent.run
def clean(v):
    if isinstance(v, dict):
        return {("subject_id" if k == "ticket_id" else k): clean(x) for k, x in v.items() if k not in volatile}
    return [clean(x) for x in v] if isinstance(v, list) else v
def run(self, *a, **k):
    try:
        return original(self, *a, **k)
    finally:
        traces.append(clean(self.run_manager.run.model_dump(mode="json")) if self.run_manager else None)
am.SupportAgent.run = run
from evaluation.runner import main
assert str(root) in sys.modules["evaluation.runner"].__file__
assert main(["--dataset", str(root / "evaluation/datasets/support_cases.json"), "--mode", mode, "--output", out + ".report"]) == 0
json.dump(traces, open(out, "w"), sort_keys=True)
"""


def main() -> int:
    ok = True
    env = {**os.environ, "PYTHONDONTWRITEBYTECODE": "1"}
    with tempfile.TemporaryDirectory() as tmp:
        for rev in (BEFORE, AFTER):
            (Path(tmp) / rev).mkdir()
            tar = subprocess.run(["git", "archive", rev, "src", "evaluation"], check=True, capture_output=True).stdout
            subprocess.run(["tar", "-x", "-C", f"{tmp}/{rev}"], input=tar, check=True)
        (Path(tmp) / "tool").mkdir()
        dump = Path(tmp) / "tool" / "dump.py"
        dump.write_text(DUMP)
        for mode in ("fake", "replay"):
            traces = []
            for rev in (BEFORE, AFTER):
                out = f"{tmp}/{rev}-{mode}.json"
                subprocess.run(
                    [sys.executable, "-P", str(dump), f"{tmp}/{rev}", mode, out, json.dumps(sorted(VOLATILE))],
                    check=True, env=env, capture_output=True,
                )
                traces.append(json.loads(Path(out).read_text()))
            before, after = traces
            same = before == after and len(before) == 27 and all(before)
            steps = sum(len(t["steps"]) for t in after if t)
            print(f"{mode}: runs={len(after)} steps={steps} traces {'IDENTICAL' if same else 'DIFFER'}")
            ok &= same
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
