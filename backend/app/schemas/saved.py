from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel


class SavedProductCreate(BaseModel):
    product_id: int


class SavedProductOut(BaseModel):
    id: int
    product_id: int
    brand: str
    model: str
    category_slug: str
    price_inr: Decimal
    saved_at: datetime


class SavedListResponse(BaseModel):
    items: list[SavedProductOut]
    total: int
