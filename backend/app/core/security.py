import logging
from datetime import datetime, timedelta, timezone
from typing import Any

from jose import JWTError, jwt
from passlib.context import CryptContext

from app.core.config import get_settings
from app.core.errors import AppError

logger = logging.getLogger(__name__)

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

DEFAULT_SECRET = "change-me-in-env"
MIN_SECRET_LENGTH = 32


class InvalidTokenError(AppError):
    code = "INVALID_TOKEN"
    http_status = 401


class WeakSecretError(AppError):
    code = "WEAK_SECRET"
    http_status = 500


def hash_password(plain: str) -> str:
    return pwd_context.hash(plain)


def verify_password(plain: str, hashed: str) -> bool:
    try:
        return pwd_context.verify(plain, hashed)
    except Exception:
        return False


def create_access_token(subject: str | int, extra: dict[str, Any] | None = None) -> tuple[str, int]:
    s = get_settings()
    now = datetime.now(timezone.utc)
    expires = now + timedelta(minutes=s.jwt_expires_minutes)
    payload: dict[str, Any] = {
        "sub": str(subject),
        "iat": int(now.timestamp()),
        "exp": int(expires.timestamp()),
    }
    if extra:
        payload.update(extra)
    token = jwt.encode(payload, s.jwt_secret_key, algorithm=s.jwt_algorithm)
    return token, s.jwt_expires_minutes * 60


def decode_access_token(token: str) -> dict[str, Any]:
    s = get_settings()
    try:
        return jwt.decode(token, s.jwt_secret_key, algorithms=[s.jwt_algorithm])
    except JWTError as exc:
        raise InvalidTokenError("Invalid or expired token") from exc


def enforce_secret_strength() -> None:
    s = get_settings()
    secret = (s.jwt_secret_key or "").strip()
    env = (s.app_env or "development").strip().lower()

    problems: list[str] = []
    if secret == DEFAULT_SECRET:
        problems.append("JWT_SECRET_KEY is still the default value")
    if len(secret) < MIN_SECRET_LENGTH:
        problems.append(f"JWT_SECRET_KEY is shorter than {MIN_SECRET_LENGTH} characters")

    if not problems:
        return

    message = "JWT secret problems: " + "; ".join(problems)
    if env == "production":
        raise WeakSecretError(message + ". Refusing to start in production.")
    logger.warning("%s - allowed in env=%s", message, env)
