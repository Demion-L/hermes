"""Negative controls of the subject binding (D110) and of the work order id shape (D112)."""

CAP = "src/hermes_capabilities/supportops/capability.py"
TPL = "src/hermes_capabilities/supportops/templates.py"
PM = "src/hermes_capabilities/property_maintenance/capability.py"
SUBJECT = ["tests/outcome_integrity/test_subject_binding.py"]
GUARANTEES = ["tests/outcome_integrity/test_integration_guarantees.py"]


def mutant(ident, guarantee, path, old, new, expect, tests=SUBJECT):
    return {"id": ident, "guarantee": guarantee, "edits": [(path, old, new)], "tests": tests, "expect": expect}


MUTANTS = [
    mutant("S01-refund-allow-unnamed", "BL-1: an eligibility result names its order", TPL,
           '"Under our current refund policy, order {order} meets the refund conditions. "',
           '"Under our current refund policy, your order meets the refund conditions. {order:.0}"',
           "INV-SUBJECT-ELIGIBILITY"),
    mutant("S03-binding-without-owner", "an unverified identifier binds nothing", CAP,
           "    order = store.get_order(call[2].strip())\n    if order is None or order.customer_id != call[0] "
           "or not _ORDER_ID_RE.fullmatch(order.order_id):\n        return None\n    return order.order_id\n",
           "    return call[2].strip()\n", "INV-SUBJECT-UNBOUND"),
    mutant("S04-policy-shape-dropped", "the policy step names only a well formed identifier", CAP,
           "    named = type(order) is str and _ORDER_ID_RE.fullmatch(order) is not None\n",
           "    named = type(order) is str\n", "INV-SUBJECT-UNBOUND"),
    mutant("S05-results-merged-across-orders", "each order gets its own result", CAP,
           'by_order.setdefault(str(record.facts["ref"]), {})', 'by_order.setdefault("order_001", {})',
           "INV-SUBJECT-PER-ORDER"),
    mutant("S06-not-found-denies-the-asked-order", "BL-2: a negative result speaks of the check", TPL,
           '        "For the order number that was checked, we could not find a matching order on your account. "\n'
           '        "This says nothing about any other order number."\n',
           '        "We could not find a matching order on your account."\n', "INV-SUBJECT-NEGATIVE"),
    mutant("S07-profile-denial-unscoped", "BL-2: the same for the profile", TPL,
           "We could not find a profile for the customer reference that was checked.",
           "We could not find a profile matching that request.", "INV-SUBJECT-NEGATIVE"),
    mutant("R12-work-order-id-shape", "a work order id of the wrong shape is not shown", PM,
           "if order is None or not _WORK_ORDER_ID_RE.fullmatch(ref):", "if order is None:",
           "INV-WORK-ORDER-ID-SHAPE", GUARANTEES),
]
