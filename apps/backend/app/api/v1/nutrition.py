"""Nutrition API routes."""

from __future__ import annotations

from uuid import UUID

from fastapi import APIRouter, Query

from app.core.deps import CurrentUser, DbSession
from app.schemas.nutrition import (
    FoodSearchResponse,
    GroceryListPublic,
    MealPlanGenerateRequest,
    MealPlanPublic,
    NutritionLogCreate,
    NutritionLogPublic,
)
from app.services.nutrition_service import NutritionService

router = APIRouter(prefix="/nutrition", tags=["nutrition"])


@router.get("/foods", response_model=FoodSearchResponse)
async def search_foods(
    db: DbSession,
    q: str | None = None,
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
) -> FoodSearchResponse:
    return await NutritionService(db).search_food(q=q, limit=limit, offset=offset)


@router.post("/meal-plans/generate", response_model=MealPlanPublic, status_code=201)
async def generate_meal_plan(
    payload: MealPlanGenerateRequest, user: CurrentUser, db: DbSession
) -> MealPlanPublic:
    return await NutritionService(db).generate_meal_plan(user.id, payload)


@router.get("/meal-plans", response_model=list[MealPlanPublic])
async def list_meal_plans(user: CurrentUser, db: DbSession) -> list[MealPlanPublic]:
    return await NutritionService(db).list_meal_plans(user.id)


@router.post("/grocery-lists/{meal_plan_id}", response_model=GroceryListPublic, status_code=201)
async def build_grocery_list(
    meal_plan_id: UUID, user: CurrentUser, db: DbSession
) -> GroceryListPublic:
    return await NutritionService(db).build_grocery_list(user.id, meal_plan_id)


@router.post("/logs", response_model=NutritionLogPublic, status_code=201)
async def log_nutrition(
    payload: NutritionLogCreate, user: CurrentUser, db: DbSession
) -> NutritionLogPublic:
    return await NutritionService(db).log_nutrition(user.id, payload)
