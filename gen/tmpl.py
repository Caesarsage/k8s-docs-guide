"""Minimal {{ dotted.path }} templating, so the generator needs no Jinja."""

import re

_EXPR = re.compile(r"\{\{\s*([\w.]+)\s*\}\}")


def lookup(ctx, path):
    """Resolve a dotted path in nested dicts; None when any part is missing."""
    cur = ctx
    for part in path.split("."):
        if isinstance(cur, dict) and part in cur:
            cur = cur[part]
        else:
            return None
    return cur


def render(text, ctx):
    """Fill {{ path }} from ctx. Unknown values render as a visible marker, never silently."""
    if not text:
        return ""

    def sub(m):
        value = lookup(ctx, m.group(1))
        if value is None or value == "":
            return f"‹{m.group(1)}: not known yet›"
        return str(value)

    return _EXPR.sub(sub, text)


def missing(text, ctx):
    """Paths in text that don't resolve, for warnings."""
    return sorted({m.group(1) for m in _EXPR.finditer(text or "") if lookup(ctx, m.group(1)) in (None, "")})
