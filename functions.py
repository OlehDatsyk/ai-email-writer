"""
functions.py

Defines the "tools" exposed to the OpenAI model (Function Calling) and the
JSON Schema used to enforce Structured Output on the final answer.

Demonstrates:
    - Function Calling: `select_email_template` is a real Python function
      that the model can invoke mid-conversation to fetch tone/structure
      guidelines before it writes the email.
    - Structured Output: `EMAIL_RESPONSE_SCHEMA` is a strict JSON Schema
      passed to the Responses API `text.format` parameter so the model's
      final answer is guaranteed to be valid, parseable JSON with the
      exact fields the frontend expects.
"""

from __future__ import annotations

import json
import logging
from typing import Any, Callable, Dict

logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Knowledge base used by the select_email_template tool
# ---------------------------------------------------------------------------

_TONE_GUIDELINES: Dict[str, Dict[str, str]] = {
    "professional": {
        "voice": "polished, respectful, businesslike",
        "greeting_style": "Dear [Name], / Hello [Name],",
        "closing_style": "Best regards, / Kind regards,",
        "sentence_style": "medium-length, clear, no slang, no exclamation marks",
    },
    "friendly": {
        "voice": "warm, approachable, conversational but still polite",
        "greeting_style": "Hi [Name],",
        "closing_style": "Warm regards, / Cheers,",
        "sentence_style": "short to medium, upbeat, light contractions allowed",
    },
    "formal": {
        "voice": "highly formal, no contractions, precise and reserved vocabulary",
        "greeting_style": "Dear Mr./Ms./Dr. [Last Name],",
        "closing_style": "Sincerely, / Respectfully,",
        "sentence_style": "longer, structured, formal register throughout",
    },
    "casual": {
        "voice": "relaxed, informal, first-name basis",
        "greeting_style": "Hey [Name], / Hi [Name],",
        "closing_style": "Thanks, / Talk soon,",
        "sentence_style": "short, contractions welcome, conversational",
    },
}

_EMAIL_TYPE_STRUCTURE: Dict[str, Dict[str, Any]] = {
    "follow_up": {
        "purpose": (
            "Politely follow up on a previous conversation, meeting, "
            "application, or email that has not yet received a response."
        ),
        "structure": [
            "Brief, courteous reference to the previous interaction",
            "Short restatement of the purpose or value of following up",
            "Clear, low-friction call to action or question",
        ],
    },
    "thank_you": {
        "purpose": (
            "Express genuine, specific gratitude for an action, gift, "
            "meeting, referral, or support that was received."
        ),
        "structure": [
            "Specific thanks that references exactly what happened",
            "Why it mattered / the impact it had",
            "Optional offer to reciprocate, help, or stay in touch",
        ],
    },
    "complaint": {
        "purpose": (
            "Clearly and constructively raise a problem or grievance while "
            "remaining professional, factual, and solution-oriented."
        ),
        "structure": [
            "Factual, unemotional description of the issue",
            "The impact the issue has had",
            "A specific, reasonable, actionable resolution request",
        ],
    },
    "custom": {
        "purpose": (
            "Fulfil the user's custom instructions as closely and coherently "
            "as possible while still reading like a well-formed email."
        ),
        "structure": [
            "Context relevant to the user's custom instructions",
            "Main message body addressing the user's request",
            "Appropriate closing thought or call to action",
        ],
    },
}


def select_email_template(email_type: str, tone: str) -> Dict[str, Any]:
    """Tool implementation for Function Calling.

    Returns formatting and structural guidelines the model must follow when
    drafting the email, based on the requested email type and tone. This is
    deterministic, non-AI logic - the "ground truth" the model is required
    to consult before writing.

    Args:
        email_type: One of "follow_up", "thank_you", "complaint", "custom".
        tone: One of "professional", "friendly", "formal", "casual".

    Returns:
        A dictionary containing tone guidelines and structural guidance.
    """
    normalized_type = email_type.strip().lower().replace(" ", "_")
    normalized_tone = tone.strip().lower()

    tone_info = _TONE_GUIDELINES.get(normalized_tone, _TONE_GUIDELINES["professional"])
    type_info = _EMAIL_TYPE_STRUCTURE.get(normalized_type, _EMAIL_TYPE_STRUCTURE["custom"])

    result: Dict[str, Any] = {
        "email_type": normalized_type,
        "tone": normalized_tone,
        "tone_guidelines": tone_info,
        "structure_guidelines": type_info,
    }

    logger.info(
        "Tool executed: select_email_template(email_type=%s, tone=%s)",
        normalized_type,
        normalized_tone,
    )
    return result


# ---------------------------------------------------------------------------
# Function Calling tool schema (OpenAI Responses API "tools" definition)
# ---------------------------------------------------------------------------

EMAIL_TOOLS: list[Dict[str, Any]] = [
    {
        "type": "function",
        "name": "select_email_template",
        "description": (
            "Retrieve formatting and structural guidelines for a specific "
            "email type and tone combination. This MUST be called before "
            "writing the final email so the correct greeting style, "
            "closing style, structure, and voice are used."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "email_type": {
                    "type": "string",
                    "enum": ["follow_up", "thank_you", "complaint", "custom"],
                    "description": "The category/type of email to write.",
                },
                "tone": {
                    "type": "string",
                    "enum": ["professional", "friendly", "formal", "casual"],
                    "description": "The desired tone of voice for the email.",
                },
            },
            "required": ["email_type", "tone"],
            "additionalProperties": False,
        },
        "strict": True,
    }
]


AVAILABLE_FUNCTIONS: Dict[str, Callable[..., Dict[str, Any]]] = {
    "select_email_template": select_email_template,
}


def execute_function_call(name: str, arguments_json: str) -> str:
    """Dispatches a function call requested by the model.

    Args:
        name: The function name the model requested.
        arguments_json: The raw JSON string of arguments supplied by the model.

    Returns:
        A JSON string result to send back to the model as the
        `function_call_output`.
    """
    if name not in AVAILABLE_FUNCTIONS:
        logger.error("Model requested unknown function: %s", name)
        return json.dumps({"error": f"Unknown function '{name}'"})

    try:
        arguments: Dict[str, Any] = json.loads(arguments_json) if arguments_json else {}
    except json.JSONDecodeError:
        logger.exception("Failed to decode function call arguments: %s", arguments_json)
        return json.dumps({"error": "Invalid arguments JSON supplied by model"})

    try:
        result = AVAILABLE_FUNCTIONS[name](**arguments)
        return json.dumps(result)
    except TypeError:
        logger.exception("Argument mismatch calling function '%s'", name)
        return json.dumps({"error": f"Invalid arguments for function '{name}'"})
    except Exception:
        logger.exception("Unexpected error executing function '%s'", name)
        return json.dumps({"error": f"Internal error executing function '{name}'"})


# ---------------------------------------------------------------------------
# Structured Output schema (OpenAI Responses API "text.format" json_schema)
# ---------------------------------------------------------------------------

EMAIL_RESPONSE_SCHEMA: Dict[str, Any] = {
    "type": "json_schema",
    "name": "email_output",
    "strict": True,
    "schema": {
        "type": "object",
        "properties": {
            "subject": {
                "type": "string",
                "description": "A concise, relevant subject line for the email.",
            },
            "greeting": {
                "type": "string",
                "description": "The opening greeting line, e.g. 'Dear John,'.",
            },
            "body": {
                "type": "string",
                "description": (
                    "The full body paragraphs of the email, excluding the "
                    "greeting and closing. Paragraphs separated by newlines."
                ),
            },
            "closing": {
                "type": "string",
                "description": "The sign-off phrase, e.g. 'Best regards,'.",
            },
            "signature": {
                "type": "string",
                "description": "The sender's name / signature line.",
            },
            "full_email": {
                "type": "string",
                "description": (
                    "The complete, ready-to-send email combining greeting, "
                    "body, closing, and signature with correct line breaks."
                ),
            },
            "tone_used": {
                "type": "string",
                "description": "The tone that was applied to the email.",
            },
            "email_type_used": {
                "type": "string",
                "description": "The email type/category that was applied.",
            },
        },
        "required": [
            "subject",
            "greeting",
            "body",
            "closing",
            "signature",
            "full_email",
            "tone_used",
            "email_type_used",
        ],
        "additionalProperties": False,
    },
}
