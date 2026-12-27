"""
email_service.py

Core business logic for AI-powered email generation, built on top of the
OpenAI Responses API.

This module is the heart of the "must demonstrate" requirements:

    - System Prompt      -> SYSTEM_PROMPT, sent as the first message every time.
    - Prompt Engineering  -> EmailGenerationService._build_user_prompt()
    - Function Calling    -> EmailGenerationService._resolve_function_calls()
    - Structured Output   -> EmailGenerationService._request_structured_email()
    - Temperature         -> request.temperature is threaded through every
                              Responses API call.

The service is deliberately decoupled from Flask (Single Responsibility /
Dependency Inversion): app.py only knows about EmailRequest / EmailGenerationService,
never about the OpenAI SDK directly.
"""

from __future__ import annotations

import json
import logging
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional

from openai import OpenAI, OpenAIError

from config import Config
from functions import EMAIL_RESPONSE_SCHEMA, EMAIL_TOOLS, execute_function_call

logger = logging.getLogger(__name__)


class EmailGenerationError(Exception):
    """Raised whenever email generation cannot be completed successfully."""


class InvalidEmailRequest(EmailGenerationError):
    """Raised when the request itself is invalid (the caller's mistake, not the AI service's)."""


@dataclass
class EmailRequest:
    """Value object describing a single email generation request.

    Using a dataclass keeps the public API of the service explicit and
    type-safe, instead of passing loose dictionaries around.
    """

    email_type: str
    tone: str
    recipient_name: str = ""
    sender_name: str = ""
    key_points: str = ""
    custom_prompt: str = ""
    temperature: float = field(default_factory=lambda: Config.DEFAULT_TEMPERATURE)

    def validate(self) -> None:
        """Raises InvalidEmailRequest if required fields are missing/invalid."""
        valid_types = {"follow_up", "thank_you", "complaint", "custom"}
        valid_tones = {"professional", "friendly", "formal", "casual"}

        if self.email_type not in valid_types:
            raise InvalidEmailRequest(
                f"Invalid email_type '{self.email_type}'. Must be one of {sorted(valid_types)}."
            )
        if self.tone not in valid_tones:
            raise InvalidEmailRequest(
                f"Invalid tone '{self.tone}'. Must be one of {sorted(valid_tones)}."
            )
        if self.email_type == "custom" and not self.custom_prompt.strip():
            raise InvalidEmailRequest(
                "custom_prompt is required when email_type is 'custom'."
            )
        if not (0.0 <= self.temperature <= 2.0):
            raise InvalidEmailRequest("temperature must be between 0.0 and 2.0.")


# ---------------------------------------------------------------------------
# System Prompt
# ---------------------------------------------------------------------------
# A well-engineered system prompt is the backbone of consistent model
# behaviour. It fixes the assistant's persona, enforces the function-calling
# workflow, and constrains the output format.

SYSTEM_PROMPT = """You are ProseCraft, an expert professional email-writing assistant.

Your responsibilities, in strict order:
1. ALWAYS call the `select_email_template` function first to retrieve the
   correct tone and structural guidelines before drafting any email. Never
   skip this step, even if you believe you already know the right style.
2. Use the guidelines returned by that function to shape the greeting style,
   closing style, structure, and voice of the email you write.
3. Write clear, well-organized, grammatically correct emails free of
   clichés, filler phrases, and generic corporate jargon.
4. Never invent facts, names, dates, or details the user did not provide.
   If information is missing, phrase the email generically rather than
   fabricating specifics.
5. Respect the requested tone strictly: professional, friendly, formal, or
   casual - the reader should be able to tell the tones apart.
6. Keep emails concise: normally 3-6 short paragraphs, unless the user's
   instructions clearly require more detail.
7. Your final answer MUST be returned using the required structured JSON
   output format described in the response schema. Do not include any
   commentary, markdown, or text outside of that structure.
"""


class EmailGenerationService:
    """Encapsulates all interaction with the OpenAI Responses API.

    Open/Closed & Dependency Inversion: app.py depends on this class's
    public interface (generate_email), not on OpenAI SDK internals, so the
    underlying provider/model could be swapped without touching app.py.
    """

    _MAX_FUNCTION_CALL_ITERATIONS = 5

    def __init__(self, api_key: Optional[str] = None, model: Optional[str] = None) -> None:
        self._model = model or Config.OPENAI_MODEL
        resolved_key = api_key or Config.OPENAI_API_KEY
        if not resolved_key:
            raise EmailGenerationError(
                "OPENAI_API_KEY is missing. Add it to your .env file (see .env.example)."
            )
        self._client = OpenAI(api_key=resolved_key)

    # -- Prompt Engineering ---------------------------------------------------

    @staticmethod
    def _build_user_prompt(request: EmailRequest) -> str:
        """Builds a clear, unambiguous, well-structured user prompt.

        Good prompt engineering here means: explicit labelled fields (instead
        of one blob of free text), only including optional fields when they
        have content, and ending with an explicit instruction of the two-step
        workflow (call the tool, then answer in structured format).
        """
        lines: List[str] = [
            f"Email type: {request.email_type}",
            f"Desired tone: {request.tone}",
        ]

        if request.recipient_name.strip():
            lines.append(f"Recipient name: {request.recipient_name.strip()}")
        if request.sender_name.strip():
            lines.append(f"Sender name (use for the signature): {request.sender_name.strip()}")
        if request.key_points.strip():
            lines.append(f"Key points to include:\n{request.key_points.strip()}")
        if request.custom_prompt.strip():
            lines.append(f"Additional custom instructions:\n{request.custom_prompt.strip()}")

        lines.append(
            "\nStep 1: Call select_email_template with the email type and tone above.\n"
            "Step 2: Using the guidelines it returns, write the final email and "
            "return it using the required structured output format."
        )
        return "\n".join(lines)

    # -- Core generation pipeline ---------------------------------------------

    def generate_email(self, request: EmailRequest) -> Dict[str, Any]:
        """Runs the full generation pipeline for a single email request.

        Pipeline:
            1. Send system prompt + user prompt with `tools` enabled so the
               model can perform Function Calling.
            2. Resolve any function call(s) the model makes, looping until
               the model stops requesting tools.
            3. Ask the model for its final answer, enforcing Structured
               Output via a strict JSON Schema.

        The `temperature` from the request is applied consistently to every
        call in the pipeline.
        """
        request.validate()
        user_prompt = self._build_user_prompt(request)

        try:
            response = self._client.responses.create(
                model=self._model,
                input=[
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": user_prompt},
                ],
                tools=EMAIL_TOOLS,
                temperature=request.temperature,
                max_output_tokens=Config.MAX_OUTPUT_TOKENS,
            )
        except OpenAIError as exc:
            logger.exception("OpenAI API call failed during the initial request")
            raise EmailGenerationError(f"OpenAI API error: {exc}") from exc

        response = self._resolve_function_calls(response, request.temperature)
        return self._request_structured_email(response, request.temperature)

    # -- Function Calling -------------------------------------------------

    def _resolve_function_calls(self, response: Any, temperature: float) -> Any:
        """Executes any tool calls the model made and feeds results back.

        Loops (bounded by _MAX_FUNCTION_CALL_ITERATIONS) in case the model
        chains multiple tool calls before it is ready to answer.
        """
        current_response = response

        for iteration in range(self._MAX_FUNCTION_CALL_ITERATIONS):
            function_calls = [
                item
                for item in getattr(current_response, "output", [])
                if getattr(item, "type", None) == "function_call"
            ]

            if not function_calls:
                return current_response

            function_outputs: List[Dict[str, Any]] = []
            for call in function_calls:
                logger.info(
                    "Model requested function call #%d: %s(%s)",
                    iteration + 1,
                    call.name,
                    call.arguments,
                )
                result_json = execute_function_call(call.name, call.arguments)
                function_outputs.append(
                    {
                        "type": "function_call_output",
                        "call_id": call.call_id,
                        "output": result_json,
                    }
                )

            try:
                current_response = self._client.responses.create(
                    model=self._model,
                    previous_response_id=current_response.id,
                    input=function_outputs,
                    tools=EMAIL_TOOLS,
                    temperature=temperature,
                    max_output_tokens=Config.MAX_OUTPUT_TOKENS,
                )
            except OpenAIError as exc:
                logger.exception("OpenAI API call failed while resolving function calls")
                raise EmailGenerationError(f"OpenAI API error: {exc}") from exc

        raise EmailGenerationError(
            "Exceeded maximum function-calling iterations without a final answer."
        )

    # -- Structured Output -----------------------------------------------

    def _request_structured_email(self, response: Any, temperature: float) -> Dict[str, Any]:
        """Requests the model's final answer, enforcing a strict JSON Schema.

        We always make one explicit final call with `text.format` set to
        EMAIL_RESPONSE_SCHEMA so the output is guaranteed to be valid JSON
        matching the exact contract the frontend expects, regardless of what
        the model said in the tool-calling turns before this one.
        """
        try:
            final_response = self._client.responses.create(
                model=self._model,
                previous_response_id=response.id,
                input=[
                    {
                        "role": "user",
                        "content": (
                            "Now write the final email and return it using the "
                            "required structured JSON output format only."
                        ),
                    }
                ],
                text={"format": EMAIL_RESPONSE_SCHEMA},
                temperature=temperature,
                max_output_tokens=Config.MAX_OUTPUT_TOKENS,
            )
        except OpenAIError as exc:
            logger.exception("OpenAI API call failed while requesting structured output")
            raise EmailGenerationError(f"OpenAI API error: {exc}") from exc

        text_output = getattr(final_response, "output_text", None)
        if not text_output:
            raise EmailGenerationError("Model returned an empty response.")

        try:
            parsed: Dict[str, Any] = json.loads(text_output)
        except json.JSONDecodeError as exc:
            logger.exception("Failed to parse structured output JSON: %s", text_output)
            raise EmailGenerationError("Failed to parse structured model output.") from exc

        return parsed
