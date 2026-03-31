from __future__ import annotations

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

    database_url: str = "sqlite:///./xo.sqlite3"

    # LLM (OpenRouter)
    openrouter_api_key: str | None = None
    openrouter_model: str = "anthropic/claude-3.7-sonnet"
    openrouter_site_url: str | None = None
    openrouter_app_name: str = "XO Villain AI"

    # Guardrails
    max_chat_chars: int = 300
    max_messages_context: int = 16
    request_rate_limit_per_minute: int = 60


settings = Settings()

