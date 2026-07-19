"""In-memory / Valkey-backed rate limiting helpers."""

from __future__ import annotations

import time
from collections import defaultdict, deque
from threading import Lock
from typing import Any

from app.core.config import get_settings

_memory_buckets: dict[str, deque[float]] = defaultdict(deque)
_memory_lock = Lock()
_valkey_client: Any | None = None


class RateLimitExceeded(Exception):
    def __init__(self, retry_after: int) -> None:
        self.retry_after = retry_after
        super().__init__(f"Rate limit exceeded. Retry after {retry_after}s")


def _get_valkey_client() -> Any | None:
    global _valkey_client
    if _valkey_client is not None:
        return _valkey_client
    try:
        import redis

        client = redis.from_url(get_settings().valkey_url, decode_responses=True)
        client.ping()
        _valkey_client = client
        return client
    except Exception:
        return None


def check_rate_limit(
    key: str,
    *,
    limit: int = 120,
    window_seconds: int = 60,
) -> None:
    """Raise RateLimitExceeded if the key exceeds limit within the window."""
    client = _get_valkey_client()
    if client is not None:
        bucket_key = f"ratelimit:{key}"
        current = client.incr(bucket_key)
        if current == 1:
            client.expire(bucket_key, window_seconds)
        if current > limit:
            ttl = int(client.ttl(bucket_key) or window_seconds)
            raise RateLimitExceeded(max(ttl, 1))
        return

    now = time.time()
    cutoff = now - window_seconds
    with _memory_lock:
        bucket = _memory_buckets[key]
        while bucket and bucket[0] < cutoff:
            bucket.popleft()
        if len(bucket) >= limit:
            retry_after = int(window_seconds - (now - bucket[0])) + 1
            raise RateLimitExceeded(max(retry_after, 1))
        bucket.append(now)


def reset_rate_limit_state() -> None:
    """Test helper to clear in-memory buckets."""
    with _memory_lock:
        _memory_buckets.clear()
