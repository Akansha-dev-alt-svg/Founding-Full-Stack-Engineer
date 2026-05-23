from sqlalchemy import Select, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.config import get_settings
from backend.middleware.inference_logger import InferenceLoggerSDK
from backend.models.conversation import Conversation
from backend.models.message import Message

settings = get_settings()


class ConversationCancelledError(Exception):
    pass


class ConversationNotFoundError(Exception):
    pass


class ChatService:
    def __init__(self, logger_sdk: InferenceLoggerSDK):
        self.logger_sdk = logger_sdk

    async def create_conversation(self, session: AsyncSession) -> Conversation:
        convo = Conversation(status="active")
        session.add(convo)
        await session.commit()
        await session.refresh(convo)
        return convo

    async def list_conversations(self, session: AsyncSession) -> list[Conversation]:
        stmt: Select = select(Conversation).order_by(Conversation.updated_at.desc()).limit(50)
        rows = await session.execute(stmt)
        return list(rows.scalars().all())

    async def get_conversation(self, session: AsyncSession, conversation_id: str) -> Conversation:
        convo = await session.get(Conversation, conversation_id)
        if not convo:
            raise ConversationNotFoundError
        return convo

    async def cancel_conversation(self, session: AsyncSession, conversation_id: str) -> Conversation:
        convo = await self.get_conversation(session, conversation_id)
        convo.status = "cancelled"
        await session.commit()
        await session.refresh(convo)
        return convo

    async def send_message(self, session: AsyncSession, conversation_id: str, content: str, session_id: str) -> tuple[Message, Message, str]:
        convo = await self.get_conversation(session, conversation_id)
        if convo.status == "cancelled":
            raise ConversationCancelledError

        next_seq = await self._next_sequence(session, conversation_id)
        user_message = Message(
            conversation_id=conversation_id,
            role="user",
            content=content,
            sequence_number=next_seq,
        )
        session.add(user_message)
        await session.commit()
        await session.refresh(user_message)

        context_messages = await self._recent_context(session, conversation_id)
        response_text = await self.logger_sdk.generate_with_logging(
            session_id=session_id,
            conversation_id=conversation_id,
            message_id=user_message.id,
            model=settings.openai_model,
            messages=context_messages,
        )

        assistant_message = Message(
            conversation_id=conversation_id,
            role="assistant",
            content=response_text,
            sequence_number=next_seq + 1,
        )
        session.add(assistant_message)
        await session.commit()
        await session.refresh(assistant_message)
        return user_message, assistant_message, response_text

    async def _next_sequence(self, session: AsyncSession, conversation_id: str) -> int:
        stmt = select(func.max(Message.sequence_number)).where(Message.conversation_id == conversation_id)
        current = await session.scalar(stmt)
        return (current or 0) + 1

    async def _recent_context(self, session: AsyncSession, conversation_id: str) -> list[dict[str, str]]:
        stmt = (
            select(Message)
            .where(Message.conversation_id == conversation_id)
            .order_by(Message.sequence_number.desc())
            .limit(settings.context_window_messages)
        )
        rows = await session.execute(stmt)
        messages = list(rows.scalars().all())
        messages.reverse()
        return [{"role": m.role, "content": m.content} for m in messages]

