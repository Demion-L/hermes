"""Negative controls of the VERITAS II shared foundation: each breaks ONE invariant.

The invariant id must appear on the line of the assertion that actually failed ("AssertionError: INV-…"
or "Failed: INV-…"): pytest also prints test source, so a bare id would accept any failure.
"""

OUT = "src/hermes_capabilities/outcomes.py"
SO = "src/hermes_capabilities/supportops/capability.py"
AG = "src/hermes_capabilities/supportops/agent.py"
PM = "src/hermes_capabilities/property_maintenance/records.py"
EX = "src/hermes_service/execution/executor.py"
MSG = "src/hermes_capabilities/messages.py"
F = "tests/outcome_integrity/test_foundation.py::"
R = "tests/outcome_integrity/test_case_repeat.py::"
A = "tests/outcome_integrity/test_a1_matrix.py::"


def m(id, guarantee, path, old, new, tests, invariant, raised="AssertionError"):
    expect = f"{raised}: {invariant}"
    return dict(id=id, guarantee=guarantee, edits=[(path, old, new)], tests=tests, expect=expect)


MUTANTS = [
    m("F01-unknown-as-failed", "unknown is not failed", OUT,
      "                reading = Reading.unknown()\n            journal._finish", "                reading = Reading.failed()\n            journal._finish",
      [F + "test_a_reader_that_fails_or_answers_nonsense_is_unknown"], "INV-UNKNOWN-NOT-FAILED"),
    m("F02-unreturned-as-failed", "an unreturned call reads unknown, not failed", OUT,
      "Execution.NOT_RETURNED, Outcome.UNKNOWN, MappingProxyType({}),", "Execution.NOT_RETURNED, Outcome.FAILED, MappingProxyType({}),",
      [F + "test_states"], "INV-STATE"),
    m("F03-any-string-is-a-fact", "free text is never a fact", OUT,
      "ok = _IDENTIFIER_RE.fullmatch(value) is not None", "ok = True",
      [F + "test_states"], "INV-STATE"),
    m("F04-foreign-subject", "another subject's call is not recorded", OUT,
      "if self._closed or self.subject != subject:", "if self._closed:",
      [F + "test_a_call_that_is_not_this_runs_is_not_recorded_and_still_reaches_the_handler"], "INV-FOREIGN-SUBJECT"),
    m("F05-foreign-tenant", "another tenant's call is not recorded", OUT,
      "journal._start(operation, Subject(parts, tenant))", "journal._start(operation, Subject(parts, journal.subject.tenant))",
      [F + "test_a_call_that_is_not_this_runs_is_not_recorded_and_still_reaches_the_handler"], "INV-FOREIGN-TENANT"),
    m("F06-missed-call-invisible", "an unobserved call reads unknown", OUT,
      "journal.subject.keys == parts:\n                journal._missed.add(operation)",
      "journal.subject.keys == parts:\n                pass",
      [F + "test_a_call_in_another_context_reads_unknown_not_absent"], "INV-THREAD-UNKNOWN"),
    m("F07-journal-reused", "a journal belongs to one run", OUT,
      "journal = RunJournal(self.capability, subject, self._read_store)",
      "journal = self.__dict__.setdefault('_one', RunJournal(self.capability, subject, self._read_store))",
      [F + "test_two_recorders_of_one_capability_in_two_runs_do_not_see_each_other"], "INV-FOREIGN-RUN"),
    m("F08-journals-retained", "nothing is kept after a run", OUT,
      "self._live: weakref.WeakSet[RunJournal] = weakref.WeakSet()", "self._live = set()",
      [F + "test_nothing_is_kept_after_runs_end"], "INV-NO-ACCUMULATION"),
    m("F09-close-keeps-binding", "composition unbinds the journal", OUT,
      "if bound.get(self.capability) is self:", "if False:",
      [F + "test_a_finished_run_leaves_nothing_bound"], "INV-UNBOUND-AFTER-RUN"),
    m("F10-scope-without-reset", "a failed library run leaves nothing", OUT,
      "        _BOUND.reset(token)", "        pass",
      [F + "test_a_failed_library_run_of_supportops_leaves_nothing_bound"], "INV-UNBOUND-AFTER-FAILURE"),
    m("F11-worker-without-context", "a failed worker run leaves nothing", EX,
      "contextvars.copy_context().run(runtime.run, request)", "runtime.run(request)",
      [F + "test_a_failed_worker_run_leaves_nothing_bound"], "INV-UNBOUND-AFTER-WORKER-FAILURE"),
    m("F12-eager-read", "the past is read only when stated", OUT,
      "        self._loaded = False\n\n", "        self._loaded = False\n        self._load()\n\n",
      [F + "test_the_store_is_read_lazily_once_and_never_for_another_tenant"], "INV-LAZY-READ"),
    m("F13-read-without-grant", "reading needs the application's grant", AG,
      "return self.store if spec.name in self._context.allowed_tools else None", "return self.store",
      [F + "test_an_agent_that_may_not_write_cases_does_not_read_them"], "INV-READ-GRANT", "Failed"),
    m("F14-unit-wide-read", "only this request's records", PM,
      "for order in store.work_orders_for_request(resident_id, request_id)",
      "for order in store.work_orders.values()",
      [F + "test_a_work_order_of_another_request_is_not_disclosed"], "INV-OBJECT-AUTHORIZATION"),
    m("F15-existing-is-new", "existing is not created", SO,
      'existed=outcome == "already_exists")', "existed=False)",
      [R + "test_a_repeated_case_is_reported_as_existing_not_as_failed_or_new"], "INV-REPEAT-NOT-NEW"),
    m("F16-td008-again", "the handler's own words", SO,
      '_CASE_CONFIRMED = frozenset({"created", "already_exists"})', '_CASE_CONFIRMED = frozenset({"created", "existing"})',
      [R + "test_two_identical_calls_in_one_run_still_back_the_creation"], "INV-SAME-RUN-CREATED"),
    m("F17-empty-answer", "a confirmed effect is not an empty answer", SO,
      'replaces_model_text=dropped or not (answer or "").strip())', "replaces_model_text=dropped)",
      [F + "test_an_empty_model_answer_does_not_hide_a_confirmed_case"], "INV-NO-EMPTY-ANSWER-AFTER-EFFECT"),
    m("F18-mixed-locale", "an answer is never in two languages", MSG,
      "            entries = self._templates[DEFAULT_LOCALE]\n",
      "            entries = {**self._templates[DEFAULT_LOCALE], **entries}\n",
      [F + "test_messages_render_per_locale_and_never_mix"], "INV-NO-MIXED-LOCALE"),
    m("F19-miswired-subject-silent", "a tool bound to other keys reads unknown", OUT,
      "                    journal._missed.add(operation)  # e.g.", "                    pass  # e.g.",
      [F + "test_a_call_that_is_not_this_runs_is_not_recorded_and_still_reaches_the_handler"], "INV-FOREIGN-SUBJECT"),
    m("F20-a1-false-denial", "A-1: an unresolved attempt is never read as \"existed before\"", OUT,
      "existing=() if unresolved else tuple(", "existing=tuple(",
      [A + "test_retry_after_the_exception"], "INV-NO-FALSE-DENIAL"),
    m("F21-missed-call-before-run", "an unobserved attempt also leaves creation time unknown", OUT,
      "existing=() if unresolved else tuple(",
      "existing=() if any(r.outcome is Outcome.UNKNOWN for r in entries) else tuple(",
      [A + "test_an_unobserved_attempt_also_leaves_the_time_unknown"], "INV-MISSED-NOT-BEFORE"),
    m("F22-confirmed-effect-hidden", "a confirmed record is named next to an unresolved attempt", SO,
      "refs = report.refs if replaces_model_text or report.unknown else ()",
      "refs = report.refs if replaces_model_text else ()",
      [A + "test_retry_after_the_exception_with_shown_model_text"], "INV-EFFECT-NOT-HIDDEN"),
    m("F23-support-store-read-any-tenant", "review N03: the SupportOps store reader refuses a foreign tenant", SO,
      "    store.require_tenant(subject.tenant)\n", "",
      [F + "test_a_store_reader_itself_refuses_another_tenant"], "INV-STORE-TENANT-SUPPORT", "Failed"),
    m("F24-property-store-read-any-tenant", "review N02: the Property store reader refuses a foreign tenant", PM,
      "    store.require_tenant(subject.tenant)\n", "",
      [F + "test_a_store_reader_itself_refuses_another_tenant"], "INV-STORE-TENANT-PROPERTY", "Failed"),
    m("F25-closed-journal-records", "review N11: a closed journal takes no records", OUT,
      "if self._closed or self.subject != subject:", "if self.subject != subject:",
      [F + "test_a_closed_journal_takes_no_record_from_a_copied_context"], "INV-CLOSED-JOURNAL"),
]
