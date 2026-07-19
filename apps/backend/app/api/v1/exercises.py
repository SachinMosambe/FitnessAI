"""Exercise API routes."""

from __future__ import annotations

from uuid import UUID

from fastapi import APIRouter, Query

from app.core.deps import DbSession
from app.schemas.exercise import ExercisePublic, ExerciseSearchResponse
from app.services.exercise_service import ExerciseService

router = APIRouter(prefix="/exercises", tags=["exercises"])


@router.get("", response_model=ExerciseSearchResponse)
async def search_exercises(
    db: DbSession,
    q: str | None = None,
    muscle: str | None = None,
    equipment: str | None = None,
    level: str | None = None,
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
) -> ExerciseSearchResponse:
    return await ExerciseService(db).search(
        q=q, muscle=muscle, equipment=equipment, level=level, limit=limit, offset=offset
    )


@router.get("/{exercise_id}", response_model=ExercisePublic)
async def get_exercise(exercise_id: UUID, db: DbSession) -> ExercisePublic:
    return await ExerciseService(db).get(exercise_id)
