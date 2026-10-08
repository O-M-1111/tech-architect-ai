from datetime import datetime
from decimal import Decimal
from typing import Any

from pydantic import BaseModel, Field


class BuildCreateRequest(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    category: str = Field(default="pc", max_length=40)
    component_ids: list[int] = Field(min_length=1, max_length=24)
    notes: str | None = None


class BuildComponentOut(BaseModel):
    component_type: str
    product_id: int
    brand: str
    model: str
    price_inr: Decimal


class BuildSummary(BaseModel):
    id: int
    name: str
    category: str
    total_price_inr: Decimal | None = None
    component_count: int
    created_at: datetime


class BuildDetail(BaseModel):
    id: int
    name: str
    category: str
    total_price_inr: Decimal | None = None
    notes: str | None = None
    created_at: datetime
    components: list[BuildComponentOut]
    compatibility_snapshot: dict[str, Any] | None = None
