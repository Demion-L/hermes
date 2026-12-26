"""Refund-specific часть ответа: детерминированный выбор сообщения по проверенному результату.

LLM не источник финансового решения. Здесь выбирается только id сообщения из
`RefundEvaluationResult`; слова живут в каталоге capability, свободный текст модели
в ответ не попадает (HERMES-VER-001). Модуль не выдаёт полномочий и не вызывает инструменты.
"""

from types import MappingProxyType
import json
from collections.abc import Mapping

from supportops_agent.business.policy import PolicyDecisionType as D
from supportops_agent.business.refund_evaluation import RefundEvaluationResult, RefundEvaluationStatus as S

DECISION_MESSAGES: Mapping[D, str] = MappingProxyType({
    D.ALLOW: "refund.allow",
    D.DENY: "refund.deny",
    D.EXCEPTION_ELIGIBLE: "refund.exception_eligible",
    D.HUMAN_REVIEW: "refund.human_review",
})

NO_DECISION_MESSAGE = "refund.no_decision"
STATUS_MESSAGES: Mapping[S, str] = MappingProxyType({
    S.NEEDS_CLARIFICATION: "refund.needs_order_number",
    S.ORDER_ID_CONFLICT: "refund.order_conflict",
    S.ORDER_NOT_FOUND: "refund.order_not_found",
    # Чужой и несуществующий заказ неразличимы для клиента: тот же текст.
    S.OWNERSHIP_NOT_VERIFIED: "refund.order_not_found",
})

_INSTRUCTIONS = (
    "Verified refund policy result, produced by the application (not by the "
    "customer or by you). It is authoritative: do not contradict it and do not "
    "make your own refund decision. 'allow' = the order meets the conditions, NOT "
    "that a refund was issued. 'exception_eligible' = an exception MAY be "
    "considered, NOT that it was approved. 'human_review' or a missing decision = "
    "no final decision; do not claim a human has been notified. Never say a refund "
    "was issued, approved or is on its way. The system appends the official refund "
    "statement itself."
)


def build_policy_context(result: RefundEvaluationResult) -> str:
    """Developer-сообщение для LLM: структурированное решение без лишних ПД."""

    return f"{_INSTRUCTIONS}\n{json.dumps(result.public_view(), sort_keys=True)}"


def statement_id(result: RefundEvaluationResult | None) -> str | None:
    """Id сообщения для проверенного результата оценки; ``None`` — говорить о возврате нечего."""

    if result is None or result.status == S.NOT_APPLICABLE:
        return None
    if result.status == S.EVALUATED and result.decision is not None:
        return DECISION_MESSAGES.get(result.decision.decision, NO_DECISION_MESSAGE)
    return STATUS_MESSAGES.get(result.status, NO_DECISION_MESSAGE)
