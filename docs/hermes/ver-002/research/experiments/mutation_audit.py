"""Audit of negative controls: for every mutant, is its anchor present, and WHICH assertions fail?

Uses the HERMES-VIG-001 runner's copy/apply/run functions unchanged (mutants go into a throwaway copy).
Run from the project root:  .venv/bin/python docs/hermes/ver-002/research/experiments/mutation_audit.py
"""

import re
import runpy
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
HERMES = HERE.parents[2]
ROOT = HERMES.parents[1]
runner = runpy.run_path(str(HERMES / "vig-001" / "mutation_check.py"), run_name="vig_runner")
SETS = {
    "i1-foundation": HERMES / "ver-002/foundation/mutants_foundation.py",
    "ver-001": HERMES / "ver-001/mutants_outcome.py",
    "review": HERE / "mutants_review_foundation.py",
}


def anchors(mutant):
    out = []
    for path, old, _new in mutant["edits"]:
        target = ROOT / path
        out.append(None if old is None else (target.read_text().count(old) if target.exists() else 0))
    return out


for name, path in SETS.items():
    mutants = runpy.run_path(str(path))["MUTANTS"]
    print(f"\n## {name}: {len(mutants)} mutants", flush=True)
    for mutant in mutants:
        found = anchors(mutant)
        missing = [t for t in mutant["tests"] if not (ROOT / t.split("::")[0]).exists()]
        if any(n not in (None, 1) for n in found) or missing:
            print(f"INAPPLICABLE {mutant['id']} anchors={found} missing_tests={missing}", flush=True)
            continue
        with tempfile.TemporaryDirectory(prefix="aud-") as tmp:
            dst = Path(tmp)
            runner["make_copy"](dst, None)
            runner["check_isolation"](dst)
            base, out = runner["pytest_run"](dst, mutant["tests"])
            if base != 0:
                print(f"BASELINE-FAIL {mutant['id']}\n{out[-2000:]}")
                continue
            runner["apply"](dst, mutant["edits"])
            code, out = runner["pytest_run"](dst, mutant["tests"])
        verdict = "SURVIVED" if code == 0 else "RED" if code == 1 else f"ERROR({code})"
        expect = mutant.get("expect")
        if expect and verdict == "RED":
            verdict = "KILLED" if expect in out else "WRONG-FAILURE"
        print(f"{verdict} {mutant['id']} — {mutant['guarantee']}", flush=True)
        failed = [line for line in out.splitlines() if line.startswith("FAILED ")]
        marks = sorted(set(re.findall(r"^E\s+(?:AssertionError|Failed): (.{0,90})", out, re.M)))
        other = sorted(set(re.findall(r"^E\s+([A-Za-z]+(?:Error|Exception))\b", out, re.M)) - {"AssertionError"})
        print(f"    failed={len(failed)} marks={marks[:4]} other_errors={other}")
        for line in failed[:3]:
            print("    " + line[:170])
