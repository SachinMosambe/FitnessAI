"""Science / evidence specialist agent."""

from __future__ import annotations

from typing import Any
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from app.services.rag import RAGService


async def run_science_agent(
    session: AsyncSession,
    user_id: UUID,
    message: str,
    profile: dict[str, Any],
) -> dict[str, Any]:
    rag = RAGService()
    chunks = await rag.retrieve(message, limit=3)
    citations = "; ".join(c["text"] for c in chunks)
    return {
        "agent": "science",
        "response": f"Evidence-based notes: {citations}",
        "data": {"sources": chunks},
    }
