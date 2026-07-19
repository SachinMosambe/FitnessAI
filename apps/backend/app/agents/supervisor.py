"""Async supervisor routing user messages to specialist agents."""

from __future__ import annotations

import re
import uuid
from typing import Any
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from app.agents.analytics_agent import run_analytics_agent
from app.agents.grocery_agent import run_grocery_agent
from app.agents.nutrition_agent import run_nutrition_agent
from app.agents.progress_agent import run_progress_agent
from app.agents.recipe_agent import run_recipe_agent
from app.agents.science_agent import run_science_agent
from app.agents.workout_agent import run_workout_agent
from app.core.config import get_settings
from app.providers.llm import Message
from app.providers.openrouter import get_llm_provider
from app.repositories.profile_repository import ProfileRepository

AGENT_KEYWORDS: dict[str, list[str]] = {
    "workout": ["workout", "exercise", "lift", "program", "training", "gym", "squat", "bench"],
    "nutrition": ["nutrition", "calorie", "macro", "diet", "meal plan", "protein"],
    "recipe": ["recipe", "cook", "ingredient", "breakfast", "lunch", "dinner"],
    "grocery": ["grocery", "shopping", "buy", "store", "list"],
    "progress": ["progress", "weight", "trend", "plateau", "track"],
    "science": ["science", "evidence", "study", "research", "why", "physiology"],
    "analytics": ["analytics", "stats", "bmi", "tdee", "dashboard", "report"],
}

AGENT_RUNNERS = {
    "workout": run_workout_agent,
    "nutrition": run_nutrition_agent,
    "recipe": run_recipe_agent,
    "grocery": run_grocery_agent,
    "progress": run_progress_agent,
    "science": run_science_agent,
    "analytics": run_analytics_agent,
}

_conversations: dict[str, list[dict[str, str]]] = {}


def route_by_keywords(message: str) -> list[str]:
    text = message.lower()
    scores: list[tuple[int, str]] = []
    for agent, keywords in AGENT_KEYWORDS.items():
        score = sum(1 for kw in keywords if kw in text)
        if score:
            scores.append((score, agent))
    scores.sort(reverse=True)
    if scores:
        return [agent for _, agent in scores[:2]]
    return ["analytics"]


async def route_with_llm(message: str) -> list[str]:
    settings = get_settings()
    if not settings.openrouter_api_key:
        return route_by_keywords(message)

    provider = get_llm_provider()
    prompt = (
        "Classify the user message into one or two agents from: "
        "workout, nutrition, recipe, grocery, progress, science, analytics. "
        "Reply with comma-separated agent names only.\n\n"
        f"Message: {message}"
    )
    try:
        completion = await provider.complete(
            [Message(role="user", content=prompt)], temperature=0
        )
        names = [n.strip().lower() for n in re.split(r"[,\\n]", completion.content)]
        valid = [n for n in names if n in AGENT_RUNNERS]
        return valid[:2] or route_by_keywords(message)
    except Exception:
        return route_by_keywords(message)


class Supervisor:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def handle(
        self,
        user_id: UUID,
        message: str,
        *,
        conversation_id: str | None = None,
        use_llm_routing: bool = True,
    ) -> dict[str, Any]:
        conv_id = conversation_id or str(uuid.uuid4())
        history = _conversations.setdefault(conv_id, [])
        history.append({"role": "user", "content": message})

        profile_row = await ProfileRepository(self._session).get_by_user_id(user_id)
        profile: dict[str, Any] = {}
        if profile_row:
            profile = {
                "fitness_goal": profile_row.fitness_goal,
                "workout_days_per_week": profile_row.workout_days_per_week,
                "workout_duration_minutes": profile_row.workout_duration_minutes,
                "equipment": profile_row.equipment,
                "location": profile_row.location,
                "diet_preference": profile_row.diet_preference,
                "weight_kg": profile_row.weight_kg,
            }

        agents = (
            await route_with_llm(message)
            if use_llm_routing
            else route_by_keywords(message)
        )

        parts: list[str] = []
        agent_data: dict[str, Any] = {}
        for agent_name in agents:
            runner = AGENT_RUNNERS[agent_name]
            result = await runner(self._session, user_id, message, profile)
            parts.append(result["response"])
            agent_data[agent_name] = result.get("data", {})

        response = " ".join(parts)
        history.append({"role": "assistant", "content": response})

        return {
            "conversation_id": conv_id,
            "response": response,
            "agents_used": agents,
            "agent_data": agent_data,
        }
