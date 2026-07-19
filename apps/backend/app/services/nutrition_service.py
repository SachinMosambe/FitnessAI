"""Nutrition services — food search, meal plans, grocery lists."""

from __future__ import annotations

from collections import defaultdict
from datetime import date
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import NotFoundError, ValidationDomainError
from app.models.nutrition import GroceryList, MealPlan, NutritionLog
from app.repositories.nutrition_repository import (
    FoodItemRepository,
    GroceryListRepository,
    MealPlanRepository,
    NutritionLogRepository,
)
from app.repositories.profile_repository import ProfileRepository
from app.schemas.nutrition import (
    FoodItemPublic,
    FoodSearchResponse,
    GroceryListPublic,
    MealPlanGenerateRequest,
    MealPlanPublic,
    NutritionLogCreate,
    NutritionLogPublic,
)
from app.services.health_math import (
    ActivityLevel,
    ExperienceLevel,
    FitnessGoal,
    Gender,
    compute_health_metrics,
)

MEAL_SLOTS = ("breakfast", "lunch", "dinner", "snack")

DIET_FOOD_PREFERENCES: dict[str, list[str]] = {
    "balanced": ["chicken-breast", "brown-rice", "broccoli", "greek-yogurt", "oats"],
    "vegetarian": ["tofu", "lentils", "brown-rice", "broccoli", "greek-yogurt"],
    "vegan": ["tofu", "lentils", "brown-rice", "broccoli", "oats"],
    "keto": ["eggs", "salmon", "avocado", "spinach", "almonds"],
}


class NutritionService:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session
        self._food_repo = FoodItemRepository(session)
        self._meal_repo = MealPlanRepository(session)
        self._grocery_repo = GroceryListRepository(session)
        self._log_repo = NutritionLogRepository(session)
        self._profile_repo = ProfileRepository(session)

    async def search_food(
        self, *, q: str | None = None, limit: int = 20, offset: int = 0
    ) -> FoodSearchResponse:
        items, total = await self._food_repo.search(q=q, limit=limit, offset=offset)
        return FoodSearchResponse(
            items=[FoodItemPublic.model_validate(i) for i in items],
            total=total,
            limit=limit,
            offset=offset,
        )

    async def generate_meal_plan(
        self, user_id: UUID, payload: MealPlanGenerateRequest
    ) -> MealPlanPublic:
        targets = await self._resolve_targets(user_id, payload)
        foods = await self._food_repo.list_all()
        if not foods:
            raise ValidationDomainError("No food items in database — run ingest_nutrition.py")

        preferred_slugs = DIET_FOOD_PREFERENCES.get(
            payload.diet_preference, DIET_FOOD_PREFERENCES["balanced"]
        )
        preferred = [f for f in foods if f.slug in preferred_slugs]
        pool = preferred or foods

        meals = self._build_daily_meals(pool, targets)
        plan = MealPlan(
            user_id=user_id,
            name=payload.name or f"{payload.diet_preference.title()} Plan",
            target_calories=targets["calories"],
            target_protein_g=targets["protein_g"],
            target_carbs_g=targets["carbs_g"],
            target_fat_g=targets["fat_g"],
            target_fiber_g=targets["fiber_g"],
            target_water_ml=targets["water_ml"],
            plan={"meals": meals, "diet_preference": payload.diet_preference},
            start_date=date.today(),
        )
        saved = await self._meal_repo.create(plan)
        return MealPlanPublic.model_validate(saved)

    async def list_meal_plans(self, user_id: UUID) -> list[MealPlanPublic]:
        plans = await self._meal_repo.list_by_user(user_id)
        return [MealPlanPublic.model_validate(p) for p in plans]

    async def build_grocery_list(
        self, user_id: UUID, meal_plan_id: UUID
    ) -> GroceryListPublic:
        plan = await self._meal_repo.get_by_id(meal_plan_id)
        if plan is None or plan.user_id != user_id:
            raise NotFoundError("Meal plan not found")

        totals: dict[str, dict] = defaultdict(lambda: {"quantity_g": 0.0, "name": ""})
        for day_meals in plan.plan.get("meals", []):
            for meal in day_meals.get("items", []):
                slug = meal.get("slug", meal.get("name", "item"))
                totals[slug]["quantity_g"] += float(meal.get("serving_g", 100))
                totals[slug]["name"] = meal.get("name", slug)

        items = [
            {
                "slug": slug,
                "name": data["name"] or slug,
                "quantity_g": round(data["quantity_g"], 1),
            }
            for slug, data in sorted(totals.items())
        ]
        grocery = GroceryList(
            user_id=user_id,
            meal_plan_id=meal_plan_id,
            name=f"Groceries for {plan.name}",
            items=items,
        )
        saved = await self._grocery_repo.create(grocery)
        return GroceryListPublic.model_validate(saved)

    async def log_nutrition(
        self, user_id: UUID, payload: NutritionLogCreate
    ) -> NutritionLogPublic:
        log = NutritionLog(
            user_id=user_id,
            logged_at=payload.logged_at or date.today(),
            calories=payload.calories,
            protein_g=payload.protein_g,
            carbs_g=payload.carbs_g,
            fat_g=payload.fat_g,
            fiber_g=payload.fiber_g,
            water_ml=payload.water_ml,
            meals=payload.meals,
            notes=payload.notes,
        )
        saved = await self._log_repo.create(log)
        return NutritionLogPublic.model_validate(saved)

    async def _resolve_targets(
        self, user_id: UUID, payload: MealPlanGenerateRequest
    ) -> dict[str, float]:
        if all(
            v is not None
            for v in (
                payload.daily_calories,
                payload.protein_g,
                payload.carbs_g,
                payload.fat_g,
            )
        ):
            return {
                "calories": float(payload.daily_calories),
                "protein_g": float(payload.protein_g),
                "carbs_g": float(payload.carbs_g),
                "fat_g": float(payload.fat_g),
                "fiber_g": float(payload.fiber_g),
                "water_ml": float(payload.water_ml),
            }

        profile = await self._profile_repo.get_by_user_id(user_id)
        if profile is None:
            return {
                "calories": float(payload.daily_calories or 2000),
                "protein_g": float(payload.protein_g or 150),
                "carbs_g": float(payload.carbs_g or 200),
                "fat_g": float(payload.fat_g or 65),
                "fiber_g": float(payload.fiber_g),
                "water_ml": float(payload.water_ml),
            }

        metrics = compute_health_metrics(
            age=profile.age,
            gender=Gender(profile.gender),
            height_cm=profile.height_cm,
            weight_kg=profile.weight_kg,
            target_weight_kg=profile.target_weight_kg,
            fitness_goal=FitnessGoal(profile.fitness_goal),
            activity_level=ActivityLevel(profile.activity_level),
            experience_level=ExperienceLevel(profile.experience_level),
        )
        return {
            "calories": metrics.daily_calories,
            "protein_g": metrics.protein_g,
            "carbs_g": metrics.carbs_g,
            "fat_g": metrics.fat_g,
            "fiber_g": float(payload.fiber_g),
            "water_ml": metrics.water_ml,
        }

    def _build_daily_meals(self, foods: list, targets: dict[str, float]) -> list[dict]:
        slot_targets = {
            "breakfast": 0.25,
            "lunch": 0.30,
            "dinner": 0.35,
            "snack": 0.10,
        }
        daily_meals: list[dict] = []
        food_cycle = list(foods)

        for slot_idx, slot in enumerate(MEAL_SLOTS):
            slot_cal = targets["calories"] * slot_targets[slot]
            items = []
            remaining = slot_cal
            for i in range(2):
                food = food_cycle[(slot_idx * 2 + i) % len(food_cycle)]
                serving = min(remaining, max(food.calories, 50))
                ratio = serving / max(food.calories, 1)
                items.append(
                    {
                        "slug": food.slug,
                        "name": food.name,
                        "serving_g": round(food.serving_g * ratio, 1),
                        "calories": round(food.calories * ratio, 1),
                        "protein_g": round(food.protein_g * ratio, 1),
                        "carbs_g": round(food.carbs_g * ratio, 1),
                        "fat_g": round(food.fat_g * ratio, 1),
                    }
                )
                remaining -= serving
            daily_meals.append(
                {
                    "slot": slot,
                    "target_calories": round(slot_cal, 1),
                    "items": items,
                }
            )
        return daily_meals
