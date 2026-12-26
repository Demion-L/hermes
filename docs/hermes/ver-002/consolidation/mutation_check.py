#!/usr/bin/env python3
"""VERITAS II D127: run the named-unknown controls and write the witness of each.

A mutant is applied to a throwaway copy (functions of the HERMES-VIG-001 runner). It is KILLED only
if the tests pass before it, fail after it with exit code 1 and the failing assertion carries the
expected invariant id. Every mutant must also leave the earlier outcome_integrity tests green: that is the gap
it closes. The witness is the failing test cases and that assertion's own output: the values that broke it.

Run from the project root:  .venv/bin/python docs/hermes/ver-002/consolidation/mutation_check.py [--witnesses FILE]
"""

import argparse
import runpy
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
vig = runpy.run_path(str(HERE.parents[1] / "vig-001" / "mutation_check.py"), run_name="vig_runner")


def witness(out: str, expect: str) -> str:
    """The failing assertion's lines, from the one carrying the expected id."""

    lines = out.splitlines()
    start = next(i for i, line in enumerate(lines) if expect in line)
    block = [lines[start].rstrip()]
    for line in lines[start + 1:]:
        if not line.startswith("E "):
            break
        block.append(line.rstrip())
    failing = [line.split(" - ")[0] for line in lines if line.startswith("FAILED ")]  # which cases broke
    return "\n".join([*(line[:220] for line in failing[:4]), *(line[:220] for line in block[:8])])


parser = argparse.ArgumentParser()
parser.add_argument("--witnesses", type=Path)
args = parser.parse_args()
mutants = runpy.run_path(str(HERE / "mutants.py"))["MUTANTS"]
assert len({m["id"] for m in mutants}) == len(mutants), "duplicate ids"

bad, report = 0, ["# Named-unknown negative controls: witnesses", "", "Written by `mutation_check.py --witnesses`.", ""]
for m in mutants:
    with tempfile.TemporaryDirectory(prefix="cons-") as tmp:
        dst = Path(tmp)
        vig["make_copy"](dst, None)
        vig["check_isolation"](dst)
        code, out = vig["pytest_run"](dst, m["tests"])
        if code != 0:
            result = "BASELINE-FAIL"
        else:
            vig["apply"](dst, m["edits"])
            code, out = vig["pytest_run"](dst, m["tests"])
            result = "SURVIVED" if code == 0 else "KILLED" if code == 1 and m["expect"] in out else "WRONG-FAILURE"
            if result == "KILLED" and m["blind"]:
                blind_code, blind_out = vig["pytest_run"](dst, m["blind"])
                if blind_code != 0:
                    result, out = "NOT-BLIND", blind_out
    print(f"{result:14} {m['id']}  — {m['guarantee']}", flush=True)
    if result == "KILLED":
        report += [f"## {m['id']} — {m['guarantee']}", "", "```", witness(out, m["expect"]), "```", ""]
        if m["blind"]:
            report += [f"The {len(m['blind'])} earlier test files stay green under this mutant.", ""]
    else:
        print(out[-3000:])
        bad += 1
print(f"{len(mutants) - bad}/{len(mutants)} mutants killed")
if args.witnesses and not bad:
    args.witnesses.write_text("\n".join(report), encoding="utf-8")
raise SystemExit(1 if bad else 0)
