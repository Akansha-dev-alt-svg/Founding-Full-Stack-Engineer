import asyncio
import logging

from backend.config import get_settings
from backend.ingestion.schemas import InferenceLogEvent

logger = logging.getLogger(__name__)
settings = get_settings()

log_queue: asyncio.Queue[InferenceLogEvent] = asyncio.Queue(maxsize=settings.ingestion_queue_size)
dropped_log_events = 0


async def publish_log_event(event: InferenceLogEvent) -> None:
    global dropped_log_events
    try:
        log_queue.put_nowait(event)
    except asyncio.QueueFull:
        dropped_log_events += 1
        logger.warning("log queue full; dropped events=%s", dropped_log_events)

