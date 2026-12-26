"""Архитектурные границы SupportOps (статическая проверка импортов).

Домен ``supportops_agent`` и перенесённая из него capability ``hermes_capabilities.supportops``
(IDEA-008). Зависимость только строго вниз по слоям:

    models, hermes_capabilities.errors
    <- classification <- business
    <- authorization, tools <- executor
    <- agent_state, run_manager <- capability <- factory, agent

Импорт service-слоя из агентного ядра и capability запрещён.
"""

from __future__ import annotations

import ast
from pathlib import Path

SRC = Path(__file__).resolve().parents[1] / "src"
ROOT = SRC / "supportops_agent"
LAYERS = ["models", "classification", "business"]  # снизу вверх

_CAP = "hermes_capabilities.supportops"
CAPABILITY_ROOT = SRC / "hermes_capabilities" / "supportops"
_RANKED = [  # снизу вверх; модули одного ранга друг друга не импортируют
    {"supportops_agent.models", "hermes_capabilities.errors", "hermes_capabilities.outcomes",
     "hermes_capabilities.messages", "hermes_capabilities.read_grant"},
    {"supportops_agent.classification"},
    {"supportops_agent.business"},
    {f"{_CAP}.authorization", f"{_CAP}.tools", f"{_CAP}.templates"},
    {f"{_CAP}.executor"},
    {f"{_CAP}.agent_state", f"{_CAP}.run_manager"},
    {f"{_CAP}.capability"},
    {f"{_CAP}.factory", f"{_CAP}.agent"},
]
RANK = {unit: i for i, units in enumerate(_RANKED) for unit in units}
_PACKAGE_ROOTS = {"supportops_agent", "hermes_capabilities", _CAP}  # их __init__ не импортирует слои
_INTERNAL = ("supportops_agent", "hermes_capabilities")
_SERVICE_SIDE = {"hermes_service", "hermes_tenancy", "hermes_demo", "evaluation", "run_agent"}


def _layer(module: str) -> str | None:
    parts = module.split(".")
    return parts[1] if parts[0] == "supportops_agent" and len(parts) > 1 else None


def _imports(path: Path) -> set[str]:
    out: set[str] = set()
    for n in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
        if isinstance(n, ast.ImportFrom):
            assert n.level == 0, f"{path}: относительные импорты запрещены, используйте абсолютные"
            if n.module:
                out.add(n.module)
                out.update(f"{n.module}.{a.name}" for a in n.names)
        elif isinstance(n, ast.Import):
            out.update(a.name for a in n.names)
    return out


def _files() -> list[Path]:
    files = sorted(p for p in ROOT.rglob("*.py") if "__pycache__" not in p.parts)
    assert len(files) >= 8
    return files


def _capability_files() -> list[Path]:
    files = sorted(p for p in CAPABILITY_ROOT.rglob("*.py") if "__pycache__" not in p.parts)
    assert len(files) >= 9  # гард не должен сканировать пустоту
    return files


def _module(path: Path) -> str:
    return ".".join(path.relative_to(SRC).with_suffix("").parts).removesuffix(".__init__")


def _unit(module: str) -> str | None:
    """Единица слоя, которой принадлежит модуль; ``None`` — корень пакета."""

    parts = module.split(".")
    size = 3 if module == _CAP or module.startswith(_CAP + ".") else 2
    return ".".join(parts[:size]) if len(parts) >= size and module != _CAP else None


def _targets(source: str) -> tuple[set[str], list[str]]:
    """Внутренние модули, которые импортирует исходник (в т.ч. внутри функций), и относительные импорты."""

    targets: set[str] = set()
    relative: list[str] = []
    for n in ast.walk(ast.parse(source)):
        if isinstance(n, ast.ImportFrom):
            if n.level:
                relative.append("." * n.level + (n.module or ""))
            elif n.module:
                # из корня пакета импортируется подмодуль: ``from supportops_agent import business``
                targets.update(n.module if _unit(n.module) else f"{n.module}.{a.name}" for a in n.names)
        elif isinstance(n, ast.Import):
            targets.update(a.name for a in n.names)
        elif isinstance(n, ast.Call) and (n.args or n.keywords):
            name = getattr(n.func, "attr", getattr(n.func, "id", ""))
            arg = n.args[0] if n.args else next((k.value for k in n.keywords if k.arg == "name"), None)
            if name in {"import_module", "__import__"} and isinstance(arg, ast.Constant) and isinstance(arg.value, str):
                if arg.value.startswith("."):
                    relative.append(arg.value)
                else:
                    targets.add(arg.value)
    return targets, relative


def layer_violations(module: str, source: str) -> list[str]:
    own = _unit(module)
    if own is None:
        if module not in _PACKAGE_ROOTS:
            return [f"{module}: модуль без объявленного слоя"]
        own_rank = -1
    elif own not in RANK:
        return [f"{module}: модуль без объявленного слоя"]
    else:
        own_rank = RANK[own]
    targets, relative = _targets(source)
    found = [f"{module}: относительный импорт {name}" for name in relative]
    for target in sorted(targets):
        if target.split(".")[0] not in _INTERNAL:
            continue
        dep = _unit(target)
        if dep is not None and dep == own:
            continue
        if dep not in RANK:
            found.append(f"{module} -> {target}: корень пакета или модуль без объявленного слоя")
        elif RANK[dep] >= own_rank:
            found.append(f"{module} -> {dep}: зависимость не вниз")
    return found


def service_side_imports(source: str) -> set[str]:
    targets, _ = _targets(source)
    return {t.split(".")[0] for t in targets} & _SERVICE_SIDE


def test_every_top_level_module_and_package_has_a_declared_layer():
    names = {p.stem if p.is_file() else p.name for p in ROOT.iterdir() if p.name not in {"__pycache__", "__init__.py"}}
    assert names == set(LAYERS)
    declared = {u for u in RANK if u.startswith(_CAP + ".")}
    on_disk = {u for u in (_unit(_module(p)) for p in _capability_files()) if u}
    assert on_disk == declared, f"слои capability: без слоя {on_disk - declared}, исчезли {declared - on_disk}"


def test_dependencies_point_only_downwards():
    rank = {name: i for i, name in enumerate(LAYERS)}
    for path in _files():
        own = path.relative_to(ROOT).parts[0].removesuffix(".py")
        if own == "__init__":
            continue
        for mod in _imports(path):
            dep = _layer(mod)
            if dep in rank and dep != own:
                assert rank[dep] < rank[own], f"{path.relative_to(ROOT)} ({own}) импортирует {mod} ({dep})"

    shared = [SRC / "hermes_capabilities" / name for name in ("__init__.py", "errors.py")]
    found = [v for path in [*_files(), *_capability_files(), *shared]
             for v in layer_violations(_module(path), path.read_text(encoding="utf-8"))]
    assert not found, "\n".join(found)


def test_agent_core_does_not_import_service_layer():
    for path in _files():
        assert not any(m.split(".")[0] == "hermes_service" for m in _imports(path)), path
    for path in [*_files(), *_capability_files()]:
        found = service_side_imports(path.read_text(encoding="utf-8"))
        assert not found, f"service-слой в {_module(path)}: {sorted(found)}"


def test_negative_controls_the_layer_detector():
    executor, tools = f"{_CAP}.executor", f"{_CAP}.tools"
    agent = f"{_CAP}.agent: зависимость не вниз"
    for source in (
        f"from {_CAP}.agent import SupportAgent",
        f"from {_CAP} import agent",
        f"import {_CAP}.agent",
        f"def f():\n    from {_CAP} import agent as a",
        f"import importlib\nimportlib.import_module('{_CAP}.agent')",
        f"__import__('{_CAP}.agent')",
        f"import importlib\nimportlib.import_module(name='{_CAP}.agent')",
    ):
        assert layer_violations(executor, source) == [f"{executor} -> {agent}"], source
    for source in ("from . import agent", "from .agent import SupportAgent", f"from {_CAP} import *",
                   f"import {_CAP}", "from hermes_capabilities import supportops",
                   "from hermes_capabilities.property_maintenance import store"):
        assert layer_violations(executor, source), source
    assert layer_violations(tools, f"from {_CAP} import authorization")  # один ранг
    assert layer_violations("supportops_agent.business.policy", f"from {_CAP} import tools")
    assert layer_violations("supportops_agent.models", "from supportops_agent import business")
    assert layer_violations(_CAP, f"from {_CAP} import agent")  # __init__ пакета
    assert layer_violations(f"{_CAP}.helpers", "import json")  # новый модуль без слоя
    assert layer_violations(executor, f"from {_CAP}.tools import x\nfrom supportops_agent import models\n"
                                      "from hermes_core import executor") == []
    assert service_side_imports("def f():\n    from hermes_service import app") == {"hermes_service"}
    assert service_side_imports("import evaluation.runner\nfrom hermes_tenancy.config import X")
