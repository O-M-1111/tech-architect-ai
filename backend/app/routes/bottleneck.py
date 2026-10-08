from fastapi import APIRouter, Depends, Request
from sqlalchemy.orm import Session

from app.db.deps import get_db
from app.schemas.bottleneck import BottleneckRequest, BottleneckResponse
from app.services.bottleneck_engine import engine as bottleneck_engine

router = APIRouter()


@router.post("/bottleneck/analyze")
def analyze(
    payload: BottleneckRequest,
    request: Request,
    db: Session = Depends(get_db),
) -> dict:
    result = bottleneck_engine.analyze(
        db,
        component_ids=payload.component_ids,
        resolution=payload.resolution,
        primary_usage=payload.primary_usage,
    )
    body = BottleneckResponse(**result).model_dump()
    rid = getattr(request.state, "request_id", None)
    return {"data": body, "meta": {"request_id": rid}}
