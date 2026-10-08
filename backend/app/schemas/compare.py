from decimal import Decimal
from typing import Any

from pydantic import BaseModel, Field


class CompareRequest(BaseModel):
    product_ids: list[int] = Field(min_length=2, max_length=4)
    component_type: str | None = None


class ComparedProduct(BaseModel):
    product_id: int
    category_slug: str
    category_name: str
    brand: str
    model: str
    price_inr: Decimal


class MetricValue(BaseModel):
    product_id: int
    raw: float | str | bool | None
    normalized: float | None
    is_best: bool = False
    is_worst: bool = False
    delta_from_best: float | None = None
    note: str | None = None


class MetricRow(BaseModel):
    key: str
    label: str
    unit: str | None = None
    higher_is_better: bool = True
    values: list[MetricValue]
    bounds: dict[str, float] | None = None
    comparable: bool = True


class CompareResponse(BaseModel):
    category_slug: str
    category_name: str
    products: list[ComparedProduct]
    rows: list[MetricRow]
    overall: list[dict[str, Any]]
    meta: dict[str, Any] = Field(default_factory=dict)
