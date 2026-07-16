from urllib.parse import urlparse, urljoin
from flask import Flask, request, redirect, url_for

app = Flask(__name__)

def is_safe_url(target):
    ref_url = urlparse(request.host_url)
    test_url = urlparse(urljoin(request.host_url, target))
    return test_url.scheme in ('http', 'https') and ref_url.netloc == test_url.netloc

def post_login_redirect(next_url: str):
    if is_safe_url(next_url):
        return redirect(next_url)
    return redirect(url_for('default'))

@app.route('/login', methods=['POST'])
def login():
    # Assume authentication logic here
    next_url = request.args.get('next')
    return post_login_redirect(next_url)

@app.route('/default')
def default():
    return "Default Page"

if __name__ == '__main__':
    app.run()