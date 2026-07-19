"""Unit tests for security helpers and agent stubs."""

from uuid import uuid4

from app.agents.state import empty_agent_state
from app.core.security import (
    create_access_token,
    create_refresh_token,
    decode_token,
    hash_password,
    verify_password,
)
from app.mcp.interfaces import StubMCPServer, StubMCPTool


def test_password_hash_roundtrip() -> None:
    hashed = hash_password("secure-password-123")
    assert verify_password("secure-password-123", hashed)
    assert not verify_password("wrong", hashed)


def test_jwt_access_and_refresh() -> None:
    user_id = uuid4()
    access = create_access_token(user_id, "user@example.com")
    refresh = create_refresh_token(user_id)
    access_payload = decode_token(access, expected_type="access")
    refresh_payload = decode_token(refresh, expected_type="refresh")
    assert access_payload["sub"] == str(user_id)
    assert access_payload["email"] == "user@example.com"
    assert refresh_payload["sub"] == str(user_id)


def test_empty_agent_state() -> None:
    state = empty_agent_state()
    assert state["messages"] == []
    assert state["final_response"] is None
    assert "agents" in state["plan"]


import pytest


@pytest.mark.asyncio
async def test_stub_mcp_server() -> None:
    server = StubMCPServer(
        "exercise",
        tools=[StubMCPTool("search_exercises", "Search exercises")],
    )
    assert len(server.list_tools()) == 1
    result = await server.call_tool("search_exercises", query="squat")
    assert result["tool"] == "search_exercises"
    assert result["status"] == "stub"
