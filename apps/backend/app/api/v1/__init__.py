"""API v1 router aggregation."""

from fastapi import APIRouter

from app.api.v1 import auth, chat, exercises, health, mcp, nutrition, profile, progress, users, vision, workouts

api_router = APIRouter(prefix="/api/v1")
api_router.include_router(health.router)
api_router.include_router(auth.router)
api_router.include_router(users.router)
api_router.include_router(profile.router)
api_router.include_router(exercises.router)
api_router.include_router(workouts.router)
api_router.include_router(nutrition.router)
api_router.include_router(chat.router)
api_router.include_router(progress.router)
api_router.include_router(vision.router)
api_router.include_router(mcp.router)
