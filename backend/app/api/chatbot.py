"""Agricultural AI Chatbot endpoints (RAG + LLM + History)."""

from __future__ import annotations

from typing import Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.api.auth import get_optional_user
from app.database import get_db
from app.models.db_models import User
from app.schemas.api_schemas import ChatHistoryResponse, ChatMessageRequest, ChatMessageResponse
from app.services.chatbot_service import ChatbotService

router = APIRouter(prefix="/chatbot", tags=["OliveShield AI Assistant"])


@router.post("/message", response_model=ChatMessageResponse, summary="Send message to OliveShield AI Assistant")
async def post_chat_message(
    payload: ChatMessageRequest,
    db: Session = Depends(get_db),
    user: Optional[User] = Depends(get_optional_user),
) -> ChatMessageResponse:
    return await ChatbotService().send_message(db, payload, user_id=user.id if user else None)


@router.get("/history", response_model=ChatHistoryResponse, summary="Retrieve persisted chatbot conversation history")
def get_chat_history(
    farm_id: str = Query(default="farm-sfax-01"),
    conversation_id: Optional[str] = Query(default=None),
    db: Session = Depends(get_db),
) -> ChatHistoryResponse:
    return ChatbotService().get_history(db, farm_id=farm_id, conversation_id=conversation_id)


@router.delete("/history", summary="Clear chatbot conversation history for a farm")
def delete_chat_history(
    farm_id: str = Query(default="farm-sfax-01"),
    db: Session = Depends(get_db),
) -> dict[str, str]:
    ChatbotService().clear_history(db, farm_id=farm_id)
    return {"status": "cleared", "farm_id": farm_id}
