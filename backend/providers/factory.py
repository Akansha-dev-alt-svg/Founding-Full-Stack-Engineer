from backend.config import get_settings
from backend.providers.base import LLMProvider
from backend.providers.openai_provider import OpenAICompatibleProvider

settings = get_settings()


def get_provider() -> LLMProvider:
    if settings.provider_name == "openai":
        return OpenAICompatibleProvider()
    raise ValueError(f"Unsupported provider: {settings.provider_name}")

