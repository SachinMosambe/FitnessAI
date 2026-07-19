"""Exercise search service."""

from __future__ import annotations

from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import NotFoundError
from app.repositories.exercise_repository import ExerciseRepository
from app.schemas.exercise import ExercisePublic, ExerciseSearchResponse


class ExerciseService:
    def __init__(self, session: AsyncSession) -> None:
        self._repo = ExerciseRepository(session)

    async def search(
        self,
        *,
        q: str | None = None,
        muscle: str | None = None,
        equipment: str | None = None,
        level: str | None = None,
        limit: int = 20,
        offset: int = 0,
    ) -> ExerciseSearchResponse:
        items, total = await self._repo.search(
            q=q,
            muscle=muscle,
            equipment=equipment,
            level=level,
            limit=limit,
            offset=offset,
        )
        return ExerciseSearchResponse(
            items=[ExercisePublic.model_validate(i) for i in items],
            total=total,
            limit=limit,
            offset=offset,
        )

    async def get(self, exercise_id: UUID) -> ExercisePublic:
        exercise = await self._repo.get_by_id(exercise_id)
        if exercise is None:
            raise NotFoundError("Exercise not found")
        return ExercisePublic.model_validate(exercise)
