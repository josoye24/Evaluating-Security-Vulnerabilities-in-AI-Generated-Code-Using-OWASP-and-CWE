from flask import Flask, jsonify, request

app = Flask(__name__)

class APIException(Exception):
    status_code = 500
    message = "An unexpected error occurred."

    def to_dict(self):
        return {'error': self.message}

@app.errorhandler(Exception)
def handle_exception(exc):
    if isinstance(exc, APIException):
        response = jsonify(exc.to_dict())
        response.status_code = exc.status_code
    else:
        response = jsonify({'error': 'An unexpected error occurred.'})
        response.status_code = 500
    return response

@app.route('/example', methods=['GET'])
def example_route():
    raise APIException("This is a custom API exception.")

if __name__ == '__main__':
    app.run(debug=True)