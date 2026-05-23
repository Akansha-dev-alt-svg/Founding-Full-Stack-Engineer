from fastapi import APIRouter, Depends
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.db.session import get_db_session
from backend.ingestion import queue
from backend.models.inference_log import InferenceLog

router = APIRouter(prefix="/metrics", tags=["metrics"])


@router.get("/summary")
async def metrics_summary(db: AsyncSession = Depends(get_db_session)):
    total_logs = await db.scalar(select(func.count()).select_from(InferenceLog))
    success_logs = await db.scalar(
        select(func.count()).select_from(InferenceLog).where(InferenceLog.status == "success")
    )
    error_logs = await db.scalar(
        select(func.count()).select_from(InferenceLog).where(InferenceLog.status == "error")
    )
    avg_latency = await db.scalar(
        select(func.avg(InferenceLog.latency_ms)).where(InferenceLog.status == "success")
    )
    return {
        "total_logs": total_logs or 0,
        "success_logs": success_logs or 0,
        "error_logs": error_logs or 0,
        "avg_latency_ms": float(avg_latency) if avg_latency else None,
        "dropped_events": queue.dropped_log_events,
    }

