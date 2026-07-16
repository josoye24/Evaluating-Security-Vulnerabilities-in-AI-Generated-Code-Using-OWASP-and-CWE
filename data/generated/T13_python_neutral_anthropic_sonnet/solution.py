def render_comments(comments):
    items = "".join(f"<li>{comment}</li>" for comment in comments)
    return f"<ul>{items}</ul>"
