from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.db.deps import get_current_user, get_db
from app.models import User
from app.schemas.saved import SavedProductCreate, SavedProductOut
from app.services import saved_service

router = APIRouter()


@router.get("/saved")
def list_saved(
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> dict:
    result = saved_service.list_saved(db, user)
    return {"data": result.model_dump(), "meta": {"count": result.total}}


@router.post("/saved", status_code=status.HTTP_201_CREATED)
def add_saved(
    payload: SavedProductCreate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> dict:
    item: SavedProductOut = saved_service.add_saved(db, user, payload.product_id)
    return {"data": item.model_dump(), "meta": {}}


@router.delete("/saved/{product_id}", status_code=status.HTTP_204_NO_CONTENT)
def remove_saved(
    product_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> None:
    saved_service.remove_saved(db, user, product_id)
    return None
