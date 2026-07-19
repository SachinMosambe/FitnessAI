"""RAG retrieval with optional Qdrant and local fallback chunks."""

from __future__ import annotations

from typing import Any

from app.core.config import get_settings
from app.providers.openrouter import get_llm_provider

LOCAL_KNOWLEDGE_CHUNKS: list[dict[str, Any]] = [
    {
        "id": "protein-intake",
        "text": "Protein intake of 1.6-2.2 g/kg supports muscle retention during fat loss.",
        "tags": ["nutrition", "protein", "muscle"],
    },
    {
        "id": "progressive-overload",
        "text": "Progressive overload increases training stimulus via load, reps, or volume.",
        "tags": ["workout", "strength", "hypertrophy"],
    },
    {
        "id": "sleep-recovery",
        "text": "7-9 hours of sleep improves recovery, appetite regulation, and performance.",
        "tags": ["recovery", "sleep", "health"],
    },
    {
        "id": "hydration",
        "text": "Adequate hydration supports thermoregulation and exercise performance.",
        "tags": ["nutrition", "water", "hydration"],
    },
    {
        "id": "hiit-endurance",
        "text": "HIIT improves VO2 max efficiently but requires adequate recovery between sessions.",
        "tags": ["endurance", "cardio", "science"],
    },
]


class RAGService:
    def __init__(self) -> None:
        self._settings = get_settings()
        self._qdrant = self._try_qdrant_client()

    def _try_qdrant_client(self) -> Any | None:
        try:
            from qdrant_client import QdrantClient

            return QdrantClient(url=self._settings.qdrant_url, timeout=3)
        except Exception:
            return None

    async def embed(self, texts: list[str]) -> list[list[float]]:
        provider = get_llm_provider()
        if not self._settings.openrouter_api_key:
            return [[float(len(t) % 10) / 10.0] * 8 for t in texts]
        return await provider.embed(texts)

    async def retrieve(self, query: str, *, limit: int = 5) -> list[dict[str, Any]]:
        if self._qdrant is not None:
            try:
                from qdrant_client.http import models as qmodels

                vectors = await self.embed([query])
                hits = self._qdrant.search(
                    collection_name=self._settings.qdrant_collection,
                    query_vector=vectors[0],
                    limit=limit,
                )
                return [
                    {
                        "id": str(hit.id),
                        "text": hit.payload.get("text", "") if hit.payload else "",
                        "score": hit.score,
                        "source": "qdrant",
                    }
                    for hit in hits
                ]
            except Exception:
                pass

        q = query.lower()
        scored: list[tuple[float, dict[str, Any]]] = []
        for chunk in LOCAL_KNOWLEDGE_CHUNKS:
            text = chunk["text"].lower()
            score = sum(1 for token in q.split() if token in text or token in chunk["tags"])
            if score > 0:
                scored.append((score, {**chunk, "score": score, "source": "local"}))
        scored.sort(key=lambda x: x[0], reverse=True)
        return [item for _, item in scored[:limit]] or [
            {**LOCAL_KNOWLEDGE_CHUNKS[0], "score": 0.1, "source": "local"}
        ]
