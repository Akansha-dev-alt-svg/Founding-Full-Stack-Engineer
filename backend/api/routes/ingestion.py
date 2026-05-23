from fastapi import APIRouter, status

from backend.ingestion.queue import publish_log_event
from backend.ingestion.schemas import InferenceLogEvent

router = APIRouter(prefix="/ingestion", tags=["ingestion"])


@router.post("/logs", status_code=status.HTTP_202_ACCEPTED)
async def ingest_log(payload: InferenceLogEvent):
    await publish_log_event(payload)
    return {"accepted": True}

