from fastapi import APIRouter, Depends, Request
from sqlalchemy.orm import Session

from app.db.deps import get_db
from app.schemas.setup import SetupBuildRequest, SetupBuildResponse
from app.services.setup_builder import engine as setup_engine

router = APIRouter()


@router.post("/setup/build")
def build_setup(
    payload: SetupBuildRequest,
    request: Request,
    db: Session = Depends(get_db),
) -> dict:
    response: SetupBuildResponse = setup_engine.build(db, payload)
    body = response.model_dump()
    rid = getattr(request.state, "request_id", None)
    body["meta"]["request_id"] = rid
    return {"data": body, "meta": {"request_id": rid}}
