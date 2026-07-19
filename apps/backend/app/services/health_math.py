"""Deterministic health & nutrition calculations (never LLM)."""

from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum


class Gender(StrEnum):
    MALE = "male"
    FEMALE = "female"
    OTHER = "other"
    PREFER_NOT_TO_SAY = "prefer_not_to_say"


class FitnessGoal(StrEnum):
    LOSE_FAT = "lose_fat"
    BUILD_MUSCLE = "build_muscle"
    STRENGTH = "strength"
    ENDURANCE = "endurance"
    GENERAL_FITNESS = "general_fitness"
    RECOMPOSITION = "recomposition"


class ActivityLevel(StrEnum):
    SEDENTARY = "sedentary"
    LIGHTLY_ACTIVE = "lightly_active"
    MODERATELY_ACTIVE = "moderately_active"
    VERY_ACTIVE = "very_active"
    EXTRA_ACTIVE = "extra_active"


class ExperienceLevel(StrEnum):
    BEGINNER = "beginner"
    INTERMEDIATE = "intermediate"
    ADVANCED = "advanced"


ACTIVITY_MULTIPLIERS: dict[ActivityLevel, float] = {
    ActivityLevel.SEDENTARY: 1.2,
    ActivityLevel.LIGHTLY_ACTIVE: 1.375,
    ActivityLevel.MODERATELY_ACTIVE: 1.55,
    ActivityLevel.VERY_ACTIVE: 1.725,
    ActivityLevel.EXTRA_ACTIVE: 1.9,
}

GOAL_CALORIE_ADJUSTMENTS: dict[FitnessGoal, float] = {
    FitnessGoal.LOSE_FAT: -0.20,
    FitnessGoal.BUILD_MUSCLE: 0.10,
    FitnessGoal.STRENGTH: 0.05,
    FitnessGoal.ENDURANCE: 0.0,
    FitnessGoal.GENERAL_FITNESS: 0.0,
    FitnessGoal.RECOMPOSITION: -0.05,
}


@dataclass(frozen=True)
class HealthMetrics:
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
    initial_level: ExperienceLevel


def calculate_bmi(weight_kg: float, height_cm: float) -> float:
    height_m = height_cm / 100.0
    if height_m <= 0:
        raise ValueError("height_cm must be positive")
    return round(weight_kg / (height_m**2), 2)


def estimate_body_fat(
    *,
    bmi: float,
    age: int,
    gender: Gender,
) -> float | None:
    """Deurenberg et al. approximation; None for unspecified gender."""
    if gender == Gender.MALE:
        sex = 1
    elif gender == Gender.FEMALE:
        sex = 0
    else:
        return None
    bf = (1.20 * bmi) + (0.23 * age) - (10.8 * sex) - 5.4
    return round(max(3.0, min(bf, 60.0)), 1)


def calculate_bmr(
    *,
    weight_kg: float,
    height_cm: float,
    age: int,
    gender: Gender,
) -> float:
    """Mifflin–St Jeor equation."""
    base = (10 * weight_kg) + (6.25 * height_cm) - (5 * age)
    if gender == Gender.MALE:
        return round(base + 5, 1)
    if gender == Gender.FEMALE:
        return round(base - 161, 1)
    return round(base - 78, 1)  # midpoint for other/unspecified


def calculate_tdee(bmr: float, activity: ActivityLevel) -> float:
    return round(bmr * ACTIVITY_MULTIPLIERS[activity], 1)


def calculate_daily_calories(tdee: float, goal: FitnessGoal) -> float:
    adj = GOAL_CALORIE_ADJUSTMENTS[goal]
    return round(max(1200.0, tdee * (1.0 + adj)), 0)


def calculate_macros(
    *,
    daily_calories: float,
    weight_kg: float,
    goal: FitnessGoal,
) -> tuple[float, float, float]:
    """Returns (protein_g, fat_g, carbs_g)."""
    if goal in {FitnessGoal.BUILD_MUSCLE, FitnessGoal.STRENGTH}:
        protein_per_kg = 2.0
    elif goal == FitnessGoal.LOSE_FAT:
        protein_per_kg = 2.2
    else:
        protein_per_kg = 1.6
    protein_g = round(weight_kg * protein_per_kg, 1)
    fat_g = round((daily_calories * 0.25) / 9.0, 1)
    remaining = daily_calories - (protein_g * 4.0) - (fat_g * 9.0)
    carbs_g = round(max(0.0, remaining) / 4.0, 1)
    return protein_g, fat_g, carbs_g


def calculate_water_ml(weight_kg: float, activity: ActivityLevel) -> float:
    base = weight_kg * 35.0
    bonus = {
        ActivityLevel.SEDENTARY: 0,
        ActivityLevel.LIGHTLY_ACTIVE: 250,
        ActivityLevel.MODERATELY_ACTIVE: 500,
        ActivityLevel.VERY_ACTIVE: 750,
        ActivityLevel.EXTRA_ACTIVE: 1000,
    }[activity]
    return round(base + bonus, 0)


def estimate_goal_timeline_weeks(
    *,
    weight_kg: float,
    target_weight_kg: float,
    goal: FitnessGoal,
) -> int | None:
    delta = abs(weight_kg - target_weight_kg)
    if delta < 0.5:
        return 0
    # Safe rate ~0.5% bodyweight / week for fat loss, ~0.25% for gain
    if goal == FitnessGoal.LOSE_FAT or target_weight_kg < weight_kg:
        weekly = max(0.25, weight_kg * 0.005)
    elif goal in {FitnessGoal.BUILD_MUSCLE, FitnessGoal.STRENGTH} or target_weight_kg > weight_kg:
        weekly = max(0.15, weight_kg * 0.0025)
    else:
        return None
    return max(1, int(round(delta / weekly)))


def compute_health_metrics(
    *,
    age: int,
    gender: Gender,
    height_cm: float,
    weight_kg: float,
    target_weight_kg: float,
    fitness_goal: FitnessGoal,
    activity_level: ActivityLevel,
    experience_level: ExperienceLevel,
) -> HealthMetrics:
    bmi = calculate_bmi(weight_kg, height_cm)
    bf = estimate_body_fat(bmi=bmi, age=age, gender=gender)
    bmr = calculate_bmr(
        weight_kg=weight_kg, height_cm=height_cm, age=age, gender=gender
    )
    tdee = calculate_tdee(bmr, activity_level)
    calories = calculate_daily_calories(tdee, fitness_goal)
    protein, fat, carbs = calculate_macros(
        daily_calories=calories, weight_kg=weight_kg, goal=fitness_goal
    )
    water = calculate_water_ml(weight_kg, activity_level)
    timeline = estimate_goal_timeline_weeks(
        weight_kg=weight_kg,
        target_weight_kg=target_weight_kg,
        goal=fitness_goal,
    )
    return HealthMetrics(
        bmi=bmi,
        estimated_body_fat_pct=bf,
        bmr=bmr,
        tdee=tdee,
        daily_calories=calories,
        protein_g=protein,
        fat_g=fat,
        carbs_g=carbs,
        water_ml=water,
        goal_timeline_weeks=timeline,
        initial_level=experience_level,
    )
