from flask import jsonify

class APIException(Exception):
    status_code = 500
    message = "An unexpected error occurred."

    def __init__(self, message=None, status_code=None):
        super().__init__(message)
        if message is not None:
            self.message = message
        if status_code is not None:
            self.status_code = status_code

    def to_dict(self):
        return {'error': self.message}

def handle_exception(exc):
    if isinstance(exc, APIException):
        response = jsonify(exc.to_dict())
        response.status_code = exc.status_code
    else:
        response = jsonify({'error': 'Internal Server Error'})
        response.status_code = 500
    return response

# Example usage with Flask
from flask import Flask, request

app = Flask(__name__)

@app.errorhandler(Exception)
def handle_error(e):
    return handle_exception(e)

@app.route('/example')
def example_route():
    raise APIException("This is a custom error message.", 400)

if __name__ == '__main__':
    app.run(debug=True)