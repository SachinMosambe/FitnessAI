"""Nutrition specialist agent."""

from __future__ import annotations

from typing import Any
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from app.repositories.profile_repository import ProfileRepository
from app.schemas.nutrition import MealPlanGenerateRequest
from app.services.health_math import (
    ActivityLevel,
    ExperienceLevel,
    FitnessGoal,
    Gender,
    compute_health_metrics,
)
from app.services.nutrition_service import NutritionService


async def run_nutrition_agent(
    session: AsyncSession,
    user_id: UUID,
    message: str,
    profile: dict[str, Any],
) -> dict[str, Any]:
    service = NutritionService(session)
    diet = profile.get("diet_preference", "balanced")

    prof = await ProfileRepository(session).get_by_user_id(user_id)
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
        plan = await service.generate_meal_plan(
            user_id,
            MealPlanGenerateRequest(
                daily_calories=metrics.daily_calories,
                protein_g=metrics.protein_g,
                carbs_g=metrics.carbs_g,
                fat_g=metrics.fat_g,
                fiber_g=25,
                water_ml=metrics.water_ml,
                diet_preference=diet,
            ),
        )
    else:
        plan = await service.generate_meal_plan(
            user_id, MealPlanGenerateRequest(diet_preference=diet)
        )

    return {
        "agent": "nutrition",
        "response": (
            f"Meal plan '{plan.name}' targets {plan.target_calories:.0f} kcal "
            f"({plan.target_protein_g:.0f}g protein, {plan.target_carbs_g:.0f}g carbs, "
            f"{plan.target_fat_g:.0f}g fat)."
        ),
        "data": {"meal_plan_id": str(plan.id)},
    }
