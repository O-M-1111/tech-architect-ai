from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.db.deps import get_current_user, get_db
from app.models import User
from app.schemas.builds import BuildCreateRequest
from app.services import build_service

router = APIRouter()


@router.get("/builds")
def list_builds(
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> dict:
    items = build_service.list_builds(db, user)
    return {"data": [b.model_dump() for b in items], "meta": {"count": len(items)}}


@router.post("/builds", status_code=status.HTTP_201_CREATED)
def create_build(
    payload: BuildCreateRequest,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> dict:
    detail = build_service.create_build(db, user, payload)
    return {"data": detail.model_dump(), "meta": {}}


@router.get("/builds/{build_id}")
def get_build(
    build_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> dict:
    detail = build_service.get_build(db, user, build_id)
    return {"data": detail.model_dump(), "meta": {}}


@router.delete("/builds/{build_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_build(
    build_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> None:
    build_service.delete_build(db, user, build_id)
    return None
