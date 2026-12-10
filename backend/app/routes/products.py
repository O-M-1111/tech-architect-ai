from decimal import Decimal

from fastapi import APIRouter, Depends, Query, Request
from sqlalchemy.orm import Session

from app.db.deps import get_db
from app.schemas.product import ProductDetail, ProductSummary
from app.services import product_service

router = APIRouter()


@router.get("/products")
def list_products(
    request: Request,
    category: str | None = Query(None, description="Category slug: pc, smartphone, monitor, headphone, speaker, tv, laptop, keyboard, mouse"),
    brand: str | None = Query(None),
    search: str | None = Query(None, min_length=1, max_length=80, description="Case-insensitive match on brand or model"),
    price_min: Decimal | None = Query(None, ge=0),
    price_max: Decimal | None = Query(None, ge=0),
    limit: int = Query(50, ge=1, le=200),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db),
) -> dict:
    rows, total = product_service.list_products(
        db,
        category_slug=category,
        brand=brand,
        search=search,
        price_min=price_min,
        price_max=price_max,
        limit=limit,
        offset=offset,
    )
    items = [ProductSummary.from_orm_product(r).model_dump() for r in rows]
    return {
        "data": items,
        "meta": {
            "request_id": getattr(request.state, "request_id", None),
            "count": len(items),
            "total": total,
            "limit": limit,
            "offset": offset,
        },
    }


@router.get("/products/{product_id}")
def get_product(product_id: int, request: Request, db: Session = Depends(get_db)) -> dict:
    product = product_service.get_product(db, product_id)
    spec = product_service.load_spec(db, product)
    detail = ProductDetail(
        **ProductSummary.from_orm_product(product).model_dump(),
        source=product.source,
        spec=spec,
    )
    return {
        "data": detail.model_dump(),
        "meta": {"request_id": getattr(request.state, "request_id", None)},
    }
