from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.api.schemas.conversations import (
    ConversationDetail,
    ConversationSummary,
    CreateConversationResponse,
    MessageItem,
)
from backend.db.session import get_db_session
from backend.models.message import Message
from backend.services.container import get_chat_service
from backend.services.chat_service import ConversationNotFoundError

router = APIRouter(prefix="/conversations", tags=["conversations"])


@router.post("", response_model=CreateConversationResponse)
async def create_conversation(
    db: AsyncSession = Depends(get_db_session),
):
    service = get_chat_service()
    convo = await service.create_conversation(db)
    return CreateConversationResponse(id=convo.id, status=convo.status, created_at=convo.created_at)


@router.get("", response_model=list[ConversationSummary])
async def list_conversations(db: AsyncSession = Depends(get_db_session)):
    service = get_chat_service()
    rows = await service.list_conversations(db)
    return [
        ConversationSummary(
            id=row.id,
            title=row.title,
            status=row.status,
            created_at=row.created_at,
            updated_at=row.updated_at,
        )
        for row in rows
    ]


@router.get("/{conversation_id}", response_model=ConversationDetail)
async def get_conversation(conversation_id: str, db: AsyncSession = Depends(get_db_session)):
    service = get_chat_service()
    try:
        convo = await service.get_conversation(db, conversation_id)
    except ConversationNotFoundError:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="conversation not found")

    stmt = (
        select(Message)
        .where(Message.conversation_id == conversation_id)
        .order_by(Message.sequence_number.asc())
    )
    rows = await db.execute(stmt)
    messages = [
        MessageItem(
            id=m.id,
            role=m.role,
            content=m.content,
            sequence_number=m.sequence_number,
            created_at=m.created_at,
        )
        for m in rows.scalars().all()
    ]
    return ConversationDetail(id=convo.id, title=convo.title, status=convo.status, messages=messages)


@router.post("/{conversation_id}/cancel", response_model=ConversationSummary)
async def cancel_conversation(conversation_id: str, db: AsyncSession = Depends(get_db_session)):
    service = get_chat_service()
    try:
        convo = await service.cancel_conversation(db, conversation_id)
    except ConversationNotFoundError:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="conversation not found")
    return ConversationSummary(
        id=convo.id,
        title=convo.title,
        status=convo.status,
        created_at=convo.created_at,
        updated_at=convo.updated_at,
    )

