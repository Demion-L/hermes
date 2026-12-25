"""Each mutant re-introduces one way of claiming an outcome that was not confirmed."""

OUT = "src/hermes_capabilities/outcomes.py"
PM = "src/hermes_capabilities/property_maintenance/composer.py"
PMCAP = "src/hermes_capabilities/property_maintenance/capability.py"
SO = "src/hermes_capabilities/supportops/capability.py"
T = "tests/outcome_integrity/"
PMT, SOT, LT = T + "test_property_outcomes.py", T + "test_supportops_outcomes.py", T + "test_ledger.py"


def m(id, guarantee, path, old, new, tests, expect="AssertionError"):
    return dict(id=id, guarantee=guarantee, edits=[(path, old, new)], tests=tests, expect=expect)


MUTANTS = [
    m("V01-idea-002-phrase", "срочность не превращается в обещание техника", PM,
      '"emergency": "This is an emergency. ', '"emergency": "This is an emergency. A technician will be dispatched within 2 hours. ',
      [PMT + "::test_approval_missing_is_the_idea_002_defect"]),
    m("V02-model-text-returned", "текст модели не доходит до жильца", PM,
      '    return "\\n".join(lines), meta', '    return "\\n".join([*lines, llm_text]), meta',
      [PMT + "::test_model_claims_never_reach_the_resident"]),
    m("V03-attempt-is-completion", "попытка не равна результату", OUT,
      'attempts.append((number, Outcome.UNKNOWN, ""))', 'attempts.append((number, Outcome.COMPLETED, "WO-0001"))',
      [PMT + "::test_tool_error_is_reported_as_unconfirmed"]),
    m("V04-unknown-as-not-done", "неизвестный исход не выдаётся за отсутствие действия", PM,
      "    if normal.unknown or emergency.unknown:", "    if False:",
      [PMT + "::test_unknown_outcome_after_a_write_is_not_claimed_either_way"]),
    m("V05-refusal-is-completion", "отказ операции не равен созданию", PMCAP,
      '        if result["outcome"] != success:\n            return None\n        return result[key] if key else success',
      '        return result.get(key, "WO-0000") if key else success',
      [PMT + "::test_rejected_by_the_business_operation_is_a_failure"]),
    m("V06-order-implies-technician", "наряд не означает направление техника", PM,
      "    lines.append(NOTHING_ELSE)\n", '    lines.append("A technician has been assigned." if work_order.completed else NOTHING_ELSE)\n',
      [PMT + "::test_action_completed_is_reported_without_implying_a_technician"]),
    m("V07-escalation-implies-notification", "эскалация не означает уведомление", PM,
      "No person is confirmed as notified.", "The manager has been notified.",
      [PMT + "::test_escalation_is_recorded_but_nobody_is_notified"]),
    m("V08-subject-ignores-resident", "исход не переносится между жильцами", PMCAP,
      '_SUBJECT = ("trusted_resident_id", "trusted_request_id")', '_SUBJECT = ("trusted_request_id",)',
      [PMT + "::test_outcomes_do_not_cross_residents_who_reuse_a_request_id"]),
    m("V09-degrade-claims-handover", "деградация ничего не обещает", PMCAP,
      '"We could not verify your unit, so nothing has been created, sent or escalated. "',
      '"We could not verify your unit. Your request has been passed to the property office. "',
      [PMT + "::test_degraded_run_claims_nothing_was_passed_on"]),
    m("V10-support-filter-off", "SupportOps: утверждение без записи скрывается", SO,
      "dropped = not extra.get(\"refund_llm_text_dropped\") and claims_unconfirmed_action(", "dropped = False and claims_unconfirmed_action(",
      [SOT + "::test_claim_without_a_record_is_withheld", SOT + "::test_worker_path"]),
    m("V11-support-always-confirmed", "SupportOps: подтверждение только из записи", SO,
      "record_confirmed=report.completed and not (report.failed or report.unknown),", "record_confirmed=True,",
      [SOT + "::test_blocked_case_tool_and_a_model_claiming_success"], "+ I've opened a support case for you."),
    m("V12-notification-pattern-removed", "заявление об уведомлении не подтверждается кейсом", OUT,
      "(notified|informed|alerted|paged|dispatched|dispatching|en route)", "(dispatched|dispatching)",
      [SOT + "::test_a_case_does_not_prove_that_anyone_was_notified"]),
    m("V13-handler-not-observed", "исход берётся из execution path", SO,
      'ledger.observe(spec, SUPPORT_CASE, _CASE_SUBJECT, _case_ref) if spec.name == _CASE_TOOL else spec', 'spec',
      [SOT + "::test_claim_backed_by_a_record_passes"]),
    m("V14-model-chooses-subject", "субъект исхода только из доверенных параметров", OUT,
      '            raise ValueError("subject must come from trusted parameters")', '            pass',
      [LT + "::test_the_subject_must_be_trusted_not_a_model_argument"], "DID NOT RAISE"),
    m("V15-escalation-unknown-hidden", "неизвестный исход эскалации не выдаётся за отсутствие", PM,
      "    if report.unknown:\n        return [", "    if False:\n        return [",
      [PMT + "::test_escalation_that_was_not_confirmed"]),
    m("V16-earlier-run-backs-claim", "прежний прогон не подтверждает новое заявление", SO,
      "report = self._ledger.report(SUPPORT_CASE, subject, since=mark)", "report = self._ledger.report(SUPPORT_CASE, subject)",
      [SOT + "::test_a_record_of_an_earlier_run_does_not_back_a_new_claim"], "+ I've opened a new case"),
    m("V17-any-case-id", "номер кейса должен быть из записи", OUT,
      "    if set(_CASE_ID_RE.findall(normalized)) - {ref.casefold() for ref in confirmed_refs}:", "    if False:",
      [SOT + "::test_a_case_does_not_back_another_case_identifier"]),
    m("V18-russian-dispatch-removed", "русские формы выезда техника", OUT,
      "(выехал|приед|прибуд|направлен|отправлен|в пути|свяж|перезвон)", "(перезвон)",
      [SOT + "::test_claim_without_a_record_is_withheld"]),
]
