"""Health math unit tests."""

from app.services.health_math import (
    ActivityLevel,
    ExperienceLevel,
    FitnessGoal,
    Gender,
    calculate_bmi,
    calculate_bmr,
    calculate_daily_calories,
    calculate_macros,
    calculate_tdee,
    calculate_water_ml,
    compute_health_metrics,
)


def test_bmi() -> None:
    assert calculate_bmi(80, 180) == 24.69


def test_bmr_male() -> None:
    bmr = calculate_bmr(weight_kg=80, height_cm=180, age=30, gender=Gender.MALE)
    assert 1700 < bmr < 1850


def test_tdee_and_calories() -> None:
    tdee = calculate_tdee(1800, ActivityLevel.MODERATELY_ACTIVE)
    assert tdee == 2790.0
    calories = calculate_daily_calories(tdee, FitnessGoal.LOSE_FAT)
    assert calories < tdee


def test_macros_sum_roughly_to_calories() -> None:
    protein, fat, carbs = calculate_macros(
        daily_calories=2200, weight_kg=80, goal=FitnessGoal.BUILD_MUSCLE
    )
    total = protein * 4 + fat * 9 + carbs * 4
    assert abs(total - 2200) < 15


def test_water() -> None:
    assert calculate_water_ml(80, ActivityLevel.SEDENTARY) == 2800


def test_full_metrics() -> None:
    m = compute_health_metrics(
        age=28,
        gender=Gender.FEMALE,
        height_cm=165,
        weight_kg=65,
        target_weight_kg=60,
        fitness_goal=FitnessGoal.LOSE_FAT,
        activity_level=ActivityLevel.LIGHTLY_ACTIVE,
        experience_level=ExperienceLevel.BEGINNER,
    )
    assert m.bmi > 0
    assert m.daily_calories > 0
    assert m.goal_timeline_weeks is not None
    assert m.initial_level == ExperienceLevel.BEGINNER
