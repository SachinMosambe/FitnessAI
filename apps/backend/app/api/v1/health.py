"""Health and readiness endpoints."""

from __future__ import annotations

from fastapi import APIRouter
from sqlalchemy import text

from app.core.config import get_settings
from app.db.session import AsyncSessionLocal
from app.providers.openrouter import get_llm_provider

router = APIRouter(tags=["health"])


@router.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok", "service": get_settings().app_name}


@router.get("/readiness")
async def readiness() -> dict[str, object]:
    db_ok = False
    try:
        async with AsyncSessionLocal() as session:
            await session.execute(text("SELECT 1"))
            db_ok = True
    except Exception:  # noqa: BLE001
        db_ok = False

    llm = get_llm_provider()
    llm_configured = bool(get_settings().openrouter_api_key)

    ready = db_ok
    return {
        "ready": ready,
        "checks": {
            "database": db_ok,
            "llm_configured": llm_configured,
            "llm_provider": type(llm).__name__,
        },
    }
