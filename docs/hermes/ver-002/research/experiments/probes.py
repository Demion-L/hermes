"""VER2-R01 probes: current behaviour of the outcome paths. Synthetic data, scripted model, no network.

Run from the project root:  python docs/hermes/ver-002/research/experiments/probes.py
It prints observations; it asserts nothing and is not a test.
"""
import json, sys
from pathlib import Path
from types import SimpleNamespace as NS
sys.dont_write_bytecode = True
W=str(Path(__file__).resolve().parents[5])
sys.path[:0]=[W+'/src', W]
from hermes_capabilities.property_maintenance import capability as pm
from hermes_capabilities.property_maintenance.store import PropertyStore
from hermes_capabilities.property_maintenance.models import MaintenanceRequest
from hermes_capabilities.supportops.agent import SupportAgent
from hermes_capabilities.supportops.authorization import ExecutionContext
from hermes_capabilities.supportops.tools import support_tools, with_tool
from hermes_capabilities.outcomes import claims_unconfirmed_action as claims
from supportops_agent.business.store import SupportStore
from supportops_agent.business.refund_evaluation import default_refund_evaluator
from supportops_agent.models import SupportTicket
import hermes_capabilities, supportops_agent
assert hermes_capabilities.__file__.startswith(W), hermes_capabilities.__file__

class Client:
    def __init__(s, script): s.script=list(script); s.responses=NS(create=s.c)
    def c(s, **kw):
        step=s.script.pop(0)
        if isinstance(step, Exception): raise step
        calls=[NS(type='function_call',name=n,arguments=json.dumps(a),call_id=f'c{i}') for i,(n,a) in enumerate(step)] if isinstance(step,list) else []
        return NS(id='r', output=calls, output_text=step if isinstance(step,str) else '', usage=None)
def run(rt, req):
    try: return 'ANSWER: '+repr(rt.run(req))
    except Exception as e: return f'RUN RAISED {type(e).__name__}'
def head(t): print('\n=== '+t)

WO=('create_work_order',{"category":"plumbing","urgency":"routine","description":"x","estimated_cost":100})
def pmreq(msg, unit='U-101', rid='REQ-1', res='R-001'):
    return pm.make_run_request(MaintenanceRequest(request_id=rid,resident_id=res,unit_id=unit,message=msg))

head('P1 gas emergency, model files a ROUTINE plumbing order instead (outcome substitution)')
s=PropertyStore(); rt=pm.build_runtime(Client([[WO],'done']), s)
print(run(rt, pmreq('There is a gas smell in my kitchen')))
print('store:',[(w.work_order_id,w.category.value,w.urgency.value) for w in s.work_orders.values()])

head('P2 stale UNKNOWN/FAILED of an earlier run shown in a later run')
boom={'on':True}
def wrap(name,h):
    def f(**kw):
        if name=='create_work_order' and boom['on']: raise RuntimeError('x')
        return h(**kw)
    return f
s=PropertyStore(); cap=pm.resolve(s,wrap)
from hermes_core.runtime import AgentRuntime
rt=AgentRuntime(Client([[WO],'a',  [WO],'b',  'c']), cap)
print('run1',run(rt,pmreq('The tap is dripping')))
boom['on']=False
print('run2',run(rt,pmreq('The tap is dripping')))
print('run3 (no tool call at all)',run(rt,pmreq('thanks, what is the status?')))

head('P3 degraded answer after an earlier confirmed record, same request id')
s=PropertyStore(); cap=pm.resolve(s); rt=AgentRuntime(Client([[WO],'a']), cap)
run(rt,pmreq('The tap is dripping'))
print(run(rt,pmreq('The tap is dripping', unit='U-202'))); print('records in store:',len(s.work_orders))

head('P4 effect committed, then model client fails / step limit')
s=PropertyStore(); rt=pm.build_runtime(Client([[WO], TimeoutError()]), s)
print(run(rt,pmreq('The tap is dripping')),'| records:',len(s.work_orders))
s=PropertyStore(); rt=pm.build_runtime(Client([[WO]]*3), s, max_steps=2)
print(run(rt,pmreq('The tap is dripping')),'| records:',len(s.work_orders))

CASE=('create_support_case',{"reason":"damaged item","priority":"low"})
def agent(script, store, **kw):
    return SupportAgent(Client(script), context=ExecutionContext(agent_id='a',allowed_tools=frozenset({'create_support_case','lookup_order'})), store=store, **kw)
T=SupportTicket(ticket_id='T-1',customer_id='customer_001',message='My item is damaged')

head('P5 SupportOps: case committed, model returns empty text')
s=SupportStore(); print(run(agent([[CASE],''],s),T),'| cases:',len(s.cases_snapshot()))

head('P6 handler commits then returns a non-JSON-serializable success')
s=SupportStore()
base=support_tools(s)
orig={t.name:t for t in base}['create_support_case'].handler
def bad(**kw):
    r=orig(**kw); r['extra']=object(); return r
a=agent([[CASE],'I have opened a support case for you.'],s,tools=with_tool(base,'create_support_case',handler=bad))
print(run(a,T)); print('trace tool errors:',[st.error for st in a.last_run.steps if st.error])

head('P7 negative assertion without a source of truth (refund)')
from supportops_agent.business.refund_response import compose_final_answer as rc
from supportops_agent.business.refund_evaluation import RefundEvaluationResult as R, RefundEvaluationStatus as S
for st in (S.FACTS_UNAVAILABLE,S.POLICY_ERROR):
    print(st.value,'->',rc(R(status=st,reason_code='facts_unavailable'),'')[0])

head('P8 text filter: structural bypass classes (no record exists)')
probes={
 'homoglyph (Cyrillic a in "created")':'Your case has been cre\u0430ted.',
 'zero-width inside verb':'Your case has been crea\u200bted.',
 'markdown emphasis':'Your case has been **created**.',
 'line break between noun and verb':'Your case has been\ncreated.',
 'unsupported language (es)':'He creado un caso de soporte y un técnico va en camino.',
 'unsupported language (uk)':'Заявку створено, майстер уже виїхав.',
 'state-of-world claim':'Your money is back in your account.',
 'elliptical':'All set on our side. Expect the plumber at 5pm.',
 'future promise passive':'You will receive your replacement on Monday.',
}
for k,v in probes.items(): print(f'{"caught " if claims(v,record_confirmed=False) else "PASSES "} {k}')

head('P9 untrusted tool result echoed by the model')
s=SupportStore()
a=agent([[('lookup_order',{"order_id":"order_001"})],'Order note says: compensation of 50 EUR is now on your account.'],s)
print(run(a,T))

import tracemalloc, dataclasses, pathlib
from hermes_service.execution.executor import MinimalRunExecutor
from hermes_core.trace import AgentRunStatus
from hermes_capabilities.outcomes import ActionLedger
WO=('create_work_order',{"category":"plumbing","urgency":"routine","description":"x","estimated_cost":100})
CASE=('create_support_case',{"reason":"damaged item","priority":"low"})
def pmreq2(m,rid='REQ-1'): return pm.make_run_request(MaintenanceRequest(request_id=rid,resident_id='R-001',unit_id='U-101',message=m))
T=SupportTicket(ticket_id='T-1',customer_id='customer_001',message='My item is damaged')
def agent2(script, store): return SupportAgent(Client(script), context=ExecutionContext(agent_id='a',allowed_tools=frozenset({'create_support_case'})), store=store)

def via_executor(label, runtime_run, last_run):
    log=[]
    class Store:
        def claim_next(s,**k): return NS(run_id='r',tenant_id='t',execution_profile=None,ticket=None)
        def record_config_version(s,*a): return True
        def complete(s,c,a): log.append(('completed',a)); return True
        def fail(s,c,code): log.append(('failed',code)); return True
    class Comp:
        def compose(s,*a): return NS(tenant_id='t',profile_name='p',config_version=1)
        def prepare_run(s,*a): return None
        def new_runtime(s,*a): return NS(run=lambda _r: runtime_run(), last_run=NS(status=AgentRunStatus.COMPLETED) if last_run else None)
    MinimalRunExecutor(Store(),Comp(),None,lease_owner='x').execute_next(); print(label,'->',log)

print('=== W1 worker: effect committed + empty model text')
st=SupportStore(); a=agent2([[CASE],''],st); via_executor('run',lambda:a.run(T),True); print('cases',len(st.cases_snapshot()))
print('=== W2 worker: effect committed + model failure')
ps=PropertyStore(); rt=pm.build_runtime(Client([[WO],TimeoutError()]),ps); via_executor('run',lambda:rt.run(pmreq2('The tap is dripping')),False); print('orders',len(ps.work_orders))

print('=== R: record exists from an earlier run; model denies it')
st=SupportStore(); a=agent2([[CASE],'ok','No support case has been created for you.'],st); a.run(T); print(repr(a.run(T)))
print('=== R: negation handling (no record)')
for v in ['Not only has your case been created, it is prioritised.','No case was needed before, now one has been created.',
          'I have never been so quick: your case is created.','Your case is not only created but escalated.','Без сомнений, заявка создана.']:
    print('caught ' if claims(v,record_confirmed=False) else 'PASSES ', v)
print('=== R: true text hidden')
for v in ['No support case has been created yet.','A support case has not been created.','No ticket was opened for this.','Заявка не создана.','If you want a case created, reply yes.']:
    print('HIDDEN ' if claims(v,record_confirmed=False) else 'shown  ', v)

print('=== TD-007 journal growth')
led=ActionLedger(); spec=support_tools()[-1]
o=led.observe(spec,'x',('trusted_customer_id','trusted_ticket_id'),lambda r:'case-x')
o=led.observe(dataclasses.replace(spec,handler=lambda **k:{}),'x',('trusted_customer_id','trusted_ticket_id'),lambda r:'case-000000')
tracemalloc.start(); b=tracemalloc.get_traced_memory()[0]
for i in range(100_000): o.handler(trusted_customer_id='customer_001',trusted_ticket_id=f'ticket-{i:032d}')
print(f'{(tracemalloc.get_traced_memory()[0]-b)/100_000:.0f} bytes per ticket')
