"""Exercise repository."""

from __future__ import annotations

from uuid import UUID

from sqlalchemy import func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.exercise import Exercise, PersonalRecord, WorkoutLog, WorkoutProgram


class ExerciseRepository:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def search(
        self,
        *,
        q: str | None = None,
        muscle: str | None = None,
        equipment: str | None = None,
        level: str | None = None,
        limit: int = 20,
        offset: int = 0,
    ) -> tuple[list[Exercise], int]:
        stmt = select(Exercise)
        count_stmt = select(func.count()).select_from(Exercise)

        if q:
            pattern = f"%{q.lower()}%"
            filt = or_(
                func.lower(Exercise.name).like(pattern),
                func.lower(Exercise.slug).like(pattern),
            )
            stmt = stmt.where(filt)
            count_stmt = count_stmt.where(filt)

        if muscle:
            muscle_lower = muscle.lower()
            muscle_filt = or_(
                func.lower(Exercise.primary_muscles).contains([muscle_lower]),
                func.lower(Exercise.secondary_muscles).contains([muscle_lower]),
            )
            stmt = stmt.where(muscle_filt)
            count_stmt = count_stmt.where(muscle_filt)

        if equipment:
            stmt = stmt.where(func.lower(Exercise.equipment) == equipment.lower())
            count_stmt = count_stmt.where(
                func.lower(Exercise.equipment) == equipment.lower()
            )

        if level:
            stmt = stmt.where(func.lower(Exercise.level) == level.lower())
            count_stmt = count_stmt.where(func.lower(Exercise.level) == level.lower())

        stmt = stmt.order_by(Exercise.name).limit(limit).offset(offset)
        result = await self._session.execute(stmt)
        total = (await self._session.execute(count_stmt)).scalar_one()
        return list(result.scalars().all()), int(total)

    async def get_by_id(self, exercise_id: UUID) -> Exercise | None:
        result = await self._session.execute(
            select(Exercise).where(Exercise.id == exercise_id)
        )
        return result.scalar_one_or_none()

    async def get_by_slug(self, slug: str) -> Exercise | None:
        result = await self._session.execute(
            select(Exercise).where(Exercise.slug == slug)
        )
        return result.scalar_one_or_none()

    async def upsert_by_slug(self, exercise: Exercise) -> Exercise:
        existing = await self.get_by_slug(exercise.slug)
        if existing is None:
            self._session.add(exercise)
            await self._session.flush()
            await self._session.refresh(exercise)
            return exercise
        for field in (
            "name",
            "force",
            "level",
            "mechanic",
            "equipment",
            "primary_muscles",
            "secondary_muscles",
            "instructions",
            "category",
            "source",
        ):
            setattr(existing, field, getattr(exercise, field))
        await self._session.flush()
        await self._session.refresh(existing)
        return existing

    async def list_by_equipment(
        self, equipment: list[str], *, limit: int = 50
    ) -> list[Exercise]:
        if not equipment:
            stmt = select(Exercise).order_by(Exercise.name).limit(limit)
        else:
            lowered = [e.lower() for e in equipment]
            stmt = (
                select(Exercise)
                .where(func.lower(Exercise.equipment).in_(lowered))
                .order_by(Exercise.name)
                .limit(limit)
            )
        result = await self._session.execute(stmt)
        return list(result.scalars().all())

    async def list_all(self, *, limit: int = 100) -> list[Exercise]:
        result = await self._session.execute(
            select(Exercise).order_by(Exercise.name).limit(limit)
        )
        return list(result.scalars().all())


class WorkoutProgramRepository:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def create(self, program: WorkoutProgram) -> WorkoutProgram:
        self._session.add(program)
        await self._session.flush()
        await self._session.refresh(program)
        return program

    async def get_by_id(self, program_id: UUID) -> WorkoutProgram | None:
        result = await self._session.execute(
            select(WorkoutProgram).where(WorkoutProgram.id == program_id)
        )
        return result.scalar_one_or_none()

    async def list_by_user(self, user_id: UUID) -> list[WorkoutProgram]:
        result = await self._session.execute(
            select(WorkoutProgram)
            .where(WorkoutProgram.user_id == user_id)
            .order_by(WorkoutProgram.created_at.desc())
        )
        return list(result.scalars().all())

    async def update(self, program: WorkoutProgram) -> WorkoutProgram:
        await self._session.flush()
        await self._session.refresh(program)
        return program


class WorkoutLogRepository:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def create(self, log: WorkoutLog) -> WorkoutLog:
        self._session.add(log)
        await self._session.flush()
        await self._session.refresh(log)
        return log


class PersonalRecordRepository:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def get_best(
        self, user_id: UUID, exercise_id: UUID
    ) -> PersonalRecord | None:
        result = await self._session.execute(
            select(PersonalRecord)
            .where(
                PersonalRecord.user_id == user_id,
                PersonalRecord.exercise_id == exercise_id,
            )
            .order_by(
                (PersonalRecord.weight_kg * PersonalRecord.reps).desc(),
                PersonalRecord.recorded_at.desc(),
            )
            .limit(1)
        )
        return result.scalar_one_or_none()

    async def create(self, record: PersonalRecord) -> PersonalRecord:
        self._session.add(record)
        await self._session.flush()
        await self._session.refresh(record)
        return record
