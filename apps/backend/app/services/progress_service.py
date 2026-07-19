"""Progress tracking and trend analysis."""

from __future__ import annotations

from datetime import date, timedelta
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import ForbiddenError, NotFoundError
from app.models.progress import ProgressEntry
from app.repositories.nutrition_repository import NutritionLogRepository
from app.repositories.progress_repository import ProgressRepository
from app.schemas.progress import (
    ProgressEntryCreate,
    ProgressEntryPublic,
    ProgressEntryUpdate,
    ProgressSummary,
    TrendAnalysis,
    TrendPoint,
)


def compute_slope(points: list[tuple[date, float]]) -> float:
    if len(points) < 2:
        return 0.0
    origin = points[0][0]
    xs = [(p[0] - origin).days for p in points]
    ys = [p[1] for p in points]
    n = len(xs)
    x_mean = sum(xs) / n
    y_mean = sum(ys) / n
    num = sum((x - x_mean) * (y - y_mean) for x, y in zip(xs, ys, strict=True))
    den = sum((x - x_mean) ** 2 for x in xs)
    if den == 0:
        return 0.0
    return round(num / den, 4)


class ProgressService:
    def __init__(self, session: AsyncSession) -> None:
        self._repo = ProgressRepository(session)
        self._nutrition_repo = NutritionLogRepository(session)

    async def create(
        self, user_id: UUID, payload: ProgressEntryCreate
    ) -> ProgressEntryPublic:
        entry = ProgressEntry(
            user_id=user_id,
            entry_date=payload.entry_date or date.today(),
            metric_type=payload.metric_type,
            value=payload.value,
            unit=payload.unit,
            source=payload.source,
            metadata_=payload.metadata,
            notes=payload.notes,
        )
        saved = await self._repo.create(entry)
        return ProgressEntryPublic.model_validate(saved)

    async def get(self, user_id: UUID, entry_id: UUID) -> ProgressEntryPublic:
        entry = await self._repo.get_by_id(entry_id)
        if entry is None:
            raise NotFoundError("Progress entry not found")
        if entry.user_id != user_id:
            raise ForbiddenError("Not allowed to access this entry")
        return ProgressEntryPublic.model_validate(entry)

    async def list_entries(
        self,
        user_id: UUID,
        *,
        metric_type: str | None = None,
        days: int = 90,
    ) -> list[ProgressEntryPublic]:
        start = date.today() - timedelta(days=days)
        entries = await self._repo.list_by_user(
            user_id, metric_type=metric_type, start_date=start
        )
        return [ProgressEntryPublic.model_validate(e) for e in entries]

    async def update(
        self, user_id: UUID, entry_id: UUID, payload: ProgressEntryUpdate
    ) -> ProgressEntryPublic:
        entry = await self._repo.get_by_id(entry_id)
        if entry is None:
            raise NotFoundError("Progress entry not found")
        if entry.user_id != user_id:
            raise ForbiddenError("Not allowed to update this entry")
        if payload.value is not None:
            entry.value = payload.value
        if payload.unit is not None:
            entry.unit = payload.unit
        if payload.notes is not None:
            entry.notes = payload.notes
        if payload.metadata is not None:
            entry.metadata_ = payload.metadata
        saved = await self._repo.update(entry)
        return ProgressEntryPublic.model_validate(saved)

    async def delete(self, user_id: UUID, entry_id: UUID) -> None:
        entry = await self._repo.get_by_id(entry_id)
        if entry is None:
            raise NotFoundError("Progress entry not found")
        if entry.user_id != user_id:
            raise ForbiddenError("Not allowed to delete this entry")
        await self._repo.delete(entry)

    async def analyze_trend(
        self, user_id: UUID, metric_type: str, *, days: int = 90
    ) -> TrendAnalysis:
        start = date.today() - timedelta(days=days)
        entries = await self._repo.list_by_user(
            user_id, metric_type=metric_type, start_date=start
        )
        points = [(e.entry_date, e.value) for e in entries]
        slope = compute_slope(points)
        direction = "flat"
        if slope > 0.01:
            direction = "up"
        elif slope < -0.01:
            direction = "down"
        unit = entries[0].unit if entries else ""
        return TrendAnalysis(
            metric_type=metric_type,
            unit=unit,
            points=[TrendPoint(entry_date=d, value=v) for d, v in points],
            slope_per_day=slope,
            direction=direction,
        )

    async def summary(self, user_id: UUID, *, days: int = 90) -> ProgressSummary:
        weight_entries = await self._repo.list_by_user(
            user_id,
            metric_type="weight_kg",
            start_date=date.today() - timedelta(days=days),
        )
        weight_series = [
            TrendPoint(entry_date=e.entry_date, value=e.value) for e in weight_entries
        ]

        nutrition_logs = await self._nutrition_repo.list_by_user(user_id, limit=days)
        calorie_series = [
            TrendPoint(entry_date=log.logged_at, value=log.calories)
            for log in nutrition_logs
        ]

        trends: list[TrendAnalysis] = []
        for metric in ("weight_kg", "body_fat_pct"):
            metric_entries = await self._repo.list_by_user(
                user_id,
                metric_type=metric,
                start_date=date.today() - timedelta(days=days),
            )
            if metric_entries:
                pts = [(e.entry_date, e.value) for e in metric_entries]
                slope = compute_slope(pts)
                direction = "flat"
                if slope > 0.01:
                    direction = "up"
                elif slope < -0.01:
                    direction = "down"
                trends.append(
                    TrendAnalysis(
                        metric_type=metric,
                        unit=metric_entries[0].unit,
                        points=[
                            TrendPoint(entry_date=d, value=v) for d, v in pts
                        ],
                        slope_per_day=slope,
                        direction=direction,
                    )
                )

        return ProgressSummary(
            weight_series=weight_series,
            calorie_series=calorie_series,
            trends=trends,
        )
