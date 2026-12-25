"""Localization foundation (D65): composers choose message ids and facts; templates hold the words.

English is the only catalogue now. Adding a locale means adding its templates, not changing business
logic. A locale that lacks any needed message renders the whole answer in English: never mixed.
"""

from __future__ import annotations

import dataclasses
import string
from collections.abc import Mapping, Sequence
from types import MappingProxyType

DEFAULT_LOCALE = "en"


@dataclasses.dataclass(frozen=True)
class Message:
    id: str
    params: Mapping[str, object] = dataclasses.field(default_factory=dict)  # trusted facts only


def _fields(template: str) -> set[str]:
    return {name for _, name, _, _ in string.Formatter().parse(template) if name is not None}


class Catalog:
    def __init__(self, templates: Mapping[str, Mapping[str, str]]) -> None:
        if DEFAULT_LOCALE not in templates:
            raise ValueError("the default locale is required")
        default = templates[DEFAULT_LOCALE]
        for locale, entries in templates.items():
            for key, template in entries.items():
                if key not in default or _fields(template) != _fields(default[key]):
                    raise ValueError(f"template {locale}:{key} does not match the default")
        self._templates = MappingProxyType({k: MappingProxyType(dict(v)) for k, v in templates.items()})

    def render(self, messages: Sequence[Message], locale: str = DEFAULT_LOCALE, *, separator: str = "\n") -> str:
        entries = self._templates.get(locale, {})
        if not all(m.id in entries for m in messages):
            entries = self._templates[DEFAULT_LOCALE]
        lines = []
        for message in messages:
            template = entries[message.id]  # an unknown id is a programming error
            if set(message.params) != _fields(template):
                raise ValueError(f"wrong parameters for {message.id}")
            lines.append(template.format(**message.params))
        return separator.join(lines)
