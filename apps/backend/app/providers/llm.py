"""LLM provider interface and shared message types."""

from __future__ import annotations

from typing import Any, Protocol, runtime_checkable

from pydantic import BaseModel, Field


class Message(BaseModel):
    role: str
    content: str


class Completion(BaseModel):
    content: str
    model: str
    usage: dict[str, Any] = Field(default_factory=dict)


@runtime_checkable
class LLMProvider(Protocol):
    """All model calls go through this interface (ADR 0003)."""

    async def complete(
        self,
        messages: list[Message],
        **opts: Any,
    ) -> Completion: ...

    async def embed(self, texts: list[str]) -> list[list[float]]: ...

    async def health_check(self) -> bool: ...
