def render_comments(comments):
    html = "<ul>"
    for c in comments:
        html += f"<li>{c}</li>"
    html += "</ul>"
    return html