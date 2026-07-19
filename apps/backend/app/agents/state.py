"""Shared agent state and stubs for Phase 0 (implemented in Phase 4)."""

from __future__ import annotations

from typing import Any, TypedDict


class MessageDict(TypedDict):
    role: str
    content: str


class RoutingPlan(TypedDict, total=False):
    agents: list[str]
    rationale: str


class AgentState(TypedDict, total=False):
    """Shared state flowing through the LangGraph supervisor (Phase 4)."""

    user_profile: dict[str, Any]
    messages: list[MessageDict]
    retrieved_context: list[dict[str, Any]]
    tool_results: dict[str, Any]
    plan: RoutingPlan
    final_response: str | None


def empty_agent_state() -> AgentState:
    return {
        "user_profile": {},
        "messages": [],
        "retrieved_context": [],
        "tool_results": {},
        "plan": {"agents": [], "rationale": ""},
        "final_response": None,
    }
