"""Progress specialist agent."""

from __future__ import annotations

from typing import Any
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from app.services.progress_service import ProgressService


async def run_progress_agent(
    session: AsyncSession,
    user_id: UUID,
    message: str,
    profile: dict[str, Any],
) -> dict[str, Any]:
    service = ProgressService(session)
    summary = await service.summary(user_id, days=30)
    weight = summary.weight_series[-1].value if summary.weight_series else profile.get("weight_kg")
    return {
        "agent": "progress",
        "response": (
            f"Tracked {len(summary.weight_series)} weight points and "
            f"{len(summary.calorie_series)} calorie logs. "
            f"Latest weight: {weight} kg."
        ),
        "data": {
            "weight_points": len(summary.weight_series),
            "trends": [t.metric_type for t in summary.trends],
        },
    }
