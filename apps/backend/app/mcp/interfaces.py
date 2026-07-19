"""MCP tool interface stubs (Phase 0). Full servers arrive in Phase 7."""

from __future__ import annotations

from typing import Any, Protocol, runtime_checkable


@runtime_checkable
class MCPTool(Protocol):
    name: str
    description: str

    async def invoke(self, **kwargs: Any) -> Any: ...


@runtime_checkable
class MCPServer(Protocol):
    name: str

    def list_tools(self) -> list[MCPTool]: ...

    async def call_tool(self, tool_name: str, **kwargs: Any) -> Any: ...


class StubMCPTool:
    """Test double / placeholder for Phase 0."""

    def __init__(self, name: str, description: str = "") -> None:
        self.name = name
        self.description = description

    async def invoke(self, **kwargs: Any) -> dict[str, Any]:
        return {"tool": self.name, "args": kwargs, "status": "stub"}


class StubMCPServer:
    def __init__(self, name: str, tools: list[StubMCPTool] | None = None) -> None:
        self.name = name
        self._tools = {t.name: t for t in (tools or [])}

    def list_tools(self) -> list[StubMCPTool]:
        return list(self._tools.values())

    async def call_tool(self, tool_name: str, **kwargs: Any) -> Any:
        tool = self._tools.get(tool_name)
        if tool is None:
            raise KeyError(f"Unknown tool: {tool_name}")
        return await tool.invoke(**kwargs)
