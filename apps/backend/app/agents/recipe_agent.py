"""Recipe specialist agent."""

from __future__ import annotations

from typing import Any
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from app.services.nutrition_service import NutritionService


async def run_recipe_agent(
    session: AsyncSession,
    user_id: UUID,
    message: str,
    profile: dict[str, Any],
) -> dict[str, Any]:
    service = NutritionService(session)
    search = await service.search_food(q="chicken", limit=3)
    items = search.items
    recipes = [
        {
            "name": f"{f.name} bowl",
            "ingredients": [f.name for f in items[:2]] or ["oats", "berries"],
            "calories": sum(f.calories for f in items[:2]) or 450,
        }
    ]
    return {
        "agent": "recipe",
        "response": f"Suggested recipe: {recipes[0]['name']} (~{recipes[0]['calories']:.0f} kcal).",
        "data": {"recipes": recipes},
    }
