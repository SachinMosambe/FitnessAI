"""MCP tool discovery and invocation routes."""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field

from fastapi import APIRouter, HTTPException

from app.mcp.registry import call_tool, list_all_tools

router = APIRouter(prefix="/mcp", tags=["mcp"])


class MCPCallRequest(BaseModel):
    server: str
    tool: str
    arguments: dict[str, Any] = Field(default_factory=dict)


class MCPCallResponse(BaseModel):
    server: str
    tool: str
    result: Any


@router.get("/tools")
async def mcp_tools() -> dict[str, list[dict[str, str]]]:
    return {"tools": list_all_tools()}


@router.post("/call", response_model=MCPCallResponse)
async def mcp_call(payload: MCPCallRequest) -> MCPCallResponse:
    try:
        result = await call_tool(payload.server, payload.tool, **payload.arguments)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    return MCPCallResponse(server=payload.server, tool=payload.tool, result=result)
