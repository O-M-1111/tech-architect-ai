from decimal import Decimal
from typing import Any

from pydantic import BaseModel, Field


class UpgradeAnalysisRequest(BaseModel):
    component_ids: list[int] | None = Field(None, min_length=1, max_length=24)
    build_id: int | None = None
    resolution: str = "1440p"
    primary_usage: list[str] = Field(default_factory=list)
    upgrade_budget: Decimal | None = Field(None, ge=0)
    max_candidates_per_slot: int = Field(3, ge=1, le=10)
    include_slots: list[str] = Field(default_factory=lambda: ["cpu", "gpu", "ram", "storage"])


class CurrentBuildSummary(BaseModel):
    component_count: int
    total_price_inr: Decimal
    verdict: str
    severity: str
    summary: str


class UpgradeOption(BaseModel):
    slot: str
    current_component_id: int
    current_product_id: int
    current_brand: str
    current_model: str
    current_price_inr: Decimal
    candidate_component_id: int
    candidate_product_id: int
    candidate_brand: str
    candidate_model: str
    candidate_price_inr: Decimal
    extra_cost_inr: Decimal
    performance_gain: float
    bottleneck_before: str
    bottleneck_after: str
    bottleneck_severity_delta: str
    impact_per_rupee: float
    compatibility_status: str
    rationale: str


class UpgradeAnalysisResponse(BaseModel):
    current_build: CurrentBuildSummary
    upgrade_budget: Decimal | None
    options: list[UpgradeOption]
    meta: dict[str, Any] = Field(default_factory=dict)
