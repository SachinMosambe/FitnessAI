"""Grocery specialist agent."""

from __future__ import annotations

from typing import Any
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from app.schemas.nutrition import MealPlanGenerateRequest
from app.services.nutrition_service import NutritionService


async def run_grocery_agent(
    session: AsyncSession,
    user_id: UUID,
    message: str,
    profile: dict[str, Any],
) -> dict[str, Any]:
    service = NutritionService(session)
    plans = await service.list_meal_plans(user_id)
    if not plans:
        plan = await service.generate_meal_plan(
            user_id, MealPlanGenerateRequest(diet_preference=profile.get("diet_preference", "balanced"))
        )
        plans = [plan]

    grocery = await service.build_grocery_list(user_id, plans[0].id)
    return {
        "agent": "grocery",
        "response": f"Grocery list '{grocery.name}' has {len(grocery.items)} items.",
        "data": {"grocery_list_id": str(grocery.id), "items": grocery.items[:10]},
    }
