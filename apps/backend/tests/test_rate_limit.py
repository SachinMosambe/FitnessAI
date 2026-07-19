"""Unit tests for rate limit helper."""

from __future__ import annotations

import pytest

from app.core.rate_limit import RateLimitExceeded, check_rate_limit, reset_rate_limit_state


@pytest.fixture(autouse=True)
def _reset_limiter() -> None:
    reset_rate_limit_state()


def test_allows_requests_under_limit() -> None:
    for _ in range(5):
        check_rate_limit("test-ip", limit=10, window_seconds=60)


def test_blocks_when_limit_exceeded() -> None:
    for _ in range(3):
        check_rate_limit("blocked-ip", limit=3, window_seconds=60)
    with pytest.raises(RateLimitExceeded) as exc:
        check_rate_limit("blocked-ip", limit=3, window_seconds=60)
    assert exc.value.retry_after >= 1
