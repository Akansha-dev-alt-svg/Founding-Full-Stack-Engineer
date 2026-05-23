from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "llm-observability-mvp"
    app_env: str = "development"
    api_prefix: str = "/api"

    database_url: str = "sqlite+aiosqlite:///./app.db"

    provider_name: str = "openai"
    openai_base_url: str = "https://api.openai.com/v1"
    openai_api_key: str = ""
    openai_model: str = "gpt-4o-mini"

    context_window_messages: int = 8
    ingestion_queue_size: int = 1000
    ingestion_retry_limit: int = 3
    ingestion_endpoint_url: str = "http://127.0.0.1:8000/api/ingestion/logs"

    preview_char_limit: int = 180

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
    )


@lru_cache
def get_settings() -> Settings:
    return Settings()

