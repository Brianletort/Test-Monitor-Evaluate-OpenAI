"""Configuration management for the evaluation package."""

import os
from typing import Optional

import openai


def load_env() -> None:
    """Load environment variables required by the application."""
    try:
        from dotenv import load_dotenv
        load_dotenv()
    except ImportError:
        # python-dotenv not installed, continue with system env vars
        pass


def get_openai_api_key() -> str:
    """Get OpenAI API key from environment."""
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise ValueError("OPENAI_API_KEY environment variable is required")
    return api_key


def get_openai_project() -> Optional[str]:
    """Get OpenAI project from environment."""
    return os.getenv("OPENAI_PROJECT")


def get_webhook_secret() -> str:
    """Get webhook secret from environment."""
    secret = os.getenv("WEBHOOK_SECRET")
    if not secret:
        raise ValueError("WEBHOOK_SECRET environment variable is required")
    return secret


def get_port() -> int:
    """Get port from environment, defaulting to 8000."""
    return int(os.getenv("PORT", "8000"))


# Initialize OpenAI client
load_env()
client: openai.OpenAI = openai.OpenAI(
    api_key=get_openai_api_key(),
    project=get_openai_project(),
) 