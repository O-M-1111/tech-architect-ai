from decimal import Decimal
from typing import Any

from pydantic import BaseModel, Field

from app.schemas.optimization import BuildOut


class SetupBuildRequest(BaseModel):
    budget: Decimal = Field(..., gt=0)
    primary_usage: list[str] = Field(default_factory=list)
    resolution: str = "1440p"
    ram_gb: int = Field(16, ge=8, le=128)
    storage_gb: int = Field(500, ge=250, le=8000)
    upgrade_priority: str = "High"
    include: list[str] | None = None
    exclude: list[str] = Field(default_factory=list)
    mode: str = "balanced"
    optimize_with_remaining: bool = False
    brand_preferences: dict[str, str] = Field(default_factory=dict)


class AllocationEntry(BaseModel):
    category: str
    allocated_inr: Decimal
    spent_inr: Decimal
    pct_of_total: float
    note: str


class SetupProductItem(BaseModel):
    category: str
    product_id: int
    brand: str
    model: str
    price_inr: Decimal
    score: float
    why: str


class CrossCheck(BaseModel):
    rule: str
    status: str
    message: str


class OptimizationSuggestion(BaseModel):
    category: str
    action: str
    suggested_extra_budget: Decimal
    reason: str


class SetupBuildResponse(BaseModel):
    mode: str
    total_budget: Decimal
    total_spent: Decimal
    remaining_budget: Decimal
    included_categories: list[str]
    allocation: list[AllocationEntry]
    pc: BuildOut | None = None
    products: list[SetupProductItem] = Field(default_factory=list)
    cross_checks: list[CrossCheck] = Field(default_factory=list)
    optimization_suggestions: list[OptimizationSuggestion] = Field(default_factory=list)
    rationale: str
    meta: dict[str, Any] = Field(default_factory=dict)
