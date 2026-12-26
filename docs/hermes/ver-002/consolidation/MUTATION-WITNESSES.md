# Named-unknown negative controls: witnesses

Written by `mutation_check.py --witnesses`.

## N01-J1-both-unknowns — a named order with an unknown result counts as named (reviewer's J1)

```
FAILED tests/outcome_integrity/test_named_unknown_composition.py::test_beside_a_named_unknown_result[policy_error-no-decision-lookup-missing]
FAILED tests/outcome_integrity/test_named_unknown_composition.py::test_beside_a_named_unknown_result[policy_error-no-decision-lookup-foreign]
FAILED tests/outcome_integrity/test_named_unknown_composition.py::test_beside_a_named_unknown_result[policy_error-no-decision-tracking-missing]
FAILED tests/outcome_integrity/test_named_unknown_composition.py::test_beside_a_named_unknown_result[policy_error-no-decision-eligibility-missing]
    assert unbound <= UNBOUND_BESIDE_NAMED, f"INV-NAMED-CROSS-SOURCE {where}"
E   AssertionError: INV-NAMED-CROSS-SOURCE calls=[('check_refund_eligibility', 'order_001'), ('lookup_order', 'order_0001')] policy=None
E     We could not make a final refund decision automatically for order order_001, and this assistant has not issued a refund.
E     For the order number that was checked, we could not find a matching order on your account. This says nothing about any other order number.
E   assert {'For the ord...rder number.'} <= frozenset({'A...t now.', ...})
E
E     Extra items in the left set:
E     'For the order number that was checked, we could not find a matching order on your account. This says nothing about any other order number.'
```

The 13 earlier test files stay green under this mutant.

## N02-J1-differs-only — refund.differs names its order

```
FAILED tests/outcome_integrity/test_named_unknown_composition.py::test_beside_a_named_unknown_result[policy_error-differs-lookup-missing]
FAILED tests/outcome_integrity/test_named_unknown_composition.py::test_beside_a_named_unknown_result[policy_error-differs-lookup-foreign]
FAILED tests/outcome_integrity/test_named_unknown_composition.py::test_beside_a_named_unknown_result[policy_error-differs-tracking-missing]
FAILED tests/outcome_integrity/test_named_unknown_composition.py::test_beside_a_named_unknown_result[policy_error-differs-eligibility-missing]
    assert unbound <= UNBOUND_BESIDE_NAMED, f"INV-NAMED-CROSS-SOURCE {where}"
E   AssertionError: INV-NAMED-CROSS-SOURCE calls=[('check_refund_eligibility', 'order_008'), ('check_refund_eligibility', 'order_008'), ('lookup_order', 'order_0001')] policy=None
E     The refund checks for order order_008 gave different results, so no refund decision is stated for it.
E     For the order number that was checked, we could not find a matching order on your account. This says nothing about any other order number.
E   assert {'For the ord...rder number.'} <= frozenset({'A...t now.', ...})
E
E     Extra items in the left set:
E     'For the order number that was checked, we could not find a matching order on your account. This says nothing about any other order number.'
```

The 13 earlier test files stay green under this mutant.

## N03-J1-no-decision-only — refund.no_decision_order names its order

```
FAILED tests/outcome_integrity/test_named_unknown_composition.py::test_beside_a_named_unknown_result[policy_error-no-decision-lookup-missing]
FAILED tests/outcome_integrity/test_named_unknown_composition.py::test_beside_a_named_unknown_result[policy_error-no-decision-lookup-foreign]
FAILED tests/outcome_integrity/test_named_unknown_composition.py::test_beside_a_named_unknown_result[policy_error-no-decision-tracking-missing]
FAILED tests/outcome_integrity/test_named_unknown_composition.py::test_beside_a_named_unknown_result[policy_error-no-decision-eligibility-missing]
    assert unbound <= UNBOUND_BESIDE_NAMED, f"INV-NAMED-CROSS-SOURCE {where}"
E   AssertionError: INV-NAMED-CROSS-SOURCE calls=[('check_refund_eligibility', 'order_001'), ('lookup_order', 'order_0001')] policy=None
E     We could not make a final refund decision automatically for order order_001, and this assistant has not issued a refund.
E     For the order number that was checked, we could not find a matching order on your account. This says nothing about any other order number.
E   assert {'For the ord...rder number.'} <= frozenset({'A...t now.', ...})
E
E     Extra items in the left set:
E     'For the order number that was checked, we could not find a matching order on your account. This says nothing about any other order number.'
```

The 13 earlier test files stay green under this mutant.
