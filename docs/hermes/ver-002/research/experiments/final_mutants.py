"""G3: the reviewer's own mutations of the newer authorization and content controls.

Each runs in a temporary copy of the tree against tests/ (no PostgreSQL); the worktree is not edited.
Run from the project root: .venv/bin/python docs/hermes/ver-002/research/experiments/final_mutants.py
"""

import runpy
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

vig = runpy.run_path("docs/hermes/vig-001/mutation_check.py", run_name="vig_runner")
SUP = "src/hermes_capabilities/supportops/capability.py"
GRANT = "src/hermes_capabilities/read_grant.py"
PM = "src/hermes_capabilities/property_maintenance/capability.py"
COMPOSER = "src/hermes_capabilities/property_maintenance/composer.py"

MUTANTS = {
    "R01 order reference shape dropped": (SUP, "if type(value) is not str or not _ORDER_ID_RE.fullmatch(value):", "if type(value) is not str:"),
    "R02 tracking number shape dropped": (SUP, 'return {"number": value} if type(value) is str and _TRACKING_RE.fullmatch(value) else {}', 'return {"number": value} if type(value) is str else {}'),
    "R03 currency shape dropped": (SUP, "or not _CURRENCY_RE.fullmatch(currency):", ":"),
    "R04 date shape and validity dropped": (SUP, "if type(value) is not str or not _DATE_RE.fullmatch(value):\n        return {}\n    try:\n        date.fromisoformat(value)\n    except ValueError:\n        return {}\n", "if type(value) is not str:\n        return {}\n"),
    "R05 case id shape dropped": (SUP, "if not _CASE_ID_RE.fullmatch(ref):", "if False:"),
    "R06 case ownership dropped": (SUP, "if store is not None and (", "if False and ("),
    "R07 order ownership wrapper dropped": (SUP, "reader = _owned_order_reader(store, reader)", "pass"),
    "R08 unknown shipment status shown": (SUP, 'status if type(status) is str and status in _SHIPMENT_STATUSES else "other"', "status"),
    "R09 subclassed policy grants reads": (GRANT, "type(policy) is not AllowListPolicy", "not isinstance(policy, AllowListPolicy)"),
    "R10 any context counts as running": (GRANT, "return _RUNNING.get() is runtime", "return True"),
    "R11 PM own-orders filter dropped": (COMPOSER, "    dropped = {ref for ref in report.refs if foreign(ref)}\n", "    dropped = set()\n"),
    "R12 PM work order id shape dropped": (PM, "if order is None or not _WORK_ORDER_ID_RE.fullmatch(ref):", "if order is None:"),
}


def run(item):
    name, (path, old, new) = item
    with tempfile.TemporaryDirectory(prefix="g3-") as tmp:
        dst = Path(tmp)
        vig["make_copy"](dst, None)
        vig["check_isolation"](dst)
        vig["apply"](dst, [(path, old, new)])
        code, out = vig["pytest_run"](dst, ["tests"])
        failing = [line[7:160] for line in out.splitlines() if line.startswith("FAILED ")]
        return name, code, failing


with ThreadPoolExecutor(3) as pool:
    for name, code, failing in pool.map(run, [m for m in MUTANTS.items() if not sys.argv[1:] or m[0].split()[0] in sys.argv[1:]]):
        print(f"{'SURVIVED' if code == 0 else 'KILLED' if code == 1 else f'ERROR({code})':9} {name}: {len(failing)} failing")
        for line in failing[:3]:
            print("            ", line)
