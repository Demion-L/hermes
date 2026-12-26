"""SupportOps capability: pre-steps, final composer, trace vocabulary and the capability factory.

Everything domain-specific that the execution core used to hard-code lives here and is handed to
the core only through ``hermes_core`` contracts (``Capability``, ``PreStep``, ``FinalComposer``,
``ToolSpec``). The capability never receives an ``ExecutionContext`` or a policy (G8).
"""

import dataclasses
import re
from collections.abc import Sequence
from functools import partial
from types import MappingProxyType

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

from hermes_capabilities.messages import DEFAULT_LOCALE, Message
from hermes_capabilities.outcomes import (
    ActionReport,
    JournalStep,
    Label,
    OperationRecord,
    Outcome,
    OutcomeRecorder,
    Reading,
    StoredRecord,
    Subject,
    journal_of,
)
from hermes_capabilities.supportops.templates import CATALOG, EN
from hermes_capabilities.supportops.tools import SUPPORT_TOOL_NAMES, support_tools
from supportops_agent.business.policy import PolicyDecisionType
from supportops_agent.business.refund_evaluation import (
    RefundEvaluationOrchestrator,
    RefundEvaluationResult,
    RefundEvaluationStatus,
)
from supportops_agent.business.store import SupportStore
from supportops_agent.business.refund_response import (
    DECISION_MESSAGES,
    NO_DECISION_MESSAGE,
    build_policy_context,
    statement_id,
)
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

CASE_UNCONFIRMED_STATEMENT = EN["case.unconfirmed"]
CASE_EARLIER_STATEMENT = EN["case.earlier"]
CASE_EXISTING_STATEMENT = EN["case.existing"]
CASE_UNKNOWN_STATEMENT = EN["case.unknown"]
CASE_FAILED_STATEMENT = EN["case.failed"]

# Fail-closed ответ при ожидаемой ошибке классификации (M03-D3): фиксированный,
# не генерируется LLM, не зависит от тикета и не содержит диагностики.
CLASSIFICATION_FAILURE_RESPONSE = CATALOG.render([Message("general.unable")])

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
    """Cases of the run's trusted tenant, customer and ticket only (subject keys: customer, ticket)."""

    store.require_tenant(subject.tenant)
    customer_id, ticket_id = subject.keys
    return [
        StoredRecord(_CASE_TOOL, case.case_id)
        for case in store.cases_for_ticket(ticket_id, customer_id=customer_id)
    ]


# --- readers of the read tools: facts only from fields of a successful answer --------------------
# An answer "nothing matches" is a completed lookup with ``found=False`` and no value taken from it:
# the identifier it may echo is the model's argument.

_NOT_FOUND = MappingProxyType({"ref": "none", "found": False})
_TRACKING_KINDS = frozenset({"tracking_found", "not_shipped", "no_shipment"})


def _optional(name: str, value) -> dict[str, object]:
    """One display fact of a system-of-record field, or nothing when it cannot be shown."""

    text = value if type(value) is str else ""
    return {name: Label(text)} if 0 < len(text) <= 80 and text.isprintable() else {}


def _read_order(result) -> Reading:
    if result is None:
        return Reading.completed(**_NOT_FOUND)
    if "outcome" in result:  # identity refusal
        return Reading.failed()
    cents = result["amount_cents"]
    return Reading.completed(
        ref=result["order_id"], found=True, status=str(result["status"]),
        amount=f"{cents // 100}.{cents % 100:02d}", currency=result["currency"],
    )


def _read_tracking(result) -> Reading:
    outcome = result["outcome"]
    if outcome == "order_not_found":
        return Reading.completed(**_NOT_FOUND)
    if outcome == "identity_verification_required":
        return Reading.failed()
    if outcome not in _TRACKING_KINDS:
        return Reading.unknown()
    facts = {"ref": result["order_id"], "found": True, "kind": outcome}
    if outcome == "no_shipment":
        facts["status"] = str(result["order_status"])
    if outcome == "tracking_found":
        facts["shipment"] = str(result["shipment_status"])
        for name, key in (("carrier", "carrier"), ("number", "tracking_number"), ("date", "last_update")):
            facts.update(_optional(name, result.get(key)))
    return Reading.completed(**facts)


def _read_customer(result) -> Reading:
    if result is None:
        return Reading.completed(**_NOT_FOUND)
    if "outcome" in result:
        return Reading.failed()
    return Reading.completed(ref=result["customer_id"], found=True)  # no PII in answers (MT-06)


_REFUND_DECISIONS = MappingProxyType({decision.value: message for decision, message in DECISION_MESSAGES.items()})
_REFUND_STATUSES = MappingProxyType({
    "order_not_verified": "refund.order_not_found",
    "facts_unavailable": NO_DECISION_MESSAGE,
    "policy_error": NO_DECISION_MESSAGE,
})


def _read_eligibility(result) -> Reading:
    outcome = result["outcome"]
    if outcome == "identity_verification_required":
        return Reading.failed()
    if outcome == "evaluated":
        message = _REFUND_DECISIONS.get(result.get("decision"), NO_DECISION_MESSAGE)
    elif outcome in _REFUND_STATUSES:
        message = _REFUND_STATUSES[outcome]
    else:
        return Reading.unknown()
    return Reading.completed(ref=message)


_READERS = MappingProxyType({
    "lookup_order": _read_order,
    "get_order_tracking": _read_tracking,
    "lookup_customer": _read_customer,
    "check_refund_eligibility": _read_eligibility,
})


def _observed(recorder: OutcomeRecorder, spec: ToolSpec) -> ToolSpec:
    """``spec`` recording its outcome in the run journal, or ``spec`` itself when it cannot be
    attributed to the run's subject (then the answer says nothing about it)."""

    if spec.name == _CASE_TOOL:
        return recorder.observe(spec, _CASE_SUBJECT, _read_case)
    reader = _READERS.get(spec.name)
    if reader is None or "trusted_customer_id" not in spec.trusted_params:
        return spec
    if "trusted_ticket_id" not in spec.trusted_params:
        # The journal is keyed by (customer, ticket): inject the trusted ticket, drop it before
        # the handler (handoff §8).
        handler = spec.handler
        spec = dataclasses.replace(
            spec,
            handler=lambda trusted_ticket_id=None, **kwargs: handler(**kwargs),
            trusted_params={**spec.trusted_params, "trusted_ticket_id": "ticket_id"},
        )
    return recorder.observe(spec, _CASE_SUBJECT, reader)


# --- sentences --------------------------------------------------------------------------------

_ORDER_STATUSES = frozenset({"paid", "shipped", "delivered", "cancelled", "refunded"})
_SHIPMENT_STATUSES = frozenset({"in_transit", "delivered"})


def _status_message(order: str, status: str) -> Message:
    return Message(f"order.{status}" if status in _ORDER_STATUSES else "order.other", {"order": order})


def _order_messages(operation: str, facts) -> list[Message]:
    order = facts["ref"]
    if operation == "lookup_order":
        total = {"order": order, "amount": facts["amount"], "currency": facts["currency"]}
        return [_status_message(order, facts["status"]), Message("order.total", total)]
    kind = facts["kind"]
    if kind == "not_shipped":
        return [Message("tracking.not_shipped", {"order": order})]
    if kind == "no_shipment":
        return [_status_message(order, facts["status"]), Message("tracking.no_shipment", {"order": order})]
    shipment = facts["shipment"] if facts["shipment"] in _SHIPMENT_STATUSES else "other"
    lines = [Message(f"tracking.{shipment}", {"order": order})]
    for name, message in (("carrier", "tracking.carrier"), ("number", "tracking.number"), ("date", "tracking.updated")):
        if name in facts:
            lines.append(Message(message, {"order": order, name: str(facts[name])}))
    return lines


def _split(records: Sequence[OperationRecord], *operations: str):
    """(facts of found records, whether something was not found, whether an attempt gave no result).

    Arguments are not recorded, so a later success cannot be matched to an earlier failure: both are said.
    """

    mine = [r for r in records if r.operation in operations]
    done = [r for r in mine if r.outcome is Outcome.COMPLETED]
    found = [(r.operation, r.facts) for r in done if r.facts.get("found")]
    return found, any(r.facts.get("found") is False for r in done), len(done) < len(mine)


def _read_messages(records: Sequence[OperationRecord]) -> list[Message]:
    lines: list[Message] = []
    orders, missing, unavailable = _split(records, "lookup_order", "get_order_tracking")
    for operation, facts in orders:
        lines += _order_messages(operation, facts)
    if missing:
        lines.append(Message("order.not_found_some" if orders else "order.not_found"))
    if unavailable:
        answered = orders or missing
        lines.append(Message("order.unavailable_some" if answered else "order.unavailable"))

    profiles, missing, unavailable = _split(records, "lookup_customer")
    if profiles:
        lines.append(Message("customer.found"))
    if missing and not profiles:
        lines.append(Message("customer.not_found"))
    # the only profile a run can find is its own, so having found it answers the question
    if unavailable and not profiles:
        lines.append(Message("customer.unavailable"))
    return lines


def _eligibility_messages(records: Sequence[OperationRecord]) -> list[Message]:
    mine = [r for r in records if r.operation == "check_refund_eligibility"]
    done = [r.facts["ref"] for r in mine if r.outcome is Outcome.COMPLETED]
    results = list(dict.fromkeys(done))
    if not results:
        return [Message("refund.unavailable")] if mine else []
    lines = [Message("refund.differs" if len(results) > 1 else results[0])]
    if len(done) < len(mine):
        lines.append(Message("refund.unavailable_some"))
    return lines


def _case_messages(report: ActionReport) -> list[Message]:
    """This run's cases. New, already there and "only known to exist" are never confused."""

    lines = []
    for ref in report.refs:
        if ref in report.existing:
            # "no new case was created" speaks for the whole answer: only when none was
            all_existing = len(report.existing) == len(report.refs)
            message = "case.existing" if all_existing else "case.existing_among_others"
        else:
            message = "case.recorded" if report.unknown else "case.created"
        lines.append(Message(message, {"ref": ref}))
    return lines


class SupportComposer:
    """The answer, from templates and trusted facts only (ADR-014, D65).

    Facts: the refund policy step, the run journal of the tool handlers and, when the application
    granted it, the business store. The model's text is never read into the answer.
    """

    def __init__(self, refund: "RefundComposer | None", locale: str = DEFAULT_LOCALE):
        self._refund = refund
        self._locale = locale

    def compose(self, outcomes, llm_text: str):
        journal = journal_of(outcomes)
        journal.close()
        report = journal.report(_CASE_TOOL)
        records = journal.records
        policy, extra = self._refund.compose(outcomes, llm_text) if self._refund else ([], {})
        # the policy step speaks for the refund question; the tool's answers only without it
        lines = [*(policy or _eligibility_messages(records)), *_read_messages(records)]

        cases = _case_messages(report)
        if not report.completed:
            # an earlier run's record must not be denied; only existence is claimed
            known = journal.on_record(_CASE_TOOL)
            alone = len(known) == 1 and not report.unknown
            cases = [Message("case.earlier" if alone else "case.recorded", {"ref": ref}) for ref in known]
        if report.unknown:
            cases.append(Message("case.unknown"))
        if report.failed:
            cases.append(Message("case.failed"))
        lines += cases

        classification = outcomes.get(CLASSIFICATION_STEP)
        clarify = getattr(classification, "requires_clarification", False) is True and not policy
        if not lines:
            lines = [Message("case.unconfirmed")]
        if clarify:
            lines.append(Message("general.clarify"))

        if (llm_text or "").strip():
            extra["llm_text_dropped"] = True
        if report.state is not Outcome.NOT_PERFORMED:
            extra["support_case_state"] = report.state.value
        unique = {(m.id, tuple(sorted(m.params.items()))): m for m in lines}
        return CATALOG.render(list(unique.values()), self._locale), extra


class RefundComposer:
    """Детерминированная refund-часть итогового ответа."""

    def compose(self, outcomes, llm_text: str):
        result = outcomes.get(REFUND_STEP)
        message = statement_id(result)
        extra = {} if result is None else {
            "refund_llm_text_dropped": message is not None and bool((llm_text or "").strip())
        }
        return [] if message is None else [Message(message)], extra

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
    observed = tuple(_observed(recorder, spec) for spec in tools)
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
