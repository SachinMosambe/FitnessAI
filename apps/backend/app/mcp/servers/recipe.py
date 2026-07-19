"""Recipe MCP server."""

from __future__ import annotations

from typing import Any
from uuid import UUID

from app.agents.recipe_agent import run_recipe_agent
from app.db.session import AsyncSessionLocal
from app.mcp.interfaces import MCPTool


class SuggestRecipeTool:
    name = "suggest_recipe"
    description = "Suggest a recipe from available foods"

    async def invoke(self, **kwargs: Any) -> Any:
        user_id = UUID(str(kwargs["user_id"]))
        message = kwargs.get("message", "recipe suggestion")
        async with AsyncSessionLocal() as session:
            result = await run_recipe_agent(session, user_id, message, {})
            await session.commit()
            return result


class RecipeMCPServer:
    name = "recipe"

    def __init__(self) -> None:
        self._tools = {SuggestRecipeTool.name: SuggestRecipeTool()}

    def list_tools(self) -> list[MCPTool]:
        return list(self._tools.values())

    async def call_tool(self, tool_name: str, **kwargs: Any) -> Any:
        tool = self._tools.get(tool_name)
        if tool is None:
            raise KeyError(f"Unknown tool: {tool_name}")
        return await tool.invoke(**kwargs)
