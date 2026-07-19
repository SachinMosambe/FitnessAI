"""Workout program and log routes."""

from __future__ import annotations

from uuid import UUID

from fastapi import APIRouter

from app.core.deps import CurrentUser, DbSession
from app.schemas.exercise import (
    ProgramGenerateRequest,
    WorkoutLogCreate,
    WorkoutLogPublic,
    WorkoutProgramPublic,
)
from app.services.program_service import ProgramService
from app.services.workout_log_service import WorkoutLogService

router = APIRouter(prefix="/workouts", tags=["workouts"])


@router.post("/programs/generate", response_model=WorkoutProgramPublic, status_code=201)
async def generate_program(
    payload: ProgramGenerateRequest, user: CurrentUser, db: DbSession
) -> WorkoutProgramPublic:
    return await ProgramService(db).generate(user.id, payload)


@router.get("/programs", response_model=list[WorkoutProgramPublic])
async def list_programs(user: CurrentUser, db: DbSession) -> list[WorkoutProgramPublic]:
    return await ProgramService(db).list_programs(user.id)


@router.post("/logs", response_model=WorkoutLogPublic, status_code=201)
async def log_workout(
    payload: WorkoutLogCreate, user: CurrentUser, db: DbSession
) -> WorkoutLogPublic:
    return await WorkoutLogService(db).log(user.id, payload)


@router.post("/programs/{program_id}/adapt", response_model=WorkoutProgramPublic)
async def adapt_program(
    program_id: UUID, user: CurrentUser, db: DbSession
) -> WorkoutProgramPublic:
    return await ProgramService(db).adapt_weekly(program_id, user.id)
