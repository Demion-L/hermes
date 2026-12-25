#!/usr/bin/env python3
"""HERMES-VER-001: negative controls for Outcome Integrity.

Uses the HERMES-VIG-001 runner unchanged (mutants go into a throwaway copy; a mutant is KILLED only
if its tests pass before and fail with the expected text after), with the mutants of this directory.

Run from the project root:  .venv/bin/python docs/hermes/ver-001/mutation_check.py
"""

import runpy
from pathlib import Path

HERE = Path(__file__).resolve().parent
runner = runpy.run_path(str(HERE.parent / "vig-001" / "mutation_check.py"), run_name="vig_runner")
runner["main"].__globals__["HERE"] = HERE
raise SystemExit(runner["main"]())
