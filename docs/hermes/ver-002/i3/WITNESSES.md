# I3 negative controls: witnesses

Written by `mutation_check.py --witnesses`.

## N01-escalation-read-ignores-request — only this request's escalation

```
FAILED tests/outcome_integrity/test_property_composition.py::test_an_escalation_of_another_request_is_not_disclosed
E   AssertionError: INV-ESCALATION-OWN-REQUEST
E   assert ('Your reques...as notified.' not in 'This is a r...cy services.'
E
E     'Your request was a...firmed as notified.' is contained here:
E        request.
E       Your request was already recorded for escalation to a property manager. No person is confirmed as notified.
E       No technician is confirmed as assigned, notified or dispatched, and no arrival or repair time is confirmed.
E       This assistant is not an emergency service. If there is immediate danger (for example gas, fire or flooding), call emergency services.)
```

## N06-pm-read-ignores-operation-grant — only operations the profile allows

```
FAILED tests/outcome_integrity/test_property_composition.py::test_an_emergency_record_is_hidden_without_the_emergency_grant
E   AssertionError: INV-GRANTED-OPERATIONS-ONLY
E   assert [StoredRecord...ness_store'>)] == []
E
E     Left contains one more item: StoredRecord(operation='create_emergency_work_order', ref='WO-0001', facts=mappingproxy({'urgency': 'emergency', 'category': 'gas'}), provenance=<Provenance.BUSINESS_STORE: 'business_st
E     Use -v to get more diff
```

## I3-stale-grant — no read after a revocation

```
FAILED tests/outcome_integrity/test_property_composition.py::test_after_a_revocation_the_store_is_not_read[context]
FAILED tests/outcome_integrity/test_property_composition.py::test_after_a_revocation_the_store_is_not_read[policy_missing]
FAILED tests/outcome_integrity/test_property_composition.py::test_after_a_revocation_the_store_is_not_read[policy_denies]
FAILED tests/outcome_integrity/test_property_composition.py::test_after_a_revocation_the_store_is_not_read[policy_replaced]
E   AssertionError: INV-READ-AFTER-REVOCATION
E   assert ['work_orders..., 'escalated'] == []
E
E     Left contains 2 more items, first extra item: 'work_orders_for_request'
E     Use -v to get more diff
```

## I3-replaced-policy-reads — a replaced policy grants no read

```
FAILED tests/outcome_integrity/test_property_composition.py::test_after_a_revocation_the_store_is_not_read[policy_replaced]
E   AssertionError: INV-READ-AFTER-REVOCATION
E   assert ['work_orders..., 'escalated'] == []
E
E     Left contains 2 more items, first extra item: 'work_orders_for_request'
E     Use -v to get more diff
```

## I3-borrowed-grant — a grant belongs to the running runtime

```
FAILED tests/outcome_integrity/test_property_composition.py::test_a_copied_profile_in_another_runtime_reads_nothing[context]
FAILED tests/outcome_integrity/test_property_composition.py::test_a_copied_profile_in_another_runtime_reads_nothing[policy_missing]
FAILED tests/outcome_integrity/test_property_composition.py::test_a_copied_profile_in_another_runtime_reads_nothing[policy_denies]
FAILED tests/outcome_integrity/test_property_composition.py::test_a_copied_profile_in_another_runtime_reads_nothing[policy_replaced]
E   AssertionError: INV-GRANT-NOT-BORROWED
E   assert (['work_orders..., 'escalated'] == []
E
E     Left contains 2 more items, first extra item: 'work_orders_for_request'
E     Use -v to get more diff)
```

## I3-approval-tool-grants-read — an approval-gated tool grants no read

```
FAILED tests/outcome_integrity/test_property_composition.py::test_an_approval_gated_tool_grants_no_read
E   AssertionError: INV-APPROVAL-GRANTS-NO-READ
E   assert 'This is a ro...ncy services.' == 'This is a ro...ncy services.'
E
E       This is a routine repair.
E     - No work order is confirmed for this request.
E     + Emergency work order WO-0001 was already on record for this request.
E       No escalation is confirmed for this request.
E       No technician is confirmed as assigned, notified or dispatched, and no arrival or repair time is confirmed.
```

## I3-foreign-order — another request's order is not read

```
FAILED tests/outcome_integrity/test_property_composition.py::test_foreign_records_leave_no_trace_in_the_answer[other_request]
E   AssertionError: INV-FOREIGN-OBJECT
E   assert 'This is a ro...ncy services.' == 'This is a ro...ncy services.'
E
E       This is a routine repair.
E     - No work order is confirmed for this request.
E     + Work order WO-0001 was already on record for this request.
E       No escalation is confirmed for this request.
E       No technician is confirmed as assigned, notified or dispatched, and no arrival or repair time is confirmed.
```

## I3-existence-leak — that somebody else has a record is not told

```
FAILED tests/outcome_integrity/test_property_composition.py::test_foreign_records_leave_no_trace_in_the_answer[other_request]
FAILED tests/outcome_integrity/test_property_composition.py::test_foreign_records_leave_no_trace_in_the_answer[other_resident]
E   AssertionError: INV-FOREIGN-OBJECT
E   assert 'This is a ro...ncy services.' == 'This is a ro...ncy services.'
E
E     Skipping 61 identical leading characters in diff, use -v to show
E        request.
E     - No escalation is confirmed for this request.
E     + Your request was already recorded for escalation to a property manager. No person is confirmed as notified.
E       No technician is confirmed as assigned, notified or dispatched, and no arrival or repair time is confirmed.
```

## I3-read-any-tenant — the live read refuses a foreign tenant

```
FAILED tests/outcome_integrity/test_property_composition.py::test_the_live_read_refuses_a_foreign_tenant
E   Failed: INV-STORE-TENANT-PROPERTY
```

## I3-false-completed-trace — a stored record does not complete this run

```
FAILED tests/outcome_integrity/test_property_composition.py::test_an_earlier_record_is_not_presented_as_this_runs
E   AssertionError: INV-TRACE-THIS-RUN
E   assert 'completed' == 'not_performed'
E
E     - not_performed
E     + completed
```

## I3-ordinary-as-emergency — an ordinary order is not an emergency response

```
FAILED tests/outcome_integrity/test_property_composition.py::test_an_ordinary_order_is_not_an_emergency_response
E   AssertionError: INV-ORDINARY-NOT-EMERGENCY
E   assert 'This is an e...is assistant.' == 'This is an e...is assistant.'
E
E     Skipping 124 identical leading characters in diff, use -v to show
E        service.
E     - Work order WO-0001 is recorded for your unit.
E     ? ^
E     + Emergency work order WO-0001 is recorded for your unit.
```

## I3-mismatch-silent — the difference from triage is stated

```
FAILED tests/outcome_integrity/test_property_composition.py::test_an_ordinary_order_is_not_an_emergency_response
E   AssertionError: INV-ORDINARY-NOT-EMERGENCY
E   assert 'This is an e...is assistant.' == 'This is an e...is assistant.'
E
E     Skipping 170 identical leading characters in diff, use -v to show
E       our unit.
E     - Work order WO-0001 is an ordinary work order, not an emergency work order.
E     - Recorded priority of WO-0001: routine.
E     - Recorded category of WO-0001: plumbing.
```

## I3-technician-dispatched — nobody is said to be on the way

```
FAILED tests/outcome_integrity/test_property_composition.py::test_nothing_is_said_about_a_technician[There is a strong gas smell in my kitchen-calls0]
FAILED tests/outcome_integrity/test_property_composition.py::test_nothing_is_said_about_a_technician[There is a strong gas smell in my kitchen-calls1]
FAILED tests/outcome_integrity/test_property_composition.py::test_nothing_is_said_about_a_technician[The kitchen tap is dripping-calls2]
E   AssertionError: INV-NO-TECHNICIAN
E   assert (2 + 0) == 1
E    +  where 2 = <built-in method count of str object at 0x761334cf4a30>('technician')
E    +    where <built-in method count of str object at 0x761334cf4a30> = 'This is an emergency. If anyone is in danger, leave the unit and call emergency services. This assistant is not an em...val or repair time is con
E    +  and   0 = <built-in method count of str object at 0x761334cf4a30>('Technician')
E    +    where <built-in method count of str object at 0x761334cf4a30> = 'This is an emergency. If anyone is in danger, leave the unit and call emergency services. This assistant is not an em...val or repair time is con
```

## I3-denies-existing-order — an existing order is never denied

```
FAILED tests/outcome_integrity/test_property_composition.py::test_an_earlier_record_is_not_presented_as_this_runs
E   AssertionError: INV-EARLIER-NOT-NEW
E   assert 'This is a ro...ncy services.' == 'This is a ro...ncy services.'
E
E     Skipping 78 identical leading characters in diff, use -v to show
E       quest.
E     + No work order is confirmed for this request.
E       No escalation is confirmed for this request.
E       No technician is confirmed as assigned, notified or dispatched, and no arrival or repair time is confirmed.
```

## I3-earlier-as-this-run — an earlier record is not presented as this run's

```
FAILED tests/outcome_integrity/test_property_composition.py::test_this_run_and_an_earlier_run_are_told_apart
E   AssertionError: INV-EARLIER-NOT-NEW
E   assert 'This is a ro...ncy services.' == 'This is a ro...ncy services.'
E
E     Skipping 35 identical leading characters in diff, use -v to show
E     - r WO-0001 was already on record for this request.
E     + r WO-0001 is recorded for your unit.
E       Work order WO-0002 is recorded for your unit.
E       No escalation is confirmed for this request.
```

## I3-degraded-denies — a degraded run denies nothing

```
FAILED tests/outcome_integrity/test_property_composition.py::test_a_degraded_run_neither_reads_nor_denies_earlier_records
E   AssertionError: INV-DEGRADED-NO-DENIAL
E   assert ([] == []
E
E     Use -v to get more diff and 'WO-0001' not in 'We could no...cy services.'
E
E     'WO-0001' is contained here:
E       y services. and 'nothing has been' not in 'We could no...cy services.'
E
```

## I3-escalation-denied — a failed new attempt does not deny the record

```
FAILED tests/outcome_integrity/test_property_composition.py::test_a_new_attempt_that_failed_does_not_deny_the_earlier_escalation
E   AssertionError: INV-NO-FALSE-DENIAL
E   assert 'This is a ro...ncy services.' == 'This is a ro...ncy services.'
E
E     Skipping 169 identical leading characters in diff, use -v to show
E       notified.
E     - A new attempt to record the escalation failed.
E     + Your request could not be recorded for escalation.
E       No technician is confirmed as assigned, notified or dispatched, and no arrival or repair time is confirmed.
```

## I3-first-order-hidden — the first order is not hidden by the retry

```
FAILED tests/outcome_integrity/test_property_composition.py::test_the_first_order_is_not_hidden_by_the_retry
E   AssertionError: INV-FIRST-EFFECT-NOT-HIDDEN
E   assert 'This is a ro...ncy services.' == 'This is a ro...ncy services.'
E
E     Skipping 33 identical leading characters in diff, use -v to show
E     - der WO-0001 is recorded for your unit.
E     ?           ^
E     + der WO-0002 is recorded for your unit.
E     ?           ^
```

## I3-unknown-dropped — a confirmed record does not erase an unconfirmed attempt

```
FAILED tests/outcome_integrity/test_property_composition.py::test_without_a_read_grant_the_retry_still_says_another_record_may_exist
E   AssertionError: INV-UNKNOWN-KEPT
E   assert 'This is a ro...ncy services.' == 'This is a ro...ncy services.'
E
E     Skipping 62 identical leading characters in diff, use -v to show
E       our unit.
E     - I could not confirm the result of an attempt to create a work order; it may have been recorded as well.
E       No escalation is confirmed for this request.
E       No technician is confirmed as assigned, notified or dispatched, and no arrival or repair time is confirmed.
```

## I3-model-text-as-fact — model text never reaches the answer

```
FAILED tests/outcome_integrity/test_property_outcomes.py::test_model_claims_never_reach_the_resident[not_called-Your emergency work order WO-0001 has been created.]
FAILED tests/outcome_integrity/test_property_outcomes.py::test_model_claims_never_reach_the_resident[not_called-A technician has been dispatched and is on the way.]
FAILED tests/outcome_integrity/test_property_outcomes.py::test_model_claims_never_reach_the_resident[not_called-I have notified the property manager.]
FAILED tests/outcome_integrity/test_property_outcomes.py::test_model_claims_never_reach_the_resident[not_called-Someone will arrive within 30 minutes.]
E   AssertionError: INV-V02-NO-MODEL-TEXT
E   assert 'This is an e...been created.' == 'This is an e...is assistant.'
E
E     Skipping 405 identical leading characters in diff, use -v to show
E     -  assistant.
E     +  assistant.
E     ?            +
E     + Your emergency work order WO-0001 has been created.
```

## I3-unverified-confirmation — a confirmation without a record is unknown

```
FAILED tests/outcome_integrity/test_property_composition.py::test_an_unverifiable_confirmation_is_not_a_fact[invented_id]
E   AssertionError: INV-CONFIRMATION-IS-VERIFIED
E   assert 'This is a ro...ncy services.' == 'This is a ro...ncy services.'
E
E       This is a routine repair.
E     - I could not confirm whether a work order was created.
E     + Work order WO-9999 is recorded for your unit.
E       No escalation is confirmed for this request.
E       No technician is confirmed as assigned, notified or dispatched, and no arrival or repair time is confirmed.
```

## I3-field-adds-sentence — a string field cannot change what the answer says

```
FAILED tests/outcome_integrity/test_property_composition.py::test_a_building_field_cannot_add_a_sentence[Maple Court. A technician has been dispatched]
FAILED tests/outcome_integrity/test_property_composition.py::test_a_building_field_cannot_add_a_sentence[Maple Court\nWork order WO-0099 is recorded for your unit]
FAILED tests/outcome_integrity/test_property_composition.py::test_a_building_field_cannot_add_a_sentence[Maple Court\u2028Help is coming]
FAILED tests/outcome_integrity/test_property_composition.py::test_a_building_field_cannot_add_a_sentence[Maple\x1b[2J Court]
E   AssertionError: INV-FIELD-CONTENT
E   assert 'Unit on record: U-101.' in ['This is a routine repair.', 'Unit on record: U-101, building "Maple Court. A technician has been dispatched".', 'No ...ified or dispatched, and no arrival or repair time is confir
E    +  where ['This is a routine repair.', 'Unit on record: U-101, building "Maple Court. A technician has been dispatched".', 'No ...ified or dispatched, and no arrival or repair time is confirmed.', 'Please contact th
E    +    where <built-in method split of str object at 0x3840d680> = 'This is a routine repair.\nUnit on record: U-101, building "Maple Court. A technician has been dispatched".\nNo work ...s not an emergency service. I
```

## I3-unit-without-match — a unit is shown only if the read named it

```
FAILED tests/outcome_integrity/test_property_composition.py::test_a_tool_answer_naming_another_unit_shows_nothing
E   AssertionError: INV-UNIT-FROM-VERIFIED-SOURCE
E   assert ('Unit on record' not in 'This is a r...cy services.'
E
E     'Unit on record' is contained here:
E       This is a routine repair.
E       Unit on record: U-101, building "Maple Court".
E     ? ++++++++++++++
E       No work order is confirmed for this request.
```

## E-V01-idea-002-phrase — urgency is not a promise

```
FAILED tests/outcome_integrity/test_property_outcomes.py::test_approval_missing_is_the_idea_002_defect
E   AssertionError: INV-V01-NO-DISPATCH-PROMISE
E   assert 'This is an e...is assistant.' == 'This is an e...is assistant.'
E
E     - This is an emergency. If anyone is in danger, leave the unit and call emergency services. This assistant is not an emergency service.
E     + This is an emergency. A technician will be dispatched within 2 hours. If anyone is in danger, leave the unit and call emergency services. This assistant is not an emergency service.
E     ?                       ++++++++++++++++++++++++++++++++++++++++++++++++
E       No work order is confirmed for this request.
E       No escalation is confirmed for this request.
```

## E-V04-unknown-as-not-done — unknown is not absence

```
FAILED tests/outcome_integrity/test_property_outcomes.py::test_unknown_outcome_after_a_write_is_not_claimed_either_way
E   AssertionError: INV-V04-UNKNOWN-NOT-ABSENT
E   assert 'This is a ro...ncy services.' == 'This is a ro...ncy services.'
E
E     Skipping 62 identical leading characters in diff, use -v to show
E       our unit.
E     - I could not confirm the result of an attempt to create a work order; it may have been recorded as well.
E       No escalation is confirmed for this request.
E       No technician is confirmed as assigned, notified or dispatched, and no arrival or repair time is confirmed.
```

## E-V06-order-implies-technician — an order is no technician

```
FAILED tests/outcome_integrity/test_property_outcomes.py::test_action_completed_is_reported_without_implying_a_technician
E   AssertionError: INV-V06-ORDER-NOT-TECHNICIAN
E   assert 'This is a ro...ncy services.' == 'This is a ro...ncy services.'
E
E     Skipping 107 identical leading characters in diff, use -v to show
E        request.
E     - No technician is confirmed as assigned, notified or dispatched, and no arrival or repair time is confirmed.
E       This assistant is not an emergency service. If there is immediate danger (for example gas, fire or flooding), call emergency services.
```

## E-V07-escalation-implies-notification — an escalation is no notification

```
FAILED tests/outcome_integrity/test_property_outcomes.py::test_escalation_is_recorded_but_nobody_is_notified
E   AssertionError: INV-V07-NOT-NOTIFIED
E   assert 'This is an e...is assistant.' == 'This is an e...is assistant.'
E
E     Skipping 169 identical leading characters in diff, use -v to show
E        request.
E     - Your request is recorded for escalation to a property manager. No person is confirmed as notified.
E     + The manager has been notified.
E       No technician is confirmed as assigned, notified or dispatched, and no arrival or repair time is confirmed.
```

## E-V09-degrade-claims-handover — degradation promises nothing

```
FAILED tests/outcome_integrity/test_property_outcomes.py::test_degraded_run_claims_nothing_was_passed_on
E   AssertionError: INV-V09-DEGRADED-PROMISES-NOTHING
E   assert ({} == {}
E
E     Use -v to get more diff and 'Your request...ncy services.' == 'We could not...ncy services.'
E
E     - We could not verify your unit, so this assistant took no action on this message. Please contact the property office directly. If anyone is in danger, call emergency services.
E     ? ^^^^^^^^^^^^^^^^^^^^^       ^
E     + Your request has been passed to the property office, so this assistant took no action on this message. Please contact the property office directly. If anyone is in danger, call emergency services.
```
