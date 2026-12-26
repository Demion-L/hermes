#!/usr/bin/env python3
"""JUDICIUM TERTIUM: reviewer's mutants against the implementer's compositional tests.

Each mutant is applied to a throwaway copy of the tree; the given tests and then the reviewer's probes
run on it. It reports who sees the defect; it never fails on a survivor (that is the finding).

Run from the project root:  .venv/bin/python docs/hermes/ver-002/research/experiments/judicium3_mutants.py
"""

import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path.cwd()
E = "docs/hermes/ver-002/research/experiments"
CAP = "src/hermes_capabilities/supportops/capability.py"
TPL = "src/hermes_capabilities/supportops/templates.py"

MUTANTS = {
    "J1 a named order with an unknown result does not count as named": (
        CAP, '    if not any("order" in m.params for m in lines):\n',
        '    if not any("order" in m.params and m.id not in ("refund.no_decision_order", "refund.differs")\n'
        "               for m in lines):\n"),
    "J2 beside a named order the negative is ambiguous in NEW words": (
        TPL, '"At least one order number that was checked did not match an order on your account." + _KEEPS_CONFIRMED',
        '"That order number did not match an order on your account."'),
}

for name, (path, old, new) in MUTANTS.items():
    with tempfile.TemporaryDirectory(prefix="judicium-") as tmp:
        dst = Path(tmp)
        for item in ("src", "tests", "evaluation", "evals", "docs", "pyproject.toml"):
            source = ROOT / item
            if source.is_dir():
                shutil.copytree(source, dst / item, ignore=shutil.ignore_patterns("__pycache__"))
            elif source.exists():
                shutil.copy(source, dst / item)
        text = (dst / path).read_text()
        assert text.count(old) == 1, name
        (dst / path).write_text(text.replace(old, new))
        env = {k: v for k, v in os.environ.items() if not k.startswith(("HERMES_", "OPENAI_"))}
        env["PYTHONPATH"] = os.pathsep.join(str(dst / p) for p in ("src", ".", E))
        where = subprocess.run([sys.executable, "-B", "-c", "import hermes_capabilities as h; print(h.__file__)"],
                               cwd=dst, env=env, capture_output=True, text=True, check=True).stdout
        assert where.startswith(str(dst)), f"the copy is not the code under test: {where}"
        tests = subprocess.run([sys.executable, "-B", "-m", "pytest", "-q", "-p", "no:cacheprovider",
                                "tests/outcome_integrity"], cwd=dst, env=env, capture_output=True, text=True)
        probes = subprocess.run([sys.executable, "-B", f"{E}/judicium3_probes.py"],
                                cwd=dst, env=env, capture_output=True, text=True)
        print(f"## {name}")
        print(f"   tests/outcome_integrity: rc={tests.returncode} {tests.stdout.strip().splitlines()[-1]}")
        ids = sorted({w.strip(':') for l in tests.stdout.splitlines() if "AssertionError: INV-" in l
                      for w in l.split() if w.startswith("INV-")})
        print(f"   assertion ids: {ids}")
        result = [l for l in probes.stdout.splitlines() if l.startswith(("## BROKEN", "RESULT"))]
        print(f"   judicium3_probes: rc={probes.returncode} {result}")
