from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from backend.api.schemas.chat import ChatMessageRequest, ChatMessageResponse
from backend.db.session import get_db_session
from backend.services.chat_service import ConversationCancelledError, ConversationNotFoundError
from backend.services.container import get_chat_service

router = APIRouter(prefix="/chat", tags=["chat"])


@router.post("/{conversation_id}/messages", response_model=ChatMessageResponse)
async def send_message(
    conversation_id: str,
    payload: ChatMessageRequest,
    db: AsyncSession = Depends(get_db_session),
):
    service = get_chat_service()
    try:
        user_msg, assistant_msg, assistant_text = await service.send_message(
            db, conversation_id, payload.content, payload.session_id
        )
    except ConversationNotFoundError:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="conversation not found")
    except ConversationCancelledError:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="conversation has been cancelled")
    except Exception as exc:
        raise HTTPException(status_code=status.HTTP_502_BAD_GATEWAY, detail=f"model call failed: {exc}")

    return ChatMessageResponse(
        conversation_id=conversation_id,
        user_message_id=user_msg.id,
        assistant_message_id=assistant_msg.id,
        assistant_reply=assistant_text,
    )

