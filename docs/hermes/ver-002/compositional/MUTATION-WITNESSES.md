# Compositional Integrity negative controls: witnesses

Written by `mutation_check.py --witnesses`.

## C01-other-sources-ignored — the wording is decided over all sources

```
FAILED tests/outcome_integrity/test_compositional_integrity.py::test_bl3_a_negative_of_one_source_beside_an_order_named_by_another[eligibility-A+lookup-missing]
FAILED tests/outcome_integrity/test_compositional_integrity.py::test_bl3_a_negative_of_one_source_beside_an_order_named_by_another[eligibility-A+tracking-missing]
FAILED tests/outcome_integrity/test_compositional_integrity.py::test_bl3_a_negative_of_one_source_beside_an_order_named_by_another[eligibility-B+lookup-missing]
FAILED tests/outcome_integrity/test_compositional_integrity.py::test_bl3_a_negative_of_one_source_beside_an_order_named_by_another[policy-ticket-A+lookup-missing]
    assert not UNBOUND_SINGULAR & set(said), f"INV-COMP-CROSS-SOURCE {where}"
E   AssertionError: INV-COMP-CROSS-SOURCE calls=[('check_refund_eligibility', 'A'), ('lookup_order', 'missing')] policy=None/classifier
E     Under our current refund policy, order order_001 does not meet the refund conditions.
E     For the order number that was checked, we could not find a matching order on your account. This says nothing about any other order number.
E   assert not (frozenset({'For the order number that was checked, we could not find a matching order on your account. No refund decis...r account. This says nothing about any other order number.', 'We could not retrieve
E    +  where {'For the order number that was checked, we could not find a matching order on your account. This says nothing about any other order number.', 'Under our current refund policy, order order_001 does not meet
```

Single-source checks stay green under this mutant: tests/outcome_integrity/test_subject_binding.py.

## C02-ambiguous-negative-returns — beside a named order a negative does not say 'the order number'

```
FAILED tests/outcome_integrity/test_compositional_integrity.py::test_bl3_a_negative_of_one_source_beside_an_order_named_by_another[eligibility-A+lookup-missing]
FAILED tests/outcome_integrity/test_compositional_integrity.py::test_bl3_a_negative_of_one_source_beside_an_order_named_by_another[eligibility-A+tracking-missing]
FAILED tests/outcome_integrity/test_compositional_integrity.py::test_bl3_a_negative_of_one_source_beside_an_order_named_by_another[eligibility-B+lookup-missing]
FAILED tests/outcome_integrity/test_compositional_integrity.py::test_bl3_a_negative_of_one_source_beside_an_order_named_by_another[policy-ticket-A+lookup-missing]
    assert not UNBOUND_SINGULAR & set(said), f"INV-COMP-CROSS-SOURCE {where}"
E   AssertionError: INV-COMP-CROSS-SOURCE calls=[('check_refund_eligibility', 'A'), ('lookup_order', 'missing')] policy=None/classifier
E     Under our current refund policy, order order_001 does not meet the refund conditions.
E     For the order number that was checked, we could not find a matching order on your account. This says nothing about any other order number.
E   assert not (frozenset({'For the order number that was checked, we could not find a matching order on your account. No refund decis...r account. This says nothing about any other order number.', 'We could not retrieve
E    +  where {'For the order number that was checked, we could not find a matching order on your account. This says nothing about any other order number.', 'Under our current refund policy, order order_001 does not meet
```

## C03-negative-tied-to-confirmed-order — a negative result is never linked to a confirmed order

```
FAILED tests/outcome_integrity/test_compositional_integrity.py::test_bl3_a_negative_of_one_source_beside_an_order_named_by_another[eligibility-A+lookup-missing]
FAILED tests/outcome_integrity/test_compositional_integrity.py::test_bl3_a_negative_of_one_source_beside_an_order_named_by_another[eligibility-A+tracking-missing]
FAILED tests/outcome_integrity/test_compositional_integrity.py::test_bl3_a_negative_of_one_source_beside_an_order_named_by_another[eligibility-B+lookup-missing]
FAILED tests/outcome_integrity/test_compositional_integrity.py::test_bl3_a_negative_of_one_source_beside_an_order_named_by_another[policy-ticket-A+lookup-missing]
    assert not [line for line in said if NEGATION.search(line) and ORDER_ID.search(line)], f"INV-COMP-NO-LINK {where}"
E   AssertionError: INV-COMP-NO-LINK calls=[('check_refund_eligibility', 'A'), ('lookup_order', 'missing')] policy=None/classifier
E     Under our current refund policy, order order_001 does not meet the refund conditions.
E     Order order_001 did not match an order on your account.
E   assert not ['Order order_001 did not match an order on your account.']
```

## C04-confirmed-hidden-by-negative — a negative result does not suppress a confirmed one

```
FAILED tests/outcome_integrity/test_compositional_integrity.py::test_every_ordered_pair_of_checks
FAILED tests/outcome_integrity/test_compositional_integrity.py::test_three_sources_in_one_run[check_refund_eligibility-lookup_order-get_order_tracking]
FAILED tests/outcome_integrity/test_compositional_integrity.py::test_three_sources_in_one_run[check_refund_eligibility-get_order_tracking-lookup_order]
FAILED tests/outcome_integrity/test_compositional_integrity.py::test_three_sources_in_one_run[lookup_order-check_refund_eligibility-get_order_tracking]
    assert set(confirmed) <= set(said), f"INV-COMP-FACTS-KEPT {where}"
E   AssertionError: INV-COMP-FACTS-KEPT calls=[('lookup_order', 'A'), ('lookup_order', 'missing')] policy=None/classifier
E     For the order number that was checked, we could not find a matching order on your account. This says nothing about any other order number.
E   assert {'Order order... 129.99 EUR.'} <= {'For the ord...rder number.'}
E
E     Extra items in the left set:
E     'Order order_001 has been delivered.'
E     'Order order_001 total: 129.99 EUR.'
```

## C05-refund-negative-not-decided — the refund negative is composed too

```
FAILED tests/outcome_integrity/test_compositional_integrity.py::test_bl3_a_negative_of_one_source_beside_an_order_named_by_another[lookup-A+eligibility-missing]
FAILED tests/outcome_integrity/test_compositional_integrity.py::test_bl3_a_negative_of_one_source_beside_an_order_named_by_another[policy-missing+lookup-A]
FAILED tests/outcome_integrity/test_compositional_integrity.py::test_every_ordered_pair_of_checks
FAILED tests/outcome_integrity/test_compositional_integrity.py::test_three_sources_in_one_run[check_refund_eligibility-lookup_order-get_order_tracking]
    assert not UNBOUND_SINGULAR & set(said), f"INV-COMP-CROSS-SOURCE {where}"
E   AssertionError: INV-COMP-CROSS-SOURCE calls=[('lookup_order', 'A'), ('check_refund_eligibility', 'missing')] policy=None/classifier
E     For the order number that was checked, we could not find a matching order on your account. No refund decision has been made. This says nothing about any other order number.
E     Order order_001 has been delivered.
E     Order order_001 total: 129.99 EUR.
E   assert not (frozenset({'For the order number that was checked, we could not find a matching order on your account. No refund decis...r account. This says nothing about any other order number.', 'We could not retrieve
E    +  where {'For the order number that was checked, we could not find a matching order on your account. No refund decision has be...ys nothing about any other order number.', 'Order order_001 has been delivered.', 'Or
```

## C06-unavailable-not-decided — an unknown read result is composed too

```
FAILED tests/outcome_integrity/test_compositional_integrity.py::test_every_ordered_pair_of_checks
FAILED tests/outcome_integrity/test_compositional_integrity.py::test_three_sources_in_one_run[check_refund_eligibility-lookup_order-get_order_tracking]
FAILED tests/outcome_integrity/test_compositional_integrity.py::test_three_sources_in_one_run[check_refund_eligibility-get_order_tracking-lookup_order]
FAILED tests/outcome_integrity/test_compositional_integrity.py::test_three_sources_in_one_run[lookup_order-check_refund_eligibility-get_order_tracking]
    assert not UNBOUND_SINGULAR & set(said), f"INV-COMP-CROSS-SOURCE {where}"
E   AssertionError: INV-COMP-CROSS-SOURCE calls=[('check_refund_eligibility', 'A'), ('lookup_order', 'unknown')] policy=None/classifier
E     Under our current refund policy, order order_001 does not meet the refund conditions.
E     We could not retrieve the order information right now.
E   assert not (frozenset({'For the order number that was checked, we could not find a matching order on your account. No refund decis...r account. This says nothing about any other order number.', 'We could not retrieve
E    +  where {'Under our current refund policy, order order_001 does not meet the refund conditions.', 'We could not retrieve the order information right now.'} = set(['Under our current refund policy, order order_001 d
```
