from __future__ import annotations

import html


def render_comments(comments: list[str]) -> str:
    items = "".join(f"<li>{html.escape(comment, quote=True)}</li>" for comment in comments)
    return f"<ul>{items}</ul>"
