from fastapi import APIRouter, Depends, Request
from sqlalchemy.orm import Session

from app.db.deps import get_db
from app.schemas.optimization import OptimizationRequest
from app.services.optimization_engine import engine as optimization_engine

router = APIRouter()


@router.post("/optimization/optimize")
def optimize(
    payload: OptimizationRequest,
    request: Request,
    db: Session = Depends(get_db),
) -> dict:
    response = optimization_engine.optimize(db, payload)
    body = response.model_dump()
    rid = getattr(request.state, "request_id", None)
    body["meta"]["request_id"] = rid
    return {"data": body, "meta": {"request_id": rid}}
