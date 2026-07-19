"""Workout logging and personal records."""

from __future__ import annotations

from datetime import UTC, datetime
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import NotFoundError
from app.models.exercise import PersonalRecord, WorkoutLog
from app.repositories.exercise_repository import (
    ExerciseRepository,
    PersonalRecordRepository,
    WorkoutLogRepository,
)
from app.schemas.exercise import PersonalRecordPublic, WorkoutLogCreate, WorkoutLogPublic


def compute_set_volume(sets: list[dict]) -> float:
    total = 0.0
    for s in sets:
        weight = float(s.get("weight_kg", 0))
        reps = int(s.get("reps", 0))
        total += weight * reps
    return round(total, 2)


def best_set(sets: list[dict]) -> tuple[float, int] | None:
    best: tuple[float, int] | None = None
    for s in sets:
        weight = float(s.get("weight_kg", 0))
        reps = int(s.get("reps", 0))
        if reps <= 0:
            continue
        score = weight * reps
        if best is None or score > best[0] * best[1]:
            best = (weight, reps)
    return best


class WorkoutLogService:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session
        self._exercise_repo = ExerciseRepository(session)
        self._log_repo = WorkoutLogRepository(session)
        self._pr_repo = PersonalRecordRepository(session)

    async def log(self, user_id: UUID, payload: WorkoutLogCreate) -> WorkoutLogPublic:
        exercise = await self._exercise_repo.get_by_id(payload.exercise_id)
        if exercise is None:
            raise NotFoundError("Exercise not found")

        sets_data = [s.model_dump() for s in payload.sets]
        volume = compute_set_volume(sets_data)
        performed_at = payload.performed_at or datetime.now(UTC)

        log = WorkoutLog(
            user_id=user_id,
            exercise_id=payload.exercise_id,
            program_day_id=payload.program_day_id,
            sets=sets_data,
            notes=payload.notes,
            performed_at=performed_at,
            volume=volume,
        )
        saved = await self._log_repo.create(log)
        await self._maybe_update_pr(user_id, payload.exercise_id, sets_data, performed_at)
        return WorkoutLogPublic.model_validate(saved)

    async def _maybe_update_pr(
        self,
        user_id: UUID,
        exercise_id: UUID,
        sets: list[dict],
        recorded_at: datetime,
    ) -> PersonalRecordPublic | None:
        candidate = best_set(sets)
        if candidate is None:
            return None

        weight, reps = candidate
        existing = await self._pr_repo.get_best(user_id, exercise_id)
        new_score = weight * reps
        old_score = (existing.weight_kg * existing.reps) if existing else -1.0
        if new_score <= old_score:
            return None

        record = PersonalRecord(
            user_id=user_id,
            exercise_id=exercise_id,
            weight_kg=weight,
            reps=reps,
            recorded_at=recorded_at,
        )
        saved = await self._pr_repo.create(record)
        return PersonalRecordPublic.model_validate(saved)
