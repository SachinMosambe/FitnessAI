"""Nutrition ORM models."""

from __future__ import annotations

from datetime import date
from uuid import UUID, uuid4

from sqlalchemy import Date, Float, ForeignKey, Integer, String, Text
from sqlalchemy.dialects.postgresql import JSONB, UUID as PGUUID
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base, TimestampMixin


class FoodItem(Base, TimestampMixin):
    __tablename__ = "food_items"

    id: Mapped[UUID] = mapped_column(
        PGUUID(as_uuid=True), primary_key=True, default=uuid4
    )
    slug: Mapped[str] = mapped_column(String(128), unique=True, nullable=False, index=True)
    name: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    brand: Mapped[str | None] = mapped_column(String(255), nullable=True)
    serving_g: Mapped[float] = mapped_column(Float, nullable=False, server_default="100")
    calories: Mapped[float] = mapped_column(Float, nullable=False)
    protein_g: Mapped[float] = mapped_column(Float, nullable=False, server_default="0")
    carbs_g: Mapped[float] = mapped_column(Float, nullable=False, server_default="0")
    fat_g: Mapped[float] = mapped_column(Float, nullable=False, server_default="0")
    fiber_g: Mapped[float] = mapped_column(Float, nullable=False, server_default="0")
    source: Mapped[str | None] = mapped_column(String(64), nullable=True)
    metadata_: Mapped[dict] = mapped_column(
        "metadata", JSONB, nullable=False, server_default="{}"
    )


class MealPlan(Base, TimestampMixin):
    __tablename__ = "meal_plans"

    id: Mapped[UUID] = mapped_column(
        PGUUID(as_uuid=True), primary_key=True, default=uuid4
    )
    user_id: Mapped[UUID] = mapped_column(
        PGUUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    target_calories: Mapped[float] = mapped_column(Float, nullable=False)
    target_protein_g: Mapped[float] = mapped_column(Float, nullable=False)
    target_carbs_g: Mapped[float] = mapped_column(Float, nullable=False)
    target_fat_g: Mapped[float] = mapped_column(Float, nullable=False)
    target_fiber_g: Mapped[float] = mapped_column(Float, nullable=False, server_default="25")
    target_water_ml: Mapped[float] = mapped_column(Float, nullable=False, server_default="2500")
    plan: Mapped[dict] = mapped_column(JSONB, nullable=False, server_default="{}")
    start_date: Mapped[date] = mapped_column(Date, nullable=False)


class GroceryList(Base, TimestampMixin):
    __tablename__ = "grocery_lists"

    id: Mapped[UUID] = mapped_column(
        PGUUID(as_uuid=True), primary_key=True, default=uuid4
    )
    user_id: Mapped[UUID] = mapped_column(
        PGUUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    meal_plan_id: Mapped[UUID | None] = mapped_column(
        PGUUID(as_uuid=True),
        ForeignKey("meal_plans.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    items: Mapped[list] = mapped_column(JSONB, nullable=False, server_default="[]")
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)


class NutritionLog(Base, TimestampMixin):
    __tablename__ = "nutrition_logs"

    id: Mapped[UUID] = mapped_column(
        PGUUID(as_uuid=True), primary_key=True, default=uuid4
    )
    user_id: Mapped[UUID] = mapped_column(
        PGUUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    logged_at: Mapped[date] = mapped_column(Date, nullable=False, index=True)
    calories: Mapped[float] = mapped_column(Float, nullable=False, server_default="0")
    protein_g: Mapped[float] = mapped_column(Float, nullable=False, server_default="0")
    carbs_g: Mapped[float] = mapped_column(Float, nullable=False, server_default="0")
    fat_g: Mapped[float] = mapped_column(Float, nullable=False, server_default="0")
    fiber_g: Mapped[float] = mapped_column(Float, nullable=False, server_default="0")
    water_ml: Mapped[float] = mapped_column(Float, nullable=False, server_default="0")
    meals: Mapped[list] = mapped_column(JSONB, nullable=False, server_default="[]")
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)
