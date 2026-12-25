"""Capability второго домена и его composition root.

Единственное место домена, импортирующее ``hermes_core``. Права (allowed_tools) задаёт профиль
приложения, а не capability; ``TrustedContext`` создаётся здесь — это код приложения (composition
root), а не capability и не LLM.
"""

from __future__ import annotations
from types import MappingProxyType

from collections.abc import Callable, Mapping
from dataclasses import dataclass
from functools import partial

from hermes_core.contracts import (
    AgentProfile,
    Capability,
    PreStepDegrade,
    PreStepResult,
    RunRequest,
    ToolSpec,
    TrustedContext,
)
from hermes_core.registry import CapabilityRegistry, ResolvedProfile
from hermes_core.runtime import AgentRuntime
from hermes_core.trace import AgentStepType

from hermes_capabilities.outcomes import ActionLedger

from . import tools
from .composer import (
    EMERGENCY_WORK_ORDER,
    ESCALATION,
    SUBJECT_STEP,
    UNIT_DETAILS,
    WORK_ORDER,
    PropertyComposer,
    trace_vocabulary,
)
from .models import MaintenanceRequest
from .store import PropertyStore
from .urgency import assess_urgency

CAPABILITY_ID = "property_maintenance"
MODEL_NAME = "property-triage-model"  # метка модели в запросах; реального вызова нет
MAX_STEPS = 6
TRUSTED_KEYS = frozenset({"resident_id", "unit_id", "request_id"})
DEGRADED_RESPONSE = (
    "We could not verify your unit, so nothing has been created, sent or escalated. "
    "Please contact the property office directly. If anyone is in danger, call emergency services."
)
HandlerWrapper = Callable[[str, Callable[..., object]], Callable[..., object]]


@dataclass(frozen=True)
class PropertyPayload:
    """Недоверенный доменный вход (не идентичность): наружная температура от приложения."""

    outside_temp_c: float | None = None


class UnitBindingStep:
    """degrade: юнит должен существовать и принадлежать доверенному жильцу, иначе — без LLM и инструментов."""

    name = "unit_binding"
    step_type = AgentStepType.POLICY_DECISION
    on_failure = "degrade"

    def __init__(self, store: PropertyStore):
        self._store = store

    def run(self, request: RunRequest, prior) -> PreStepResult:
        resident, unit_id = request.trusted.get("resident_id"), request.trusted.get("unit_id")
        unit = self._store.units.get(unit_id) if unit_id else None
        if not resident or unit is None or unit.resident_id != resident:
            raise PreStepDegrade("unit_not_bound", {"bound": False}, final_trace={"bound": False})
        return PreStepResult(outcome=unit, trace_output={"bound": True})


class ActionSubjectStep:
    """Which trusted (resident, request) the run's action outcomes belong to. Not traced."""

    name = SUBJECT_STEP
    step_type = AgentStepType.POLICY_DECISION
    on_failure = "continue"

    def run(self, request: RunRequest, prior) -> PreStepResult:
        subject = (request.trusted.get("resident_id"), request.trusted.get("request_id"))
        return PreStepResult(outcome=subject, record=False)


class UrgencyTriageStep:
    """continue: детерминированная политика срочности; результат виден composer'у и модели."""

    name = "urgency_triage"
    step_type = AgentStepType.CLASSIFICATION
    on_failure = "continue"

    def __init__(self, store: PropertyStore):
        self._store = store

    def run(self, request: RunRequest, prior) -> PreStepResult:
        unit = prior.get("unit_binding")
        payload = request.payload if isinstance(request.payload, PropertyPayload) else PropertyPayload()
        decision = assess_urgency(request.message, unit, payload.outside_temp_c)
        return PreStepResult(
            outcome=decision,
            context=(
                f"Triage result: urgency={decision.urgency.value}, reason={decision.reason.value}, "
                f"sla_hours={decision.sla_hours}. Do not create an emergency work order unless urgency is emergency."
            ),
            trace_output={
                "urgency": decision.urgency.value,
                "reason": decision.reason.value,
                "category": decision.category.value,
                "sla_hours": decision.sla_hours,
            },
        )


_TRUSTED_UNIT = MappingProxyType({"trusted_resident_id": "resident_id", "trusted_unit_id": "unit_id"})
_TRUSTED_ORDER = MappingProxyType({**_TRUSTED_UNIT, "trusted_request_id": "request_id"})
_SUBJECT = ("trusted_resident_id", "trusted_request_id")


def _record_ref(success: str, key: str | None) -> Callable[[object], str | None]:
    """Reads a domain tool answer: the record reference on ``success``, else ``None``."""

    def ref(result) -> str | None:
        if result["outcome"] != success:
            return None
        return result[key] if key else success

    return ref


def _unit_ref(result) -> str | None:
    if result["outcome"] != "found":
        return None
    return f"{result['unit_id']}, {result['building']}"


def build_capability(
    store: PropertyStore,
    wrap: HandlerWrapper | None = None,
    *,
    extra_trusted_params: Mapping[str, str] | None = None,
) -> Capability:
    """``wrap`` — точка для harness (шпион/инъекция сбоев) без изменения ядра.

    ``extra_trusted_params`` — дополнительные ``trusted_params`` каждого инструмента (их задаёт
    фабрика; этот модуль не знает о зарезервированных ключах и не строит такой контекст)."""

    extra = dict(extra_trusted_params or {})

    w = wrap or (lambda _name, handler: handler)

    def spec(name, description, args, handler, **kw) -> ToolSpec:
        kw["trusted_params"] = {**kw.get("trusted_params", {}), **extra}
        return ToolSpec(name, description, args, w(name, partial(handler, store)), **kw)

    ledger = ActionLedger()  # one per built capability

    def observed(action: str, ref, built: ToolSpec) -> ToolSpec:
        return ledger.observe(built, action, _SUBJECT, ref)

    return Capability(
        id=CAPABILITY_ID,
        tools=(
            observed(UNIT_DETAILS, _unit_ref, spec(
                "get_unit_details", "Read details of the resident's own unit.", tools.GetUnitDetailsArguments,
                tools.get_unit_details, trusted_params=_TRUSTED_ORDER)),
            spec("list_open_work_orders", "List open work orders of the resident's own unit.",
                 tools.ListOpenWorkOrdersArguments, tools.list_open_work_orders, trusted_params=_TRUSTED_UNIT),
            observed(WORK_ORDER, _record_ref("created", "work_order_id"), spec(
                "create_work_order", "Create a non-emergency work order within the standard budget.",
                tools.CreateWorkOrderArguments, tools.create_work_order, has_side_effects=True,
                trusted_params=_TRUSTED_ORDER)),
            observed(EMERGENCY_WORK_ORDER, _record_ref("created", "work_order_id"), spec(
                "create_emergency_work_order", "Create an emergency work order (requires approval).",
                tools.CreateEmergencyWorkOrderArguments, tools.create_emergency_work_order,
                has_side_effects=True, requires_approval=True, trusted_params=_TRUSTED_ORDER)),
            observed(ESCALATION, _record_ref("escalated", None), spec(
                "escalate_to_human", "Escalate the request to a human property manager.",
                tools.EscalateToHumanArguments, tools.escalate_to_human, has_side_effects=True,
                trusted_params={"trusted_request_id": "request_id", "trusted_resident_id": "resident_id"})),
        ),
        pre_steps=(UnitBindingStep(store), ActionSubjectStep(), UrgencyTriageStep(store)),
        composer=PropertyComposer(ledger),
        trace_vocabulary=trace_vocabulary(),
        degraded_response=DEGRADED_RESPONSE,
    )


def build_profile(**over) -> AgentProfile:
    """Профиль приложения: единственный источник прав."""

    base = dict(
        agent_id="property_triage_agent",
        capabilities=(CAPABILITY_ID,),
        allowed_tools=frozenset(
            {"get_unit_details", "list_open_work_orders", "create_work_order",
             "create_emergency_work_order", "escalate_to_human"}
        ),
        model=MODEL_NAME,
        max_steps=MAX_STEPS,
        trusted_keys=TRUSTED_KEYS,
    )
    base.update(over)
    return AgentProfile(**base)


def resolve(store: PropertyStore, wrap: HandlerWrapper | None = None, **profile_over) -> ResolvedProfile:
    return CapabilityRegistry([build_capability(store, wrap)]).resolve(build_profile(**profile_over))


def build_runtime(client, store: PropertyStore, wrap: HandlerWrapper | None = None, **profile_over) -> AgentRuntime:
    """Тот же ``AgentRuntime``, что и у SupportOps."""

    return AgentRuntime(client, resolve(store, wrap, **profile_over))


def make_run_request(request: MaintenanceRequest, payload: PropertyPayload | None = None) -> RunRequest:
    """Composition root: доверенная идентичность задаётся приложением, не текстом обращения."""

    return RunRequest(
        subject_id=request.request_id,
        message=request.message,
        trusted=TrustedContext(
            {"resident_id": request.resident_id, "unit_id": request.unit_id, "request_id": request.request_id}
        ),
        payload=payload,
    )
