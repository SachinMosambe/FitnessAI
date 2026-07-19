"""Computer vision helpers — optional MediaPipe/OpenCV with deterministic fallbacks."""

from __future__ import annotations

import math
from typing import Any

try:
    import cv2  # noqa: F401

    OPENCV_AVAILABLE = True
except ImportError:
    OPENCV_AVAILABLE = False

try:
    import mediapipe as mp  # noqa: F401

    MEDIAPIPE_AVAILABLE = True
except ImportError:
    MEDIAPIPE_AVAILABLE = False


def analyze_pose_stub(landmarks: list[dict[str, float]]) -> dict[str, Any]:
    """Analyze pose landmarks and return form feedback without external CV libs."""
    if len(landmarks) < 3:
        return {
            "status": "insufficient_landmarks",
            "feedback": ["Provide at least 3 landmark points"],
            "score": 0.0,
        }

    left_shoulder = _find(landmarks, "left_shoulder")
    right_shoulder = _find(landmarks, "right_shoulder")
    left_hip = _find(landmarks, "left_hip")
    right_hip = _find(landmarks, "right_hip")

    feedback: list[str] = []
    score = 80.0

    if left_shoulder and right_shoulder:
        shoulder_tilt = abs(left_shoulder["y"] - right_shoulder["y"])
        if shoulder_tilt > 0.05:
            feedback.append("Level your shoulders")
            score -= 10

    if left_hip and right_hip and left_shoulder and right_shoulder:
        torso_angle = _angle(
            (left_shoulder["x"], left_shoulder["y"]),
            (left_hip["x"], left_hip["y"]),
            (right_hip["x"], right_hip["y"]),
        )
        if torso_angle < 150:
            feedback.append("Maintain a neutral spine")
            score -= 15

    if not feedback:
        feedback.append("Good form detected")

    return {
        "status": "ok",
        "feedback": feedback,
        "score": max(0.0, min(100.0, score)),
        "opencv_available": OPENCV_AVAILABLE,
        "mediapipe_available": MEDIAPIPE_AVAILABLE,
    }


def count_reps(angles_sequence: list[float], *, down_threshold: float = 90.0, up_threshold: float = 160.0) -> dict[str, Any]:
    """Count reps from a joint angle sequence using peak/trough detection."""
    if len(angles_sequence) < 3:
        return {"reps": 0, "phases": [], "method": "angle_threshold"}

    reps = 0
    phase = "up"
    phases: list[str] = []

    for angle in angles_sequence:
        if phase == "up" and angle <= down_threshold:
            phase = "down"
            phases.append("eccentric")
        elif phase == "down" and angle >= up_threshold:
            phase = "up"
            phases.append("concentric")
            reps += 1

    return {
        "reps": reps,
        "phases": phases,
        "method": "angle_threshold",
        "down_threshold": down_threshold,
        "up_threshold": up_threshold,
    }


def analyze_video_metadata(metadata: dict[str, Any]) -> dict[str, Any]:
    """Stub analysis when only video metadata is provided."""
    duration = float(metadata.get("duration_seconds", 0))
    fps = float(metadata.get("fps", 30))
    frames = int(duration * fps)
    return {
        "status": "metadata_stub",
        "estimated_frames": frames,
        "opencv_available": OPENCV_AVAILABLE,
        "mediapipe_available": MEDIAPIPE_AVAILABLE,
        "note": "Upload landmark JSON for full pose analysis",
    }


def _find(landmarks: list[dict[str, float]], name: str) -> dict[str, float] | None:
    for lm in landmarks:
        if lm.get("name") == name:
            return lm
    return None


def _angle(a: tuple[float, float], b: tuple[float, float], c: tuple[float, float]) -> float:
    ba = (a[0] - b[0], a[1] - b[1])
    bc = (c[0] - b[0], c[1] - b[1])
    dot = ba[0] * bc[0] + ba[1] * bc[1]
    mag_ba = math.hypot(*ba)
    mag_bc = math.hypot(*bc)
    if mag_ba == 0 or mag_bc == 0:
        return 180.0
    cos_angle = max(-1.0, min(1.0, dot / (mag_ba * mag_bc)))
    return math.degrees(math.acos(cos_angle))
