from fastapi import APIRouter, Depends, Request
from sqlalchemy.orm import Session

from app.db.deps import get_db
from app.schemas.compare import CompareRequest, CompareResponse
from app.services.compare_engine import engine as compare_engine

router = APIRouter()


@router.post("/compare/products")
def compare(
    payload: CompareRequest,
    request: Request,
    db: Session = Depends(get_db),
) -> dict:
    result = compare_engine.compare(db, payload.product_ids, payload.component_type)
    body = CompareResponse(**result).model_dump()
    rid = getattr(request.state, "request_id", None)
    body["meta"]["request_id"] = rid
    return {"data": body, "meta": {"request_id": rid}}
