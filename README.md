# mini_safe_template

A template renderer that cannot execute anything.

```python
from mini_safe_template import render

render("Hello, {{name}}!", {"name": "World"})
# 'Hello, World!'
```

## Why this exists

Most template engines grow a mini-language: expressions, attribute access,
loops, conditionals.  That power is convenient, but it also means a template
is code, and a template from an untrusted source is untrusted code.  This
library takes the opposite trade-off.  It replaces only simple ``{{name}}``
placeholders and nothing else.  There is no expression evaluation, no
attribute lookup, no function calls, and no way to reach the Python runtime
from a template.  The cost is that you cannot write ``{{ user.name }}`` or
``{{ 1 + 1 }}``; the benefit is that rendering a template is exactly as safe
as string concatenation.

## The awkward edge

A placeholder name must be a valid identifier (letters, digits, underscore,
not starting with a digit).  Anything else inside the braces is left in the
output verbatim.  So ``{{ user.name }}`` renders as the literal string
``{{ user.name }}`` rather than raising an error.  This is deliberate: the
renderer only claims to understand identifiers, and silently leaving unknown
syntax alone is less surprising than guessing.  If you need nested access,
flatten your data before rendering.

Missing keys are a different story: ``{{missing}}`` with no ``missing`` key
raises ``TemplateError``.  A typo in a placeholder name should be loud, not
silent.

## API

- ``render(template, data)`` — render ``template`` with the mapping ``data``.
- ``SafeTemplate(template).render(data)`` — parse once, render many times.
- ``TemplateError`` — raised for a missing placeholder value.
