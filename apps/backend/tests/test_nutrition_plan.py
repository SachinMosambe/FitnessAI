"""Tests for nutrition meal plan generation."""

from __future__ import annotations

from types import SimpleNamespace

from app.services.nutrition_service import NutritionService


class FakeFood:
    def __init__(self, slug: str, name: str, calories: float) -> None:
        self.slug = slug
        self.name = name
        self.calories = calories
        self.serving_g = 100
        self.protein_g = 10
        self.carbs_g = 10
        self.fat_g = 3


def test_build_daily_meals_respects_targets() -> None:
    service = NutritionService(session=SimpleNamespace())  # type: ignore[arg-type]
    foods = [
        FakeFood("a", "Food A", 200),
        FakeFood("b", "Food B", 150),
        FakeFood("c", "Food C", 120),
        FakeFood("d", "Food D", 100),
    ]
    targets = {
        "calories": 2000,
        "protein_g": 150,
        "carbs_g": 200,
        "fat_g": 65,
        "fiber_g": 25,
        "water_ml": 2500,
    }
    meals = service._build_daily_meals(foods, targets)
    assert len(meals) == 4
    total_target = sum(m["target_calories"] for m in meals)
    assert abs(total_target - 2000) < 1
    assert all(m["items"] for m in meals)
