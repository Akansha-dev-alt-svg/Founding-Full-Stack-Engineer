from __future__ import annotations

from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field


class InferenceLogEvent(BaseModel):
    conversation_id: str
    message_id: int | None = None
    session_id: str
    provider: str
    model: str
    status: str
    latency_ms: int | None = None
    prompt_tokens: int | None = None
    completion_tokens: int | None = None
    total_tokens: int | None = None
    input_preview: str | None = None
    output_preview: str | None = None
    error_type: str | None = None
    error_message: str | None = None
    requested_at: datetime
    completed_at: datetime | None = None
    metadata: dict[str, Any] = Field(default_factory=dict)


