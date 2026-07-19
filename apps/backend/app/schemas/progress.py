"""Progress Pydantic schemas."""

from __future__ import annotations

from datetime import date
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class ProgressEntryCreate(BaseModel):
    entry_date: date | None = None
    metric_type: str
    value: float
    unit: str
    source: str | None = None
    metadata: dict = Field(default_factory=dict)
    notes: str | None = None


class ProgressEntryUpdate(BaseModel):
    value: float | None = None
    unit: str | None = None
    notes: str | None = None
    metadata: dict | None = None


class ProgressEntryPublic(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    user_id: UUID
    entry_date: date
    metric_type: str
    value: float
    unit: str
    source: str | None = None
    notes: str | None = None


class TrendPoint(BaseModel):
    entry_date: date
    value: float


class TrendAnalysis(BaseModel):
    metric_type: str
    unit: str
    points: list[TrendPoint]
    slope_per_day: float
    direction: str


class ProgressSummary(BaseModel):
    weight_series: list[TrendPoint]
    calorie_series: list[TrendPoint]
    trends: list[TrendAnalysis]
