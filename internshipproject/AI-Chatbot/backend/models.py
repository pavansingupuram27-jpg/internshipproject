from datetime import datetime

from pydantic import BaseModel
from sqlalchemy import Column, DateTime, Integer, String

from database import Base


class Conversation(Base):
    """Represents one stored chat exchange in the SQLite database."""

    __tablename__ = "conversations"

    id = Column(Integer, primary_key=True, index=True)
    user_message = Column(String(500), nullable=False)
    bot_response = Column(String(1000), nullable=False)
    timestamp = Column(DateTime, default=datetime.utcnow, nullable=False)


class ChatRequest(BaseModel):
    """Request payload for the /chat endpoint."""

    message: str


class ChatResponse(BaseModel):
    """Response payload for the /chat endpoint."""

    reply: str


class HistoryItem(BaseModel):
    """A historical conversation entry returned by the API."""

    id: int
    user_message: str
    bot_response: str
    timestamp: str
