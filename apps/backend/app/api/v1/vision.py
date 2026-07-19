"""Vision API routes."""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field

from fastapi import APIRouter

from app.services.vision import analyze_pose_stub, analyze_video_metadata, count_reps

router = APIRouter(prefix="/vision", tags=["vision"])


class VisionAnalyzeRequest(BaseModel):
    landmarks: list[dict[str, float]] = Field(default_factory=list)
    angles_sequence: list[float] = Field(default_factory=list)
    video_metadata: dict[str, Any] | None = None


class VisionAnalyzeResponse(BaseModel):
    pose: dict[str, Any]
    reps: dict[str, Any] | None = None
    video: dict[str, Any] | None = None


@router.post("/analyze", response_model=VisionAnalyzeResponse)
async def analyze_vision(payload: VisionAnalyzeRequest) -> VisionAnalyzeResponse:
    pose = analyze_pose_stub(payload.landmarks)
    reps = count_reps(payload.angles_sequence) if payload.angles_sequence else None
    video = analyze_video_metadata(payload.video_metadata) if payload.video_metadata else None
    return VisionAnalyzeResponse(pose=pose, reps=reps, video=video)
