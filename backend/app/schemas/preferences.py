from typing import Any

from pydantic import BaseModel, Field


class PreferenceUpsert(BaseModel):
    prefs: dict[str, Any] = Field(default_factory=dict)


class PreferenceOut(BaseModel):
    category: str
    prefs: dict[str, Any]


class PreferenceListResponse(BaseModel):
    items: list[PreferenceOut]
