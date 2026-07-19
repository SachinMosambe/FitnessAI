"""Wearable sync MCP server."""

from __future__ import annotations

from datetime import date
from typing import Any
from uuid import UUID

from app.db.session import AsyncSessionLocal
from app.mcp.interfaces import MCPTool
from app.models.progress import ProgressEntry


class SyncWearableTool:
    name = "sync_wearable"
    description = "Accept wearable payload and store progress entries"

    async def invoke(self, **kwargs: Any) -> Any:
        user_id = UUID(str(kwargs["user_id"]))
        payload = kwargs.get("payload", {})
        entries: list[dict[str, Any]] = []

        async with AsyncSessionLocal() as session:
            for item in payload.get("metrics", []):
                entry = ProgressEntry(
                    user_id=user_id,
                    entry_date=date.fromisoformat(str(item.get("date", date.today()))),
                    metric_type=str(item.get("metric_type", "steps")),
                    value=float(item["value"]),
                    unit=str(item.get("unit", "count")),
                    source="wearable",
                    metadata_=item.get("metadata", {}),
                )
                session.add(entry)
                entries.append(
                    {
                        "metric_type": entry.metric_type,
                        "value": entry.value,
                        "unit": entry.unit,
                    }
                )
            await session.commit()

        return {"synced": len(entries), "entries": entries}


class WearableMCPServer:
    name = "wearable"

    def __init__(self) -> None:
        self._tools = {SyncWearableTool.name: SyncWearableTool()}

    def list_tools(self) -> list[MCPTool]:
        return list(self._tools.values())

    async def call_tool(self, tool_name: str, **kwargs: Any) -> Any:
        tool = self._tools.get(tool_name)
        if tool is None:
            raise KeyError(f"Unknown tool: {tool_name}")
        return await tool.invoke(**kwargs)
