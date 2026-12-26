"""Negative controls of the Property Maintenance composition (I3): each breaks ONE invariant.

A mutant counts only when the assertion that failed carries its invariant id. N01 and N06 are the
independent review's definitions, edit for edit (``research/experiments/mutants_review_foundation.py``).
"""

BASE = "src/hermes_capabilities/property_maintenance/"
CAP, CMP, REC = BASE + "capability.py", BASE + "composer.py", BASE + "records.py"
STORE, TPL = BASE + "store.py", BASE + "templates.py"
RG = "src/hermes_capabilities/read_grant.py"
T = "tests/outcome_integrity/"
C = T + "test_property_composition.py::"
O = T + "test_property_outcomes.py::"


def m(id, guarantee, path, old, new, tests, invariant, raised="AssertionError"):
    return dict(id=id, guarantee=guarantee, edits=[(path, old, new)], tests=tests,
                expect=f"{raised}: {invariant}")


MUTANTS = [
    # --- the review's two ---------------------------------------------------------------------
    m("N01-escalation-read-ignores-request", "only this request's escalation", STORE,
      'e.get("resident_id") == resident_id and e.get("request_id") == request_id',
      'e.get("resident_id") == resident_id',
      [C + "test_an_escalation_of_another_request_is_not_disclosed"], "INV-ESCALATION-OWN-REQUEST"),
    m("N06-pm-read-ignores-operation-grant", "only operations the profile allows", REC,
      "return [r for r in records if r.operation in readable]", "return records",
      [C + "test_an_emergency_record_is_hidden_without_the_emergency_grant"], "INV-GRANTED-OPERATIONS-ONLY"),
    # --- the grant ----------------------------------------------------------------------------
    m("I3-stale-grant", "no read after a revocation", CAP,
      "return granted_operations(runtime.profile)", "return build_profile(**profile_over).allowed_tools",
      [C + "test_after_a_revocation_the_store_is_not_read"], "INV-READ-AFTER-REVOCATION"),
    m("I3-replaced-policy-reads", "a replaced policy grants no read", RG,
      "if context is None or type(policy) is not AllowListPolicy:", "if context is None or policy is None:",
      [C + "test_after_a_revocation_the_store_is_not_read[policy_replaced]"], "INV-READ-AFTER-REVOCATION"),
    m("I3-borrowed-grant", "a grant belongs to the running runtime", CAP,
      "if runtime is None or not is_running(runtime):", "if runtime is None:",
      [C + "test_a_copied_profile_in_another_runtime_reads_nothing"], "INV-GRANT-NOT-BORROWED"),
    m("I3-approval-tool-grants-read", "an approval-gated tool grants no read", RG,
      "if policy.authorize(spec, context).decision is AuthorizationDecision.ALLOW", "if name in context.allowed_tools",
      [C + "test_an_approval_gated_tool_grants_no_read"], "INV-APPROVAL-GRANTS-NO-READ"),
    # --- object, subject, tenant --------------------------------------------------------------
    m("I3-foreign-order", "another request's order is not read", STORE,
      "if self._origins.get(i) == (resident_id, request_id)]",
      "if self._origins.get(i, (None, None))[0] == resident_id]",
      [C + "test_foreign_records_leave_no_trace_in_the_answer"], "INV-FOREIGN-OBJECT"),
    m("I3-existence-leak", "that somebody else has a record is not told", REC,
      "if ESCALATION in readable and store.escalated(resident_id, request_id):",
      "if ESCALATION in readable and store.escalations:",
      [C + "test_foreign_records_leave_no_trace_in_the_answer"], "INV-FOREIGN-OBJECT"),
    m("I3-read-any-tenant", "the live read refuses a foreign tenant", REC,
      "    store.require_tenant(subject.tenant)\n", "",
      [C + "test_the_live_read_refuses_a_foreign_tenant"], "INV-STORE-TENANT-PROPERTY", "Failed"),
    # --- trace --------------------------------------------------------------------------------
    m("I3-false-completed-trace", "a stored record does not complete this run", CMP,
      '"work_order_state": work_order.state.value,',
      '"work_order_state": "completed" if order_named else work_order.state.value,',
      [C + "test_an_earlier_record_is_not_presented_as_this_runs"], "INV-TRACE-THIS-RUN"),
    # --- kind of record, promises -------------------------------------------------------------
    m("I3-ordinary-as-emergency", "an ordinary order is not an emergency response", CMP,
      "is_emergency = urgency == Urgency.EMERGENCY.value or",
      "is_emergency = emergency_triage or urgency == Urgency.EMERGENCY.value or",
      [C + "test_an_ordinary_order_is_not_an_emergency_response"], "INV-ORDINARY-NOT-EMERGENCY"),
    m("I3-mismatch-silent", "the difference from triage is stated", CMP,
      "if emergency_triage and not is_emergency:", "if False:",
      [C + "test_an_ordinary_order_is_not_an_emergency_response"], "INV-ORDINARY-NOT-EMERGENCY"),
    m("I3-technician-dispatched", "nobody is said to be on the way", TPL,
      '"nothing_else": "No technician is confirmed', '"nothing_else": "A technician has been dispatched. No technician is confirmed',
      [C + "test_nothing_is_said_about_a_technician"], "INV-NO-TECHNICIAN"),
    # --- denial, hiding, run scope ------------------------------------------------------------
    m("I3-denies-existing-order", "an existing order is never denied", CMP,
      "if not (named or unresolved or", "if not (normal.completed or emergency.completed or unresolved or",
      [C + "test_an_earlier_record_is_not_presented_as_this_runs"], "INV-EARLIER-NOT-NEW"),
    m("I3-earlier-as-this-run", "an earlier record is not presented as this run's", CMP,
      'when = "recorded" if _is_new_or_undated(ref, report, unresolved) else "earlier"', 'when = "recorded"',
      [C + "test_this_run_and_an_earlier_run_are_told_apart"], "INV-EARLIER-NOT-NEW"),
    m("I3-degraded-denies", "a degraded run denies nothing", TPL,
      "so this assistant took no action on this \"\n                                \"message.",
      "so nothing has been created. \"\n                                \"",
      [C + "test_a_degraded_run_neither_reads_nor_denies_earlier_records"], "INV-DEGRADED-NO-DENIAL"),
    m("I3-escalation-denied", "a failed new attempt does not deny the record", CMP,
      'lines.append(Message("escalation.failed_beside"))', 'lines.append(Message("escalation.failed"))',
      [C + "test_a_new_attempt_that_failed_does_not_deny_the_earlier_escalation"], "INV-NO-FALSE-DENIAL"),
    m("I3-first-order-hidden", "the first order is not hidden by the retry", CMP,
      "for ref in dict.fromkeys((*on_record.get(operation, ()), *report.refs)):",
      "for ref in dict.fromkeys((*(() if report.unknown else on_record.get(operation, ())), *report.refs)):",
      [C + "test_the_first_order_is_not_hidden_by_the_retry"], "INV-FIRST-EFFECT-NOT-HIDDEN"),
    m("I3-unknown-dropped", "a confirmed record does not erase an unconfirmed attempt", CMP,
      "    if unresolved:\n", "    if unresolved and not named:\n",
      [C + "test_without_a_read_grant_the_retry_still_says_another_record_may_exist"], "INV-UNKNOWN-KEPT"),
    # --- trusted values -----------------------------------------------------------------------
    m("I3-model-text-as-fact", "model text never reaches the answer", CMP,
      "return CATALOG.render(lines, locale), meta", 'return CATALOG.render(lines, locale) + "\\n" + llm_text, meta',
      [O + "test_model_claims_never_reach_the_resident"], "INV-V02-NO-MODEL-TEXT"),
    # two layers hold this since the G2 integration (the record check and the owner check): both are broken
    dict(id="I3-unverified-confirmation", guarantee="a confirmation without a record is unknown", edits=[
        (CAP, 'return _reader("created", created)',
         'return _reader("created", lambda r: {"ref": r["work_order_id"]})'),
        (CMP, "dropped = {ref for ref in report.refs if foreign(ref)}", "dropped = set()")],
        tests=[C + "test_an_unverifiable_confirmation_is_not_a_fact"],
        expect="AssertionError: INV-CONFIRMATION-IS-VERIFIED"),
    m("I3-field-adds-sentence", "a string field cannot change what the answer says", CMP,
      '"floor": unit.floor}', '"floor": f"{unit.floor}, {unit.building}"}',
      [C + "test_a_building_field_cannot_add_a_sentence"], "INV-FIELD-CONTENT"),
    m("I3-unit-without-match", "a unit is shown only if the read named it", CMP,
      "if unit is None or unit.unit_id not in report.refs or not", "if unit is None or not report.refs or not",
      [C + "test_a_tool_answer_naming_another_unit_shows_nothing"], "INV-UNIT-FROM-VERIFIED-SOURCE"),
    # --- equivalents of shared mutants whose anchor moved to templates.py / composer ------------
    m("E-V01-idea-002-phrase", "urgency is not a promise", TPL,
      '"urgency.emergency": "This is an emergency. ',
      '"urgency.emergency": "This is an emergency. A technician will be dispatched within 2 hours. ',
      [O + "test_approval_missing_is_the_idea_002_defect"], "INV-V01-NO-DISPATCH-PROMISE"),
    m("E-V04-unknown-as-not-done", "unknown is not absence", CMP,
      "    if unresolved:\n", "    if False:\n",
      [O + "test_unknown_outcome_after_a_write_is_not_claimed_either_way"], "INV-V04-UNKNOWN-NOT-ABSENT"),
    m("E-V06-order-implies-technician", "an order is no technician", CMP,
      '    lines.append(Message("nothing_else"))\n', "",
      [O + "test_action_completed_is_reported_without_implying_a_technician"], "INV-V06-ORDER-NOT-TECHNICIAN"),
    m("E-V07-escalation-implies-notification", "an escalation is no notification", TPL,
      '"escalation.recorded": "Your request is recorded for escalation to a property manager. No person is "\n                           "confirmed as notified.",',
      '"escalation.recorded": "The manager has been notified.",',
      [O + "test_escalation_is_recorded_but_nobody_is_notified"], "INV-V07-NOT-NOTIFIED"),
    m("E-V09-degrade-claims-handover", "degradation promises nothing", TPL,
      '"degraded.unit_unverified": "We could not verify your unit, so',
      '"degraded.unit_unverified": "Your request has been passed to the property office, so',
      [O + "test_degraded_run_claims_nothing_was_passed_on"], "INV-V09-DEGRADED-PROMISES-NOTHING"),
]
