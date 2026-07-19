"""Science MCP server."""

from __future__ import annotations

from typing import Any

from app.mcp.interfaces import MCPTool
from app.services.rag import RAGService


class RetrieveEvidenceTool:
    name = "retrieve_evidence"
    description = "Retrieve evidence chunks for a query"

    async def invoke(self, **kwargs: Any) -> Any:
        rag = RAGService()
        query = str(kwargs.get("query", ""))
        limit = int(kwargs.get("limit", 5))
        return await rag.retrieve(query, limit=limit)


class ScienceMCPServer:
    name = "science"

    def __init__(self) -> None:
        self._tools = {RetrieveEvidenceTool.name: RetrieveEvidenceTool()}

    def list_tools(self) -> list[MCPTool]:
        return list(self._tools.values())

    async def call_tool(self, tool_name: str, **kwargs: Any) -> Any:
        tool = self._tools.get(tool_name)
        if tool is None:
            raise KeyError(f"Unknown tool: {tool_name}")
        return await tool.invoke(**kwargs)
