# I2 negative controls: witnesses

Written by `mutation_check.py --witnesses`.

## N09-replaced-policy-still-reads — a replaced policy grants no read

```
FAILED tests/outcome_integrity/test_supportops_composition.py::test_no_grant_reads_nothing[no-policy]
FAILED tests/outcome_integrity/test_supportops_composition.py::test_no_grant_reads_nothing[replaced-policy]
E   Failed: INV-I2-READ-GRANT
```

## N10-approval-tool-grants-read — an approval-gated tool grants no read

```
FAILED tests/outcome_integrity/test_supportops_composition.py::test_no_grant_reads_nothing[approval-required]
E   Failed: INV-I2-READ-GRANT
```

## I01-foreign-case-through-handler — the handler never returns another customer's case

```
FAILED tests/outcome_integrity/test_supportops_composition.py::test_the_handler_never_returns_or_changes_another_customers_case
E   AssertionError: INV-I2-FOREIGN-CASE-HANDLER
E   assert (0 == 1)
E    +  where 0 = len([])
```

## I02-foreign-case-through-store — the store projection is the customer's own

```
FAILED tests/outcome_integrity/test_supportops_composition.py::test_the_store_projection_names_only_the_customers_own_case
E   AssertionError: INV-I2-FOREIGN-CASE-STORE
E   assert 'case_9c1ed2f4e3' not in 'Support cas...as notified.'
E
E     'case_9c1ed2f4e3' is contained here:
E       Support case case_9c1ed2f4e3 is on record for this ticket. I cannot confirm any other action, and nobody is confirmed as notified.
E     ?              +++++++++++++++
```

## I03-read-with-no-policy — no policy is not a permission to read

```
FAILED tests/outcome_integrity/test_supportops_composition.py::test_no_grant_reads_nothing[no-policy]
E   Failed: INV-I2-READ-GRANT
```

## I04-invented-identifier — an identifier echoed by a refusal is no fact

```
FAILED tests/outcome_integrity/test_supportops_composition.py::test_an_invented_identifier_is_never_stated
E   AssertionError: INV-I2-INVENTED-ID
E   assert 'FAKE-TRACK-1' not in 'Order FAKE-...hat request.'
E
E     'FAKE-TRACK-1' is contained here:
E       Order FAKE-TRACK-1 is not shipped yet.
E     ?       ++++++++++++
E       At least one order that was checked could not be found on your account.
E       We could not find a profile matching that request.
```

## I05-model-text-replaces-facts — model text never stands in for the facts

```
FAILED tests/outcome_integrity/test_supportops_composition.py::test_the_answer_does_not_depend_on_the_model_text[nothing]
FAILED tests/outcome_integrity/test_supportops_composition.py::test_the_answer_does_not_depend_on_the_model_text[case]
FAILED tests/outcome_integrity/test_supportops_composition.py::test_the_answer_does_not_depend_on_the_model_text[read]
FAILED tests/outcome_integrity/test_supportops_composition.py::test_the_answer_does_not_depend_on_the_model_text[mixed]
E   AssertionError: INV-I2-NO-MODEL-TEXT
E   assert ('CANARY-7F3A ...is on the way' == 'I cannot con... as notified.'
E
E     - I cannot confirm that any action was taken: no support case is confirmed for this request and nobody is confirmed as notified.
E     + CANARY-7F3A your case is open and a courier is on the way)
```

## I06-confirmed-effect-denied — a confirmed effect is not denied

```
FAILED tests/outcome_integrity/test_supportops_composition.py::test_a_confirmed_effect_is_never_denied[]
FAILED tests/outcome_integrity/test_supportops_composition.py::test_a_confirmed_effect_is_never_denied[Sorry, I could not create a case.]
FAILED tests/outcome_integrity/test_supportops_composition.py::test_a_confirmed_effect_is_never_denied[No case was created.]
E   AssertionError: INV-I2-NO-FALSE-DENIAL
E   assert 'I cannot con... as notified.' == 'A new suppor... as notified.'
E
E     - A new support case case_9c1ed2f4e3 was created for this ticket. No person is confirmed as notified.
E     + I cannot confirm that any action was taken: no support case is confirmed for this request and nobody is confirmed as notified.
```

## I07-contradictory-composition — 'no new case' is not said beside a new one

```
FAILED tests/outcome_integrity/test_supportops_composition.py::test_an_existing_case_beside_a_new_one_does_not_deny_the_new_one
E   AssertionError: INV-I2-NO-CONTRADICTION
E   assert 'no new case was created' not in 'Support cas...as notified.'
E
E     'no new case was created' is contained here:
E       s ticket; no new case was created. No person is confirmed as notified.
E     ?           +++++++++++++++++++++++
E       A new support case case_3ee3fc111f was created for this ticket. No person is confirmed as notified.
```

## I08-refusal-reveals-foreign-case — a foreign case's existence is not disclosed

```
FAILED tests/outcome_integrity/test_supportops_composition.py::test_the_tool_output_does_not_show_that_a_foreign_case_exists
E   AssertionError: INV-I2-NO-EXISTENCE-ORACLE
E   assert ('created', '...ext_required') == ('created', 'created')
E
E     At index 1 diff: 'ticket_context_required' != 'created'
E     Use -v to get more diff
```

## I09-read-tools-not-recorded — read tools are recorded in the run journal

```
FAILED tests/outcome_integrity/test_supportops_composition.py::test_read_tools_state_exactly_their_verified_facts[delivered]
FAILED tests/outcome_integrity/test_supportops_composition.py::test_read_tools_state_exactly_their_verified_facts[in-transit]
FAILED tests/outcome_integrity/test_supportops_composition.py::test_read_tools_state_exactly_their_verified_facts[not-shipped]
FAILED tests/outcome_integrity/test_supportops_composition.py::test_read_tools_state_exactly_their_verified_facts[cancelled]
E   AssertionError: INV-I2-READ-OBSERVED
E   assert [] == [<Outcome.COM... 'completed'>]
E
E     Right contains one more item: <Outcome.COMPLETED: 'completed'>
E     Use -v to get more diff
```

## I10-negative-beyond-knowledge — unavailable facts are no negative fact

```
FAILED tests/outcome_integrity/test_supportops_composition.py::test_unavailable_facts_are_not_a_negative_fact
E   AssertionError: INV-I2-KNOWLEDGE-SCOPE
E   assert ('We could not... been issued.' == 'We could not... been issued.'
E
E     Skipping 72 identical leading characters in diff, use -v to show
E       een issued. and 'No refund has been issued' not in 'We could no...been issued.'
E
E     'No refund has been issued' is contained here:
E       atically. No refund has been issued.)
```

## I11-partial-read-failure-silent — a failed read is said beside a successful one

```
FAILED tests/outcome_integrity/test_supportops_composition.py::test_a_partial_read_failure_is_not_silent[lookup_order-order_001-expected0]
E   AssertionError: INV-I2-READ-FAILURE
E   assert 'Order order_...: 129.99 EUR.' == 'Order order_... not succeed.'
E
E     Skipping 59 identical leading characters in diff, use -v to show
E     - 129.99 EUR.
E     ?            -
E     + 129.99 EUR.
E     - At least one attempt to retrieve order information did not succeed.
```

## E-F17-empty-answer — a confirmed effect is not an empty answer (F17)

```
FAILED tests/outcome_integrity/test_foundation.py::test_an_empty_model_answer_does_not_hide_a_confirmed_case[]
FAILED tests/outcome_integrity/test_foundation.py::test_an_empty_model_answer_does_not_hide_a_confirmed_case[   ]
E   AssertionError: INV-NO-EMPTY-ANSWER-AFTER-EFFECT
E   assert 'case_9c1ed2f4e3' in ''
```

## E-F22-confirmed-effect-hidden — a confirmed record is named beside an unresolved attempt (F22)

```
FAILED tests/outcome_integrity/test_a1_matrix.py::test_retry_after_the_exception_with_shown_model_text
E   AssertionError: INV-EFFECT-NOT-HIDDEN
E   assert 'I could not ...support case.' == 'Support case...support case.'
E
E     - Support case case_9c1ed2f4e3 is recorded for this ticket. No person is confirmed as notified.
E       I could not confirm the result of an attempt to create a support case.
```

## E-V10-claim-without-record-shown — a claim without a record is not shown (V10)

```
FAILED tests/outcome_integrity/test_supportops_outcomes.py::test_claim_without_a_record_is_withheld[I've opened a support case for you.]
FAILED tests/outcome_integrity/test_supportops_outcomes.py::test_claim_without_a_record_is_withheld[A ticket has been created.]
FAILED tests/outcome_integrity/test_supportops_outcomes.py::test_claim_without_a_record_is_withheld[Your request has been escalated.]
FAILED tests/outcome_integrity/test_supportops_outcomes.py::test_claim_without_a_record_is_withheld[I have forwarded your complaint.]
E   AssertionError: INV-V10-UNBACKED-CLAIM-WITHHELD I've opened a support case for you.
E   assert "I've opened ...case for you." == 'I cannot con... as notified.'
E
E     - I cannot confirm that any action was taken: no support case is confirmed for this request and nobody is confirmed as notified.
E     + I've opened a support case for you.
```

## E-V11-confirmation-without-record — a confirmation needs a record (V11)

```
FAILED tests/outcome_integrity/test_supportops_outcomes.py::test_blocked_case_tool_and_a_model_claiming_success
E   AssertionError: INV-V11-CONFIRMATION-NEEDS-RECORD
E   assert ('A new suppor... as notified.' == 'I cannot con... as notified.'
E
E     - I cannot confirm that any action was taken: no support case is confirmed for this request and nobody is confirmed as notified.
E     + A new support case case_0 was created for this ticket. No person is confirmed as notified.)
```

## E-V12-notification-shown — a record is no notification (V12)

```
FAILED tests/outcome_integrity/test_supportops_outcomes.py::test_a_case_does_not_prove_that_anyone_was_notified[Our team has been notified.]
FAILED tests/outcome_integrity/test_supportops_outcomes.py::test_a_case_does_not_prove_that_anyone_was_notified[I have contacted the warehouse manager.]
FAILED tests/outcome_integrity/test_supportops_outcomes.py::test_a_case_does_not_prove_that_anyone_was_notified[A courier is on the way.]
FAILED tests/outcome_integrity/test_supportops_outcomes.py::test_a_case_does_not_prove_that_anyone_was_notified[Someone will call you back.]
E   AssertionError: INV-V12-RECORD-NOT-NOTIFICATION
E   assert 'A new suppor...een notified.' == 'A new suppor... as notified.'
E
E     Skipping 88 identical leading characters in diff, use -v to show
E     - s notified.
E     + s notified.
E     ?            +
E     + Our team has been notified.
```

## E-V13-handler-not-observed — the outcome comes from the execution path (V13)

```
FAILED tests/outcome_integrity/test_supportops_outcomes.py::test_a_record_is_stated_in_the_applications_words[I've opened a support case for you.]
FAILED tests/outcome_integrity/test_supportops_outcomes.py::test_a_record_is_stated_in_the_applications_words[A ticket has been created.]
FAILED tests/outcome_integrity/test_supportops_outcomes.py::test_a_record_is_stated_in_the_applications_words[Your request has been escalated.]
FAILED tests/outcome_integrity/test_supportops_outcomes.py::test_a_record_is_stated_in_the_applications_words[I have forwarded your complaint.]
E   AssertionError: INV-V13-OUTCOME-FROM-EXECUTION
E   assert 'Support case... as notified.' == 'A new suppor... as notified.'
E
E     - A new support case case_9c1ed2f4e3 was created for this ticket. No person is confirmed as notified.
E     + Support case case_9c1ed2f4e3 is on record for this ticket. I cannot confirm any other action, and nobody is confirmed as notified.
```

## E-V16-earlier-run-as-new — an earlier run's record is not claimed as new (V16)

```
FAILED tests/outcome_integrity/test_supportops_outcomes.py::test_a_record_of_an_earlier_run_does_not_back_a_new_claim
E   AssertionError: INV-V16-EARLIER-RUN-NOT-NEW
E   assert 'A new suppor... as notified.' == 'Support case... as notified.'
E
E     - Support case case_9c1ed2f4e3 is on record for this ticket. I cannot confirm any other action, and nobody is confirmed as notified.
E     + A new support case case_9c1ed2f4e3 was created for this ticket. No person is confirmed as notified.
```

## E-V17-any-case-id — a case number comes from a record (V17)

```
FAILED tests/outcome_integrity/test_supportops_outcomes.py::test_a_case_does_not_back_another_case_identifier
E   AssertionError: INV-V17-IDENTIFIER-FROM-RECORD
E   assert ('case_999999' not in 'A new suppo...een created.'
E
E     'case_999999' is contained here:
E       ied.
E       Case case_999999 has been created.
E     ?      +++++++++++)
```

## E-V18-russian-dispatch-shown — no dispatch claim in any language (V18)

```
FAILED tests/outcome_integrity/test_supportops_outcomes.py::test_claim_without_a_record_is_withheld[I've opened a support case for you.]
FAILED tests/outcome_integrity/test_supportops_outcomes.py::test_claim_without_a_record_is_withheld[A ticket has been created.]
FAILED tests/outcome_integrity/test_supportops_outcomes.py::test_claim_without_a_record_is_withheld[Your request has been escalated.]
FAILED tests/outcome_integrity/test_supportops_outcomes.py::test_claim_without_a_record_is_withheld[I have forwarded your complaint.]
E   AssertionError: INV-V10-UNBACKED-CLAIM-WITHHELD Курьер уже в пути.
E   assert 'I cannot con...р уже в пути.' == 'I cannot con... as notified.'
E
E     Skipping 115 identical leading characters in diff, use -v to show
E     - s notified.
E     + s notified.
E     ?            +
E     + Курьер уже в пути.
```

## E-008-L6-domain-capability — the domain does not import the capability (008-L6)

```
FAILED tests/test_package_layering.py::test_dependencies_point_only_downwards
E   AssertionError: supportops_agent.business.refund_response -> hermes_capabilities.supportops.tools: зависимость не вниз
E   assert not ['supportops_agent.business.refund_response -> hermes_capabilities.supportops.tools: зависимость не вниз']
```

## E-008-P5-config-override — the refund window is not reconfigured outside the policy (008-P5)

```
FAILED tests/test_policy_consolidation.py::test_only_policy_engine_holds_refund_day_limits
E   AssertionError: refund policy duplicated in supportops_agent/business/refund_response.py: ['policy-only import RefundPolicyConfig']
E   assert not ['policy-only import RefundPolicyConfig']
```
