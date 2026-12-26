"""Negative controls of the SupportOps composition (I2): each breaks ONE invariant.

A mutant counts only when the assertion that failed carries its invariant id.
"""

CAP = "src/hermes_capabilities/supportops/capability.py"
AG = "src/hermes_capabilities/supportops/agent.py"
RG = "src/hermes_capabilities/read_grant.py"
TPL = "src/hermes_capabilities/supportops/templates.py"
STORE = "src/supportops_agent/business/store.py"
TOOLS = "src/supportops_agent/business/support_tools.py"
RESP = "src/supportops_agent/business/refund_response.py"
T = "tests/outcome_integrity/"
C = T + "test_supportops_composition.py::"
O = T + "test_supportops_outcomes.py::"
A = T + "test_a1_matrix.py::"
F = T + "test_foundation.py::"
LAYERS = "tests/test_package_layering.py::test_dependencies_point_only_downwards"
POLICY = "tests/test_policy_consolidation.py::test_only_policy_engine_holds_refund_day_limits"

_RENDER = "        return CATALOG.render(list(unique.values()), self._locale), extra\n"
_ECHO = "        return f\"{CATALOG.render(list(unique.values()), self._locale)}\\n{llm_text}\", extra\n"
_MODEL_FIRST = "        return llm_text or CATALOG.render(list(unique.values()), self._locale), extra\n"
_GRANT = "    if context is None or type(policy) is not AllowListPolicy:\n"
_DOC = '    """Id сообщения для проверенного результата оценки; ``None`` — говорить о возврате нечего."""\n'


def m(id, guarantee, path, old, new, tests, invariant, raised="AssertionError"):
    return dict(id=id, guarantee=guarantee, edits=[(path, old, new)], tests=tests,
                expect=f"{raised}: {invariant}")


def layer(id, guarantee, statement, test, expect):
    return dict(id=id, guarantee=guarantee, tests=[test], expect=expect,
                edits=[(RESP, _DOC, _DOC + f"    def _mutant():\n        {statement}\n\n")])


MUTANTS = [
    # --- the review's surviving mutants ---------------------------------------------------------
    m("N09-replaced-policy-still-reads", "a replaced policy grants no read", RG, _GRANT, "    if context is None or policy is None:\n",
      [C + "test_no_grant_reads_nothing"], "INV-I2-READ-GRANT", "Failed"),
    m("N10-approval-tool-grants-read", "an approval-gated tool grants no read", RG,
      "if policy.authorize(spec, context).decision is AuthorizationDecision.ALLOW",
      "if name in context.allowed_tools", [C + "test_no_grant_reads_nothing"], "INV-I2-READ-GRANT", "Failed"),
    # --- the owner's list ------------------------------------------------------------------------
    m("I01-foreign-case-through-handler", "the handler never returns another customer's case", STORE,
      "if self._case_origin.get(case_id) != customer_id:", "if False:",
      [C + "test_the_handler_never_returns_or_changes_another_customers_case"], "INV-I2-FOREIGN-CASE-HANDLER"),
    m("I02-foreign-case-through-store", "the store projection is the customer's own", CAP,
      "store.cases_for_ticket(ticket_id, customer_id=customer_id)", "store.cases_for_ticket(ticket_id)",
      [C + "test_the_store_projection_names_only_the_customers_own_case"], "INV-I2-FOREIGN-CASE-STORE"),
    m("I03-read-with-no-policy", "no policy is not a permission to read", RG, _GRANT,
      "    if policy is None:\n        return frozenset(profile.tools)\n" + _GRANT,
      [C + "test_no_grant_reads_nothing"], "INV-I2-READ-GRANT", "Failed"),
    # two layers hold this since the G2 integration (the reader and the ownership check): both are broken
    dict(id="I04-invented-identifier", guarantee="an identifier echoed by a refusal is no fact", edits=[
        (CAP, '    if outcome == "order_not_found":\n        return Reading.completed(**_NOT_FOUND)\n',
         '    if outcome == "order_not_found":\n'
         '        return Reading.completed(ref=result["order_id"], found=True, kind="not_shipped")\n'),
        (CAP, "if call is None or order is None or order.customer_id != call[0]:", "if False:"),
        (CAP, "if type(value) is not str or not _ORDER_ID_RE.fullmatch(value):", "if type(value) is not str:")],
        tests=[C + "test_an_invented_identifier_is_never_stated"], expect="AssertionError: INV-I2-INVENTED-ID"),
    m("I05-model-text-replaces-facts", "model text never stands in for the facts", CAP, _RENDER, _MODEL_FIRST,
      [C + "test_the_answer_does_not_depend_on_the_model_text"], "INV-I2-NO-MODEL-TEXT"),
    m("I06-confirmed-effect-denied", "a confirmed effect is not denied", CAP,
      "        cases = _case_messages(report)\n",
      '        cases = [Message("case.unconfirmed")] if report.completed else []\n',
      [C + "test_a_confirmed_effect_is_never_denied"], "INV-I2-NO-FALSE-DENIAL"),
    m("I07-contradictory-composition", "'no new case' is not said beside a new one", CAP,
      "all_existing = len(report.existing) == len(report.refs)", "all_existing = True",
      [C + "test_an_existing_case_beside_a_new_one_does_not_deny_the_new_one"], "INV-I2-NO-CONTRADICTION"),
    # --- further invariants of this work ---------------------------------------------------------
    m("I08-refusal-reveals-foreign-case", "a foreign case's existence is not disclosed", TOOLS,
      '    if status == "foreign":\n', '    if False:\n',
      [C + "test_the_tool_output_does_not_show_that_a_foreign_case_exists"], "INV-I2-NO-EXISTENCE-ORACLE"),
    m("I09-read-tools-not-recorded", "read tools are recorded in the run journal", CAP,
      "return recorder.observe(_attributed(spec), _CASE_SUBJECT, reader)",
      'return recorder.observe(_attributed(spec), ("trusted_customer_id",), reader)',
      [C + "test_read_tools_state_exactly_their_verified_facts"], "INV-I2-READ-OBSERVED"),
    m("I10-negative-beyond-knowledge", "unavailable facts are no negative fact", TPL,
      "This assistant has not issued a refund.", "No refund has been issued.",
      [C + "test_unavailable_facts_are_not_a_negative_fact"], "INV-I2-KNOWLEDGE-SCOPE"),
    m("I11-partial-read-failure-silent", "a failed read is said beside a successful one", CAP,
      "len(done) < len(mine)\n\n\ndef _read_messages", "not done and bool(mine)\n\n\ndef _read_messages",
      [C + "test_a_partial_read_failure_is_not_silent"], "INV-I2-READ-FAILURE"),
    # --- equivalents of shared controls that no longer apply -------------------------------------
    m("E-F17-empty-answer", "a confirmed effect is not an empty answer (F17)", CAP, _RENDER,
      "        return (CATALOG.render(list(unique.values()), self._locale) if (llm_text or '').strip() else ''), extra\n",
      [F + "test_an_empty_model_answer_does_not_hide_a_confirmed_case"], "INV-NO-EMPTY-ANSWER-AFTER-EFFECT"),
    m("E-F22-confirmed-effect-hidden", "a confirmed record is named beside an unresolved attempt (F22)", CAP,
      "    for ref in report.refs:\n", "    for ref in (() if report.unknown else report.refs):\n",
      [A + "test_retry_after_the_exception_with_shown_model_text"], "INV-EFFECT-NOT-HIDDEN"),
    m("E-V10-claim-without-record-shown", "a claim without a record is not shown (V10)", CAP, _RENDER, _MODEL_FIRST,
      [O + "test_claim_without_a_record_is_withheld", O + "test_worker_path"], "INV-V10-"),
    m("E-V11-confirmation-without-record", "a confirmation needs a record (V11)", CAP,
      'lines = [Message("case.unconfirmed")]', 'lines = [Message("case.created", {"ref": "case_0"})]',
      [O + "test_blocked_case_tool_and_a_model_claiming_success"], "INV-V11-CONFIRMATION-NEEDS-RECORD"),
    m("E-V12-notification-shown", "a record is no notification (V12)", CAP, _RENDER, _ECHO,
      [O + "test_a_case_does_not_prove_that_anyone_was_notified"], "INV-V12-RECORD-NOT-NOTIFICATION"),
    m("E-V13-handler-not-observed", "the outcome comes from the execution path (V13)", CAP,
      "return recorder.observe(_attributed(spec), _CASE_SUBJECT, _case_reader(store))\n", "return spec\n",
      [O + "test_a_record_is_stated_in_the_applications_words"], "INV-V13-OUTCOME-FROM-EXECUTION"),
    m("E-V16-earlier-run-as-new", "an earlier run's record is not claimed as new (V16)", CAP,
      'Message("case.earlier" if alone else "case.recorded", {"ref": ref})', 'Message("case.created", {"ref": ref})',
      [O + "test_a_record_of_an_earlier_run_does_not_back_a_new_claim"], "INV-V16-EARLIER-RUN-NOT-NEW"),
    m("E-V17-any-case-id", "a case number comes from a record (V17)", CAP, _RENDER, _ECHO,
      [O + "test_a_case_does_not_back_another_case_identifier"], "INV-V17-IDENTIFIER-FROM-RECORD"),
    m("E-V18-russian-dispatch-shown", "no dispatch claim in any language (V18)", CAP, _RENDER, _ECHO,
      [O + "test_claim_without_a_record_is_withheld"], "INV-V10-UNBACKED-CLAIM-WITHHELD Курьер уже в пути."),
    layer("E-008-L6-domain-capability", "the domain does not import the capability (008-L6)",
          "from hermes_capabilities.supportops import tools", LAYERS,
          "supportops_agent.business.refund_response -> hermes_capabilities.supportops.tools: зависимость не вниз"),
    layer("E-008-P5-config-override", "the refund window is not reconfigured outside the policy (008-P5)",
          "from supportops_agent.business.policy import RefundPolicyConfig", POLICY,
          "['policy-only import RefundPolicyConfig']"),
]
