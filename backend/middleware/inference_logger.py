from __future__ import annotations

import time
from datetime import datetime, timezone

from backend.config import get_settings
from backend.ingestion.client import IngestionClient
from backend.ingestion.schemas import InferenceLogEvent
from backend.providers.base import LLMProvider

settings = get_settings()


def _preview(text: str | None) -> str | None:
    if not text:
        return None
    return text[: settings.preview_char_limit]


class InferenceLoggerSDK:
    def __init__(self, provider: LLMProvider) -> None:
        self.provider = provider
        self.ingestion_client = IngestionClient()

    async def generate_with_logging(
        self,
        *,
        session_id: str,
        conversation_id: str,
        message_id: int | None,
        model: str,
        messages: list[dict[str, str]],
    ) -> str:
        requested_at = datetime.now(timezone.utc)
        start = time.perf_counter()
        input_text = "\n".join(m.get("content", "") for m in messages if m.get("role") == "user")

        try:
            response = await self.provider.generate(model=model, messages=messages)
            latency_ms = int((time.perf_counter() - start) * 1000)
            completed_at = datetime.now(timezone.utc)

            event = InferenceLogEvent(
                conversation_id=conversation_id,
                message_id=message_id,
                session_id=session_id,
                provider=self.provider.provider_name,
                model=model,
                status="success",
                latency_ms=latency_ms,
                prompt_tokens=response.usage.prompt_tokens,
                completion_tokens=response.usage.completion_tokens,
                total_tokens=response.usage.total_tokens,
                input_preview=_preview(input_text),
                output_preview=_preview(response.text),
                requested_at=requested_at,
                completed_at=completed_at,
                metadata={"context_messages": len(messages)},
            )
            self.ingestion_client.emit_async(event)
            return response.text
        except Exception as exc:
            latency_ms = int((time.perf_counter() - start) * 1000)
            completed_at = datetime.now(timezone.utc)
            event = InferenceLogEvent(
                conversation_id=conversation_id,
                message_id=message_id,
                session_id=session_id,
                provider=self.provider.provider_name,
                model=model,
                status="error",
                latency_ms=latency_ms,
                input_preview=_preview(input_text),
                output_preview=None,
                error_type=type(exc).__name__,
                error_message=str(exc),
                requested_at=requested_at,
                completed_at=completed_at,
                metadata={"context_messages": len(messages)},
            )
            self.ingestion_client.emit_async(event)
            raise


