"""Negative controls of Compositional Integrity (D119, BL-3)."""

CAP = "src/hermes_capabilities/supportops/capability.py"
TPL = "src/hermes_capabilities/supportops/templates.py"
MATRIX = ["tests/outcome_integrity/test_compositional_integrity.py"]
ONE_SOURCE = ["tests/outcome_integrity/test_subject_binding.py"]


def mutant(ident, guarantee, edits, expect, blind=()):
    return {"id": ident, "guarantee": guarantee, "edits": edits, "tests": MATRIX, "expect": expect,
            "blind": list(blind)}


_DECIDED = "    return [Message(_BESIDE_NAMED_ORDER[m.id]) if m.id in _BESIDE_NAMED_ORDER else m for m in lines]\n"

MUTANTS = [
    mutant("C01-other-sources-ignored", "the wording is decided over all sources", [
        (CAP, "lines = _compositional([*(policy or _eligibility_messages(records)), *_read_messages(records)])",
         "lines = [*_compositional(list(policy or _eligibility_messages(records))), "
         "*_compositional(_read_messages(records))]"),
    ], "INV-COMP-CROSS-SOURCE", blind=ONE_SOURCE),
    mutant("C02-ambiguous-negative-returns", "beside a named order a negative does not say 'the order number'", [
        (TPL,
         '        "At least one order number that was checked did not match an order on your account." + _KEEPS_CONFIRMED\n',
         '        "For the order number that was checked, we could not find a matching order on your account. "\n'
         '        "This says nothing about any other order number."\n'),
    ], "INV-COMP-CROSS-SOURCE"),
    mutant("C03-negative-tied-to-confirmed-order", "a negative result is never linked to a confirmed order", [
        (CAP, _DECIDED,
         "    named = next(m.params['order'] for m in lines if 'order' in m.params)\n"
         "    return [m if m.id not in _BESIDE_NAMED_ORDER else\n"
         "            Message('order.not_found_some', {'order': named}) if m.id == 'order.not_found' else\n"
         "            Message(_BESIDE_NAMED_ORDER[m.id]) for m in lines]\n"),
        (TPL,
         '        "At least one order number that was checked did not match an order on your account." + _KEEPS_CONFIRMED\n',
         '        "Order {order} did not match an order on your account."\n'),
    ], "INV-COMP-NO-LINK"),
    mutant("C04-confirmed-hidden-by-negative", "a negative result does not suppress a confirmed one", [
        (CAP, "    for operation, facts in orders:\n", "    for operation, facts in ([] if missing else orders):\n"),
    ], "INV-COMP-FACTS-KEPT"),
    mutant("C05-refund-negative-not-decided", "the refund negative is composed too", [
        (CAP, '    "refund.order_not_found": "refund.order_not_found_some",\n', ""),
    ], "INV-COMP-CROSS-SOURCE"),
    mutant("C06-unavailable-not-decided", "an unknown read result is composed too", [
        (CAP, '    "order.unavailable": "order.unavailable_some",\n', ""),
    ], "INV-COMP-CROSS-SOURCE"),
]
