"""SupportOps customer-facing sentences (D65): the only place that holds their words.

The composer picks message ids and trusted facts; English is the only catalogue now. A new locale
(FI, SV) adds its templates here. Safety and financial texts need a human check before translation.
"""

from types import MappingProxyType

from hermes_capabilities.messages import Catalog

_NOT_NOTIFIED = "No person is confirmed as notified."
# for a "not found" that stands beside a named order: it must not read as a statement about that order
_KEEPS_CONFIRMED = " This does not change the confirmed information about any order named in this reply."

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
    # a "not found" speaks of the number that was checked, which need not be the one asked about
    "order.not_found": (
        "For the order number that was checked, we could not find a matching order on your account. "
        "This says nothing about any other order number."
    ),
    "order.not_found_some": (
        "At least one order number that was checked did not match an order on your account." + _KEEPS_CONFIRMED
    ),
    "order.unavailable": "We could not retrieve the order information right now.",
    "order.unavailable_some": "At least one attempt to retrieve order information did not succeed.",
    "tracking.in_transit": "The shipment for order {order} is in transit.",
    "tracking.delivered": "The shipment for order {order} is delivered.",
    "tracking.other": "There is a shipment record for order {order}.",
    "tracking.number": "Tracking number for order {order}: {number}.",
    "tracking.updated": "Last shipment update for order {order}: {date}.",
    "tracking.not_shipped": "Order {order} is not shipped yet.",
    "tracking.no_shipment": "Order {order} has no shipment.",
    # customer profile
    "customer.found": "We found your profile.",
    "customer.not_found": "We could not find a profile for the customer reference that was checked.",
    "customer.unavailable": "We could not retrieve the profile information right now.",
    # refund policy assessment (never a refund action: the platform has none). A result names the order
    # it was verified for: the one checked need not be the one asked about.
    "refund.allow": (
        "Under our current refund policy, order {order} meets the refund conditions. "
        "This is an eligibility assessment only; no refund has been issued yet."
    ),
    "refund.deny": "Under our current refund policy, order {order} does not meet the refund conditions.",
    "refund.exception_eligible": (
        "The standard refund period for order {order} has expired, but it falls within the "
        "period in which an exception may be considered. No exception has been "
        "approved and no refund has been issued."
    ),
    "refund.human_review": (
        "An automatic decision is not possible for order {order} and it requires "
        "additional review. This is not a final decision."
    ),
    "refund.needs_order_number": (
        "To check refund eligibility we need your order number. No refund decision has been made."
    ),
    "refund.order_conflict": (
        "The order number in your request is ambiguous. Please confirm it. No refund decision has been made."
    ),
    "refund.order_not_found": (
        "For the order number that was checked, we could not find a matching order on your account. "
        "No refund decision has been made. This says nothing about any other order number."
    ),
    "refund.order_not_found_some": (
        "At least one order number that was checked for a refund did not match an order on your account, "
        "and that check produced no refund decision." + _KEEPS_CONFIRMED
    ),
    "refund.no_decision": (
        "We could not make a final refund decision automatically. This assistant has not issued a refund."
    ),
    "refund.no_decision_order": (
        "We could not make a final refund decision automatically for order {order}, "
        "and this assistant has not issued a refund."
    ),
    "refund.differs": (
        "The refund checks for order {order} gave different results, so no refund decision is stated for it."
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
