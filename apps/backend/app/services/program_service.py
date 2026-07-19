"""Workout program generation and adaptation."""

from __future__ import annotations

from copy import deepcopy
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import ForbiddenError, NotFoundError
from app.models.exercise import WorkoutProgram
from app.repositories.exercise_repository import ExerciseRepository, WorkoutProgramRepository
from app.schemas.exercise import ProgramGenerateRequest, WorkoutProgramPublic

FALLBACK_TEMPLATES: dict[int, list[dict]] = {
    2: [
        {
            "day": 1,
            "name": "Full Body A",
            "exercises": [
                {"slug": "barbell-squat", "sets": 3, "reps": 8, "weight_kg": 40},
                {"slug": "bench-press", "sets": 3, "reps": 8, "weight_kg": 30},
                {"slug": "barbell-row", "sets": 3, "reps": 10, "weight_kg": 25},
            ],
        },
        {
            "day": 2,
            "name": "Full Body B",
            "exercises": [
                {"slug": "deadlift", "sets": 3, "reps": 6, "weight_kg": 50},
                {"slug": "overhead-press", "sets": 3, "reps": 8, "weight_kg": 20},
                {"slug": "pull-up", "sets": 3, "reps": 8, "weight_kg": 0},
            ],
        },
    ],
    3: [
        {
            "day": 1,
            "name": "Push",
            "exercises": [
                {"slug": "bench-press", "sets": 4, "reps": 8, "weight_kg": 30},
                {"slug": "overhead-press", "sets": 3, "reps": 10, "weight_kg": 20},
                {"slug": "triceps-pushdown", "sets": 3, "reps": 12, "weight_kg": 15},
            ],
        },
        {
            "day": 2,
            "name": "Pull",
            "exercises": [
                {"slug": "barbell-row", "sets": 4, "reps": 8, "weight_kg": 25},
                {"slug": "pull-up", "sets": 3, "reps": 8, "weight_kg": 0},
                {"slug": "barbell-curl", "sets": 3, "reps": 12, "weight_kg": 12},
            ],
        },
        {
            "day": 3,
            "name": "Legs",
            "exercises": [
                {"slug": "barbell-squat", "sets": 4, "reps": 8, "weight_kg": 40},
                {"slug": "romanian-deadlift", "sets": 3, "reps": 10, "weight_kg": 35},
                {"slug": "calf-raise", "sets": 3, "reps": 15, "weight_kg": 20},
            ],
        },
    ],
    4: [
        {
            "day": 1,
            "name": "Upper A",
            "exercises": [
                {"slug": "bench-press", "sets": 4, "reps": 6, "weight_kg": 32},
                {"slug": "barbell-row", "sets": 4, "reps": 8, "weight_kg": 28},
            ],
        },
        {
            "day": 2,
            "name": "Lower A",
            "exercises": [
                {"slug": "barbell-squat", "sets": 4, "reps": 6, "weight_kg": 45},
                {"slug": "romanian-deadlift", "sets": 3, "reps": 8, "weight_kg": 38},
            ],
        },
        {
            "day": 3,
            "name": "Upper B",
            "exercises": [
                {"slug": "overhead-press", "sets": 4, "reps": 8, "weight_kg": 22},
                {"slug": "pull-up", "sets": 3, "reps": 8, "weight_kg": 0},
            ],
        },
        {
            "day": 4,
            "name": "Lower B",
            "exercises": [
                {"slug": "deadlift", "sets": 3, "reps": 5, "weight_kg": 55},
                {"slug": "lunges", "sets": 3, "reps": 10, "weight_kg": 16},
            ],
        },
    ],
}

GOAL_REP_RANGES: dict[str, tuple[int, int]] = {
    "strength": (4, 6),
    "build_muscle": (8, 12),
    "lose_fat": (10, 15),
    "endurance": (12, 20),
    "general_fitness": (8, 12),
    "recomposition": (8, 10),
}


class ProgramService:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session
        self._exercise_repo = ExerciseRepository(session)
        self._program_repo = WorkoutProgramRepository(session)

    async def generate(
        self, user_id: UUID, payload: ProgramGenerateRequest
    ) -> WorkoutProgramPublic:
        days = min(max(payload.days_per_week, 1), 7)
        exercises = await self._exercise_repo.list_by_equipment(payload.equipment)
        if not exercises:
            exercises = await self._exercise_repo.list_all()

        plan_days = self._build_plan(
            exercises=exercises,
            days=days,
            goal=payload.goal,
            duration_minutes=payload.duration_minutes,
            location=payload.location,
        )

        name = payload.name or f"{payload.goal.replace('_', ' ').title()} — {days}d/wk"
        program = WorkoutProgram(
            user_id=user_id,
            name=name,
            goal=payload.goal,
            location=payload.location,
            days_per_week=days,
            duration_minutes=payload.duration_minutes,
            plan={"days": plan_days, "equipment": payload.equipment},
            week_number=1,
        )
        saved = await self._program_repo.create(program)
        return WorkoutProgramPublic.model_validate(saved)

    async def list_programs(self, user_id: UUID) -> list[WorkoutProgramPublic]:
        programs = await self._program_repo.list_by_user(user_id)
        return [WorkoutProgramPublic.model_validate(p) for p in programs]

    async def adapt_weekly(self, program_id: UUID, user_id: UUID) -> WorkoutProgramPublic:
        program = await self._program_repo.get_by_id(program_id)
        if program is None:
            raise NotFoundError("Workout program not found")
        if program.user_id != user_id:
            raise ForbiddenError("Not allowed to adapt this program")

        plan = deepcopy(program.plan)
        days = plan.get("days", [])
        for day in days:
            for ex in day.get("exercises", []):
                weight = float(ex.get("weight_kg", 0))
                reps = int(ex.get("reps", 8))
                if weight > 0:
                    ex["weight_kg"] = round(weight * 1.025, 1)
                else:
                    ex["reps"] = reps + 1

        program.plan = plan
        program.week_number = (program.week_number or 1) + 1
        updated = await self._program_repo.update(program)
        return WorkoutProgramPublic.model_validate(updated)

    def _build_plan(
        self,
        *,
        exercises: list,
        days: int,
        goal: str,
        duration_minutes: int,
        location: str,
    ) -> list[dict]:
        if not exercises:
            template_key = days if days in FALLBACK_TEMPLATES else 3
            return deepcopy(FALLBACK_TEMPLATES.get(template_key, FALLBACK_TEMPLATES[3]))

        rep_low, rep_high = GOAL_REP_RANGES.get(goal, (8, 12))
        exercises_per_day = max(3, min(6, duration_minutes // 10))
        plan_days: list[dict] = []

        for day_idx in range(days):
            start = (day_idx * exercises_per_day) % len(exercises)
            selected = []
            for i in range(exercises_per_day):
                ex = exercises[(start + i) % len(exercises)]
                reps = rep_low + (i % (rep_high - rep_low + 1))
                selected.append(
                    {
                        "exercise_id": str(ex.id),
                        "slug": ex.slug,
                        "name": ex.name,
                        "sets": 3 if goal != "strength" else 4,
                        "reps": reps,
                        "weight_kg": self._default_weight(ex, goal),
                    }
                )
            plan_days.append(
                {
                    "day": day_idx + 1,
                    "name": f"Day {day_idx + 1} — {location.title()}",
                    "exercises": selected,
                }
            )
        return plan_days

    @staticmethod
    def _default_weight(exercise, goal: str) -> float:
        equipment = (exercise.equipment or "").lower()
        if equipment in ("body only", "bodyweight", "none"):
            return 0.0
        base = 20.0
        if "barbell" in equipment:
            base = 40.0
        elif "dumbbell" in equipment:
            base = 12.0
        if goal == "strength":
            return round(base * 1.2, 1)
        if goal == "endurance":
            return round(base * 0.7, 1)
        return round(base, 1)
