#!/usr/bin/env python3
"""HERMES-VIG-001: negative controls (targeted mutation testing) for the restored guards.

Every mutant is applied to a throwaway COPY of the project, never to the working tree.
A mutant is KILLED only if the named tests (1) pass on the unmutated copy, (2) fail on the
mutated copy, (3) fail with the expected assertion text and without collection/import errors.

Run from the project root:  .venv/bin/python docs/hermes/vig-001/mutation_check.py
``--tests-rev <rev>`` takes ``tests/`` from that revision (shows what the old tests missed).
Mutant specs: ``mutants_*.py`` next to this file, each defining ``MUTANTS``: list of dicts
  id, guarantee, edits=[(path, old, new)] (old=None creates a new file), tests=[pytest node ids],
  expect=substring of the failure output.
"""

from __future__ import annotations

import argparse
import os
import runpy
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent
COPY = ("src", "tests", "evaluation", "evals", "scripts", "docs", "run_agent.py", "pyproject.toml")


def make_copy(dst: Path, tests_rev: str | None) -> None:
    for name in COPY:
        src = ROOT / name
        if src.is_dir():
            shutil.copytree(src, dst / name, ignore=shutil.ignore_patterns("__pycache__", "*.egg-info"))
        elif src.exists():
            shutil.copy2(src, dst / name)
    if tests_rev:
        shutil.rmtree(dst / "tests")
        tar = subprocess.run(["git", "archive", tests_rev, "tests"], cwd=ROOT, check=True, capture_output=True)
        subprocess.run(["tar", "-x", "-C", str(dst)], input=tar.stdout, check=True)


def apply(dst: Path, edits) -> None:
    for path, old, new in edits:
        target = dst / path
        if old is None:
            assert not target.exists(), f"{path} already exists"
            target.write_text(new, encoding="utf-8")
            continue
        text = target.read_text(encoding="utf-8")
        assert text.count(old) == 1, f"{path}: anchor occurs {text.count(old)} times: {old!r}"
        target.write_text(text.replace(old, new), encoding="utf-8")


def pytest_run(dst: Path, tests) -> tuple[int, str]:
    env = {**os.environ, "PYTHONPATH": str(dst / "src"), "PYTHONDONTWRITEBYTECODE": "1"}
    proc = subprocess.run(
        [sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", "--tb=short", *tests],
        cwd=dst, env=env, capture_output=True, text=True, timeout=600,
    )
    return proc.returncode, proc.stdout + proc.stderr


def check_isolation(dst: Path) -> None:
    """The copy must be what gets imported, not the installed editable package."""

    env = {**os.environ, "PYTHONPATH": str(dst / "src"), "PYTHONDONTWRITEBYTECODE": "1"}
    code = ("import hermes_core, hermes_capabilities, supportops_agent as s;"
            "print(hermes_core.__file__); print(hermes_capabilities.__file__); print(s.__file__)")
    out = subprocess.run([sys.executable, "-c", code], cwd=dst, env=env, check=True,
                         capture_output=True, text=True).stdout.split()
    assert len(out) == 3 and all(Path(p).resolve().is_relative_to(dst.resolve()) for p in out), out


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--tests-rev")
    parser.add_argument("--only", help="substring of a mutant id")
    parser.add_argument("-v", "--verbose", action="store_true")
    args = parser.parse_args()
    mutants = [m for f in sorted(HERE.glob("mutants_*.py")) for m in runpy.run_path(str(f))["MUTANTS"]]
    mutants = [m for m in mutants if not args.only or args.only in m["id"]]
    ids = [m["id"] for m in mutants]
    assert mutants and len(ids) == len(set(ids)), "no mutants or duplicate ids"

    bad = 0
    for m in mutants:
        with tempfile.TemporaryDirectory(prefix="vig-") as tmp:
            dst = Path(tmp)
            make_copy(dst, args.tests_rev)
            check_isolation(dst)
            code, out = pytest_run(dst, m["tests"])
            if code != 0:
                verdict, detail = "BASELINE-FAIL", out
            else:
                apply(dst, m["edits"])
                code, out = pytest_run(dst, m["tests"])
                if code == 0:
                    verdict, detail = "SURVIVED", out
                elif code != 1 or m["expect"] not in out:
                    verdict, detail = "WRONG-FAILURE", out
                else:
                    verdict, detail = "KILLED", out
        print(f"{verdict:14} {m['id']}  — {m['guarantee']}", flush=True)
        if args.verbose or (verdict != "KILLED" and not args.tests_rev):
            print(detail[-3000:])
        bad += verdict != "KILLED"
    print(f"{len(mutants) - bad}/{len(mutants)} mutants killed")
    # With --tests-rev survivors are the expected finding, so it only reports.
    return 0 if args.tests_rev or not bad else 1


if __name__ == "__main__":
    raise SystemExit(main())
