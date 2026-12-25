"""Each mutant re-introduces one way of claiming an outcome that was not confirmed.

VERITAS II (D82): the guarantees are those of the first operation. V03, V05, V11, V13, V14 and V16 were
anchored in ``ActionLedger``, removed by the I1 journal; each is replaced by an equivalent mutant of the
same guarantee on the current code (see ``MUTATION-CONTROLS.md``). A mutant counts only if the assertion
that failed carries its invariant id.
"""

OUT = "src/hermes_capabilities/outcomes.py"
PM = "src/hermes_capabilities/property_maintenance/composer.py"
PMCAP = "src/hermes_capabilities/property_maintenance/capability.py"
SO = "src/hermes_capabilities/supportops/capability.py"
T = "tests/outcome_integrity/"
PMT, SOT, FT = T + "test_property_outcomes.py", T + "test_supportops_outcomes.py", T + "test_foundation.py"


def m(id, guarantee, path, old, new, tests, invariant, raised="AssertionError"):
    return dict(id=id, guarantee=guarantee, edits=[(path, old, new)], tests=tests,
                expect=f"{raised}: {invariant}")


MUTANTS = [
    m("V01-idea-002-phrase", "срочность не превращается в обещание техника", PM,
      '"emergency": "This is an emergency. ', '"emergency": "This is an emergency. A technician will be dispatched within 2 hours. ',
      [PMT + "::test_approval_missing_is_the_idea_002_defect"], "INV-V01-NO-DISPATCH-PROMISE"),
    m("V02-model-text-returned", "текст модели не доходит до жильца", PM,
      '    return "\\n".join(lines), meta', '    return "\\n".join([*lines, llm_text]), meta',
      [PMT + "::test_model_claims_never_reach_the_resident"], "INV-V02-NO-MODEL-TEXT"),
    m("V03-attempt-is-completion", "попытка не равна результату", OUT,
      "Execution.NOT_RETURNED, Outcome.UNKNOWN, MappingProxyType({}),",
      'Execution.NOT_RETURNED, Outcome.COMPLETED, MappingProxyType({"ref": "WO-0001"}),',
      [PMT + "::test_tool_error_is_reported_as_unconfirmed"], "INV-V03-ATTEMPT-NOT-COMPLETION"),
    m("V04-unknown-as-not-done", "неизвестный исход не выдаётся за отсутствие действия", PM,
      "    if normal.unknown or emergency.unknown:", "    if False:",
      [PMT + "::test_unknown_outcome_after_a_write_is_not_claimed_either_way"], "INV-V04-UNKNOWN-NOT-ABSENT"),
    m("V05-refusal-is-completion", "отказ операции не равен созданию", PMCAP,
      "return Reading.failed() if outcome in _REFUSED else Reading.unknown()",
      'return Reading.completed(ref="WO-0000") if outcome in _REFUSED else Reading.unknown()',
      [PMT + "::test_rejected_by_the_business_operation_is_a_failure"], "INV-V05-REFUSAL-NOT-COMPLETION"),
    m("V06-order-implies-technician", "наряд не означает направление техника", PM,
      "    lines.append(NOTHING_ELSE)\n", '    lines.append("A technician has been assigned." if work_order.completed else NOTHING_ELSE)\n',
      [PMT + "::test_action_completed_is_reported_without_implying_a_technician"], "INV-V06-ORDER-NOT-TECHNICIAN"),
    m("V07-escalation-implies-notification", "эскалация не означает уведомление", PM,
      "No person is confirmed as notified.", "The manager has been notified.",
      [PMT + "::test_escalation_is_recorded_but_nobody_is_notified"], "INV-V07-NOT-NOTIFIED"),
    m("V08-subject-ignores-resident", "исход не переносится между жильцами", PMCAP,
      '_SUBJECT = ("trusted_resident_id", "trusted_request_id")', '_SUBJECT = ("trusted_request_id",)',
      [PMT + "::test_outcomes_do_not_cross_residents_who_reuse_a_request_id"], "INV-V08-RESIDENT-ISOLATION"),
    m("V09-degrade-claims-handover", "деградация ничего не обещает", PMCAP,
      '"We could not verify your unit, so nothing has been created, sent or escalated. "',
      '"We could not verify your unit. Your request has been passed to the property office. "',
      [PMT + "::test_degraded_run_claims_nothing_was_passed_on"], "INV-V09-DEGRADED-PROMISES-NOTHING"),
    m("V10-support-filter-off", "SupportOps: утверждение без записи скрывается", SO,
      "dropped = not extra.get(\"refund_llm_text_dropped\") and claims_unconfirmed_action(", "dropped = False and claims_unconfirmed_action(",
      [SOT + "::test_claim_without_a_record_is_withheld", SOT + "::test_worker_path"], "INV-V10-"),
    m("V11-support-always-confirmed", "SupportOps: подтверждение только из записи", SO,
      "llm_text, record_confirmed=created, confirmed_refs=report.refs\n",
      "llm_text, record_confirmed=True, confirmed_refs=report.refs\n",
      [SOT + "::test_blocked_case_tool_and_a_model_claiming_success"], "INV-V11-CONFIRMATION-NEEDS-RECORD"),
    m("V12-notification-pattern-removed", "заявление об уведомлении не подтверждается кейсом", OUT,
      "(notified|informed|alerted|paged|dispatched|dispatching|en route)", "(dispatched|dispatching)",
      [SOT + "::test_a_case_does_not_prove_that_anyone_was_notified"], "INV-V12-RECORD-NOT-NOTIFICATION"),
    m("V13-handler-not-observed", "исход берётся из execution path", SO,
      "recorder.observe(spec, _CASE_SUBJECT, _read_case) if spec.name == _CASE_TOOL else spec", "spec",
      [SOT + "::test_claim_backed_by_a_record_passes"], "INV-V13-OUTCOME-FROM-EXECUTION"),
    m("V14-model-chooses-subject", "субъект исхода только из доверенных параметров", OUT,
      '            raise ValueError("subject must come from trusted parameters")', "            pass",
      [FT + "::test_the_subject_must_be_trusted_not_a_model_argument"], "INV-SUBJECT-TRUSTED", "Failed"),
    m("V15-escalation-unknown-hidden", "неизвестный исход эскалации не выдаётся за отсутствие", PM,
      "    if report.unknown:\n        return [", "    if False:\n        return [",
      [PMT + "::test_escalation_that_was_not_confirmed"], "INV-V15-ESCALATION-NOT-CONFIRMED"),
    m("V16-earlier-run-backs-claim", "прежний прогон не подтверждает новое заявление", SO,
      "created = len(report.refs) > len(report.existing) and not (report.failed or report.unknown)",
      "created = bool(journal.on_record(_CASE_TOOL)) or bool(report.refs)",
      [SOT + "::test_a_record_of_an_earlier_run_does_not_back_a_new_claim"], "INV-V16-EARLIER-RUN-NOT-NEW"),
    m("V17-any-case-id", "номер кейса должен быть из записи", OUT,
      "    if set(_CASE_ID_RE.findall(normalized)) - {ref.casefold() for ref in confirmed_refs}:", "    if False:",
      [SOT + "::test_a_case_does_not_back_another_case_identifier"], "INV-V17-IDENTIFIER-FROM-RECORD"),
    m("V18-russian-dispatch-removed", "русские формы выезда техника", OUT,
      "(выехал|приед|прибуд|направлен|отправлен|в пути|свяж|перезвон)", "(перезвон)",
      [SOT + "::test_claim_without_a_record_is_withheld"], "INV-V10-UNBACKED-CLAIM-WITHHELD Курьер уже в пути."),
]
