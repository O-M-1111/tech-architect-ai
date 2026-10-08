from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.errors import AppError
from app.core.security import create_access_token, hash_password, verify_password
from app.models import User
from app.schemas.auth import LoginRequest, RegisterRequest, TokenResponse, UserOut


class EmailTakenError(AppError):
    code = "EMAIL_TAKEN"
    http_status = 409


class InvalidCredentialsError(AppError):
    code = "INVALID_CREDENTIALS"
    http_status = 401


class PasswordTooShortError(AppError):
    code = "WEAK_PASSWORD"
    http_status = 400


def _normalize_email(email: str) -> str:
    return email.strip().lower()


def register(db: Session, payload: RegisterRequest) -> UserOut:
    s = get_settings()
    if len(payload.password) < s.password_min_length:
        raise PasswordTooShortError(
            f"Password must be at least {s.password_min_length} characters."
        )

    email = _normalize_email(payload.email)
    existing = db.scalar(select(User).where(func.lower(User.email) == email))
    if existing:
        raise EmailTakenError("An account with this email already exists.")

    user = User(
        email=email,
        password_hash=hash_password(payload.password),
        name=(payload.name or None),
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return UserOut.model_validate(user)


def login(db: Session, payload: LoginRequest) -> TokenResponse:
    email = _normalize_email(payload.email)
    user = db.scalar(select(User).where(func.lower(User.email) == email))
    if not user or not verify_password(payload.password, user.password_hash):
        raise InvalidCredentialsError("Invalid email or password.")

    token, expires_in = create_access_token(user.id)
    return TokenResponse(
        access_token=token,
        token_type="bearer",
        expires_in=expires_in,
        user=UserOut.model_validate(user),
    )
