"""Ingest sample USDA-like and OFF-like nutrition foods (idempotent by slug)."""

from __future__ import annotations

import argparse
import asyncio
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.db.session import AsyncSessionLocal
from app.models.nutrition import FoodItem
from app.repositories.nutrition_repository import FoodItemRepository

SAMPLE_FOODS: list[dict] = [
    {
        "slug": "chicken-breast",
        "name": "Chicken Breast",
        "brand": "Generic",
        "serving_g": 100,
        "calories": 165,
        "protein_g": 31,
        "carbs_g": 0,
        "fat_g": 3.6,
        "fiber_g": 0,
        "source": "usda-like",
    },
    {
        "slug": "brown-rice",
        "name": "Brown Rice Cooked",
        "brand": "Generic",
        "serving_g": 100,
        "calories": 123,
        "protein_g": 2.7,
        "carbs_g": 25.6,
        "fat_g": 1,
        "fiber_g": 1.8,
        "source": "usda-like",
    },
    {
        "slug": "broccoli",
        "name": "Broccoli",
        "brand": "Generic",
        "serving_g": 100,
        "calories": 34,
        "protein_g": 2.8,
        "carbs_g": 7,
        "fat_g": 0.4,
        "fiber_g": 2.6,
        "source": "usda-like",
    },
    {
        "slug": "greek-yogurt",
        "name": "Greek Yogurt Plain",
        "brand": "Generic",
        "serving_g": 170,
        "calories": 100,
        "protein_g": 17,
        "carbs_g": 6,
        "fat_g": 0.7,
        "fiber_g": 0,
        "source": "usda-like",
    },
    {
        "slug": "oats",
        "name": "Rolled Oats",
        "brand": "Generic",
        "serving_g": 40,
        "calories": 150,
        "protein_g": 5,
        "carbs_g": 27,
        "fat_g": 3,
        "fiber_g": 4,
        "source": "usda-like",
    },
    {
        "slug": "salmon",
        "name": "Atlantic Salmon",
        "brand": "Generic",
        "serving_g": 100,
        "calories": 208,
        "protein_g": 20,
        "carbs_g": 0,
        "fat_g": 13,
        "fiber_g": 0,
        "source": "usda-like",
    },
    {
        "slug": "eggs",
        "name": "Whole Eggs",
        "brand": "Generic",
        "serving_g": 50,
        "calories": 72,
        "protein_g": 6.3,
        "carbs_g": 0.4,
        "fat_g": 4.8,
        "fiber_g": 0,
        "source": "usda-like",
    },
    {
        "slug": "tofu",
        "name": "Firm Tofu",
        "brand": "Generic",
        "serving_g": 100,
        "calories": 144,
        "protein_g": 17,
        "carbs_g": 3,
        "fat_g": 9,
        "fiber_g": 2,
        "source": "usda-like",
    },
    {
        "slug": "lentils",
        "name": "Lentils Cooked",
        "brand": "Generic",
        "serving_g": 100,
        "calories": 116,
        "protein_g": 9,
        "carbs_g": 20,
        "fat_g": 0.4,
        "fiber_g": 8,
        "source": "usda-like",
    },
    {
        "slug": "avocado",
        "name": "Avocado",
        "brand": "Generic",
        "serving_g": 100,
        "calories": 160,
        "protein_g": 2,
        "carbs_g": 9,
        "fat_g": 15,
        "fiber_g": 7,
        "source": "usda-like",
    },
    {
        "slug": "spinach",
        "name": "Spinach Raw",
        "brand": "Generic",
        "serving_g": 100,
        "calories": 23,
        "protein_g": 2.9,
        "carbs_g": 3.6,
        "fat_g": 0.4,
        "fiber_g": 2.2,
        "source": "usda-like",
    },
    {
        "slug": "almonds",
        "name": "Almonds",
        "brand": "Generic",
        "serving_g": 28,
        "calories": 164,
        "protein_g": 6,
        "carbs_g": 6,
        "fat_g": 14,
        "fiber_g": 3.5,
        "source": "usda-like",
    },
    {
        "slug": "protein-bar-choco",
        "name": "Chocolate Protein Bar",
        "brand": "OFF Brand",
        "serving_g": 60,
        "calories": 210,
        "protein_g": 20,
        "carbs_g": 22,
        "fat_g": 7,
        "fiber_g": 3,
        "source": "off-like",
        "metadata": {"barcode": "0001234567890"},
    },
    {
        "slug": "oat-milk",
        "name": "Oat Milk",
        "brand": "OFF Brand",
        "serving_g": 240,
        "calories": 120,
        "protein_g": 3,
        "carbs_g": 16,
        "fat_g": 5,
        "fiber_g": 2,
        "source": "off-like",
        "metadata": {"barcode": "0009876543210"},
    },
]


def normalize_food(raw: dict) -> FoodItem:
    return FoodItem(
        slug=raw["slug"],
        name=raw["name"],
        brand=raw.get("brand"),
        serving_g=float(raw.get("serving_g", 100)),
        calories=float(raw["calories"]),
        protein_g=float(raw.get("protein_g", 0)),
        carbs_g=float(raw.get("carbs_g", 0)),
        fat_g=float(raw.get("fat_g", 0)),
        fiber_g=float(raw.get("fiber_g", 0)),
        source=raw.get("source", "import"),
        metadata_=raw.get("metadata", {}),
    )


async def ingest(records: list[dict]) -> tuple[int, int]:
    created = 0
    updated = 0
    async with AsyncSessionLocal() as session:
        repo = FoodItemRepository(session)
        for raw in records:
            item = normalize_food(raw)
            existing = await repo.get_by_slug(item.slug)
            await repo.upsert_by_slug(item)
            if existing:
                updated += 1
            else:
                created += 1
        await session.commit()
    return created, updated


def load_records(path: Path | None) -> list[dict]:
    if path is None:
        return SAMPLE_FOODS
    data = json.loads(path.read_text(encoding="utf-8"))
    if isinstance(data, dict):
        return data.get("foods", data.get("items", []))
    return data


async def main() -> None:
    parser = argparse.ArgumentParser(description="Ingest nutrition foods (idempotent by slug)")
    parser.add_argument("--file", type=Path, help="Path to JSON food list")
    args = parser.parse_args()
    records = load_records(args.file)
    created, updated = await ingest(records)
    print(f"Ingested {len(records)} foods ({created} new, {updated} updated)")


if __name__ == "__main__":
    asyncio.run(main())
