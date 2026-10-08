from fastapi import APIRouter, Depends, Request
from sqlalchemy.orm import Session

from app.db.deps import get_db
from app.schemas.compatibility import (
    CompatibilityCheckRequest,
    CompatibilityRuleOut,
)
from app.services.compatibility_engine import engine as compatibility_engine

router = APIRouter()


@router.get("/compatibility/rules")
def list_rules(request: Request, db: Session = Depends(get_db)) -> dict:
    rules: list[CompatibilityRuleOut] = compatibility_engine.list_rules(db)
    return {
        "data": [r.model_dump() for r in rules],
        "meta": {
            "request_id": getattr(request.state, "request_id", None),
            "count": len(rules),
        },
    }


@router.post("/compatibility/check")
def check(
    payload: CompatibilityCheckRequest,
    request: Request,
    db: Session = Depends(get_db),
) -> dict:
    report = compatibility_engine.check(db, payload.component_ids)
    body = report.model_dump()
    rid = getattr(request.state, "request_id", None)
    body["meta"]["request_id"] = rid
    return {"data": body, "meta": {"request_id": rid}}
