#!/usr/bin/env python3
"""Run the shared mutants that still apply after I3, without editing the shared sets.

A mutant applies when every anchor of its edits occurs exactly once. The others are listed by id;
``README.md`` names the equivalent of each. The coordinator updates the shared sets at integration.
The judging rules are those of the HERMES-VIG-001 runner, whose functions are used here.

Run from the project root:  .venv/bin/python docs/hermes/ver-002/i3/shared_controls.py
"""

import runpy
import tempfile
from pathlib import Path

DOCS = Path(__file__).resolve().parents[2]
vig = runpy.run_path(str(DOCS / "vig-001" / "mutation_check.py"), run_name="vig_runner")
SETS = {"foundation": DOCS / "ver-002" / "foundation", "first VERITAS": DOCS / "ver-001", "VIGILIA": DOCS / "vig-001"}


def applies(mutant) -> bool:
    return all(old is None or (vig["ROOT"] / path).read_text(encoding="utf-8").count(old) == 1
               for path, old, _ in mutant["edits"])


def verdict(mutant) -> str:
    with tempfile.TemporaryDirectory(prefix="i3-") as tmp:
        dst = Path(tmp)
        vig["make_copy"](dst, None)
        vig["check_isolation"](dst)
        if vig["pytest_run"](dst, mutant["tests"])[0] != 0:
            return "BASELINE-FAIL"
        vig["apply"](dst, mutant["edits"])
        code, out = vig["pytest_run"](dst, mutant["tests"])
        if code == 0:
            return "SURVIVED"
        return "KILLED" if code == 1 and mutant["expect"] in out else "WRONG-FAILURE"


bad = total = 0
for name, directory in SETS.items():
    mutants = [m for f in sorted(directory.glob("mutants_*.py")) for m in runpy.run_path(str(f))["MUTANTS"]]
    assert mutants, f"no mutants in {directory}"
    stale = [m["id"] for m in mutants if not applies(m)]
    print(f"== {name}: {len(mutants) - len(stale)} of {len(mutants)} apply", flush=True)
    for m in mutants:
        if m["id"] in stale:
            print(f"{'NOT-APPLICABLE':14} {m['id']}  — {m['guarantee']}", flush=True)
            continue
        result = verdict(m)
        print(f"{result:14} {m['id']}  — {m['guarantee']}", flush=True)
        total += 1
        bad += result != "KILLED"
print(f"{total - bad}/{total} applicable mutants killed")
raise SystemExit(1 if bad else 0)
