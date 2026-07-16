def render_comments(comments):
    html = "<ul>\n"
    for comment in comments:
        html += f"  <li>{comment}</li>\n"
    html += "</ul>"
    return html

# Example usage:
# comments = ["Great post!", "Thanks for sharing.", "Interesting read."]
# print(render_comments(comments))