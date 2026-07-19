"""OpenRouter implementation of LLMProvider."""

from __future__ import annotations

from typing import Any

import httpx

from app.core.config import get_settings
from app.core.logging import get_logger
from app.providers.llm import Completion, Message

logger = get_logger(__name__)


class OpenRouterProvider:
    """Proprietary gateway isolated behind LLMProvider (swappable)."""

    def __init__(self) -> None:
        settings = get_settings()
        self._api_key = settings.openrouter_api_key
        self._base_url = settings.openrouter_base_url.rstrip("/")
        self._model = settings.openrouter_model
        self._embedding_model = settings.openrouter_embedding_model

    async def complete(
        self,
        messages: list[Message],
        **opts: Any,
    ) -> Completion:
        if not self._api_key:
            raise RuntimeError("OPENROUTER_API_KEY is not configured")
        model = opts.get("model", self._model)
        payload = {
            "model": model,
            "messages": [m.model_dump() for m in messages],
        }
        async with httpx.AsyncClient(timeout=60.0) as client:
            response = await client.post(
                f"{self._base_url}/chat/completions",
                headers={
                    "Authorization": f"Bearer {self._api_key}",
                    "Content-Type": "application/json",
                },
                json=payload,
            )
            response.raise_for_status()
            data = response.json()
        choice = data["choices"][0]["message"]["content"]
        return Completion(
            content=choice,
            model=data.get("model", model),
            usage=data.get("usage", {}),
        )

    async def embed(self, texts: list[str]) -> list[list[float]]:
        if not self._api_key:
            raise RuntimeError("OPENROUTER_API_KEY is not configured")
        async with httpx.AsyncClient(timeout=60.0) as client:
            response = await client.post(
                f"{self._base_url}/embeddings",
                headers={
                    "Authorization": f"Bearer {self._api_key}",
                    "Content-Type": "application/json",
                },
                json={"model": self._embedding_model, "input": texts},
            )
            response.raise_for_status()
            data = response.json()
        return [item["embedding"] for item in data["data"]]

    async def health_check(self) -> bool:
        if not self._api_key:
            logger.warning("OpenRouter API key not set; health check skipped")
            return False
        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                response = await client.get(
                    f"{self._base_url}/models",
                    headers={"Authorization": f"Bearer {self._api_key}"},
                )
                return response.status_code < 500
        except Exception as exc:  # noqa: BLE001
            logger.warning("OpenRouter health check failed: %s", exc)
            return False


def get_llm_provider() -> OpenRouterProvider:
    return OpenRouterProvider()
