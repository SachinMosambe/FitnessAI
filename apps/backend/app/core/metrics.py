"""Prometheus-style request metrics."""

from __future__ import annotations

from threading import Lock

_lock = Lock()
_request_total = 0
_request_by_path: dict[str, int] = {}
_request_by_status: dict[str, int] = {}


def increment_request(path: str, status_code: int) -> None:
    global _request_total
    with _lock:
        _request_total += 1
        _request_by_path[path] = _request_by_path.get(path, 0) + 1
        key = str(status_code)
        _request_by_status[key] = _request_by_status.get(key, 0) + 1


def render_metrics() -> str:
    with _lock:
        lines = [
            "# HELP vitalos_http_requests_total Total HTTP requests",
            "# TYPE vitalos_http_requests_total counter",
            f"vitalos_http_requests_total {_request_total}",
            "# HELP vitalos_http_requests_by_path Total HTTP requests by path",
            "# TYPE vitalos_http_requests_by_path counter",
        ]
        for path, count in sorted(_request_by_path.items()):
            safe_path = path.replace('"', '\\"')
            lines.append(f'vitalos_http_requests_by_path{{path="{safe_path}"}} {count}')
        lines.append("# HELP vitalos_http_requests_by_status Total HTTP requests by status")
        lines.append("# TYPE vitalos_http_requests_by_status counter")
        for status, count in sorted(_request_by_status.items()):
            lines.append(
                f'vitalos_http_requests_by_status{{status="{status}"}} {count}'
            )
        return "\n".join(lines) + "\n"


def reset_metrics() -> None:
    global _request_total
    with _lock:
        _request_total = 0
        _request_by_path.clear()
        _request_by_status.clear()
