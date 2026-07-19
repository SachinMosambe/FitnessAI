"""Celery application for background jobs."""

from __future__ import annotations

from celery import Celery

from app.core.config import get_settings

settings = get_settings()

celery_app = Celery(
    "vitalos",
    broker=settings.celery_broker_url,
    backend=settings.celery_result_backend,
)

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
)


@celery_app.task(name="vitalos.ping")
def ping() -> str:
    return "pong"


@celery_app.task(name="vitalos.analyze_pose")
def analyze_pose_task(payload: dict) -> dict:
    from app.services.vision import analyze_pose_stub, count_reps

    landmarks = payload.get("landmarks", [])
    angles = payload.get("angles_sequence", [])
    result = {"pose": analyze_pose_stub(landmarks)}
    if angles:
        result["reps"] = count_reps(angles)
    return result
