"""IDEA-008: негативные контроли восстановленных статических стражей (формат: mutation_check.py)."""

_CAP = "src/hermes_capabilities/supportops"
_BUSINESS = "src/supportops_agent/business"
_LAYERS = ["tests/test_package_layering.py::test_dependencies_point_only_downwards"]
_DECLARED = ["tests/test_package_layering.py::test_every_top_level_module_and_package_has_a_declared_layer"]
_SERVICE = ["tests/test_package_layering.py::test_agent_core_does_not_import_service_layer"]
_POLICY = ["tests/test_policy_consolidation.py::test_only_policy_engine_holds_refund_day_limits"]

_EXECUTOR = f"{_CAP}/executor.py"
_EXECUTOR_ANCHOR = '    """Structured request to execute a tool (arguments validated against the SupportOps tools)."""\n'
_TOOLS = f"{_CAP}/tools.py"
_RESPONSE = f"{_BUSINESS}/refund_response.py"
_RESPONSE_ANCHOR = '    """(ответ, отброшен_ли_текст_LLM). Без результата оценки ответ не меняется."""\n'


def _in_executor(statement):
    """Импорт внутри функции: цикл импортов и ошибка сбора не возникают."""

    return (_EXECUTOR, _EXECUTOR_ANCHOR,
            _EXECUTOR_ANCHOR + f"\n    def _mutant(self):\n        {statement}\n")


def _in_response(statement):
    return (_RESPONSE, _RESPONSE_ANCHOR, _RESPONSE_ANCHOR + f"    def _mutant():\n        {statement}\n\n")


def _append(path, code):
    """Вставляет код после уникального импорта ``ToolSpec`` (только tools.py)."""

    return (path, "from hermes_core.tools import ToolSpec\n",
            "from hermes_core.tools import ToolSpec\n" + code)


def _m(id, guarantee, edit, tests, expect):
    return {"id": f"008-{id}", "guarantee": guarantee, "edits": [edit], "tests": tests, "expect": expect}


_UP = "hermes_capabilities.supportops.executor -> hermes_capabilities.supportops.agent: зависимость не вниз"

MUTANTS = [
    _m("L1-from-package", "executor не импортирует agent (from пакет import подмодуль)",
       _in_executor("from hermes_capabilities.supportops import agent"), _LAYERS, _UP),
    _m("L2-import-dotted", "executor не импортирует agent (import a.b.c)",
       _in_executor("import hermes_capabilities.supportops.agent"), _LAYERS, _UP),
    _m("L3-relative", "относительный импорт не обходит стража",
       _in_executor("from . import agent"), _LAYERS,
       "hermes_capabilities.supportops.executor: относительный импорт ."),
    _m("L4-dynamic", "importlib с литералом не обходит стража",
       _in_executor('__import__("hermes_capabilities.supportops.agent")'), _LAYERS, _UP),
    _m("L5-tools-runtime", "tools не импортирует capability",
       _append(_TOOLS, "\ndef _mutant():\n    from hermes_capabilities.supportops.capability import MODEL_NAME\n"),
       _LAYERS, "hermes_capabilities.supportops.tools -> hermes_capabilities.supportops.capability: зависимость не вниз"),
    _m("L6-domain-capability", "домен не импортирует capability",
       _in_response("from hermes_capabilities.supportops import tools"), _LAYERS,
       "supportops_agent.business.refund_response -> hermes_capabilities.supportops.tools: зависимость не вниз"),
    _m("L7-new-module", "новый модуль capability обязан объявить слой",
       (f"{_CAP}/helpers.py", None, "HELPER = True\n"), _DECLARED,
       "без слоя {'hermes_capabilities.supportops.helpers'}"),
    _m("L8-package-init", "__init__ capability не протаскивает слои",
       (f"{_CAP}/__init__.py", "``authorization`` (application-owned rights).\n\"\"\"\n",
        "``authorization`` (application-owned rights).\n\"\"\"\n\n\ndef _mutant():\n"
        "    from hermes_capabilities.supportops import agent\n"), _LAYERS,
       "hermes_capabilities.supportops -> hermes_capabilities.supportops.agent: зависимость не вниз"),
    _m("S1-service", "capability не импортирует service-слой",
       _in_executor("from hermes_service import app"), _SERVICE,
       "service-слой в hermes_capabilities.supportops.executor"),
    _m("P1-constant", "порог окна не дублируется в перенесённом коде",
       _append(_TOOLS, "\n_MUTANT_WINDOW = 30\n"), _POLICY,
       "refund policy duplicated in hermes_capabilities/supportops/tools.py: ['day-limit constant 30']"),
    _m("P2-second-policy-py", "освобождён один policy.py по пути, а не любой по имени",
       (f"{_CAP}/policy.py", None, "WINDOW_DAYS = 40\n"), _POLICY,
       "refund policy duplicated in hermes_capabilities/supportops/policy.py: ['day-limit constant 40']"),
    _m("P3-prompt-text", "срок окна не дублируется текстом",
       _append(_TOOLS, "\n_MUTANT_HINT = 'Refunds are accepted within 40 days.'\n"), _POLICY,
       "day-limit text '40 day'"),
    _m("P4-window-compare", "правило окна не переписано вне политики без литералов",
       _append(_TOOLS, "\ndef _mutant(decision, limit):\n    return decision.days_since_delivery <= limit\n"),
       _POLICY, "['window comparison on days_since_delivery']"),
    _m("P5-config-override", "окно не переконфигурируется вне политики",
       _in_response("from supportops_agent.business.policy import RefundPolicyConfig"), _POLICY,
       "['policy-only import RefundPolicyConfig']"),
]
