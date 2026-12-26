"""Live read grant for earlier business records (ADR-014).

Earlier records are read only while the granting runtime is executing its own run, under the profile
that runtime holds at that moment. A grant computed when a capability is built would outlive a
``reconfigure`` that withdraws it, so no such form is offered. Uses the public runtime API only.
"""

from __future__ import annotations

import contextvars
from collections.abc import Iterator
from contextlib import contextmanager

from hermes_core.authorization import AllowListPolicy, AuthorizationDecision
from hermes_core.registry import ResolvedProfile
from hermes_core.runtime import AgentRuntime

_RUNNING: contextvars.ContextVar[AgentRuntime | None] = contextvars.ContextVar("hermes_running", default=None)


@contextmanager
def running(runtime: AgentRuntime) -> Iterator[None]:
    """Marks the current context as executing ``runtime``'s run."""

    token = _RUNNING.set(runtime)
    try:
        yield
    finally:
        _RUNNING.reset(token)


def is_running(runtime: AgentRuntime) -> bool:
    return _RUNNING.get() is runtime


def granted_operations(profile: ResolvedProfile) -> frozenset[str]:
    """Operations whose records may be read under ``profile``: those the Gate would execute now.

    Only the standard policy grants a read: a missing, replaced or unknown policy grants nothing,
    and neither does a tool that needs an approval."""

    context, policy = profile.context, profile.policy
    if context is None or type(policy) is not AllowListPolicy:
        return frozenset()
    return frozenset(
        name for name, spec in profile.tools.items()
        if policy.authorize(spec, context).decision is AuthorizationDecision.ALLOW
    )
