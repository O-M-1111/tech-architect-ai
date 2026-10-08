from decimal import Decimal

from pydantic import BaseModel, Field


class OptimizationRequest(BaseModel):
    budget: Decimal = Field(..., gt=0)
    primary_usage: list[str] = Field(default_factory=list)
    resolution: str = "1440p"
    ram_gb: int = Field(16, ge=8, le=128)
    storage_gb: int = Field(500, ge=250, le=8000)
    upgrade_priority: str = "High"
    brand_preferences: dict[str, str] = Field(default_factory=dict)
    modes: list[str] = Field(
        default_factory=lambda: ["balanced", "value", "performance", "min_cost"]
    )


class BuildComponentOut(BaseModel):
    component_type: str
    pc_component_id: int
    product_id: int
    brand: str
    model: str
    price_inr: Decimal


class BuildOut(BaseModel):
    mode: str
    name: str
    total_price_inr: Decimal
    performance_score: float
    value_score: float
    compatibility_status: str
    compatibility_summary: dict[str, int]
    compatibility_messages: list[str]
    component_ids: list[int]
    components: list[BuildComponentOut]
    rationale: str


class OptimizationResponse(BaseModel):
    budget: Decimal
    requirements: dict
    builds: list[BuildOut]
    meta: dict
