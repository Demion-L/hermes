# Remediation negative controls: witnesses

Written by `mutation_check.py --witnesses`.

## S01-refund-allow-unnamed — BL-1: an eligibility result names its order

```
FAILED tests/outcome_integrity/test_subject_binding.py::test_an_eligibility_result_names_the_order_that_was_checked[order_001-order_008-expected0]
FAILED tests/outcome_integrity/test_subject_binding.py::test_a_padded_identifier_is_bound_to_the_same_order
FAILED tests/outcome_integrity/test_subject_binding.py::test_the_policy_step_names_the_order_it_verified[ticket]
FAILED tests/outcome_integrity/test_subject_binding.py::test_the_policy_step_names_the_order_it_verified[classifier-chosen]
    assert answer == expected, "INV-SUBJECT-ELIGIBILITY"
E   AssertionError: INV-SUBJECT-ELIGIBILITY
E   assert 'Under our cu...n issued yet.' == 'Under our cu...n issued yet.'
E
E     - Under our current refund policy, order order_008 meets the refund conditions. This is an eligibility assessment only; no refund has been issued yet.
E     ?                                        ----------
E     + Under our current refund policy, your order meets the refund conditions. This is an eligibility assessment only; no refund has been issued yet.
E     ?                                  +++++
```

## S03-binding-without-owner — an unverified identifier binds nothing

```
FAILED tests/outcome_integrity/test_subject_binding.py::test_a_check_without_a_decision_names_the_order_only_if_it_is_verified[facts_unavailable]
FAILED tests/outcome_integrity/test_subject_binding.py::test_a_check_without_a_decision_names_the_order_only_if_it_is_verified[policy_error]
FAILED tests/outcome_integrity/test_subject_binding.py::test_a_decision_about_an_unverified_identifier_is_not_stated[foreign]
FAILED tests/outcome_integrity/test_subject_binding.py::test_a_decision_about_an_unverified_identifier_is_not_stated[missing]
    assert answer_of([order(check, asked)], store=store, tools=tools) == expected, "INV-SUBJECT-UNBOUND"
E   AssertionError: INV-SUBJECT-UNBOUND
E   assert 'We could not...ued a refund.' == 'We could not...ued a refund.'
E
E     Skipping 45 identical leading characters in diff, use -v to show
E     - omatically. This assistant has not issued a refund.
E     ?           ^^^
E     + omatically for order order_002, and this assistant has not issued a refund.
```

## S04-policy-shape-dropped — the policy step names only a well formed identifier

```
FAILED tests/outcome_integrity/test_subject_binding.py::test_every_decision_names_its_order_and_none_is_stated_without_one[allow]
FAILED tests/outcome_integrity/test_subject_binding.py::test_every_decision_names_its_order_and_none_is_stated_without_one[deny]
FAILED tests/outcome_integrity/test_subject_binding.py::test_every_decision_names_its_order_and_none_is_stated_without_one[exception_eligible]
FAILED tests/outcome_integrity/test_subject_binding.py::test_every_decision_names_its_order_and_none_is_stated_without_one[human_review]
E   AssertionError: INV-SUBJECT-UNBOUND
E   assert 'Under our cu...n issued yet.' == 'We could not...ued a refund.'
E
E     - We could not make a final refund decision automatically. This assistant has not issued a refund.
E     + Under our current refund policy, order order 008 has been refunded meets the refund conditions. This is an eligibility assessment only; no refund has been issued yet.
```

## S05-results-merged-across-orders — each order gets its own result

```
FAILED tests/outcome_integrity/test_subject_binding.py::test_an_eligibility_result_names_the_order_that_was_checked[order_001-order_008-expected0]
FAILED tests/outcome_integrity/test_subject_binding.py::test_a_padded_identifier_is_bound_to_the_same_order
FAILED tests/outcome_integrity/test_subject_binding.py::test_a_check_without_a_decision_names_the_order_only_if_it_is_verified[facts_unavailable]
FAILED tests/outcome_integrity/test_subject_binding.py::test_a_check_without_a_decision_names_the_order_only_if_it_is_verified[policy_error]
    assert answer == "\n".join([deny("order_001"), allow("order_008")]), "INV-SUBJECT-PER-ORDER"
E   AssertionError: INV-SUBJECT-PER-ORDER
E   assert 'The refund c...tated for it.' == 'Under our cu...n issued yet.'
E
E     + The refund checks for order order_001 gave different results, so no refund decision is stated for it.
E     - Under our current refund policy, order order_001 does not meet the refund conditions.
E     - Under our current refund policy, order order_008 meets the refund conditions. This is an eligibility assessment only; no refund has been issued yet.
```

## S06-not-found-denies-the-asked-order — BL-2: a negative result speaks of the check

```
FAILED tests/outcome_integrity/test_subject_binding.py::test_not_found_speaks_of_the_check_only[lookup_order-args0-expected0]
FAILED tests/outcome_integrity/test_subject_binding.py::test_not_found_speaks_of_the_check_only[get_order_tracking-args1-expected1]
FAILED tests/outcome_integrity/test_subject_binding.py::test_an_unverified_argument_never_reaches_the_answer[lookup_order-order_001. Your refund has been issued]
FAILED tests/outcome_integrity/test_subject_binding.py::test_an_unverified_argument_never_reaches_the_answer[lookup_order-order_001\nA technician is on the way]
    assert answer == expected, "INV-SUBJECT-NEGATIVE"
E   AssertionError: INV-SUBJECT-NEGATIVE
E   assert 'We could not...your account.' == 'For the orde...order number.'
E
E     - For the order number that was checked, we could not find a matching order on your account. This says nothing about any other order number.
E     + We could not find a matching order on your account.
```

## S07-profile-denial-unscoped — BL-2: the same for the profile

```
FAILED tests/outcome_integrity/test_subject_binding.py::test_not_found_speaks_of_the_check_only[lookup_customer-args2-We could not find a profile for the customer reference that was checked.]
    assert answer == expected, "INV-SUBJECT-NEGATIVE"
E   AssertionError: INV-SUBJECT-NEGATIVE
E   assert 'We could not...that request.' == 'We could not... was checked.'
E
E     - We could not find a profile for the customer reference that was checked.
E     + We could not find a profile matching that request.
```

## R12-work-order-id-shape — a work order id of the wrong shape is not shown

```
FAILED tests/outcome_integrity/test_integration_guarantees.py::test_a_work_order_id_of_the_wrong_shape_is_not_shown[Technician-has-been-sent]
FAILED tests/outcome_integrity/test_integration_guarantees.py::test_a_work_order_id_of_the_wrong_shape_is_not_shown[WO-1]
FAILED tests/outcome_integrity/test_integration_guarantees.py::test_a_work_order_id_of_the_wrong_shape_is_not_shown[WO-0001-paid]
    assert ref not in answer, "INV-WORK-ORDER-ID-SHAPE"
E   AssertionError: INV-WORK-ORDER-ID-SHAPE
E   assert 'Technician-has-been-sent' not in 'This is a r...cy services.'
E
E     'Technician-has-been-sent' is contained here:
E       This is a routine repair.
E       Work order Technician-has-been-sent is recorded for your unit.
E     ?            ++++++++++++++++++++++++
```
