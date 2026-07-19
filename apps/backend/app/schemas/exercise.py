"""Exercise and workout Pydantic schemas."""

from __future__ import annotations

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class ExercisePublic(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    slug: str
    name: str
    force: str | None = None
    level: str | None = None
    mechanic: str | None = None
    equipment: str | None = None
    primary_muscles: list[str]
    secondary_muscles: list[str]
    instructions: list[str]
    category: str | None = None
    source: str | None = None


class ExerciseSearchResponse(BaseModel):
    items: list[ExercisePublic]
    total: int
    limit: int
    offset: int


class ProgramGenerateRequest(BaseModel):
    goal: str = "general_fitness"
    location: str = "gym"
    days_per_week: int = Field(default=3, ge=1, le=7)
    duration_minutes: int = Field(default=45, ge=15, le=180)
    equipment: list[str] = Field(default_factory=list)
    name: str | None = None


class WorkoutProgramPublic(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    user_id: UUID
    name: str
    goal: str
    location: str
    days_per_week: int
    duration_minutes: int
    plan: dict
    week_number: int


class WorkoutSetEntry(BaseModel):
    weight_kg: float = 0
    reps: int = 0
    rpe: float | None = None


class WorkoutLogCreate(BaseModel):
    exercise_id: UUID
    program_day_id: str | None = None
    sets: list[WorkoutSetEntry]
    notes: str | None = None
    performed_at: datetime | None = None


class WorkoutLogPublic(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    user_id: UUID
    exercise_id: UUID
    program_day_id: str | None
    sets: list
    notes: str | None
    performed_at: datetime
    volume: float


class PersonalRecordPublic(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    user_id: UUID
    exercise_id: UUID
    weight_kg: float
    reps: int
    recorded_at: datetime
