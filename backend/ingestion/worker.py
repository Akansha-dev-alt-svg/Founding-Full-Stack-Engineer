from __future__ import annotations

import asyncio
import logging

from sqlalchemy.ext.asyncio import async_sessionmaker

from backend.config import get_settings
from backend.ingestion.queue import log_queue
from backend.models.inference_log import InferenceLog

logger = logging.getLogger(__name__)
settings = get_settings()


class IngestionWorker:
    def __init__(self, session_factory: async_sessionmaker):
        self.session_factory = session_factory
        self._running = False
        self._task: asyncio.Task | None = None

    async def start(self) -> None:
        if self._running:
            return
        self._running = True
        self._task = asyncio.create_task(self._run_loop())

    async def stop(self) -> None:
        self._running = False
        if self._task:
            self._task.cancel()
            try:
                await self._task
            except asyncio.CancelledError:
                pass

    async def _run_loop(self) -> None:
        while self._running:
            event = await log_queue.get()
            await self._persist_with_retry(event)
            log_queue.task_done()

    async def _persist_with_retry(self, event) -> None:
        attempt = 0
        while attempt < settings.ingestion_retry_limit:
            try:
                async with self.session_factory() as session:
                    row = InferenceLog(
                        conversation_id=event.conversation_id,
                        message_id=event.message_id,
                        provider=event.provider,
                        model=event.model,
                        status=event.status,
                        latency_ms=event.latency_ms,
                        prompt_tokens=event.prompt_tokens,
                        completion_tokens=event.completion_tokens,
                        total_tokens=event.total_tokens,
                        input_preview=event.input_preview,
                        output_preview=event.output_preview,
                        error_type=event.error_type,
                        error_message=event.error_message,
                        requested_at=event.requested_at,
                        completed_at=event.completed_at,
                        metadata_json=event.metadata,
                    )
                    session.add(row)
                    await session.commit()
                    return
            except Exception:
                attempt += 1
                logger.exception("failed writing inference log (attempt %s)", attempt)
                await asyncio.sleep(0.15 * attempt)


