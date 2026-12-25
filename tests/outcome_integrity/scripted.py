"""Scripted (fake) model for the Outcome Integrity tests: tool calls first, then a fixed text."""

from __future__ import annotations

import json
from types import SimpleNamespace

USAGE = SimpleNamespace(input_tokens=1, output_tokens=1, total_tokens=2)


class Scripted:
    """Stateless across runs: a first request gets ``calls``, the follow-up gets ``text``."""

    def __init__(self, calls=(), text="Noted."):
        self._calls, self._text = list(calls), text
        self.responses = SimpleNamespace(create=self._create)

    def _create(self, **kw):
        if "previous_response_id" not in kw and self._calls:
            out = [SimpleNamespace(type="function_call", name=n, arguments=json.dumps(a), call_id=f"c{i}")
                   for i, (n, a) in enumerate(self._calls)]
            return SimpleNamespace(id="r1", output=out, output_text="", usage=USAGE)
        return SimpleNamespace(id="r2", output=[], output_text=self._text, usage=USAGE)
