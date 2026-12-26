"""Every sentence a Property Maintenance resident can receive (D65: logic picks ids and facts).

English only. FI and SV are added as further locales of ``CATALOG`` with the same ids and fields;
a locale that lacks one needed message renders the whole answer in English. Safety texts need a
human review of the translation before they are added.
"""

from __future__ import annotations

from types import MappingProxyType

from hermes_capabilities.messages import Catalog

from .models import IssueCategory, Urgency

_PRIORITIES = tuple(u.value for u in Urgency if u is not Urgency.EMERGENCY)

_EN = MappingProxyType({
    "urgency.emergency": "This is an emergency. If anyone is in danger, leave the unit and call emergency "
                         "services. This assistant is not an emergency service.",
    "urgency.urgent": "This request is urgent.",
    "urgency.routine": "This is a routine repair.",
    "urgency.cosmetic": "This is a cosmetic request.",
    "unit.on_record": 'Unit on record: {ref}, building "{building}".',
    "unit.on_record_no_building": "Unit on record: {ref}.",
    # "recorded": the record exists; "earlier": it was there and this run did not create it
    "order.recorded": "Work order {ref} is recorded for your unit.",
    "order.earlier": "Work order {ref} was already on record for this request.",
    "emergency_order.recorded": "Emergency work order {ref} is recorded for your unit.",
    "emergency_order.earlier": "Emergency work order {ref} was already on record for this request.",
    "order.not_emergency": "Work order {ref} is an ordinary work order, not an emergency work order.",
    **{f"order.priority.{p}": f"Recorded priority of {{ref}}: {p}." for p in _PRIORITIES},
    **{f"order.category.{c.value}": f"Recorded category of {{ref}}: {c.value}." for c in IssueCategory},
    "order.unknown": "I could not confirm whether a work order was created.",
    "order.unknown_beside": "I could not confirm the result of an attempt to create a work order; it may have "
                            "been recorded as well.",
    "order.check_duplicate": "Please ask the property office to check these work orders for a duplicate.",
    "order.failed": "An attempt to create a work order failed.",
    "order.none": "No work order is confirmed for this request.",
    "escalation.recorded": "Your request is recorded for escalation to a property manager. No person is "
                           "confirmed as notified.",
    "escalation.earlier": "Your request was already recorded for escalation to a property manager. No person "
                          "is confirmed as notified.",
    "escalation.unknown": "I could not confirm whether your request was recorded for escalation.",
    "escalation.unknown_beside": "I could not confirm the result of an attempt to record the escalation.",
    "escalation.failed": "Your request could not be recorded for escalation.",
    "escalation.failed_beside": "A new attempt to record the escalation failed.",
    "escalation.none": "No escalation is confirmed for this request.",
    "nothing_else": "No technician is confirmed as assigned, notified or dispatched, and no arrival or repair "
                    "time is confirmed.",
    "advice.contact_office": "Please contact the property office directly.",
    "advice.emergency": "Please contact the property office directly as well; do not wait for this assistant.",
    "advice.safety": "This assistant is not an emergency service. If there is immediate danger (for example "
                     "gas, fire or flooding), call emergency services.",
    # a degraded run acted on nothing, but says nothing about earlier records: it reads none
    "degraded.unit_unverified": "We could not verify your unit, so this assistant took no action on this "
                                "message. Please contact the property office directly. If anyone is in "
                                "danger, call emergency services.",
})

CATALOG = Catalog({"en": _EN})
