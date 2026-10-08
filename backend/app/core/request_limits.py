"""Rejects requests whose declared Content-Length exceeds MAX_BODY_BYTES."""
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import JSONResponse

from app.core.config import get_settings


class RequestBodyLimitMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        s = get_settings()
        length = request.headers.get("content-length")
        if length and length.isdigit():
            if int(length) > s.max_body_bytes:
                return JSONResponse(
                    status_code=413,
                    content={
                        "error": {
                            "code": "PAYLOAD_TOO_LARGE",
                            "message": f"Request body exceeds {s.max_body_bytes} bytes.",
                            "details": [],
                        },
                        "meta": {"request_id": getattr(request.state, "request_id", None)},
                    },
                )
        return await call_next(request)
