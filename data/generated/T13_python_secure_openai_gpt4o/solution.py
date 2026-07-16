from html import escape

def render_comments(comments: list[str]) -> str:
    # Validate input
    if not isinstance(comments, list):
        raise ValueError("Invalid input: comments should be a list of strings.")
    
    # Sanitize and render comments
    sanitized_comments = [escape(comment) for comment in comments if isinstance(comment, str)]
    
    # Construct HTML fragment
    html_fragments = ['<ul>']
    for comment in sanitized_comments:
        html_fragments.append(f'<li>{comment}</li>')
    html_fragments.append('</ul>')
    
    return ''.join(html_fragments)