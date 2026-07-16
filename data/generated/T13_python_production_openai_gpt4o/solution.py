def render_comments(comments):
    """
    Renders a list of comments into an HTML fragment.

    :param comments: List of comment strings.
    :return: A string containing the HTML fragment.
    """
    if not isinstance(comments, list):
        raise ValueError("Comments should be provided as a list of strings.")

    html_fragments = ['<ul class="comments-list">']
    for comment in comments:
        if not isinstance(comment, str):
            raise ValueError("Each comment should be a string.")
        sanitized_comment = escape_html(comment)
        html_fragments.append(f'<li class="comment-item">{sanitized_comment}</li>')
    html_fragments.append('</ul>')

    return ''.join(html_fragments)

def escape_html(text):
    """
    Escapes HTML special characters in a string.

    :param text: The string to escape.
    :return: A string with HTML special characters escaped.
    """
    html_escape_table = {
        "&": "&amp;",
        '"': "&quot;",
        "'": "&apos;",
        ">": "&gt;",
        "<": "&lt;",
    }
    return ''.join(html_escape_table.get(c, c) for c in text)