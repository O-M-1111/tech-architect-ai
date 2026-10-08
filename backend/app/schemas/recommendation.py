from decimal import Decimal
from typing import Any

from pydantic import BaseModel, Field


class RecommendationPreferences(BaseModel):
    budget_max: Decimal | None = Field(None, ge=0)
    budget_min: Decimal | None = Field(None, ge=0)
    primary_usage: list[str] = Field(default_factory=list)
    brand_preference: str | None = None
    min_specs: dict[str, Any] = Field(default_factory=dict)
    weight_overrides: dict[str, float] = Field(default_factory=dict)
    limit: int = Field(4, ge=1, le=20)


class ScoreContribution(BaseModel):
    key: str
    label: str
    weight: float
    raw: float
    weighted: float
    reason: str


class RecommendationResult(BaseModel):
    rank: int
    id: int
    brand: str
    model: str
    price_inr: Decimal
    score: float
    score_breakdown: list[ScoreContribution]
    why: str


class RecommendationResponse(BaseModel):
    category: str
    results: list[RecommendationResult]
    meta: dict[str, Any]
