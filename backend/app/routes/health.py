from fastapi import APIRouter, Depends
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.db.deps import get_db

router = APIRouter()


@router.get("/health")
def health(db: Session = Depends(get_db)) -> dict:
    settings = get_settings()
    db_ok = True
    try:
        db.execute(text("SELECT 1"))
    except Exception:
        db_ok = False

    return {
        "data": {
            "status": "ok" if db_ok else "degraded",
            "app": settings.app_name,
            "database": "ok" if db_ok else "unreachable",
        },
        "meta": {},
    }
