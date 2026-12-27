"""
app.py

Flask application entry point for the AI Email Writer.

Responsibilities of this module are kept intentionally thin (Single
Responsibility Principle): it only handles HTTP concerns (routing, request
parsing, response formatting, error handling). All AI / business logic lives
in email_service.py and functions.py.
"""

from __future__ import annotations

import logging
from typing import Any, Dict, Tuple

from flask import Flask, jsonify, render_template, request

from config import Config
from email_service import (
    EmailGenerationError,
    EmailGenerationService,
    EmailRequest,
    InvalidEmailRequest,
)

logger = logging.getLogger(__name__)

app = Flask(__name__)
app.config["SECRET_KEY"] = Config.FLASK_SECRET_KEY

# The service is instantiated lazily (on first use) rather than at import
# time, so the app can still boot and serve the frontend / a friendly error
# even if OPENAI_API_KEY has not been configured yet.
_email_service: EmailGenerationService | None = None


def get_email_service() -> EmailGenerationService:
    """Returns a lazily-initialized, process-wide EmailGenerationService instance."""
    global _email_service
    if _email_service is None:
        _email_service = EmailGenerationService()
    return _email_service


# ---------------------------------------------------------------------------
# Frontend routes
# ---------------------------------------------------------------------------


@app.route("/", methods=["GET"])
def index() -> str:
    """Serves the single-page application shell."""
    return render_template("index.html")


# ---------------------------------------------------------------------------
# API routes
# ---------------------------------------------------------------------------


@app.route("/api/health", methods=["GET"])
def health_check() -> Tuple[Dict[str, Any], int]:
    """Simple health/readiness check, useful for troubleshooting setup."""
    api_key_configured = bool(Config.OPENAI_API_KEY)
    return (
        jsonify(
            {
                "status": "ok",
                "openai_api_key_configured": api_key_configured,
                "model": Config.OPENAI_MODEL,
            }
        ),
        200,
    )


@app.route("/api/generate", methods=["POST"])
def generate_email() -> Tuple[Dict[str, Any], int]:
    """Generates an email based on the JSON payload submitted by the frontend.

    Expected JSON body:
        {
            "email_type": "follow_up" | "thank_you" | "complaint" | "custom",
            "tone": "professional" | "friendly" | "formal" | "casual",
            "recipient_name": str (optional),
            "sender_name": str (optional),
            "key_points": str (optional),
            "custom_prompt": str (optional, required if email_type == "custom"),
            "temperature": float (optional, 0.0-2.0)
        }
    """
    payload = request.get_json(silent=True)
    if payload is None:
        return jsonify({"success": False, "error": "Request body must be valid JSON."}), 400
    if not isinstance(payload, dict):
        return jsonify({"success": False, "error": "Request body must be a JSON object."}), 400

    try:
        email_request = EmailRequest(
            email_type=str(payload.get("email_type", "")).strip().lower(),
            tone=str(payload.get("tone", "")).strip().lower(),
            recipient_name=str(payload.get("recipient_name", "")),
            sender_name=str(payload.get("sender_name", "")),
            key_points=str(payload.get("key_points", "")),
            custom_prompt=str(payload.get("custom_prompt", "")),
            temperature=float(payload.get("temperature", Config.DEFAULT_TEMPERATURE)),
        )
    except (TypeError, ValueError) as exc:
        logger.warning("Malformed request payload: %s", exc)
        return jsonify({"success": False, "error": "Invalid request payload."}), 400

    try:
        service = get_email_service()
        result = service.generate_email(email_request)
        return jsonify({"success": True, "data": result}), 200
    except InvalidEmailRequest as exc:
        return jsonify({"success": False, "error": str(exc)}), 400
    except EmailGenerationError as exc:
        logger.error("Email generation failed: %s", exc)
        return jsonify({"success": False, "error": str(exc)}), 502
    except Exception:  # noqa: BLE001 - final safety net, never leak stack traces to the client
        logger.exception("Unexpected error during email generation")
        return (
            jsonify({"success": False, "error": "An unexpected server error occurred."}),
            500,
        )


# ---------------------------------------------------------------------------
# Error handlers
# ---------------------------------------------------------------------------


@app.errorhandler(404)
def not_found(_error: Exception) -> Tuple[Dict[str, Any], int]:
    return jsonify({"success": False, "error": "Resource not found."}), 404


@app.errorhandler(500)
def server_error(_error: Exception) -> Tuple[Dict[str, Any], int]:
    return jsonify({"success": False, "error": "Internal server error."}), 500


if __name__ == "__main__":
    logger.info("Starting AI Email Writer on %s:%s", Config.FLASK_HOST, Config.FLASK_PORT)
    app.run(host=Config.FLASK_HOST, port=Config.FLASK_PORT, debug=Config.FLASK_DEBUG)
