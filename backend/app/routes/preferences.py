from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db.deps import get_current_user, get_db
from app.models import User
from app.schemas.preferences import PreferenceUpsert
from app.services import preferences_service

router = APIRouter()


@router.get("/preferences")
def list_preferences(
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> dict:
    result = preferences_service.list_preferences(db, user)
    return {"data": result.model_dump(), "meta": {"count": len(result.items)}}


@router.put("/preferences/{category}")
def upsert_preference(
    category: str,
    payload: PreferenceUpsert,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> dict:
    result = preferences_service.upsert_preference(db, user, category, payload)
    return {"data": result.model_dump(), "meta": {}}
