from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db.deps import get_db
from app.schemas.category import CategoryOut
from app.services import product_service

router = APIRouter()


@router.get("/categories")
def list_categories(db: Session = Depends(get_db)) -> dict:
    rows = product_service.list_categories(db)
    data = [CategoryOut.model_validate(r).model_dump() for r in rows]
    return {"data": data, "meta": {"count": len(data)}}
