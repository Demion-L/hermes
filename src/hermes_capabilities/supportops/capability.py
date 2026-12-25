"""SupportOps capability: pre-steps, final composer, trace vocabulary and the capability factory.

Everything domain-specific that the execution core used to hard-code lives here and is handed to
the core only through ``hermes_core`` contracts (``Capability``, ``PreStep``, ``FinalComposer``,
``ToolSpec``). The capability never receives an ``ExecutionContext`` or a policy (G8).
"""

import re
from collections.abc import Sequence
from functools import partial

from hermes_core.contracts import (
    Capability,
    PreStepDefect,
    PreStepDegrade,
    PreStepResult,
    RunRequest,
)
from hermes_core.executor import safe_diagnostic_type
from hermes_core.tools import ToolSpec
from hermes_core.runtime import UNKNOWN_TOOL_LABEL, _failure_code as _core_failure_code
from hermes_core.trace import AgentStepType
from hermes_core.tracing import safe_usage as _safe_usage

from hermes_capabilities.outcomes import (
    ActionReport,
    JournalStep,
    Outcome,
    OutcomeRecorder,
    Reading,
    StoredRecord,
    Subject,
    claims_unconfirmed_action,
    journal_of,
)
from hermes_capabilities.supportops.tools import SUPPORT_TOOL_NAMES, support_tools
from supportops_agent.business.policy import PolicyDecisionType
from supportops_agent.business.refund_evaluation import (
    RefundEvaluationOrchestrator,
    RefundEvaluationResult,
    RefundEvaluationStatus,
)
from supportops_agent.business.store import SupportStore
from supportops_agent.business.refund_response import build_policy_context, compose_final_answer
from supportops_agent.classification import (
    CLASSIFIER_MODEL_NAME,
    ClassificationError,
    ClassificationResult,
    TicketClassifier,
    TicketIntent,
    format_classification_context,
)
from supportops_agent.models import SupportTicket

MAX_AGENT_STEPS = 10
MODEL_NAME = "gpt-4.1-mini"

SUPPORT_CAPABILITY_ID = "supportops"
CLASSIFICATION_STEP = "classification"
REFUND_STEP = "refund_evaluation"
_CASE_TOOL = "create_support_case"
_CASE_SUBJECT = ("trusted_customer_id", "trusted_ticket_id")

CASE_UNCONFIRMED_STATEMENT = (
    "I cannot confirm that any action was taken: no support case is confirmed for this request "
    "and nobody is confirmed as notified."
)
CASE_EARLIER_STATEMENT = (
    "Support case {ref} is on record for this ticket. I cannot confirm any other action, "
    "and nobody is confirmed as notified."
)
CASE_EXISTING_STATEMENT = (
    "Support case {ref} was already on record for this ticket; no new case was created. "
    "No person is confirmed as notified."
)
CASE_UNKNOWN_STATEMENT = "I could not confirm the result of an attempt to create a support case."
CASE_FAILED_STATEMENT = "An attempt to create a support case failed."

# Fail-closed ответ при ожидаемой ошибке классификации (M03-D3): фиксированный,
# не генерируется LLM, не зависит от тикета и не содержит диагностики.
CLASSIFICATION_FAILURE_RESPONSE = (
    "We're unable to process your request right now. "
    "Please try again later or contact support."
)

# Допустимые значения ClassificationError.kind в trace (F-1); прочее -> "unknown".
_SAFE_CLASSIFICATION_KINDS = frozenset({"invalid_output", "api_error"})

_VALIDATION_STATUSES = ("valid", "invalid_json", "invalid_schema")
_UNKNOWN_REASON_CODE = "unknown_reason"


_KNOWN_INTENTS = frozenset(i.value for i in TicketIntent)
_UNKNOWN_INTENT_LABEL = "unknown_intent"
_KNOWN_MODELS = frozenset({MODEL_NAME, CLASSIFIER_MODEL_NAME})
_UNKNOWN_MODEL_LABEL = "unknown_model"


def _safe_model(model) -> str:
    """Имя модели для trace: только известные константы, иначе фиксированная метка."""

    if type(model) is str and model in _KNOWN_MODELS:
        return model
    return _UNKNOWN_MODEL_LABEL


def _safe_intent(intent) -> str:
    value = intent.value if isinstance(intent, TicketIntent) else intent
    if type(value) is str and value in _KNOWN_INTENTS:
        return value
    return _UNKNOWN_INTENT_LABEL


def _classification_diagnostics(classification) -> dict[str, object]:
    """Безопасное представление классификации для trace.

    Только закрытые intents, булевы флаги и фиксированные метки. claimed_reason,
    order_id и любые произвольные строки в trace не попадают (раскрывается лишь
    факт наличия). Сам объект классификации не изменяется и не копируется.
    """

    try:
        intents = [_safe_intent(i) for i in list(classification.intents)[: len(_KNOWN_INTENTS)]]
        return {
            "intents": intents,
            "primary_intent": _safe_intent(classification.primary_intent),
            "requires_clarification": classification.requires_clarification is True,
            "exception_requested": classification.context.exception_requested is True,
            "has_order_id": bool(classification.entities.order_id),
            "has_claimed_reason": bool(classification.context.claimed_reason),
        }
    except Exception:  # noqa: BLE001 - диагностика не должна ломать прогон
        return {"classification_summary_unavailable": True}

_KNOWN_POLICY_REASONS = frozenset({
    # RefundPolicyEngine
    "unknown_order_status", "already_refunded", "order_cancelled", "not_delivered_yet",
    "missing_delivery_date", "delivery_date_in_future", "within_standard_window",
    "within_grace_period", "outside_grace_period",
    # RefundEvaluationOrchestrator
    "not_a_refund_request", "classification_requires_clarification",
    "order_id_conflict", "missing_order_id", "order_not_owned_by_customer",
    "order_not_found", "facts_unavailable", "policy_engine_error",
    "refund_evaluation_error",
})
_POLICY_VERSION_RE = re.compile(r"[a-z0-9._-]{1,32}")


def _safe_policy_reason(code) -> str:
    if type(code) is str and code in _KNOWN_POLICY_REASONS:
        return code
    return _UNKNOWN_REASON_CODE


def _safe_diagnostic_type(name) -> str:
    return safe_diagnostic_type(name)


def _policy_decision_diagnostics(result) -> dict[str, object]:
    """Безопасное представление результата оценки возврата для trace.

    Закрытые enum-ы и коды, версия политики по строгому шаблону, ограниченное
    число дней, булев факт наличия order_id и число полей provenance. Сами
    order_id и provenance (значения) в trace не пишутся. Никогда не бросает.
    """

    try:
        decision = result.decision
        days = decision.days_since_delivery if decision else None
        version = decision.policy_version if decision else None
        status = result.status
        return {
            "status": status.value if isinstance(status, RefundEvaluationStatus) else _UNKNOWN_REASON_CODE,
            "decision": (
                decision.decision.value
                if decision and isinstance(decision.decision, PolicyDecisionType)
                else None
            ),
            "reason_code": _safe_policy_reason(result.reason_code),
            "policy_version": (
                version
                if type(version) is str and _POLICY_VERSION_RE.fullmatch(version)
                else None
            ),
            "has_order_id": bool(result.order_id),
            "days_since_delivery": (
                days if type(days) is int and 0 <= days <= 10**5 else None
            ),
            "provenance_field_count": (
                len(result.provenance) if type(result.provenance) is dict else 0
            ),
        }
    except Exception:  # noqa: BLE001
        return {"policy_summary_unavailable": True}


def _safe_tool_label(name) -> str:
    """Имя инструмента для trace: только ключ реестра, иначе фиксированная метка."""

    if type(name) is str and name in SUPPORT_TOOL_NAMES:
        return name
    return UNKNOWN_TOOL_LABEL



def _failure_code(exc: BaseException) -> str:
    """Безопасная категория сбоя прогона (см. ``hermes_core.runtime._failure_code``)."""

    if isinstance(exc, ClassificationError):
        return "classification_error"
    return _core_failure_code(exc)


# --- SupportOps capability: pre-steps, composer, vocabulary ---------------------


class ClassificationStep:
    """Classify before the loop (режим ``degrade``): ожидаемая ошибка -> fail-closed ответ."""

    name = CLASSIFICATION_STEP
    step_type = AgentStepType.CLASSIFICATION
    on_failure = "degrade"

    def __init__(self, classifier: TicketClassifier):
        self.classifier = classifier

    def run(self, request: RunRequest, prior) -> PreStepResult:
        ticket: SupportTicket = request.payload
        # Текст обращения в trace не пишем (персональные данные) — только длину.
        trace_input = {"message_length": len(ticket.message)}

        try:
            result: ClassificationResult = self.classifier.classify(ticket)
        except ClassificationError as exc:
            # kind нормализуется allowlist-ом: сторонний TicketClassifier не может
            # протащить произвольный текст (PII) в trace через exc.kind.
            safe_kind = (
                exc.kind
                if type(exc.kind) is str and exc.kind in _SAFE_CLASSIFICATION_KINDS
                else "unknown"
            )
            raise PreStepDegrade(
                f"ClassificationError: {safe_kind}",
                {"fallback": True},
                trace_input=trace_input,
                final_trace={"classification_failed": True},
            ) from None
        except Exception as exc:
            # Программный дефект: фиксируем диагностику и НЕ подавляем (run -> FAILED).
            raise PreStepDefect(
                "Unexpected classifier error [classification_error]",
                {"fallback": False, "unexpected_error": True},
                trace_input=trace_input,
                original=exc,
            ) from None

        return PreStepResult(
            outcome=result.classification,
            context=format_classification_context(result.classification),
            trace_input=trace_input,
            # SR-4/H5: только закрытые метаданные.
            trace_output={
                **_classification_diagnostics(result.classification),
                "model": _safe_model(result.model),
                "usage": _safe_usage(result.usage),
            },
        )


class RefundEvaluationStep:
    """Детерминированная оценка возврата политикой (без LLM), режим ``continue``.

    Решение принимает политика, а не LLM; сбои не прерывают прогон и не превращаются
    в ALLOW. Для нерелевантных обращений (NOT_APPLICABLE) шаг не пишется.
    """

    name = REFUND_STEP
    step_type = AgentStepType.POLICY_DECISION
    on_failure = "continue"

    def __init__(self, evaluator: RefundEvaluationOrchestrator):
        self.evaluator = evaluator

    def run(self, request: RunRequest, prior) -> PreStepResult:
        ticket: SupportTicket = request.payload
        try:
            result: RefundEvaluationResult = self.evaluator.evaluate(
                ticket, prior.get(CLASSIFICATION_STEP)
            )
        except Exception:
            # Текст исключения в trace не пишем.
            result = RefundEvaluationResult(
                status=RefundEvaluationStatus.POLICY_ERROR,
                reason_code="refund_evaluation_error",
            )

        if result.status == RefundEvaluationStatus.NOT_APPLICABLE:
            return PreStepResult(record=False)

        return PreStepResult(
            outcome=result,
            context=build_policy_context(result),
            trace_input={"refund_evaluation": True},
            trace_output=_policy_decision_diagnostics(result),
            trace_error=(
                _safe_policy_reason(result.reason_code)
                if result.status
                in (
                    RefundEvaluationStatus.FACTS_UNAVAILABLE,
                    RefundEvaluationStatus.POLICY_ERROR,
                )
                else None
            ),
        )


# The complete vocabulary of the ``create_support_case`` handler. Anything else is unknown.
_CASE_CONFIRMED = frozenset({"created", "already_exists"})
_CASE_REFUSED = frozenset({"ticket_context_required", "identity_verification_required"})


def _read_case(result) -> Reading:
    outcome = result["outcome"]
    if outcome in _CASE_REFUSED:
        return Reading.failed()
    if outcome not in _CASE_CONFIRMED:
        return Reading.unknown()
    return Reading.completed(ref=result["case"]["case_id"], existed=outcome == "already_exists")


def _cases_on_record(store: SupportStore, subject: Subject) -> list[StoredRecord]:
    """Cases of the run's trusted ticket only (subject keys: customer, ticket)."""

    store.require_tenant(subject.tenant)
    _customer_id, ticket_id = subject.keys
    return [StoredRecord(_CASE_TOOL, case.case_id) for case in store.cases_for_ticket(ticket_id)]


def _case_statements(report: ActionReport, *, replaces_model_text: bool) -> list[str]:
    """Facts to add. A plain success adds nothing unless model text was withheld; next to an
    unresolved attempt the confirmed records are always named, so their effect is not lost."""

    refs = report.refs if replaces_model_text or report.unknown else ()
    lines = [
        CASE_EXISTING_STATEMENT.format(ref=ref)
        if ref in report.existing
        else f"Support case {ref} is recorded for this ticket. No person is confirmed as notified."
        for ref in refs
    ]
    if report.unknown:
        lines.append(CASE_UNKNOWN_STATEMENT)
    if report.failed:
        lines.append(CASE_FAILED_STATEMENT)
    return lines


class SupportComposer:
    """Refund statement plus support-case facts from the run journal and the store (ADR-014).

    Model text that appears to claim an action the journal cannot confirm is withheld. That filter is a
    keyword heuristic: other free text passes, so SupportOps answers carry no general guarantee.
    """

    def __init__(self, refund: "RefundComposer | None"):
        self._refund = refund

    def compose(self, outcomes, llm_text: str):
        journal = journal_of(outcomes)
        journal.close()
        report = journal.report(_CASE_TOOL)
        answer, extra = self._refund.compose(outcomes, llm_text) if self._refund else (llm_text, {})
        # a partly failed or unknown attempt does not back "I opened it"
        created = len(report.refs) > len(report.existing) and not (report.failed or report.unknown)
        # Text the refund filter already withheld cannot claim anything any more.
        dropped = not extra.get("refund_llm_text_dropped") and claims_unconfirmed_action(
            llm_text, record_confirmed=created, confirmed_refs=report.refs
        )
        known: tuple[str, ...] = ()
        if dropped:
            # only now is the past needed: it may back a quoted identifier, and must not be denied
            known = tuple(dict.fromkeys((*journal.on_record(_CASE_TOOL), *report.refs)))
            dropped = claims_unconfirmed_action(llm_text, record_confirmed=created, confirmed_refs=known)
        if dropped:
            answer = self._refund.compose(outcomes, "")[0] if self._refund else ""
        # a confirmed record must not leave an empty answer (the worker would report a failed run)
        lines = _case_statements(report, replaces_model_text=dropped or not (answer or "").strip())
        if dropped and not report.completed:
            # an earlier run's record must not be denied
            lines += [CASE_EARLIER_STATEMENT.format(ref=ref) for ref in known] or [CASE_UNCONFIRMED_STATEMENT]
        if lines:
            answer = "\n\n".join(part for part in (answer, "\n".join(lines)) if part)
        if dropped:
            extra["action_llm_text_dropped"] = True
        if report.state is not Outcome.NOT_PERFORMED:
            extra["support_case_state"] = report.state.value
        return answer, extra


class RefundComposer:
    """Детерминированная refund-часть итогового ответа."""

    def compose(self, outcomes, llm_text: str):
        result = outcomes.get(REFUND_STEP)
        answer, dropped = compose_final_answer(result, llm_text)
        extra = {"refund_llm_text_dropped": dropped} if result is not None else {}
        return answer, extra


def _trace_vocabulary(evaluator) -> dict[str, frozenset[str]]:
    intents = frozenset(_KNOWN_INTENTS | {_UNKNOWN_INTENT_LABEL})
    reasons = frozenset(_KNOWN_POLICY_REASONS | {_UNKNOWN_REASON_CODE})
    versions = {"refund-policy-v1"}
    version = getattr(getattr(getattr(evaluator, "engine", None), "config", None), "policy_version", None)
    if type(version) is str and _POLICY_VERSION_RE.fullmatch(version):
        versions.add(version)
    return {
        "intents": intents,
        "primary_intent": intents,
        "model": frozenset(_KNOWN_MODELS | {_UNKNOWN_MODEL_LABEL}),
        "support_case_state": frozenset(o.value for o in Outcome),
        "status": frozenset({s.value for s in RefundEvaluationStatus} | {_UNKNOWN_REASON_CODE}),
        "decision": frozenset(d.value for d in PolicyDecisionType),
        "reason_code": reasons,
        "policy_version": frozenset(versions),
        "error": frozenset(
            {
                *(f"ClassificationError: {k}" for k in (*_SAFE_CLASSIFICATION_KINDS, "unknown")),
                "Unexpected classifier error [classification_error]",
                *reasons,
            }
        ),
    }


def support_capability(
    classifier: TicketClassifier | None,
    refund_evaluator: RefundEvaluationOrchestrator | None,
    *,
    tools: Sequence[ToolSpec] | None = None,
    store: SupportStore | None = None,
) -> Capability:
    """``tools`` — локальная конфигурация инструментов (``None`` — ``support_tools()`` над ``store``).

    ``store`` — the application's grant to read this ticket's cases from that store. Without it
    earlier records are not read: the answer does not state them and does not say there are none.
    """

    if tools is None:
        tools = support_tools(store)
    recorder = OutcomeRecorder(
        SUPPORT_CAPABILITY_ID, None if store is None else partial(_cases_on_record, store)
    )
    observed = tuple(
        recorder.observe(spec, _CASE_SUBJECT, _read_case) if spec.name == _CASE_TOOL else spec
        for spec in tools
    )
    steps = [JournalStep(recorder, ("customer_id", "ticket_id"))]
    if classifier is not None:
        steps.append(ClassificationStep(classifier))
    if refund_evaluator is not None:
        steps.append(RefundEvaluationStep(refund_evaluator))
    return Capability(
        id=SUPPORT_CAPABILITY_ID,
        tools=observed,
        pre_steps=tuple(steps),
        composer=SupportComposer(RefundComposer() if refund_evaluator is not None else None),
        trace_vocabulary=_trace_vocabulary(refund_evaluator),
        degraded_response=CLASSIFICATION_FAILURE_RESPONSE,
    )
