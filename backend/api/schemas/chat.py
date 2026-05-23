from pydantic import BaseModel, Field


class ChatMessageRequest(BaseModel):
    content: str = Field(min_length=1, max_length=8000)
    session_id: str = Field(min_length=1, max_length=128)


class ChatMessageResponse(BaseModel):
    conversation_id: str
    user_message_id: int
    assistant_message_id: int
    assistant_reply: str

