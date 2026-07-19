"""Tests for vision rep counting."""

from __future__ import annotations

from app.services.vision import analyze_pose_stub, count_reps


def test_count_reps_from_squat_angles() -> None:
    angles = [170, 160, 140, 90, 85, 100, 150, 170, 160, 90, 80, 120, 170]
    result = count_reps(angles)
    assert result["reps"] >= 1


def test_count_reps_empty_sequence() -> None:
    assert count_reps([])["reps"] == 0


def test_analyze_pose_stub_feedback() -> None:
    landmarks = [
        {"name": "left_shoulder", "x": 0.3, "y": 0.2},
        {"name": "right_shoulder", "x": 0.7, "y": 0.2},
        {"name": "left_hip", "x": 0.35, "y": 0.6},
        {"name": "right_hip", "x": 0.65, "y": 0.6},
    ]
    result = analyze_pose_stub(landmarks)
    assert result["status"] == "ok"
    assert "score" in result
