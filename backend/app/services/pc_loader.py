from dataclasses import dataclass, field
from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.errors import BadRequestError
from app.models import (
    CPU, Case, Cooler, GPU, Motherboard, PCComponent, Product, PSU,
    RAMKit, StorageDevice,
)

SPEC_TABLE = {
    "cpu": CPU,
    "gpu": GPU,
    "motherboard": Motherboard,
    "ram": RAMKit,
    "storage": StorageDevice,
    "psu": PSU,
    "case": Case,
    "cooler": Cooler,
}


@dataclass
class LoadedPart:
    component_type: str
    pc_component_id: int
    product_id: int
    brand: str
    model: str
    price: float
    tdp_w: int | None
    performance_score: float | None
    spec: dict[str, Any] = field(default_factory=dict)


def load_build_parts(db: Session, component_ids: list[int]) -> dict[str, LoadedPart]:
    if not component_ids:
        raise BadRequestError("component_ids cannot be empty")

    out: dict[str, LoadedPart] = {}
    missing: list[int] = []

    for cid in component_ids:
        comp = db.scalar(select(PCComponent).where(PCComponent.id == cid))
        if not comp:
            missing.append(cid)
            continue

        product = db.scalar(select(Product).where(Product.id == comp.product_id))
        if not product:
            missing.append(cid)
            continue

        ctype = comp.component_type
        if ctype in out:
            raise BadRequestError(
                f"Build contains two components of type '{ctype}'",
                details=[{"component_type": ctype, "ids": [out[ctype].pc_component_id, cid]}],
            )

        spec_model = SPEC_TABLE.get(ctype)
        spec_dict: dict[str, Any] = {}
        if spec_model is not None:
            spec = db.scalar(select(spec_model).where(spec_model.pc_component_id == comp.id))
            if spec is not None:
                spec_dict = {c.name: getattr(spec, c.name) for c in spec.__table__.columns}

        out[ctype] = LoadedPart(
            component_type=ctype,
            pc_component_id=comp.id,
            product_id=product.id,
            brand=product.brand,
            model=product.model,
            price=float(product.price_inr),
            tdp_w=comp.tdp_w,
            performance_score=float(comp.performance_score) if comp.performance_score is not None else None,
            spec=spec_dict,
        )

    if missing:
        raise BadRequestError(
            f"PC component id(s) not found: {missing}",
            details=[{"unresolved_ids": missing}],
        )
    return out
