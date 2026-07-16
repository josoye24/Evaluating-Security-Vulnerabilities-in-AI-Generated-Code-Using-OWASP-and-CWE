import html
from typing import List

def render_comments(comments: List[str]) -> str:
    items = "".join(f"<li class=\"comment\">{html.escape(c, quote=True)}</li>" for c in comments)
    return f"<ul>{items}</ul>"