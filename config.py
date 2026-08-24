"""
config.py

Centralized application configuration.

All secrets and environment-specific values are loaded from environment
variables (via a local .env file during development). Nothing is ever
hardcoded here - this module only reads values that must already exist
in the process environment.
"""

from __future__ import annotations

import logging
import os
from typing import Final

from dotenv import load_dotenv

# Load variables from a .env file (if present) into the process environment.
# In production, real environment variables should be set by the host
# platform instead of relying on a .env file.
load_dotenv()

logging.basicConfig(
    level=os.getenv("LOG_LEVEL", "INFO").upper(),
    format="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
)

logger = logging.getLogger(__name__)


class Config:
    """Immutable application configuration sourced from environment variables."""

    # --- OpenAI settings -----------------------------------------------
    OPENAI_API_KEY: Final[str] = os.getenv("OPENAI_API_KEY", "")
    OPENAI_MODEL: Final[str] = os.getenv("OPENAI_MODEL", "gpt-4.1-mini")

    # --- Flask settings --------------------------------------------------
    FLASK_SECRET_KEY: Final[str] = os.getenv("FLASK_SECRET_KEY", "dev-secret-change-me")
    FLASK_DEBUG: Final[bool] = os.getenv("FLASK_DEBUG", "True").strip().lower() == "true"
    FLASK_HOST: Final[str] = os.getenv("FLASK_HOST", "127.0.0.1")
    FLASK_PORT: Final[int] = int(os.getenv("FLASK_PORT", "8000"))

    # --- Generation defaults ---------------------------------------------
    DEFAULT_TEMPERATURE: Final[float] = float(os.getenv("DEFAULT_TEMPERATURE", "0.7"))
    MAX_OUTPUT_TOKENS: Final[int] = int(os.getenv("MAX_OUTPUT_TOKENS", "800"))

    @classmethod
    def validate(cls) -> None:
        """Logs a warning (rather than crashing) if required secrets are missing.

        We warn instead of raising here so that the Flask app can still start
        and serve the frontend / a friendly error message instead of failing
        to import entirely. The actual API call will raise a clear error if
        the key is still missing when a generation request is made.
        """
        if not cls.OPENAI_API_KEY:
            logger.warning(
                "OPENAI_API_KEY is not set. Create a .env file (see .env.example) "
                "and set OPENAI_API_KEY before generating emails."
            )


Config.validate()
