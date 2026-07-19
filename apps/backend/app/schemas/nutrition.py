"""Nutrition Pydantic schemas."""

from __future__ import annotations

from datetime import date
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class FoodItemPublic(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    slug: str
    name: str
    brand: str | None = None
    serving_g: float
    calories: float
    protein_g: float
    carbs_g: float
    fat_g: float
    fiber_g: float
    source: str | None = None


class FoodSearchResponse(BaseModel):
    items: list[FoodItemPublic]
    total: int
    limit: int
    offset: int


class MealPlanGenerateRequest(BaseModel):
    daily_calories: float | None = None
    protein_g: float | None = None
    carbs_g: float | None = None
    fat_g: float | None = None
    fiber_g: float = 25
    water_ml: float = 2500
    diet_preference: str = "balanced"
    name: str | None = None


class MealPlanPublic(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    user_id: UUID
    name: str
    target_calories: float
    target_protein_g: float
    target_carbs_g: float
    target_fat_g: float
    target_fiber_g: float
    target_water_ml: float
    plan: dict
    start_date: date


class GroceryListPublic(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    user_id: UUID
    meal_plan_id: UUID | None
    name: str
    items: list
    notes: str | None = None


class NutritionLogCreate(BaseModel):
    logged_at: date | None = None
    calories: float = 0
    protein_g: float = 0
    carbs_g: float = 0
    fat_g: float = 0
    fiber_g: float = 0
    water_ml: float = 0
    meals: list[dict] = Field(default_factory=list)
    notes: str | None = None


class NutritionLogPublic(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    user_id: UUID
    logged_at: date
    calories: float
    protein_g: float
    carbs_g: float
    fat_g: float
    fiber_g: float
    water_ml: float
    meals: list
    notes: str | None = None
