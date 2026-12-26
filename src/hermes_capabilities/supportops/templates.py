"""SupportOps customer-facing sentences (D65): the only place that holds their words.

The composer picks message ids and trusted facts; English is the only catalogue now. A new locale
(FI, SV) adds its templates here. Safety and financial texts need a human check before translation.
"""

from types import MappingProxyType

from hermes_capabilities.messages import Catalog

_NOT_NOTIFIED = "No person is confirmed as notified."

EN = MappingProxyType({
    # support cases
    "case.created": "A new support case {ref} was created for this ticket. " + _NOT_NOTIFIED,
    "case.recorded": "Support case {ref} is recorded for this ticket. " + _NOT_NOTIFIED,
    "case.existing": (
        "Support case {ref} was already on record for this ticket; no new case was created. " + _NOT_NOTIFIED
    ),
    "case.existing_among_others": "Support case {ref} was already on record for this ticket. " + _NOT_NOTIFIED,
    "case.earlier": (
        "Support case {ref} is on record for this ticket. I cannot confirm any other action, "
        "and nobody is confirmed as notified."
    ),
    "case.unconfirmed": (
        "I cannot confirm that any action was taken: no support case is confirmed for this request "
        "and nobody is confirmed as notified."
    ),
    "case.unknown": "I could not confirm the result of an attempt to create a support case.",
    "case.failed": "An attempt to create a support case failed.",
    # orders and shipments
    "order.paid": "Order {order} is paid.",
    "order.shipped": "Order {order} has been shipped.",
    "order.delivered": "Order {order} has been delivered.",
    "order.cancelled": "Order {order} is cancelled.",
    "order.refunded": "Order {order} is recorded as refunded.",
    "order.other": "Order {order} is on your account.",
    "order.total": "Order {order} total: {amount} {currency}.",
    "order.not_found": "We could not find a matching order on your account.",
    "order.not_found_some": "At least one order that was checked could not be found on your account.",
    "order.unavailable": "We could not retrieve the order information right now.",
    "order.unavailable_some": "At least one attempt to retrieve order information did not succeed.",
    "tracking.in_transit": "The shipment for order {order} is in transit.",
    "tracking.delivered": "The shipment for order {order} is delivered.",
    "tracking.other": "There is a shipment record for order {order}.",
    "tracking.carrier": "Carrier for order {order}: {carrier}.",
    "tracking.number": "Tracking number for order {order}: {number}.",
    "tracking.updated": "Last shipment update for order {order}: {date}.",
    "tracking.not_shipped": "Order {order} is not shipped yet.",
    "tracking.no_shipment": "Order {order} has no shipment.",
    # customer profile
    "customer.found": "We found your profile.",
    "customer.not_found": "We could not find a profile matching that request.",
    "customer.unavailable": "We could not retrieve the profile information right now.",
    # refund policy assessment (never a refund action: the platform has none)
    "refund.allow": (
        "Under our current refund policy, your order meets the refund conditions. "
        "This is an eligibility assessment only; no refund has been issued yet."
    ),
    "refund.deny": "Under our current refund policy, your order does not meet the refund conditions.",
    "refund.exception_eligible": (
        "The standard refund period has expired, but your request falls within the "
        "period in which an exception may be considered. No exception has been "
        "approved and no refund has been issued."
    ),
    "refund.human_review": (
        "An automatic decision is not possible for this order and it requires "
        "additional review. This is not a final decision."
    ),
    "refund.needs_order_number": (
        "To check refund eligibility we need your order number. No refund decision has been made."
    ),
    "refund.order_conflict": (
        "The order number in your request is ambiguous. Please confirm it. No refund decision has been made."
    ),
    "refund.order_not_found": (
        "We could not find a matching order on your account. No refund decision has been made."
    ),
    "refund.no_decision": (
        "We could not make a final refund decision automatically. This assistant has not issued a refund."
    ),
    "refund.differs": (
        "The orders that were checked have different refund results. Please ask about one order at a time."
    ),
    "refund.unavailable": "We could not check refund eligibility right now.",
    "refund.unavailable_some": "At least one refund eligibility check did not return a result.",
    # general
    "general.clarify": (
        "Please tell us more about your request, including the order number if it concerns an order."
    ),
    "general.unable": "We're unable to process your request right now. Please try again later or contact support.",
})

CATALOG = Catalog({"en": EN})
