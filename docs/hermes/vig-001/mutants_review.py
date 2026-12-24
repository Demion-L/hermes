"""Мутанты по замечаниям независимого review (F1, F2, N2-N4 в REVIEW.md)."""

_AGENT = "src/hermes_capabilities/supportops/agent.py"
_TOOLS = "src/hermes_capabilities/supportops/tools.py"
_EXECUTOR = "src/hermes_capabilities/supportops/executor.py"
_EXEC_ANCHOR = "        # Модульное имя (его подменяют тесты-шпионы на границе исполнения инструментов).\n"
_TOOLS_ANCHOR = "from hermes_core.tools import ToolSpec\n"
_GUARD = "tests/test_policy_consolidation.py::test_only_policy_engine_holds_refund_day_limits"
_AUTH = "tests/test_classification.py::test_authority_follows_context_for_every_intent"


def _in_tools(mid, guarantee, body, expect):
    return dict(id=mid, guarantee=guarantee, edits=[(_TOOLS, _TOOLS_ANCHOR, _TOOLS_ANCHOR + "\n\n" + body)],
                tests=[_GUARD], expect=expect)


def _in_execute(mid, guarantee, body, tests, expect):
    return dict(id=mid, guarantee=guarantee, edits=[(_AGENT, _EXEC_ANCHOR, body + _EXEC_ANCHOR)],
                tests=tests, expect=expect)


MUTANTS = [
    _in_execute(
        "R-F1-snapshot-read-on-refusal", "отказ не читает таблицу кейсов через публичный API",
        "        if self.profile.context is not None and tool_call.name not in self.profile.context.allowed_tools:\n"
        "            self.store.cases_snapshot()\n",
        ["tests/test_trusted_ticket_binding.py::test_agent_authorization_refusal_accesses_no_case_data"],
        "assert (['items'] == []"),
    _in_tools("R-F2a-config-assign", "окно не переприсваивается вне политики",
              "def _m(engine, other):\n    engine.config = other\n", "assignment to .config"),
    _in_tools("R-F2b-setattr-config", "окно не подменяется через setattr",
              "def _m(engine, other):\n    setattr(engine, 'config', other)\n", "setattr of config"),
    _in_tools("R-F2c-engine-alias", "движок не конструируется через псевдоним",
              "def _m(cfg):\n    from supportops_agent.business.policy import RefundPolicyEngine\n"
              "    Engine = RefundPolicyEngine\n    return Engine(cfg)\n", "RefundPolicyEngine aliased"),
    _in_tools("R-N2-russian-text", "срок окна не дублируется русским текстом",
              "_HINT = 'Возврат в течение 40 календарных дней.'\n", "day-limit text"),
    dict(id="R-N3-import-module-keyword", guarantee="import_module(name=...) не обходит стража слоёв",
         edits=[(_EXECUTOR, "\nclass ToolCall(_core.ToolCall):",
                 "\ndef _m():\n    import importlib\n"
                 "    return importlib.import_module(name='hermes_capabilities.supportops.agent')\n\n\n"
                 "class ToolCall(_core.ToolCall):")],
         tests=["tests/test_package_layering.py::test_dependencies_point_only_downwards"],
         expect="hermes_capabilities.supportops.executor -> hermes_capabilities.supportops.agent"),
    _in_execute(
        "R-N4a-multi-intent-revokes", "многозначная классификация не отзывает grant",
        "        _c = self.outcomes.get(CLASSIFICATION_STEP)\n"
        "        if len(getattr(getattr(_c, 'classification', _c), 'intents', ())) > 1:\n"
        "            return execute_tool_call(tool_call, self.profile.tools, None, self.profile.policy, trusted=trusted)\n",
        [_AUTH + "[granted]"], "order_status+refund_request"),
    _in_execute(
        "R-N4b-multi-intent-grants", "многозначная классификация не выдаёт прав",
        "        _c = self.outcomes.get(CLASSIFICATION_STEP)\n"
        "        if len(getattr(getattr(_c, 'classification', _c), 'intents', ())) > 1:\n"
        "            return execute_tool_call(tool_call, self.profile.tools, ExecutionContext(\n"
        "                agent_id='a', allowed_tools=frozenset({tool_call.name})), self.profile.policy, trusted=trusted)\n",
        [_AUTH + "[not_granted]"], "order_status+refund_request"),
]
