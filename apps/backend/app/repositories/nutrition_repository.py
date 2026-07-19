"""Nutrition repository."""

from __future__ import annotations

from uuid import UUID

from sqlalchemy import func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.nutrition import FoodItem, GroceryList, MealPlan, NutritionLog


class FoodItemRepository:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def search(
        self,
        *,
        q: str | None = None,
        limit: int = 20,
        offset: int = 0,
    ) -> tuple[list[FoodItem], int]:
        stmt = select(FoodItem)
        count_stmt = select(func.count()).select_from(FoodItem)

        if q:
            pattern = f"%{q.lower()}%"
            filt = or_(
                func.lower(FoodItem.name).like(pattern),
                func.lower(FoodItem.slug).like(pattern),
                func.lower(FoodItem.brand).like(pattern),
            )
            stmt = stmt.where(filt)
            count_stmt = count_stmt.where(filt)

        stmt = stmt.order_by(FoodItem.name).limit(limit).offset(offset)
        result = await self._session.execute(stmt)
        total = (await self._session.execute(count_stmt)).scalar_one()
        return list(result.scalars().all()), int(total)

    async def get_by_slug(self, slug: str) -> FoodItem | None:
        result = await self._session.execute(
            select(FoodItem).where(FoodItem.slug == slug)
        )
        return result.scalar_one_or_none()

    async def upsert_by_slug(self, item: FoodItem) -> FoodItem:
        existing = await self.get_by_slug(item.slug)
        if existing is None:
            self._session.add(item)
            await self._session.flush()
            await self._session.refresh(item)
            return item
        for field in (
            "name",
            "brand",
            "serving_g",
            "calories",
            "protein_g",
            "carbs_g",
            "fat_g",
            "fiber_g",
            "source",
            "metadata_",
        ):
            setattr(existing, field, getattr(item, field))
        await self._session.flush()
        await self._session.refresh(existing)
        return existing

    async def list_all(self, *, limit: int = 200) -> list[FoodItem]:
        result = await self._session.execute(
            select(FoodItem).order_by(FoodItem.name).limit(limit)
        )
        return list(result.scalars().all())


class MealPlanRepository:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def create(self, plan: MealPlan) -> MealPlan:
        self._session.add(plan)
        await self._session.flush()
        await self._session.refresh(plan)
        return plan

    async def get_by_id(self, plan_id: UUID) -> MealPlan | None:
        result = await self._session.execute(
            select(MealPlan).where(MealPlan.id == plan_id)
        )
        return result.scalar_one_or_none()

    async def list_by_user(self, user_id: UUID) -> list[MealPlan]:
        result = await self._session.execute(
            select(MealPlan)
            .where(MealPlan.user_id == user_id)
            .order_by(MealPlan.created_at.desc())
        )
        return list(result.scalars().all())


class GroceryListRepository:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def create(self, grocery: GroceryList) -> GroceryList:
        self._session.add(grocery)
        await self._session.flush()
        await self._session.refresh(grocery)
        return grocery

    async def get_by_id(self, grocery_id: UUID) -> GroceryList | None:
        result = await self._session.execute(
            select(GroceryList).where(GroceryList.id == grocery_id)
        )
        return result.scalar_one_or_none()


class NutritionLogRepository:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def create(self, log: NutritionLog) -> NutritionLog:
        self._session.add(log)
        await self._session.flush()
        await self._session.refresh(log)
        return log

    async def list_by_user(
        self, user_id: UUID, *, limit: int = 100
    ) -> list[NutritionLog]:
        result = await self._session.execute(
            select(NutritionLog)
            .where(NutritionLog.user_id == user_id)
            .order_by(NutritionLog.logged_at.desc())
            .limit(limit)
        )
        return list(result.scalars().all())
