"""Tests for supervisor keyword routing."""

from __future__ import annotations

from app.agents.supervisor import route_by_keywords


def test_routes_workout_message() -> None:
    agents = route_by_keywords("I need a new gym workout program for squats")
    assert "workout" in agents


def test_routes_nutrition_message() -> None:
    agents = route_by_keywords("What should my daily protein and calorie targets be?")
    assert "nutrition" in agents


def test_routes_grocery_message() -> None:
    agents = route_by_keywords("Create my grocery shopping list for the week")
    assert "grocery" in agents


def test_default_analytics_when_no_match() -> None:
    agents = route_by_keywords("hello there")
    assert agents == ["analytics"]
