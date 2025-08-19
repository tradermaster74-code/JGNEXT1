"""
Application settings and configuration (compat fallback)

This module provides a lightweight Settings object that reads from
environment variables. It intentionally avoids a hard dependency on
`pydantic.BaseSettings` so the codebase works whether the environment
has pydantic v1, pydantic v2, or lacks `pydantic-settings`.
"""

import os
from functools import lru_cache
from typing import Dict, Any


# Try to respect a .env file if python-dotenv is available
if os.path.exists(".env"):
    try:
        from dotenv import load_dotenv

        load_dotenv(".env")
    except Exception:
        # optional dependency; ignore if not present
        pass


class Settings:
    """Minimal settings container reading from environment variables."""

    def __init__(self):
        # Basic settings
        self.app_name: str = os.environ.get("APP_NAME", "JGNEXT Enterprise Backend")
        self.version: str = os.environ.get("VERSION", "2.0.0")
        self.environment: str = os.environ.get("ENVIRONMENT", "development")
        self.debug: bool = os.environ.get("DEBUG", "true").lower() in ("1", "true", "yes")
        self.timezone: str = os.environ.get("TIMEZONE", "America/Sao_Paulo")

        # Security
        self.secret_key: str = os.environ.get(
            "SECRET_KEY", "jgnext-enterprise-backend-2025"
        )
        self.jwt_secret_key: str = os.environ.get(
            "JWT_SECRET_KEY", "jgnext-enterprise-backend-2025"
        )

        # Database
        self.database_url: str = os.environ.get("DATABASE_URL", "sqlite:///jgnext.db")

        # API Keys
        self.openai_api_key: str = os.environ.get("OPENAI_API_KEY", "")
        self.claude_api_key: str = os.environ.get("CLAUDE_API_KEY", "")

        # Payment Gateways
        self.stripe_secret_key: str = os.environ.get("STRIPE_SECRET_KEY", "")
        self.stripe_publishable_key: str = os.environ.get("STRIPE_PUBLISHABLE_KEY", "")

        # Agent Configuration
        self.default_agent: str = os.environ.get("DEFAULT_AGENT", "gabriel")
        self.max_conversation_history: int = int(os.environ.get("MAX_CONVERSATION_HISTORY", "20"))
        self.auto_select_model: bool = os.environ.get("AUTO_SELECT_MODEL", "true").lower() in (
            "1",
            "true",
            "yes",
        )
        self.fallback_provider: str = os.environ.get("FALLBACK_PROVIDER", "openai")
        self.response_timeout_seconds: int = int(os.environ.get("RESPONSE_TIMEOUT_SECONDS", "30"))
        self.max_tokens_per_request: int = int(os.environ.get("MAX_TOKENS_PER_REQUEST", "2000"))
        self.temperature: float = float(os.environ.get("TEMPERATURE", "0.7"))

        # System Paths
        self.static_dir: str = os.environ.get("STATIC_DIR", "static")


@lru_cache
def get_settings() -> Settings:
    """Return a cached Settings instance."""

    return Settings()


def get_agent_config(agent_name: str) -> Dict[str, Any]:
    """Import from legacy config.py to maintain compatibility."""

    from config import get_agent_config as legacy_get_agent_config

    return legacy_get_agent_config(agent_name)
