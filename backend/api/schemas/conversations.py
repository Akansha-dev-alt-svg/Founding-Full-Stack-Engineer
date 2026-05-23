from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel


class CreateConversationResponse(BaseModel):
    id: str
    status: str
    created_at: datetime


class ConversationSummary(BaseModel):
    id: str
    title: str | None
    status: str
    created_at: datetime
    updated_at: datetime


class MessageItem(BaseModel):
    id: int
    role: str
    content: str
    sequence_number: int
    created_at: datetime


class ConversationDetail(BaseModel):
    id: str
    title: str | None
    status: str
    messages: list[MessageItem]


