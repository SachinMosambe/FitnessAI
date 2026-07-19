"""Profile API routes."""

from __future__ import annotations

from fastapi import APIRouter

from app.core.deps import CurrentUser, DbSession
from app.schemas.profile import ProfilePublic, ProfileUpsert
from app.services.profile_service import ProfileService

router = APIRouter(prefix="/profile", tags=["profile"])


@router.get("", response_model=ProfilePublic)
async def get_profile(user: CurrentUser, db: DbSession) -> ProfilePublic:
    return await ProfileService(db).get(user.id)


@router.put("", response_model=ProfilePublic)
async def upsert_profile(
    payload: ProfileUpsert, user: CurrentUser, db: DbSession
) -> ProfilePublic:
    return await ProfileService(db).upsert(user, payload)
