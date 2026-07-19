"""Profile service."""

from __future__ import annotations

from dataclasses import asdict
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import NotFoundError, ValidationDomainError
from app.models.profile import UserProfile
from app.models.user import User
from app.repositories.profile_repository import ProfileRepository
from app.schemas.profile import ProfilePublic, ProfileUpsert
from app.services.health_math import (
    ActivityLevel,
    ExperienceLevel,
    FitnessGoal,
    Gender,
    compute_health_metrics,
)


class ProfileService:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session
        self._repo = ProfileRepository(session)

    async def get(self, user_id: UUID) -> ProfilePublic:
        profile = await self._repo.get_by_user_id(user_id)
        if profile is None:
            raise NotFoundError("Profile not found")
        return ProfilePublic.model_validate(profile)

    async def upsert(self, user: User, payload: ProfileUpsert) -> ProfilePublic:
        try:
            metrics = compute_health_metrics(
                age=payload.age,
                gender=Gender(payload.gender),
                height_cm=payload.height_cm,
                weight_kg=payload.weight_kg,
                target_weight_kg=payload.target_weight_kg,
                fitness_goal=FitnessGoal(payload.fitness_goal),
                activity_level=ActivityLevel(payload.activity_level),
                experience_level=ExperienceLevel(payload.experience_level),
            )
        except ValueError as exc:
            raise ValidationDomainError(str(exc)) from exc

        metrics_dict = asdict(metrics)
        metrics_dict["initial_level"] = metrics.initial_level.value

        existing = await self._repo.get_by_user_id(user.id)
        if existing is None:
            profile = UserProfile(user_id=user.id, **payload.model_dump(), metrics=metrics_dict)
        else:
            for key, value in payload.model_dump().items():
                setattr(existing, key, value)
            existing.metrics = metrics_dict
            profile = existing

        await self._repo.upsert(profile)
        user.onboarding_completed = True
        user.full_name = payload.full_name
        await self._session.flush()
        return ProfilePublic.model_validate(profile)
