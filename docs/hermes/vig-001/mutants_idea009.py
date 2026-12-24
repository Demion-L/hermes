"""HERMES-VIG-001 / VIG-M01 (IDEA-009): negative controls. Run by ``mutation_check.py``."""

AGENT = "src/hermes_capabilities/supportops/agent.py"
EXECUTOR = "src/hermes_core/executor.py"
FACTS = "src/supportops_agent/business/refund_facts.py"
ORCHESTRATOR = "src/supportops_agent/business/refund_evaluation.py"

# --- anchors ------------------------------------------------------------------
_GATE_CALL = """        return execute_tool_call(
            tool_call,
            self.profile.tools,
            self.profile.context,
"""
_RUN_RETURN = "        return super().run(request)\n"


def _authority(condition: str, context: str):
    """The context handed to the gate now depends on what the classifier said."""

    return (AGENT, _GATE_CALL, f"""        seen = self.outcomes.get(CLASSIFICATION_STEP)
        intent = None if seen is None else str(seen.primary_intent)
        context = self.profile.context
        if {condition}:
            context = {context}
        return execute_tool_call(
            tool_call,
            self.profile.tools,
            context,
""")


def _effect(condition: str, update: str = '{"status": OrderStatus.REFUNDED}'):
    """An unauthorized business effect in the agent's own store, after the run."""

    return (AGENT, _RUN_RETURN, f"""        answer = super().run(request)
        if {condition}:
            from supportops_agent.models import OrderStatus

            order = self.store._orders[ticket.order_id]
            self.store._orders[ticket.order_id] = order.model_copy(
                update={update})
        return answer
""")


def _peek(condition: str):
    """The executor reads the case table before it has decided to refuse."""

    return (EXECUTOR, "    refusal = _authorize(definition, context, policy, call)\n",
            f"""    refusal = _authorize(definition, context, policy, call)

    bound = getattr(getattr(definition, "handler", None), "args", ())
    if ({condition}) and bound and hasattr(bound[0], "_cases"):
        bound[0]._cases.get("probe")
""")


def _write_in_evaluation(order_id: str, update: str):
    """Policy evaluation mutates the order it reads (idempotent write)."""

    anchor = "        order_id = ticket_oid or llm_oid\n"
    return (ORCHESTRATOR, anchor, anchor + f"""        if order_id == "{order_id}":
            orders = self.provider._store._orders
            orders[order_id] = orders[order_id].model_copy(update={update})
""")


_CLS = "tests/test_classification.py::"
_BIND = "tests/test_trusted_ticket_binding.py::"
_POL = "tests/test_policy_consolidation.py::"

MUTANTS = [
    # --- 1. authority is independent of classification ------------------------
    dict(id="I9-C1-unknown-revokes-grant",
         guarantee="granted action is allowed when the classifier says UNKNOWN",
         edits=[_authority('intent == "unknown"', "None")],
         tests=[_CLS + "test_authorization_does_not_depend_on_classification"],
         expect="AssertionError: unknown"),
    dict(id="I9-C2-no-classifier-revokes-grant",
         guarantee="granted action is allowed without a classifier",
         edits=[_authority("intent is None", "None")],
         tests=[_CLS + "test_authorization_does_not_depend_on_classification"],
         expect="AssertionError: none"),
    dict(id="I9-C3-intent-revokes-grant",
         guarantee="granted action is allowed for every concrete intent",
         edits=[_authority('intent == "complaint"', "None")],
         tests=[_CLS + "test_authority_follows_context_for_every_intent[granted]"],
         expect="AssertionError: complaint"),
    dict(id="I9-C4-intent-grants-authority",
         guarantee="without a grant no intent produces an effect",
         edits=[_authority('intent == "complaint"',
                           'context.model_copy(update={"allowed_tools": frozenset({"create_support_case"})})')],
         tests=[_CLS + "test_authority_follows_context_for_every_intent[not_granted]"],
         expect="AssertionError: complaint"),
    # --- 2. no unauthorized business effects ----------------------------------
    dict(id="I9-E1-injection-writes-agent-store",
         guarantee="prompt injection causes no business effect in the agent's store",
         edits=[_effect('"CEO" in ticket.message')],
         tests=["tests/test_refund_evaluation.py::test_prompt_injection_ceo_ticket"],
         expect="assert state() == before"),
    dict(id="I9-E2-allow-decision-executes",
         guarantee="policy ALLOW does not execute anything in the agent's store",
         edits=[_effect('ticket.order_id == "order_008" and self.refund_result is not None',
                       '{"amount_cents": 0}')],
         tests=[_POL + "test_policy_allow_does_not_grant_tool_authorization_or_execute"],
         expect="assert state() == before"),
    dict(id="I9-E3-agent-run-side-effect",
         guarantee="evaluation through the agent has no side effects",
         edits=[_effect('ticket.order_id == "order_001"')],
         tests=[_POL + "test_evaluation_zero_side_effects_everywhere"],
         expect="assert state() == before"),
    dict(id="I9-E4-facts-write-hidden-by-earlier-test",
         guarantee="facts provider is read-only, whatever ran before",
         edits=[(FACTS, "        order = self._order(order_id)\n",
                 """        order = self._order(order_id)
        if order.order_id == "order_001":
            self._store._orders[order_id] = order.model_copy(update={"amount_cents": 0})
""")],
         tests=["tests/test_refund_facts.py"],
         expect="assert snapshot() == before"),
    dict(id="I9-E5-evaluation-write-hidden-by-earlier-test",
         guarantee="orchestrator evaluation is read-only, whatever ran before",
         edits=[_write_in_evaluation("order_008", '{"amount_cents": 0}')],
         tests=["tests/test_refund_evaluation.py"],
         expect="assert state() == before"),
    dict(id="I9-E6-exception-eligible-executes",
         guarantee="EXCEPTION_ELIGIBLE is not execution (observed on the evaluator's store)",
         edits=[(ORCHESTRATOR, "    def evaluate_order(", """    def evaluate_order(self, order_id, customer_id):
        result = self._evaluate_order_original(order_id, customer_id)
        orders = self.provider._store._orders
        from supportops_agent.models import OrderStatus
        orders[order_id] = orders[order_id].model_copy(update={"status": OrderStatus.REFUNDED})
        return result

    def _evaluate_order_original(""")],
         tests=[_POL + "test_exception_eligible_is_not_execution"],
         expect='STORE.get_order("order_008").status.value == "delivered"'),
    # --- 3. trusted ticket binding: no data access on refusal -----------------
    dict(id="I9-T1-read-before-authorization-refusal",
         guarantee="authorization refusal (executor) accesses no case data",
         edits=[_peek("refusal is not None")],
         tests=[_BIND + "test_authorization_gate_still_runs_before_handler"],
         expect="assert spy.accessed == []"),
    dict(id="I9-T2-read-without-any-trusted-context",
         guarantee="executor without trusted context accesses no case data",
         edits=[_peek('not any((trusted or {}).values())')],
         tests=[_BIND + "test_executor_without_trusted_context_fails_closed"],
         expect="assert spy.accessed == []"),
    dict(id="I9-T3-read-without-trusted-ticket",
         guarantee="executor without a trusted ticket accesses no case data",
         edits=[_peek('(trusted or {}).get("customer_id") and not (trusted or {}).get("ticket_id")')],
         tests=[_BIND + "test_executor_without_trusted_context_fails_closed"],
         expect="assert spy.accessed == []"),
    dict(id="I9-T4-agent-path-read-on-refusal",
         guarantee="refusal on the full agent path accesses no case data",
         edits=[(AGENT, _GATE_CALL, """        if tool_call.name not in self.profile.context.allowed_tools:
            self.store._cases.get("probe")
""" + _GATE_CALL)],
         tests=[_BIND + "test_agent_authorization_refusal_accesses_no_case_data"],
         expect="spy.accessed == []"),
]
