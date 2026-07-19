"""Ingest exercises from JSON file or embedded sample (idempotent by slug)."""

from __future__ import annotations

import argparse
import asyncio
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.db.session import AsyncSessionLocal
from app.models.exercise import Exercise
from app.repositories.exercise_repository import ExerciseRepository

SAMPLE_EXERCISES: list[dict] = [
    {
        "slug": "barbell-squat",
        "name": "Barbell Squat",
        "force": "push",
        "level": "intermediate",
        "mechanic": "compound",
        "equipment": "barbell",
        "primaryMuscles": ["quadriceps"],
        "secondaryMuscles": ["glutes", "hamstrings"],
        "instructions": ["Stand with bar on upper back", "Squat to parallel", "Drive up"],
        "category": "strength",
        "source": "sample",
    },
    {
        "slug": "bench-press",
        "name": "Bench Press",
        "force": "push",
        "level": "intermediate",
        "mechanic": "compound",
        "equipment": "barbell",
        "primaryMuscles": ["chest"],
        "secondaryMuscles": ["triceps", "shoulders"],
        "instructions": ["Lie on bench", "Lower bar to chest", "Press up"],
        "category": "strength",
        "source": "sample",
    },
    {
        "slug": "deadlift",
        "name": "Deadlift",
        "force": "pull",
        "level": "intermediate",
        "mechanic": "compound",
        "equipment": "barbell",
        "primaryMuscles": ["lower back"],
        "secondaryMuscles": ["glutes", "hamstrings"],
        "instructions": ["Hinge at hips", "Grip bar", "Stand tall"],
        "category": "strength",
        "source": "sample",
    },
    {
        "slug": "overhead-press",
        "name": "Overhead Press",
        "force": "push",
        "level": "intermediate",
        "mechanic": "compound",
        "equipment": "barbell",
        "primaryMuscles": ["shoulders"],
        "secondaryMuscles": ["triceps"],
        "instructions": ["Press bar overhead", "Lock out arms"],
        "category": "strength",
        "source": "sample",
    },
    {
        "slug": "barbell-row",
        "name": "Barbell Row",
        "force": "pull",
        "level": "intermediate",
        "mechanic": "compound",
        "equipment": "barbell",
        "primaryMuscles": ["middle back"],
        "secondaryMuscles": ["biceps", "lats"],
        "instructions": ["Hinge forward", "Row bar to torso"],
        "category": "strength",
        "source": "sample",
    },
    {
        "slug": "pull-up",
        "name": "Pull Up",
        "force": "pull",
        "level": "intermediate",
        "mechanic": "compound",
        "equipment": "body only",
        "primaryMuscles": ["lats"],
        "secondaryMuscles": ["biceps"],
        "instructions": ["Hang from bar", "Pull chin over bar"],
        "category": "strength",
        "source": "sample",
    },
    {
        "slug": "triceps-pushdown",
        "name": "Triceps Pushdown",
        "force": "push",
        "level": "beginner",
        "mechanic": "isolation",
        "equipment": "cable",
        "primaryMuscles": ["triceps"],
        "secondaryMuscles": [],
        "instructions": ["Push cable down", "Extend elbows"],
        "category": "strength",
        "source": "sample",
    },
    {
        "slug": "barbell-curl",
        "name": "Barbell Curl",
        "force": "pull",
        "level": "beginner",
        "mechanic": "isolation",
        "equipment": "barbell",
        "primaryMuscles": ["biceps"],
        "secondaryMuscles": [],
        "instructions": ["Curl bar without swinging"],
        "category": "strength",
        "source": "sample",
    },
    {
        "slug": "romanian-deadlift",
        "name": "Romanian Deadlift",
        "force": "pull",
        "level": "intermediate",
        "mechanic": "compound",
        "equipment": "barbell",
        "primaryMuscles": ["hamstrings"],
        "secondaryMuscles": ["glutes"],
        "instructions": ["Hinge with soft knees", "Feel hamstring stretch"],
        "category": "strength",
        "source": "sample",
    },
    {
        "slug": "calf-raise",
        "name": "Calf Raise",
        "force": "push",
        "level": "beginner",
        "mechanic": "isolation",
        "equipment": "machine",
        "primaryMuscles": ["calves"],
        "secondaryMuscles": [],
        "instructions": ["Raise heels", "Lower under control"],
        "category": "strength",
        "source": "sample",
    },
    {
        "slug": "lunges",
        "name": "Lunges",
        "force": "push",
        "level": "beginner",
        "mechanic": "compound",
        "equipment": "dumbbell",
        "primaryMuscles": ["quadriceps"],
        "secondaryMuscles": ["glutes"],
        "instructions": ["Step forward", "Lower back knee"],
        "category": "strength",
        "source": "sample",
    },
    {
        "slug": "plank",
        "name": "Plank",
        "force": "static",
        "level": "beginner",
        "mechanic": "isolation",
        "equipment": "body only",
        "primaryMuscles": ["abdominals"],
        "secondaryMuscles": ["shoulders"],
        "instructions": ["Hold rigid body line"],
        "category": "strength",
        "source": "sample",
    },
    {
        "slug": "lat-pulldown",
        "name": "Lat Pulldown",
        "force": "pull",
        "level": "beginner",
        "mechanic": "compound",
        "equipment": "cable",
        "primaryMuscles": ["lats"],
        "secondaryMuscles": ["biceps"],
        "instructions": ["Pull bar to upper chest"],
        "category": "strength",
        "source": "sample",
    },
    {
        "slug": "leg-press",
        "name": "Leg Press",
        "force": "push",
        "level": "beginner",
        "mechanic": "compound",
        "equipment": "machine",
        "primaryMuscles": ["quadriceps"],
        "secondaryMuscles": ["glutes"],
        "instructions": ["Press platform away", "Control descent"],
        "category": "strength",
        "source": "sample",
    },
    {
        "slug": "dumbbell-shoulder-press",
        "name": "Dumbbell Shoulder Press",
        "force": "push",
        "level": "beginner",
        "mechanic": "compound",
        "equipment": "dumbbell",
        "primaryMuscles": ["shoulders"],
        "secondaryMuscles": ["triceps"],
        "instructions": ["Press dumbbells overhead"],
        "category": "strength",
        "source": "sample",
    },
]


def normalize_record(raw: dict) -> Exercise:
    slug = raw.get("slug") or raw.get("id") or raw["name"].lower().replace(" ", "-")
    return Exercise(
        slug=slug,
        name=raw["name"],
        force=raw.get("force"),
        level=raw.get("level"),
        mechanic=raw.get("mechanic"),
        equipment=raw.get("equipment"),
        primary_muscles=raw.get("primaryMuscles") or raw.get("primary_muscles") or [],
        secondary_muscles=raw.get("secondaryMuscles") or raw.get("secondary_muscles") or [],
        instructions=raw.get("instructions") or [],
        category=raw.get("category"),
        source=raw.get("source", "import"),
    )


async def ingest(records: list[dict]) -> tuple[int, int]:
    created = 0
    updated = 0
    async with AsyncSessionLocal() as session:
        repo = ExerciseRepository(session)
        for raw in records:
            exercise = normalize_record(raw)
            existing = await repo.get_by_slug(exercise.slug)
            await repo.upsert_by_slug(exercise)
            if existing:
                updated += 1
            else:
                created += 1
        await session.commit()
    return created, updated


def load_records(path: Path | None) -> list[dict]:
    if path is None:
        return SAMPLE_EXERCISES
    data = json.loads(path.read_text(encoding="utf-8"))
    if isinstance(data, dict):
        return data.get("exercises", data.get("items", []))
    return data


async def main() -> None:
    parser = argparse.ArgumentParser(description="Ingest exercises (idempotent by slug)")
    parser.add_argument("--file", type=Path, help="Path to JSON file (free-exercise-db shape)")
    args = parser.parse_args()
    records = load_records(args.file)
    created, updated = await ingest(records)
    print(f"Ingested {len(records)} records ({created} new, {updated} updated)")


if __name__ == "__main__":
    asyncio.run(main())
