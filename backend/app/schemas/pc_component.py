from decimal import Decimal

from pydantic import BaseModel


class PCComponentSummary(BaseModel):
    id: int
    product_id: int
    component_type: str
    brand: str
    model: str
    price_inr: Decimal
    tdp_w: int | None = None
    performance_score: Decimal | None = None

    @classmethod
    def from_orm_row(cls, row) -> "PCComponentSummary":
        comp, product = row
        return cls(
            id=comp.id,
            product_id=comp.product_id,
            component_type=comp.component_type,
            brand=product.brand,
            model=product.model,
            price_inr=product.price_inr,
            tdp_w=comp.tdp_w,
            performance_score=comp.performance_score,
        )


class PCComponentDetail(PCComponentSummary):
    spec: dict = {}

    @classmethod
    def from_orm_row_with_spec(cls, row, spec: dict) -> "PCComponentDetail":
        base = PCComponentSummary.from_orm_row(row)
        return cls(**base.model_dump(), spec=spec)
