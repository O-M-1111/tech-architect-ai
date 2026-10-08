"""
In-process token-bucket rate limiter.

Not distributed. Each Uvicorn worker has its own bucket map. For multi-worker
deployments use a reverse-proxy limiter or Redis. Documented in docs.
"""
import logging
import time
from dataclasses import dataclass, field
from threading import Lock

from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import JSONResponse

from app.core.config import get_settings

logger = logging.getLogger(__name__)


@dataclass
class Bucket:
    capacity: int
    refill_per_second: float
    tokens: float
    last_refill: float = field(default_factory=time.monotonic)


class TokenBucketStore:
    def __init__(self) -> None:
        self._buckets: dict[tuple[str, str], Bucket] = {}
        self._lock = Lock()

    def take(self, ip: str, group: str, capacity: int, refill_per_second: float) -> tuple[bool, float]:
        now = time.monotonic()
        key = (ip, group)
        with self._lock:
            bucket = self._buckets.get(key)
            if bucket is None or bucket.capacity != capacity or abs(bucket.refill_per_second - refill_per_second) > 1e-9:
                bucket = Bucket(capacity=capacity, refill_per_second=refill_per_second, tokens=float(capacity))
                self._buckets[key] = bucket
            elapsed = now - bucket.last_refill
            bucket.tokens = min(bucket.capacity, bucket.tokens + elapsed * bucket.refill_per_second)
            bucket.last_refill = now
            if bucket.tokens >= 1.0:
                bucket.tokens -= 1.0
                return True, 0.0
            deficit = 1.0 - bucket.tokens
            retry_after = deficit / bucket.refill_per_second if bucket.refill_per_second > 0 else 60.0
            return False, retry_after


_store = TokenBucketStore()


def _client_ip(request: Request) -> str:
    if request.client and request.client.host:
        return request.client.host
    return "unknown"


def _classify(path: str) -> str:
    p = path or ""
    if p.startswith("/api/auth/"):
        return "auth"
    if any(p.startswith(pre) for pre in (
        "/api/optimization/", "/api/setup/", "/api/assistant/",
        "/api/upgrade/", "/api/performance/", "/api/compatibility/", "/api/compare/",
    )):
        return "heavy"
    return "default"


def _limits_for(group: str) -> tuple[int, float]:
    s = get_settings()
    if group == "auth":
        per_min = s.rate_limit_auth_per_minute
    elif group == "heavy":
        per_min = s.rate_limit_heavy_per_minute
    else:
        per_min = s.rate_limit_default_per_minute
    per_min = max(1, per_min)
    return s.rate_limit_burst, per_min / 60.0


class RateLimitMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        s = get_settings()
        if not s.rate_limit_enabled:
            return await call_next(request)

        path = request.url.path
        if path in {"/api/health"} or path.startswith("/api/docs") or path.startswith("/api/openapi.json"):
            return await call_next(request)

        group = _classify(path)
        capacity, refill = _limits_for(group)
        ip = _client_ip(request)
        allowed, retry_after = _store.take(ip, group, capacity, refill)

        if not allowed:
            payload = {
                "error": {
                    "code": "RATE_LIMITED",
                    "message": "Too many requests. Please slow down.",
                    "details": [{"group": group, "retry_after_seconds": round(retry_after, 2)}],
                },
                "meta": {"request_id": getattr(request.state, "request_id", None)},
            }
            response = JSONResponse(status_code=429, content=payload)
            response.headers["Retry-After"] = str(int(retry_after) + 1)
            return response

        return await call_next(request)
