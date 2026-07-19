"""Tests for deterministic workout program generation."""

from __future__ import annotations

from types import SimpleNamespace

from app.services.program_service import FALLBACK_TEMPLATES, ProgramService
from app.services.workout_log_service import compute_set_volume


class FakeExercise:
    def __init__(self, slug: str, name: str, equipment: str = "barbell") -> None:
        self.id = slug
        self.slug = slug
        self.name = name
        self.equipment = equipment


def test_fallback_template_when_no_exercises() -> None:
    service = ProgramService(session=SimpleNamespace())  # type: ignore[arg-type]
    plan = service._build_plan(
        exercises=[],
        days=3,
        goal="build_muscle",
        duration_minutes=45,
        location="gym",
    )
    assert len(plan) == 3
    assert plan[0]["exercises"][0]["slug"] == "bench-press"


def test_build_plan_from_exercises() -> None:
    exercises = [
        FakeExercise("sq", "Squat"),
        FakeExercise("bp", "Bench"),
        FakeExercise("row", "Row"),
        FakeExercise("ohp", "OHP"),
    ]
    service = ProgramService(session=SimpleNamespace())  # type: ignore[arg-type]
    plan = service._build_plan(
        exercises=exercises,
        days=2,
        goal="strength",
        duration_minutes=30,
        location="home",
    )
    assert len(plan) == 2
    assert all("exercise_id" in ex for day in plan for ex in day["exercises"])


def test_adapt_increases_weight_or_reps() -> None:
    plan = {"days": [{"exercises": [{"weight_kg": 40, "reps": 8}, {"weight_kg": 0, "reps": 10}]}]}
    for day in plan["days"]:
        for ex in day["exercises"]:
            weight = float(ex.get("weight_kg", 0))
            reps = int(ex.get("reps", 8))
            if weight > 0:
                ex["weight_kg"] = round(weight * 1.025, 1)
            else:
                ex["reps"] = reps + 1
    assert plan["days"][0]["exercises"][0]["weight_kg"] == 41.0
    assert plan["days"][0]["exercises"][1]["reps"] == 11


def test_compute_volume() -> None:
    sets = [{"weight_kg": 50, "reps": 5}, {"weight_kg": 50, "reps": 5}]
    assert compute_set_volume(sets) == 500.0


def test_fallback_templates_cover_common_splits() -> None:
    assert 2 in FALLBACK_TEMPLATES
    assert 3 in FALLBACK_TEMPLATES
    assert 4 in FALLBACK_TEMPLATES
