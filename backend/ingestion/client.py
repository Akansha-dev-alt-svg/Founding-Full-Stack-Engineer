from __future__ import annotations

import asyncio
import logging

import httpx

from backend.config import get_settings
from backend.ingestion.schemas import InferenceLogEvent

logger = logging.getLogger(__name__)
settings = get_settings()


class IngestionClient:
    def __init__(self, endpoint_url: str | None = None) -> None:
        self.endpoint_url = endpoint_url or settings.ingestion_endpoint_url

    def emit_async(self, event: InferenceLogEvent) -> None:
        asyncio.create_task(self._post_event(event))

    async def _post_event(self, event: InferenceLogEvent) -> None:
        try:
            async with httpx.AsyncClient(timeout=5.0) as client:
                response = await client.post(self.endpoint_url, json=event.model_dump(mode="json"))
                response.raise_for_status()
        except Exception:
            logger.exception("failed to publish ingestion event")

