"""Progress repository."""

from __future__ import annotations

from datetime import date
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.progress import ProgressEntry


class ProgressRepository:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def create(self, entry: ProgressEntry) -> ProgressEntry:
        self._session.add(entry)
        await self._session.flush()
        await self._session.refresh(entry)
        return entry

    async def get_by_id(self, entry_id: UUID) -> ProgressEntry | None:
        result = await self._session.execute(
            select(ProgressEntry).where(ProgressEntry.id == entry_id)
        )
        return result.scalar_one_or_none()

    async def list_by_user(
        self,
        user_id: UUID,
        *,
        metric_type: str | None = None,
        start_date: date | None = None,
        end_date: date | None = None,
        limit: int = 200,
    ) -> list[ProgressEntry]:
        stmt = select(ProgressEntry).where(ProgressEntry.user_id == user_id)
        if metric_type:
            stmt = stmt.where(ProgressEntry.metric_type == metric_type)
        if start_date:
            stmt = stmt.where(ProgressEntry.entry_date >= start_date)
        if end_date:
            stmt = stmt.where(ProgressEntry.entry_date <= end_date)
        stmt = stmt.order_by(ProgressEntry.entry_date.asc()).limit(limit)
        result = await self._session.execute(stmt)
        return list(result.scalars().all())

    async def update(self, entry: ProgressEntry) -> ProgressEntry:
        await self._session.flush()
        await self._session.refresh(entry)
        return entry

    async def delete(self, entry: ProgressEntry) -> None:
        await self._session.delete(entry)
        await self._session.flush()
