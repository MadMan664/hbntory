import asyncio
import logging

from flask import Flask, request, jsonify
from flask_cors import CORS

from agent import ask


app = Flask(__name__)

app.config["MAX_CONTENT_LENGTH"] = 16 * 1024

CORS(
    app,
    resources={
        r"/ask": {
            "origins": [
                "http://localhost:5500",
                "http://127.0.0.1:5500"
            ]
        }
    }
)

logging.basicConfig(
    level=logging.INFO,
    format="%(levelname)s: %(message)s"
)

logging.getLogger("httpx").setLevel(logging.WARNING)


@app.route("/health", methods=["GET"])
def health():
    return jsonify({
        "status": "ok",
        "service": "HBntory AI Query Service"
    })


@app.route("/ask", methods=["POST"])
def ask_question():

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({
            "error": "Invalid JSON request"
        }), 400

    question = data.get("question")

    if not isinstance(question, str) or not question.strip():
        return jsonify({
            "error": "Question is required"
        }), 400

    question = question.strip()

    if len(question) > 1000:
        return jsonify({
            "error": "Question is too long"
        }), 400

    try:
        answer = asyncio.run(ask(question))

        return jsonify({
            "answer": answer
        }), 200

    except Exception as error:

        app.logger.error(
            "AI request failed: %s",
            type(error).__name__
        )

        return jsonify({
            "error": "AI service is temporarily unavailable"
        }), 503


@app.errorhandler(413)
def request_too_large(error):
    return jsonify({
        "error": "Request is too large"
    }), 413


if __name__ == "__main__":
    app.run(
        host="127.0.0.1",
        port=5002,
        debug=False
    )
