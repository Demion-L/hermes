"""Negative controls of the named-unknown coverage (D127, D128): the reviewer's J1 and its parts."""

CAP = "src/hermes_capabilities/supportops/capability.py"
TPL = "src/hermes_capabilities/supportops/templates.py"
NEW = ["tests/outcome_integrity/test_named_unknown_composition.py"]
# every outcome_integrity test that existed before this consolidation
BEFORE = sorted(
    f"tests/outcome_integrity/{name}.py" for name in (
        "test_a1_matrix", "test_case_repeat", "test_compositional_integrity", "test_evaluation_fake_replay",
        "test_foundation", "test_integration_guarantees", "test_property_composition",
        "test_property_dev_scenarios", "test_property_outcomes", "test_subject_binding",
        "test_supportops_composition", "test_supportops_dev_scenarios", "test_supportops_outcomes",
    ))

_NAMED = '    if not any("order" in m.params for m in lines):\n'


def _ignoring(*ids):
    excluded = ", ".join(repr(i) for i in ids)
    return [(CAP, _NAMED,
             f'    if not any("order" in m.params and m.id not in ({excluded},)\n'
             "               for m in lines):\n")]


def mutant(ident, guarantee, edits, expect):
    return {"id": ident, "guarantee": guarantee, "edits": edits, "tests": NEW, "expect": expect, "blind": BEFORE}


MUTANTS = [
    mutant("N01-J1-both-unknowns", "a named order with an unknown result counts as named (reviewer's J1)",
           _ignoring("refund.no_decision_order", "refund.differs"), "INV-NAMED-CROSS-SOURCE"),
    mutant("N02-J1-differs-only", "refund.differs names its order",
           _ignoring("refund.differs"), "INV-NAMED-CROSS-SOURCE"),
    mutant("N03-J1-no-decision-only", "refund.no_decision_order names its order",
           _ignoring("refund.no_decision_order"), "INV-NAMED-CROSS-SOURCE"),
]
