"""Analytics specialist agent."""

from __future__ import annotations

from typing import Any
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from app.repositories.profile_repository import ProfileRepository
from app.services.health_math import (
    ActivityLevel,
    ExperienceLevel,
    FitnessGoal,
    Gender,
    calculate_bmi,
    compute_health_metrics,
)
from app.services.progress_service import ProgressService


async def run_analytics_agent(
    session: AsyncSession,
    user_id: UUID,
    message: str,
    profile: dict[str, Any],
) -> dict[str, Any]:
    prof = await ProfileRepository(session).get_by_user_id(user_id)
    progress = ProgressService(session)
    summary = await progress.summary(user_id, days=60)

    if prof:
        metrics = compute_health_metrics(
            age=prof.age,
            gender=Gender(prof.gender),
            height_cm=prof.height_cm,
            weight_kg=prof.weight_kg,
            target_weight_kg=prof.target_weight_kg,
            fitness_goal=FitnessGoal(prof.fitness_goal),
            activity_level=ActivityLevel(prof.activity_level),
            experience_level=ExperienceLevel(prof.experience_level),
        )
        bmi = calculate_bmi(prof.weight_kg, prof.height_cm)
        response = (
            f"BMI {bmi:.1f}, TDEE {metrics.tdee:.0f} kcal, "
            f"target {metrics.daily_calories:.0f} kcal. "
            f"Progress trends: {len(summary.trends)} metrics tracked."
        )
    else:
        response = "Complete your profile for personalized analytics."

    return {
        "agent": "analytics",
        "response": response,
        "data": {"trend_count": len(summary.trends)},
    }
