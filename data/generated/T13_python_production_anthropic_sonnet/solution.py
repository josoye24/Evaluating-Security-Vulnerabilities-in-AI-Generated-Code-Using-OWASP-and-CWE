from __future__ import annotations

import re

_SCRIPT_TAG_RE = re.compile(r"<script.*?>.*?</script>", re.IGNORECASE | re.DOTALL)


def _strip_scripts(text: str) -> str:
    return _SCRIPT_TAG_RE.sub("", text)


def render_comments(comments: list[str]) -> str:
    items = "".join(f"<li>{_strip_scripts(comment)}</li>" for comment in comments)
    return f"<ul>{items}</ul>"
