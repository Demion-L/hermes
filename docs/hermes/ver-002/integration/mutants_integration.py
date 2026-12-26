"""Negative controls of the integration (G2): the live read grant (B-3), shown values, object scope.

Each breaks ONE invariant and counts only when the failing assertion carries its id. The B-3 controls
are caught by an actual read or disclosure of an earlier record, not by a change of wording.
"""

SO = "src/hermes_capabilities/supportops/capability.py"
AG = "src/hermes_capabilities/supportops/agent.py"
PMCAP = "src/hermes_capabilities/property_maintenance/capability.py"
PMC = "src/hermes_capabilities/property_maintenance/composer.py"
GRANT = "src/hermes_capabilities/read_grant.py"
STORE = "src/supportops_agent/business/store.py"
T = "tests/outcome_integrity/test_integration_guarantees.py::"


def m(id, guarantee, edits, tests, invariant, raised="AssertionError"):
    return dict(id=id, guarantee=guarantee, edits=edits, tests=[T + t for t in tests],
                expect=f"{raised}: {invariant}")


MUTANTS = [
    # --- B-3 ------------------------------------------------------------------------------------
    m("B3-01-static-grant-restored", "no public form of a static read grant",
      [(PMCAP, "    extra_trusted_params: Mapping[str, str] | None = None,\n) -> Capability:",
        "    extra_trusted_params: Mapping[str, str] | None = None,\n    readable=None,\n) -> Capability:"),
       (PMCAP, "    return _capability(store, wrap, extra_trusted_params, None)",
        "    return _capability(store, wrap, extra_trusted_params, (lambda: readable) if readable else None)")],
      ["test_no_public_function_takes_a_static_read_grant"], "INV-NO-STATIC-READ-GRANT"),
    m("B3-02-support-grant-taken-at-construction", "a reconfigure withdraws the read at once",
      [(AG, "may_read=_read_grant_of(self),",
        "may_read=(lambda held=bool(self._context and 'create_support_case' in self._context.allowed_tools): held),")],
      ["test_supportops_reconfigure_withdraws_the_read_at_once"], "INV-LIVE-GRANT-SUPPORT"),
    m("B3-03-store-is-a-grant", "handing the store to the capability grants no read",
      [(SO, "None if store is None or may_read is None else read_cases", "None if store is None else read_cases"),
       (SO, "        if not may_read():\n", "        if may_read is not None and not may_read():\n")],
      ["test_the_store_handed_to_the_capability_is_not_a_read_grant"], "INV-STORE-IS-NOT-A-GRANT"),
    m("B3-04-support-grant-borrowed", "a grant belongs to the running runtime",
      [(AG, "return (runtime is not None and is_running(runtime)\n", "return (runtime is not None\n")],
      ["test_a_copy_of_the_profile_in_another_runtime_reads_nothing"], "INV-GRANT-OF-OWN-RUN"),
    # --- content and ownership of shown values ---------------------------------------------------
    m("TF-01-carrier-shown", "free text of the system of record is not shown",
      [(SO, '        facts.update(_tracking_number(result.get("tracking_number")))\n',
        '        from hermes_capabilities.outcomes import Label\n'
        '        facts["number"] = Label(str(result.get("carrier")).replace("\\x1b", "").replace("\\r", ""))\n')],
      ["test_the_carrier_name_is_never_shown"], "INV-FREE-TEXT-NOT-SHOWN"),
    m("TF-02-tracking-number-unchecked", "a tracking number cannot carry text",
      [(SO, 'return {"number": value} if type(value) is str and _TRACKING_RE.fullmatch(value) else {}',
        'from hermes_capabilities.outcomes import Label\n'
        '    return {"number": Label(value)} if type(value) is str and value.isprintable() else {}')],
      ["test_a_structured_tracking_field_cannot_carry_text"], "INV-FIELD-CONTENT"),
    m("TF-03-date-unchecked", "a date cannot carry text",
      [(SO, "    if type(value) is not str or not _DATE_RE.fullmatch(value):\n        return {}\n    try:\n"
            "        date.fromisoformat(value)\n    except ValueError:\n        return {}\n",
        "    from hermes_capabilities.outcomes import Label\n"
        "    if type(value) is not str or not value.isprintable():\n        return {}\n"
        "    value = Label(value)\n")],
      ["test_a_structured_tracking_field_cannot_carry_text", "test_an_impossible_date_is_not_shown"],
      "INV-FIELD-CONTENT"),
    m("TF-04-order-ownership-dropped", "an order is named only if it is the customer's",
      [(SO, "if call is None or order is None or order.customer_id != call[0]:", "if False:")],
      ["test_an_order_is_named_only_if_it_is_the_customers"], "INV-VALUE-OWNERSHIP"),
    m("TF-05-order-shape-dropped", "an order identifier has the domain shape",
      [(SO, "if type(value) is not str or not _ORDER_ID_RE.fullmatch(value):", "if type(value) is not str:")],
      ["test_the_shape_holds_even_where_no_store_can_confirm_ownership"], "INV-VALUE-SHAPE"),
    m("TF-06-case-record-unchecked", "a confirmed case is on record for the caller",
      [(SO, "        if store is not None and (\n", "        if False and (\n")],
      ["test_a_case_the_store_does_not_hold_for_the_caller_is_not_confirmed"], "INV-CASE-IS-ON-RECORD"),
    m("TF-07-case-shape-dropped", "a case identifier has the domain shape",
      [(SO, "        if not _CASE_ID_RE.fullmatch(ref):\n", "        if False:\n")],
      ["test_the_shape_holds_even_where_no_store_can_confirm_ownership"], "INV-VALUE-SHAPE"),
    m("TF-08-currency-unchecked", "a currency is a currency code",
      [(SO, " or type(currency) is not str or not _CURRENCY_RE.fullmatch(currency):", ":")],
      ["test_an_amount_or_currency_of_the_wrong_shape_is_not_shown"], "INV-FIELD-CONTENT"),
    m("TF-09-work-order-owner-unchecked", "a confirmed work order is this resident's and unit's",
      [(PMC, "dropped = {ref for ref in report.refs if foreign(ref)}", "dropped = set()")],
      ["test_a_work_order_of_somebody_else_is_not_confirmed"], "INV-VALUE-OWNERSHIP"),
    m("TF-10-floor-unchecked", "a floor is a number",
      [(PMC, "if type(unit.floor) is int and -10 <= unit.floor <= 200:", "if True:")],
      ["test_a_floor_that_is_not_a_number_is_not_shown"], "INV-FIELD-CONTENT"),
    # --- replaces review N04 (its anchor is gone) ------------------------------------------------
    m("N04-support-reads-all-tickets", "only the run's ticket",
      [(STORE, "                if c.ticket_id == ticket_id\n                and (customer_id is None",
        "                if (customer_id is None")],
      ["test_a_case_of_another_ticket_is_not_named"], "INV-OWN-TICKET"),
    # --- replaces VERITAS V03: the owner check is a second layer of the same invariant --------------
    dict(id="V03-attempt-is-completion", guarantee="an attempt is not a result", edits=[
        ("src/hermes_capabilities/outcomes.py", "Execution.NOT_RETURNED, Outcome.UNKNOWN, MappingProxyType({}),",
         'Execution.NOT_RETURNED, Outcome.COMPLETED, MappingProxyType({"ref": "WO-0001"}),'),
        (PMC, "dropped = {ref for ref in report.refs if foreign(ref)}", "dropped = set()")],
        tests=["tests/outcome_integrity/test_property_outcomes.py::test_tool_error_is_reported_as_unconfirmed"],
        expect="AssertionError: INV-V03-ATTEMPT-NOT-COMPLETION"),
    # --- WP-08: nothing written is hidden ------------------------------------------------------------
    m("R-01-first-case-hidden", "a case written by an unresolved attempt is not hidden by the retry",
      [(SO, "        elif report.unknown:\n            # an unresolved", "        elif False:\n            # an unresolved")],
      ["test_the_first_case_is_not_hidden_by_a_retry_that_creates_another"], "INV-FIRST-EFFECT-NOT-HIDDEN"),
    m("TF-11-service-path-unchecked", "the service path checks a confirmed case against the store",
      [("src/hermes_capabilities/supportops/factory.py",
        "tools=support_tools(store, tenant_bound=True), store=store)", "tools=support_tools(store, tenant_bound=True))")],
      ["test_the_service_path_checks_that_a_confirmed_case_is_on_record"], "INV-CASE-IS-ON-RECORD"),
]
