"""Database package — export Base only; models imported in Alembic env."""

from app.db.base import Base

__all__ = ["Base"]
