"""Exercise MCP server."""

from __future__ import annotations

from typing import Any
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import AsyncSessionLocal
from app.mcp.interfaces import MCPTool
from app.services.exercise_service import ExerciseService


class SearchExercisesTool:
    name = "search_exercises"
    description = "Search exercises by query and filters"

    async def invoke(self, **kwargs: Any) -> Any:
        async with AsyncSessionLocal() as session:
            service = ExerciseService(session)
            result = await service.search(
                q=kwargs.get("q"),
                muscle=kwargs.get("muscle"),
                equipment=kwargs.get("equipment"),
                level=kwargs.get("level"),
                limit=int(kwargs.get("limit", 10)),
                offset=int(kwargs.get("offset", 0)),
            )
            await session.commit()
            return result.model_dump()


class GetExerciseTool:
    name = "get_exercise"
    description = "Get exercise by ID"

    async def invoke(self, **kwargs: Any) -> Any:
        exercise_id = UUID(str(kwargs["exercise_id"]))
        async with AsyncSessionLocal() as session:
            service = ExerciseService(session)
            result = await service.get(exercise_id)
            await session.commit()
            return result.model_dump()


class ExerciseMCPServer:
    name = "exercise"

    def __init__(self) -> None:
        self._tools: dict[str, MCPTool] = {
            SearchExercisesTool.name: SearchExercisesTool(),
            GetExerciseTool.name: GetExerciseTool(),
        }

    def list_tools(self) -> list[MCPTool]:
        return list(self._tools.values())

    async def call_tool(self, tool_name: str, **kwargs: Any) -> Any:
        tool = self._tools.get(tool_name)
        if tool is None:
            raise KeyError(f"Unknown tool: {tool_name}")
        return await tool.invoke(**kwargs)
