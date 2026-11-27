"""A template renderer that cannot execute anything.

The renderer performs a single pass over the template and substitutes
``{{name}}`` placeholders with values from a provided mapping.  It never
calls ``eval``, ``exec``, or any other code-execution primitive, and it
does not evaluate expressions, attribute lookups, or function calls.

Design decisions:

* Only the exact placeholder syntax ``{{name}}`` is recognised.  Whitespace
  inside the braces is ignored (``{{ name }}`` works), but anything more
  complex (``{{ user.name }}``, ``{{ 1 + 1 }}``) is treated as a literal
  string and left untouched.  This is deliberately conservative: a template
  author cannot accidentally introduce executable logic.
* Missing keys raise :class:`TemplateError` rather than silently producing
  an empty string.  Silent substitution hides typos and makes debugging
  harder; an explicit error is safer for the use cases this library targets.
* The renderer is a pure function: given the same template and data it
  always returns the same string.  There is no caching, no global state,
  and no environment access.
"""

from __future__ import annotations

import re
from typing import Any, Mapping

__all__ = ["render", "TemplateError", "SafeTemplate"]

# Matches ``{{``, optional whitespace, a name, optional whitespace, ``}}``.
# The name is restricted to identifiers (letters, digits, underscore) so that
# expressions like ``{{ a.b }}`` are not accidentally interpreted.
_PLACEHOLDER_RE = re.compile(r"\{\{\s*([A-Za-z_][A-Za-z0-9_]*)\s*\}\}")


class TemplateError(Exception):
    """Raised when a template cannot be rendered.

    This is the only exception type the library raises for template-related
    problems.  It inherits from :class:`Exception` so callers can catch it
    without catching unrelated errors.
    """


class SafeTemplate:
    """A template that can be rendered with a mapping of values.

    The template is parsed once at construction time; rendering only performs
    string substitution.  This makes repeated renders cheap and, more
    importantly, ensures that the set of placeholders is fixed and cannot
    change between renders.
    """

    __slots__ = ("_template",)

    def __init__(self, template: str) -> None:
        if not isinstance(template, str):
            raise TypeError("template must be a str")
        self._template = template

    def render(self, data: Mapping[str, Any]) -> str:
        """Return the template with placeholders replaced by ``data``.

        ``data`` must be a mapping.  Values are converted to strings using
        :func:`str`.  If a placeholder name is not present in ``data``,
        :class:`TemplateError` is raised.
        """
        if not isinstance(data, Mapping):
            raise TypeError("data must be a mapping")

        def replace(match: re.Match[str]) -> str:
            name = match.group(1)
            try:
                value = data[name]
            except KeyError:
                raise TemplateError(f"missing value for placeholder {name!r}") from None
            return str(value)

        return _PLACEHOLDER_RE.sub(replace, self._template)

    def __repr__(self) -> str:
        return f"SafeTemplate({self._template!r})"


def render(template: str, data: Mapping[str, Any]) -> str:
    """Render ``template`` with ``data`` in a single call.

    This is a convenience wrapper around :class:`SafeTemplate` for one-off
    renders.  It is equivalent to ``SafeTemplate(template).render(data)``.
    """
    return SafeTemplate(template).render(data)
