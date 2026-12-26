"""Response versus trace under a handler answer that cannot be serialized (HE-01[extra_field]).

Run: PYTHONPATH=src:.:docs/hermes/ver-002/research/experiments .venv/bin/python docs/hermes/ver-002/remediation/trace_probe.py
"""
import logging, json
from final_adapter import Spy, step
from final_probes import build_composer, configs, service, store_of
from hermes_capabilities.supportops.tools import support_tools
logging.disable(logging.CRITICAL)
from hermes_capabilities.supportops.agent import SupportAgent
from hermes_capabilities.supportops.authorization import support_agent_context
from hermes_capabilities.supportops.tools import wrap_tools
from supportops_agent.business.store import SupportStore
from final_adapter import Model
from final_probes import ticket
s = SupportStore()
spy = Spy([{"tool_calls": [{}], "fault": "nonserializable_after_write"}], mode="extra_field")
agent = SupportAgent(Model([step("create_support_case", {"reason": "r", "priority": "low"}), step(text="ok")]),
                     context=support_agent_context(), tools=wrap_tools(support_tools(s), spy.wrap), store=s)
print("answer:", agent.run(ticket(message="help")))
print("store cases:", sorted(s.cases_snapshot()), "fault:", spy.fired)
print(json.dumps(agent.last_run.model_dump(mode="json"), default=str, indent=1))
