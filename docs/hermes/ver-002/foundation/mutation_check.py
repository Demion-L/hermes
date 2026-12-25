#!/usr/bin/env python3
"""VERITAS II: run the foundation's negative controls with the HERMES-VIG-001 runner, unchanged.

Run from the project root:  .venv/bin/python docs/hermes/ver-002/foundation/mutation_check.py
"""

import runpy
from pathlib import Path

HERE = Path(__file__).resolve().parent
runner = runpy.run_path(str(HERE.parents[1] / "vig-001" / "mutation_check.py"), run_name="vig_runner")
runner["main"].__globals__["HERE"] = HERE
raise SystemExit(runner["main"]())
