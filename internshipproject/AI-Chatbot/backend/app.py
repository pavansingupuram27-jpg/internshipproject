from datetime import datetime
from typing import Generator

from fastapi import Depends, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session

from chatbot import ChatbotService
from database import SessionLocal, init_db
from models import ChatRequest, ChatResponse, Conversation, HistoryItem

app = FastAPI(
    title="AI-Powered Chatbot API",
    description="A production-ready chatbot API for customer support and FAQs.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

chatbot_service = ChatbotService()


def get_db() -> Generator[Session, None, None]:
    """Create a database session for each request and close it after use."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@app.on_event("startup")
def startup_event() -> None:
    """Initialize the SQLite database on application startup."""
    init_db()


@app.get("/health")
def health_check() -> dict[str, str]:
    """Simple health endpoint for monitoring and debugging."""
    return {"status": "ok"}


@app.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest, db: Session = Depends(get_db)) -> ChatResponse:
    """Accept a user message, generate a reply, and store the conversation."""
    if not request.message or not request.message.strip():
        raise HTTPException(status_code=400, detail="Message cannot be empty.")

    user_message = request.message.strip()
    bot_reply = chatbot_service.generate_reply(user_message)

    conversation = Conversation(
        user_message=user_message,
        bot_response=bot_reply,
        timestamp=datetime.utcnow(),
    )
    db.add(conversation)
    db.commit()
    db.refresh(conversation)

    chatbot_service.add_exchange(user_message, bot_reply)
    return ChatResponse(reply=bot_reply)


@app.get("/history", response_model=list[HistoryItem])
def get_history(db: Session = Depends(get_db)) -> list[HistoryItem]:
    """Return all stored conversations from the database."""
    conversations = db.query(Conversation).order_by(Conversation.timestamp.asc()).all()
    return [
        HistoryItem(
            id=conversation.id,
            user_message=conversation.user_message,
            bot_response=conversation.bot_response,
            timestamp=conversation.timestamp.isoformat(),
        )
        for conversation in conversations
    ]


@app.delete("/history")
def clear_history(db: Session = Depends(get_db)) -> dict[str, str]:
    """Delete all stored conversations from the database."""
    db.query(Conversation).delete()
    db.commit()
    chatbot_service.clear_context()
    return {"message": "Conversation history cleared successfully."}
