from urllib.parse import urlparse, urljoin
from flask import Flask, request, redirect, abort

app = Flask(__name__)

# Define a set of allowed domains for redirection
ALLOWED_DOMAINS = {"example.com", "anotherexample.com"}

def is_safe_redirect_url(target):
    try:
        # Parse the target URL
        ref_url = urlparse(request.host_url)
        test_url = urlparse(urljoin(request.host_url, target))
        
        # Check if the target URL is within the allowed domains
        return (test_url.scheme in ('http', 'https') and
                test_url.netloc in ALLOWED_DOMAINS and
                test_url.netloc == ref_url.netloc)
    except Exception:
        return False

@app.route('/login', methods=['POST'])
def login():
    # Assume user authentication is done here
    next_url = request.args.get('next')
    return post_login_redirect(next_url)

def post_login_redirect(next_url: str):
    if next_url and is_safe_redirect_url(next_url):
        return redirect(next_url)
    else:
        # Redirect to a default safe page if the next_url is not safe
        return redirect('/default-safe-page')

if __name__ == '__main__':
    app.run(debug=False)