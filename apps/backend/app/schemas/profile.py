"""Profile Pydantic schemas."""

from __future__ import annotations

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class HealthMetricsOut(BaseModel):
    bmi: float
    estimated_body_fat_pct: float | None
    bmr: float
    tdee: float
    daily_calories: float
    protein_g: float
    fat_g: float
    carbs_g: float
    water_ml: float
    goal_timeline_weeks: int | None
    initial_level: str


class ProfileUpsert(BaseModel):
    full_name: str = Field(min_length=1, max_length=255)
    age: int = Field(ge=13, le=120)
    gender: str
    height_cm: float = Field(gt=0, le=300)
    weight_kg: float = Field(gt=0, le=500)
    target_weight_kg: float = Field(gt=0, le=500)
    fitness_goal: str
    activity_level: str
    experience_level: str
    location: str | None = None
    equipment: list[str] = Field(default_factory=list)
    workout_days_per_week: int = Field(ge=1, le=7)
    workout_duration_minutes: int = Field(ge=15, le=180)
    diet_preference: str
    allergies: list[str] = Field(default_factory=list)
    injuries: list[str] = Field(default_factory=list)
    sleep_hours: float = Field(ge=0, le=24)


class ProfilePublic(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    user_id: UUID
    full_name: str
    age: int
    gender: str
    height_cm: float
    weight_kg: float
    target_weight_kg: float
    fitness_goal: str
    activity_level: str
    experience_level: str
    location: str | None
    equipment: list[str]
    workout_days_per_week: int
    workout_duration_minutes: int
    diet_preference: str
    allergies: list[str]
    injuries: list[str]
    sleep_hours: float
    metrics: HealthMetricsOut
    created_at: datetime
    updated_at: datetime
