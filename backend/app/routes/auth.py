from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.db.deps import get_current_user, get_db
from app.models import User
from app.schemas.auth import (
    LoginRequest,
    RegisterRequest,
    UserOut,
)
from app.services import auth_service

router = APIRouter()


@router.post("/auth/register", status_code=status.HTTP_201_CREATED)
def register(payload: RegisterRequest, db: Session = Depends(get_db)) -> dict:
    user = auth_service.register(db, payload)
    return {"data": user.model_dump(), "meta": {}}


@router.post("/auth/login")
def login(payload: LoginRequest, db: Session = Depends(get_db)) -> dict:
    tokens = auth_service.login(db, payload)
    return {"data": tokens.model_dump(), "meta": {}}


@router.get("/auth/me")
def me(current: User = Depends(get_current_user)) -> dict:
    return {"data": UserOut.model_validate(current).model_dump(), "meta": {}}
