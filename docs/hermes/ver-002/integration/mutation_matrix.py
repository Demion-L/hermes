#!/usr/bin/env python3
"""VERITAS II, G2: every negative control of the project against the integrated tree.

Sets: foundation, first VERITAS, VIGILIA, I2, I3 and the integration's own. A mutant of a historical
set whose code is gone is not rewritten: it must be listed in ``REPLACED`` with the control(s) that
now check the same invariant, and those must be killed in this run. An unlisted one fails the run,
as does a listed one that applies and is killed again. The rules of judging are those of the
HERMES-VIG-001 runner: the tests pass before the edit, fail after it with exit code 1, and the failing
assertion carries the expected text.

Run from the project root:  .venv/bin/python docs/hermes/ver-002/integration/mutation_matrix.py
    [--matrix FILE]     write the matrix and the witness of every kill
"""

import argparse
import runpy
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

DOCS = Path(__file__).resolve().parents[2]
vig = runpy.run_path(str(DOCS / "vig-001" / "mutation_check.py"), run_name="vig_runner")

SETS = {
    "foundation": sorted((DOCS / "ver-002" / "foundation").glob("mutants_*.py")),
    "veritas-1": sorted((DOCS / "ver-001").glob("mutants_*.py")),
    "vigilia": sorted((DOCS / "vig-001").glob("mutants_*.py")),
    "i2": [DOCS / "ver-002" / "i2" / "mutants_supportops.py"],
    "i3": [DOCS / "ver-002" / "i3" / "mutants_property.py"],
    "integration": [DOCS / "ver-002" / "integration" / "mutants_integration.py"],
}

MOVED = "the composer no longer holds the sentence (templates.py); the anchor is gone"
HEURISTIC = "claims_unconfirmed_action is no longer called by any domain: model text is never composed"
LAYER = "still applies but survives alone: the work-order owner check now holds the same invariant"
GRANT = "the grant moved from SupportAgent._readable_store to the live read_grant"

# (set, id) -> (reason, equivalents as (set, id))
REPLACED = {
    ("foundation", "F13-read-without-grant"): (GRANT, [("integration", "B3-02-support-grant-taken-at-construction"),
                                                       ("i2", "N10-approval-tool-grants-read")]),
    ("foundation", "F17-empty-answer"): (MOVED, [("i2", "E-F17-empty-answer")]),
    ("foundation", "F22-confirmed-effect-hidden"): (MOVED, [("i2", "E-F22-confirmed-effect-hidden")]),
    ("veritas-1", "V01-idea-002-phrase"): (MOVED, [("i3", "E-V01-idea-002-phrase")]),
    ("veritas-1", "V02-model-text-returned"): (MOVED, [("i3", "I3-model-text-as-fact")]),
    ("veritas-1", "V03-attempt-is-completion"): (LAYER, [("integration", "V03-attempt-is-completion")]),
    ("veritas-1", "V04-unknown-as-not-done"): (MOVED, [("i3", "E-V04-unknown-as-not-done")]),
    ("veritas-1", "V06-order-implies-technician"): (MOVED, [("i3", "E-V06-order-implies-technician")]),
    ("veritas-1", "V07-escalation-implies-notification"): (MOVED, [("i3", "E-V07-escalation-implies-notification")]),
    ("veritas-1", "V09-degrade-claims-handover"): (MOVED, [("i3", "E-V09-degrade-claims-handover")]),
    ("veritas-1", "V10-support-filter-off"): (MOVED, [("i2", "E-V10-claim-without-record-shown")]),
    ("veritas-1", "V11-support-always-confirmed"): (MOVED, [("i2", "E-V11-confirmation-without-record")]),
    ("veritas-1", "V12-notification-pattern-removed"): (HEURISTIC, [("i2", "E-V12-notification-shown")]),
    ("veritas-1", "V13-handler-not-observed"): (MOVED, [("i2", "E-V13-handler-not-observed")]),
    ("veritas-1", "V16-earlier-run-backs-claim"): (MOVED, [("i2", "E-V16-earlier-run-as-new")]),
    ("veritas-1", "V17-any-case-id"): (HEURISTIC, [("i2", "E-V17-any-case-id")]),
    ("veritas-1", "V18-russian-dispatch-removed"): (HEURISTIC, [("i2", "E-V18-russian-dispatch-shown")]),
    ("vigilia", "008-L6-domain-capability"): ("refund_response.py was rewritten", [("i2", "E-008-L6-domain-capability")]),
    ("vigilia", "008-P5-config-override"): ("refund_response.py was rewritten", [("i2", "E-008-P5-config-override")]),
}

# The seven that survived the independent review of the foundation -> where each is detected now.
SEVEN = {
    "N01": [("i3", "N01-escalation-read-ignores-request")],
    "N02": [("foundation", "F24-property-store-read-any-tenant"), ("i3", "I3-read-any-tenant")],
    "N03": [("foundation", "F23-support-store-read-any-tenant")],
    "N06": [("i3", "N06-pm-read-ignores-operation-grant")],
    "N09": [("i2", "N09-replaced-policy-still-reads"), ("i3", "I3-replaced-policy-reads")],
    "N10": [("i2", "N10-approval-tool-grants-read"), ("i3", "I3-approval-tool-grants-read")],
    "N11": [("foundation", "F25-closed-journal-records")],
}


def applies(mutant) -> bool:
    return all(old is None or (vig["ROOT"] / path).read_text(encoding="utf-8").count(old) == 1
               for path, old, _ in mutant["edits"])


def witness(out: str, expect: str) -> str:
    lines = out.splitlines()
    failing = [line.split(" - ")[0] for line in lines if line.startswith("FAILED ")]
    start = next((i for i, line in enumerate(lines) if expect in line), None)
    block = [] if start is None else [lines[start]]
    for line in lines[start + 1:] if start is not None else []:
        if not line.startswith("E "):
            break
        block.append(line)
    return "\n".join(line.rstrip()[:220] for line in [*failing[:3], *block[:6]])


def verdict(mutant):
    with tempfile.TemporaryDirectory(prefix="g2-") as tmp:
        dst = Path(tmp)
        vig["make_copy"](dst, None)
        vig["check_isolation"](dst)
        code, out = vig["pytest_run"](dst, mutant["tests"])
        if code != 0:
            return "BASELINE-FAIL", out
        vig["apply"](dst, mutant["edits"])
        code, out = vig["pytest_run"](dst, mutant["tests"])
        if code == 0:
            return "SURVIVED", out
        return ("KILLED" if code == 1 and mutant["expect"] in out else "WRONG-FAILURE"), out


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--matrix", type=Path)
    parser.add_argument("--workers", type=int, default=4)
    args = parser.parse_args()

    mutants = {}
    for name, files in SETS.items():
        loaded = [m for f in files for m in runpy.run_path(str(f))["MUTANTS"]]
        assert loaded and len({m["id"] for m in loaded}) == len(loaded), f"set {name}: empty or duplicate ids"
        mutants.update({(name, m["id"]): m for m in loaded})
    assert set(REPLACED) <= set(mutants), set(REPLACED) - set(mutants)

    runnable = [key for key, m in mutants.items() if applies(m)]
    with ThreadPoolExecutor(args.workers) as pool:
        results = dict(zip(runnable, pool.map(lambda key: verdict(mutants[key]), runnable)))

    bad, rows = [], []
    for key, m in mutants.items():
        result, out = results.get(key, ("NOT-APPLICABLE", ""))
        if key in REPLACED:
            reason, equivalents = REPLACED[key]
            gone = result in ("NOT-APPLICABLE", "SURVIVED")  # survived: it breaks code nothing calls
            covered = gone and all(results.get(e, ("", ""))[0] == "KILLED" for e in equivalents)
            status = "REPLACED" if covered else f"REPLACEMENT-INVALID({result})"
            if not covered:
                bad.append(key)
        else:
            status = result
            if result != "KILLED":
                bad.append(key)
                print(out[-2500:])
        print(f"{status:24} {key[0]:12} {key[1]}", flush=True)
        rows.append((key, m, status, out))

    killed = sum(status == "KILLED" for _, _, status, _ in rows)
    replaced = sum(status == "REPLACED" for _, _, status, _ in rows)
    seven = {n: all(results.get(e, ("",))[0] == "KILLED" for e in es) for n, es in SEVEN.items()}
    for name, ok in seven.items():
        print(f"{'DETECTED' if ok else 'NOT-DETECTED':24} review {name}: {', '.join(i for _, i in SEVEN[name])}")
    summary = (f"{len(rows)} controls: {killed} killed, {replaced} replaced by killed equivalents, "
               f"{len(bad)} failing; {sum(seven.values())}/{len(seven)} of the review's survivors detected")
    print(summary)

    if args.matrix and not bad and all(seven.values()):
        text = ["# G2 mutation matrix", "", "Written by `mutation_matrix.py --matrix`.", "", summary, "",
                "## The seven that survived the foundation review", "", "| Review | Detected by |", "|---|---|"]
        text += [f"| {n} | {', '.join(f'{s} `{i}`' for s, i in es)} |" for n, es in SEVEN.items()]
        text += ["", "## Matrix", "", "| Set | Control | Invariant broken | Result | Expected failure |",
                 "|---|---|---|---|---|"]
        for (name, ident), m, status, _ in rows:
            expect = m.get("expect", "").replace("|", "\\|")
            text.append(f"| {name} | `{ident}` | {m['guarantee']} | {status} | `{expect}` |")
        text += ["", "## Replaced controls", "", "| Set | Original | Why it no longer applies | Equivalent |",
                 "|---|---|---|---|"]
        text += [f"| {name} | `{ident}` | {reason} | {', '.join(f'{s} `{i}`' for s, i in es)} |"
                 for (name, ident), (reason, es) in REPLACED.items()]
        text += ["", "## Witnesses", ""]
        for (name, ident), m, status, out in rows:
            if status == "KILLED":
                text += [f"### {name} / {ident}", "", "```", witness(out, m["expect"]), "```", ""]
        args.matrix.write_text("\n".join(text), encoding="utf-8")
    return 1 if bad or not all(seven.values()) else 0


if __name__ == "__main__":
    raise SystemExit(main())
