"""Workout specialist agent."""

from __future__ import annotations

from typing import Any
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from app.repositories.exercise_repository import ExerciseRepository
from app.repositories.profile_repository import ProfileRepository
from app.services.health_math import (
    ActivityLevel,
    ExperienceLevel,
    FitnessGoal,
    Gender,
    compute_health_metrics,
)
from app.services.program_service import ProgramService
from app.schemas.exercise import ProgramGenerateRequest


async def run_workout_agent(
    session: AsyncSession,
    user_id: UUID,
    message: str,
    profile: dict[str, Any],
) -> dict[str, Any]:
    repo = ExerciseRepository(session)
    exercises, _ = await repo.search(limit=5)
    program_service = ProgramService(session)

    goal = profile.get("fitness_goal", "general_fitness")
    days = int(profile.get("workout_days_per_week", 3))
    duration = int(profile.get("workout_duration_minutes", 45))
    equipment = profile.get("equipment", [])

    program = await program_service.generate(
        user_id,
        ProgramGenerateRequest(
            goal=goal,
            location=profile.get("location", "gym") or "gym",
            days_per_week=days,
            duration_minutes=duration,
            equipment=equipment,
        ),
    )

    metrics_text = ""
    prof = await ProfileRepository(session).get_by_user_id(user_id)
    if prof:
        m = compute_health_metrics(
            age=prof.age,
            gender=Gender(prof.gender),
            height_cm=prof.height_cm,
            weight_kg=prof.weight_kg,
            target_weight_kg=prof.target_weight_kg,
            fitness_goal=FitnessGoal(prof.fitness_goal),
            activity_level=ActivityLevel(prof.activity_level),
            experience_level=ExperienceLevel(prof.experience_level),
        )
        metrics_text = (
            f"Daily calories: {m.daily_calories:.0f} kcal, protein: {m.protein_g:.0f}g."
        )

    return {
        "agent": "workout",
        "response": (
            f"Generated a {program.days_per_week}-day program '{program.name}' "
            f"with {len(program.plan.get('days', []))} sessions. "
            f"Top exercises in DB: {', '.join(e.name for e in exercises[:3]) or 'seed data'}. "
            f"{metrics_text}"
        ),
        "data": {"program_id": str(program.id), "plan_days": len(program.plan.get("days", []))},
    }
