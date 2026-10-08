from typing import Any

from pydantic import BaseModel


class Envelope(BaseModel):
    data: Any
    meta: dict[str, Any] = {}


class ErrorDetail(BaseModel):
    code: str
    message: str
    details: list[dict[str, Any]] = []


class ErrorEnvelope(BaseModel):
    error: ErrorDetail
    meta: dict[str, Any] = {}
