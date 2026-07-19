"""Progress API routes."""

from __future__ import annotations

from uuid import UUID

from fastapi import APIRouter, Query, Response

from app.core.deps import CurrentUser, DbSession
from app.schemas.progress import (
    ProgressEntryCreate,
    ProgressEntryPublic,
    ProgressEntryUpdate,
    ProgressSummary,
    TrendAnalysis,
)
from app.services.progress_service import ProgressService

router = APIRouter(prefix="/progress", tags=["progress"])


@router.post("", response_model=ProgressEntryPublic, status_code=201)
async def create_entry(
    payload: ProgressEntryCreate, user: CurrentUser, db: DbSession
) -> ProgressEntryPublic:
    return await ProgressService(db).create(user.id, payload)


@router.get("", response_model=list[ProgressEntryPublic])
async def list_entries(
    user: CurrentUser,
    db: DbSession,
    metric_type: str | None = None,
    days: int = Query(default=90, ge=1, le=365),
) -> list[ProgressEntryPublic]:
    return await ProgressService(db).list_entries(user.id, metric_type=metric_type, days=days)


@router.get("/summary", response_model=ProgressSummary)
async def progress_summary(
    user: CurrentUser,
    db: DbSession,
    days: int = Query(default=90, ge=1, le=365),
) -> ProgressSummary:
    return await ProgressService(db).summary(user.id, days=days)


@router.get("/trends/{metric_type}", response_model=TrendAnalysis)
async def trend_analysis(
    metric_type: str,
    user: CurrentUser,
    db: DbSession,
    days: int = Query(default=90, ge=1, le=365),
) -> TrendAnalysis:
    return await ProgressService(db).analyze_trend(user.id, metric_type, days=days)


@router.patch("/{entry_id}", response_model=ProgressEntryPublic)
async def update_entry(
    entry_id: UUID,
    payload: ProgressEntryUpdate,
    user: CurrentUser,
    db: DbSession,
) -> ProgressEntryPublic:
    return await ProgressService(db).update(user.id, entry_id, payload)


@router.delete("/{entry_id}", status_code=204, response_class=Response)
async def delete_entry(entry_id: UUID, user: CurrentUser, db: DbSession) -> Response:
    await ProgressService(db).delete(user.id, entry_id)
    return Response(status_code=204)
