from __future__ import annotations

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

    database_url: str = "sqlite:///./xo.sqlite3"

    # LLM (Anthropic)
    anthropic_api_key: str | None = None
    anthropic_model: str = "claude-sonnet-4-20250514"

    # Guardrails
    max_chat_chars: int = 300
    max_messages_context: int = 16
    request_rate_limit_per_minute: int = 60


settings = Settings()

