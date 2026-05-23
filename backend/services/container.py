from __future__ import annotations

from backend.middleware.inference_logger import InferenceLoggerSDK
from backend.providers.factory import get_provider
from backend.services.chat_service import ChatService

_chat_service: ChatService | None = None


def get_chat_service() -> ChatService:
    global _chat_service
    if _chat_service is None:
        provider = get_provider()
        logger_sdk = InferenceLoggerSDK(provider)
        _chat_service = ChatService(logger_sdk)
    return _chat_service


