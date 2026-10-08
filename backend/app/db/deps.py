from typing import Generator

from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.errors import AuthRequiredError
from app.core.security import InvalidTokenError, decode_access_token
from app.db.database import SessionLocal
from app.models import User


def get_db() -> Generator[Session, None, None]:
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


_bearer = HTTPBearer(auto_error=False)


def get_current_user(
    creds: HTTPAuthorizationCredentials | None = Depends(_bearer),
    db: Session = Depends(get_db),
) -> User:
    if creds is None or not creds.credentials:
        raise AuthRequiredError("Missing Authorization header (Bearer token required)")
    payload = decode_access_token(creds.credentials)
    sub = payload.get("sub")
    if not sub:
        raise InvalidTokenError("Token has no subject")
    try:
        uid = int(sub)
    except (TypeError, ValueError):
        raise InvalidTokenError("Token subject is malformed")
    user = db.scalar(select(User).where(User.id == uid))
    if not user:
        raise AuthRequiredError("User for this token no longer exists")
    return user


def get_current_user_optional(
    creds: HTTPAuthorizationCredentials | None = Depends(_bearer),
    db: Session = Depends(get_db),
) -> User | None:
    if creds is None or not creds.credentials:
        return None
    try:
        payload = decode_access_token(creds.credentials)
        sub = payload.get("sub")
        if not sub:
            return None
        uid = int(sub)
    except Exception:
        return None
    return db.scalar(select(User).where(User.id == uid))
