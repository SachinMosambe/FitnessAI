"""Vision MCP server."""

from __future__ import annotations

from typing import Any

from app.mcp.interfaces import MCPTool
from app.services.vision import analyze_pose_stub, count_reps


class AnalyzePoseTool:
    name = "analyze_pose"
    description = "Analyze pose landmarks"

    async def invoke(self, **kwargs: Any) -> Any:
        landmarks = kwargs.get("landmarks", [])
        return analyze_pose_stub(landmarks)


class CountRepsTool:
    name = "count_reps"
    description = "Count reps from angle sequence"

    async def invoke(self, **kwargs: Any) -> Any:
        angles = kwargs.get("angles", [])
        return count_reps(angles)


class VisionMCPServer:
    name = "vision"

    def __init__(self) -> None:
        self._tools = {
            AnalyzePoseTool.name: AnalyzePoseTool(),
            CountRepsTool.name: CountRepsTool(),
        }

    def list_tools(self) -> list[MCPTool]:
        return list(self._tools.values())

    async def call_tool(self, tool_name: str, **kwargs: Any) -> Any:
        tool = self._tools.get(tool_name)
        if tool is None:
            raise KeyError(f"Unknown tool: {tool_name}")
        return await tool.invoke(**kwargs)
