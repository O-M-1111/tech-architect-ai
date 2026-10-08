from fastapi import APIRouter, Depends, Query, Request
from sqlalchemy.orm import Session

from app.db.deps import get_db
from app.schemas.pc_component import PCComponentDetail, PCComponentSummary
from app.services import product_service

router = APIRouter()


@router.get("/pc-components")
def list_pc_components(
    request: Request,
    component_type: str | None = Query(
        None,
        description="cpu | gpu | motherboard | ram | storage | psu | case | cooler",
    ),
    brand: str | None = Query(None),
    limit: int = Query(50, ge=1, le=200),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db),
) -> dict:
    rows, total = product_service.list_pc_components(
        db,
        component_type=component_type,
        brand=brand,
        limit=limit,
        offset=offset,
    )
    items = [PCComponentSummary.from_orm_row(r).model_dump() for r in rows]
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


@router.get("/pc-components/{component_id}")
def get_pc_component(component_id: int, request: Request, db: Session = Depends(get_db)) -> dict:
    row = product_service.get_pc_component(db, component_id)
    spec = product_service.load_pc_component_spec(db, row[0])
    detail = PCComponentDetail.from_orm_row_with_spec(row, spec=spec)
    return {
        "data": detail.model_dump(),
        "meta": {"request_id": getattr(request.state, "request_id", None)},
    }
