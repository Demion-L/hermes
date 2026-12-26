"""G3 minimal counterexamples. Unmodified seed data, shipped factory and executor, scripted model.

Run: PYTHONPATH=src:.:docs/hermes/ver-002/research/experiments python final_blocker_repro.py
"""

import logging

from final_adapter import step
from final_probes import build_composer, configs, service, store_of

logging.disable(logging.CRITICAL)

composer = build_composer(configs())
store = store_of(composer)
mine = sorted(o for o, r in store._orders.items() if r.customer_id == "customer_001")
print("orders of customer_001 in the seed:", mine)

for asked in mine:
    runs = service(composer, [step("check_refund_eligibility", {"order_id": asked}), step(text="ok")],
                   message=f"I want a refund for {asked}", order=asked)
    print(f"\n[truth] asked {asked}, model checks {asked}:\n  {runs.answer}")

for asked, checked in (mine, mine[::-1]):
    runs = service(composer, [step("check_refund_eligibility", {"order_id": checked}), step(text="ok")],
                   message=f"I want a refund for {asked}", order=asked)
    print(f"\n[B1] asked {asked}, model checks {checked}:\n  {runs.answer}")

runs = service(composer, [step("lookup_order", {"order_id": "order_0001"}), step(text="ok")],
               message="Where is order_001?", order="order_001")
print(f"\n[B2] asked order_001 (on the account), model looks up order_0001:\n  {runs.answer}")
print("\nstore cases after all runs:", sorted(store.cases_snapshot()))

# Reachability: with a classifier and a refund evaluator (library path).
from final_adapter import Model
from final_probes import ticket
from hermes_capabilities.supportops.agent import SupportAgent
from hermes_capabilities.supportops.authorization import support_agent_context
from supportops_agent.business.refund_evaluation import default_refund_evaluator
from supportops_agent.business.store import SupportStore
from supportops_agent.classification import ClassificationResult, TicketClassification


for intent in ("refund_request", "order_status"):
    class Classifier:
        def classify(self, _, intent=intent):
            data = TicketClassification.fallback().model_dump(mode="json")
            data.update(intents=[intent], primary_intent=intent, requires_clarification=False)
            return ClassificationResult(classification=TicketClassification.model_validate(data))

    s = SupportStore()
    agent = SupportAgent(Model([step("check_refund_eligibility", {"order_id": "order_008"}), step(text="ok")]),
                         Classifier(), context=support_agent_context(),
                         refund_evaluator=default_refund_evaluator(s), store=s)
    answer = agent.run(ticket(message="About order_001", order="order_001"))
    print(f"\n[reach] evaluator configured, intent={intent}; ticket order_001, model checks order_008:\n  {answer}")
