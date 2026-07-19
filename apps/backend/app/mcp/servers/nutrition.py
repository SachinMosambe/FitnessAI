"""Nutrition MCP server."""

from __future__ import annotations

from typing import Any
from uuid import UUID

from app.db.session import AsyncSessionLocal
from app.mcp.interfaces import MCPTool
from app.schemas.nutrition import MealPlanGenerateRequest
from app.services.nutrition_service import NutritionService


class SearchFoodTool:
    name = "search_food"
    description = "Search food items"

    async def invoke(self, **kwargs: Any) -> Any:
        async with AsyncSessionLocal() as session:
            service = NutritionService(session)
            result = await service.search_food(
                q=kwargs.get("q"), limit=int(kwargs.get("limit", 10))
            )
            await session.commit()
            return result.model_dump()


class GenerateMealPlanTool:
    name = "generate_meal_plan"
    description = "Generate a deterministic meal plan"

    async def invoke(self, **kwargs: Any) -> Any:
        user_id = UUID(str(kwargs["user_id"]))
        async with AsyncSessionLocal() as session:
            service = NutritionService(session)
            result = await service.generate_meal_plan(
                user_id,
                MealPlanGenerateRequest(
                    diet_preference=kwargs.get("diet_preference", "balanced"),
                    daily_calories=kwargs.get("daily_calories"),
                    protein_g=kwargs.get("protein_g"),
                    carbs_g=kwargs.get("carbs_g"),
                    fat_g=kwargs.get("fat_g"),
                ),
            )
            await session.commit()
            return result.model_dump()


class NutritionMCPServer:
    name = "nutrition"

    def __init__(self) -> None:
        self._tools: dict[str, MCPTool] = {
            SearchFoodTool.name: SearchFoodTool(),
            GenerateMealPlanTool.name: GenerateMealPlanTool(),
        }

    def list_tools(self) -> list[MCPTool]:
        return list(self._tools.values())

    async def call_tool(self, tool_name: str, **kwargs: Any) -> Any:
        tool = self._tools.get(tool_name)
        if tool is None:
            raise KeyError(f"Unknown tool: {tool_name}")
        return await tool.invoke(**kwargs)
