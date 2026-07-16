from urllib.parse import urlparse, urljoin
from flask import Flask, request, redirect, url_for, abort

app = Flask(__name__)

# Define a list of allowed domains for redirection
ALLOWED_DOMAINS = {'example.com', 'anotherdomain.com'}

def is_safe_url(target):
    """
    Check if the target URL is safe for redirection.
    """
    ref_url = urlparse(request.host_url)
    test_url = urlparse(urljoin(request.host_url, target))
    return (test_url.scheme in ('http', 'https') and
            (test_url.netloc == ref_url.netloc or test_url.netloc in ALLOWED_DOMAINS))

@app.route('/login', methods=['POST'])
def login():
    # Simulate authentication logic
    # In a real application, you would verify user credentials here
    user_authenticated = True  # Placeholder for authentication logic

    if user_authenticated:
        next_url = request.args.get('next')
        return post_login_redirect(next_url)
    else:
        # Handle authentication failure
        abort(401)

def post_login_redirect(next_url: str):
    """
    Redirect the user to the specified next URL after successful authentication.
    """
    if next_url and is_safe_url(next_url):
        return redirect(next_url)
    else:
        # Redirect to a default page if the next URL is not safe or not provided
        return redirect(url_for('default_page'))

@app.route('/default')
def default_page():
    return "Welcome to the default page!"

if __name__ == '__main__':
    app.run(debug=True)