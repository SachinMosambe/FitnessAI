"""Chat API routes."""

from __future__ import annotations

from pydantic import BaseModel, Field

from fastapi import APIRouter

from app.agents.supervisor import Supervisor
from app.core.deps import CurrentUser, DbSession

router = APIRouter(prefix="/chat", tags=["chat"])


class ChatRequest(BaseModel):
    message: str = Field(min_length=1)
    conversation_id: str | None = None
    use_llm_routing: bool = True


class ChatResponse(BaseModel):
    conversation_id: str
    response: str
    agents_used: list[str]


@router.post("", response_model=ChatResponse)
async def chat(payload: ChatRequest, user: CurrentUser, db: DbSession) -> ChatResponse:
    result = await Supervisor(db).handle(
        user.id,
        payload.message,
        conversation_id=payload.conversation_id,
        use_llm_routing=payload.use_llm_routing,
    )
    return ChatResponse(
        conversation_id=result["conversation_id"],
        response=result["response"],
        agents_used=result["agents_used"],
    )
