"""VER2-R01: 12 mutants not in the VERITAS set, each run against the whole suite in a throwaway copy.

Run from the project root:  .venv/bin/python docs/hermes/ver-002/research/experiments/extra_mutants.py [E01 ...]
PostgreSQL tests are deselected unless HERMES_TEST_DATABASE_URL is set.
"""
import os, runpy, sys, tempfile
from pathlib import Path
sys.dont_write_bytecode = True
W=Path(__file__).resolve().parents[5]
R=runpy.run_path(str(W/'docs/hermes/vig-001/mutation_check.py'), run_name='r')
OUT="src/hermes_capabilities/outcomes.py"; PM="src/hermes_capabilities/property_maintenance/composer.py"; SO="src/hermes_capabilities/supportops/capability.py"
RR="src/supportops_agent/business/refund_response.py"
M={
 'E01 handler exception read as FAILED (UNKNOWN->FAILED)':(OUT,'attempts.append((number, Outcome.UNKNOWN, ""))','attempts.append((number, Outcome.FAILED, ""))'),
 'E02 unreadable answer read as FAILED':(OUT,'an unreadable answer is not a confirmation\n                entry = (Outcome.UNKNOWN, "")','an unreadable answer is not a confirmation\n                entry = (Outcome.FAILED, "")'),
 'E03 one journal shared by all capability instances (tenants)':(OUT,'self._attempts: dict[tuple[str, tuple[str, ...]], list[tuple[int, Outcome, str]]] = {}','self._attempts = globals().setdefault("_SHARED", {})'),
 'E04 SupportOps hides UNKNOWN attempt':(SO,'    if report.unknown:\n        lines.append','    if False:\n        lines.append'),
 'E05 SupportOps hides FAILED attempt':(SO,'    if report.failed:\n        lines.append','    if False:\n        lines.append'),
 'E06 PM presents ordinary order as emergency order':(PM,'[f"Work order {ref} is recorded','[f"Emergency work order {ref} is recorded'),
 'E07 PM hides failed escalation':(PM,'    if report.failed:\n        return ["Your request could not','    if False:\n        return ["Your request could not'),
 'E08 PM hides failed work order':(PM,'    elif normal.failed or emergency.failed:','    elif False:'),
 'E09 PM adds unsupported promise after real order':(PM,'    lines.append(NOTHING_ELSE)\n','    lines.append(NOTHING_ELSE)\n    if work_order.completed:\n        lines.append("Our team will follow up with you shortly.")\n'),
 'E10 refund filter fails open':(RR,'if _REFUND_TALK.search(text):','if False:'),
 'E11 all model text hidden when no record':(OUT,'return not record_confirmed and bool(_RECORD_RE.search(_NEGATED_RE.sub("", normalized)))','return not record_confirmed'),
 'E12 PM reports success of one action for another':(PM,'            escalation=self._ledger.report(ESCALATION, subject),','            escalation=self._ledger.report(WORK_ORDER, subject),'),
}
only=sys.argv[1:]; pg=os.environ.get('HERMES_TEST_DATABASE_URL')
for name,edit in M.items():
    if only and name.split()[0] not in only: continue
    with tempfile.TemporaryDirectory(prefix='v2-') as t:
        d=Path(t); R['make_copy'](d,None); R['check_isolation'](d); R['apply'](d,[edit])
        args=['tests'] if pg else ['tests','-m','not postgres']
        code,out=R['pytest_run'](d,args)
        fails=[l.split(' - ')[0].replace('FAILED ','') for l in out.splitlines() if l.startswith('FAILED ')]
        print(f"{'SURVIVED' if code==0 else 'detected' if code==1 else 'ERROR'+str(code)} {name} | {len(fails)} failed {fails[:2]}", flush=True)
