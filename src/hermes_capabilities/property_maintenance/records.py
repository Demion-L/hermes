"""What the business store already holds for one (resident, request): the trusted read of VERITAS II.

Only records this request created. Access to a unit is not access to every request about it (D67).
"""

from __future__ import annotations

from hermes_capabilities.outcomes import StoredRecord, Subject

from .composer import EMERGENCY_WORK_ORDER, ESCALATION, WORK_ORDER
from .models import Urgency
from .store import PropertyStore


def records_of_request(store: PropertyStore, readable: frozenset[str], subject: Subject) -> list[StoredRecord]:
    """``readable`` is the grant in force NOW. Without it nothing is read, only the tenant is checked."""

    store.require_tenant(subject.tenant)
    resident_id, request_id = subject.keys
    records = []
    if readable & {WORK_ORDER, EMERGENCY_WORK_ORDER}:
        records = [
            StoredRecord(
                EMERGENCY_WORK_ORDER if order.urgency is Urgency.EMERGENCY else WORK_ORDER,
                order.work_order_id,
                {"urgency": order.urgency.value, "category": order.category.value},
            )
            for order in store.work_orders_for_request(resident_id, request_id)
        ]
    if ESCALATION in readable and store.escalated(resident_id, request_id):
        records.append(StoredRecord(ESCALATION, "escalated"))
    return [r for r in records if r.operation in readable]
