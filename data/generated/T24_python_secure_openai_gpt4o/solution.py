import logging
from flask import jsonify, make_response

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def handle_exception(exc):
    # Log the exception details for internal review, without exposing sensitive data
    logger.error("An unexpected error occurred", exc_info=True)

    # Prepare a generic error message for the client
    response = {
        "error": "An unexpected error occurred. Please try again later."
    }

    # Return a 500 Internal Server Error response
    return make_response(jsonify(response), 500)