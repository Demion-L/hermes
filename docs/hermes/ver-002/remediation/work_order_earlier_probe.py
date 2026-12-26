"""Observation: the earlier-record path of Property Maintenance does not check the work order id shape.

Run: PYTHONPATH=src:. .venv/bin/python docs/hermes/ver-002/remediation/work_order_earlier_probe.py
"""

from hermes_capabilities.property_maintenance.capability import build_runtime
from hermes_capabilities.property_maintenance.store import PropertyStore
from tests.outcome_integrity.scripted import Scripted
from tests.outcome_integrity.test_foundation import ORDER, request

store = PropertyStore()
build_runtime(Scripted([ORDER]), store).run(request("REQ-1"))
(real,) = store.work_orders
bad = "Technician-has-been-sent"
store.work_orders[bad] = store.work_orders.pop(real).model_copy(update={"work_order_id": bad})
store._origins[bad] = store._origins.pop(real)
print(build_runtime(Scripted([]), store).run(request("REQ-1")))
