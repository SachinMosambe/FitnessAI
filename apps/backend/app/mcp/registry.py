"""In-process MCP server registry."""

from __future__ import annotations

from typing import Any

from app.mcp.interfaces import MCPServer
from app.mcp.servers.exercise import ExerciseMCPServer
from app.mcp.servers.nutrition import NutritionMCPServer
from app.mcp.servers.recipe import RecipeMCPServer
from app.mcp.servers.science import ScienceMCPServer
from app.mcp.servers.vision import VisionMCPServer
from app.mcp.servers.wearable import WearableMCPServer

_SERVERS: dict[str, MCPServer] = {
    "exercise": ExerciseMCPServer(),
    "nutrition": NutritionMCPServer(),
    "recipe": RecipeMCPServer(),
    "science": ScienceMCPServer(),
    "vision": VisionMCPServer(),
    "wearable": WearableMCPServer(),
}


def list_all_tools() -> list[dict[str, str]]:
    tools: list[dict[str, str]] = []
    for server_name, server in _SERVERS.items():
        for tool in server.list_tools():
            tools.append(
                {
                    "server": server_name,
                    "name": tool.name,
                    "description": tool.description,
                }
            )
    return tools


async def call_tool(server_name: str, tool_name: str, **kwargs: Any) -> Any:
    server = _SERVERS.get(server_name)
    if server is None:
        raise KeyError(f"Unknown MCP server: {server_name}")
    return await server.call_tool(tool_name, **kwargs)
