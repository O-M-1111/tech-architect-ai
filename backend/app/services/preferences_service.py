import json

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import User, UserPreference
from app.schemas.preferences import PreferenceListResponse, PreferenceOut, PreferenceUpsert


def list_preferences(db: Session, user: User) -> PreferenceListResponse:
    rows = db.scalars(
        select(UserPreference).where(UserPreference.user_id == user.id)
    ).all()
    items = []
    for r in rows:
        try:
            prefs = json.loads(r.prefs_json or "{}")
        except (ValueError, TypeError):
            prefs = {}
        items.append(PreferenceOut(category=r.category, prefs=prefs))
    return PreferenceListResponse(items=items)


def upsert_preference(db: Session, user: User, category: str, payload: PreferenceUpsert) -> PreferenceOut:
    category = category.strip().lower()
    row = db.scalar(
        select(UserPreference).where(
            UserPreference.user_id == user.id,
            UserPreference.category == category,
        )
    )
    serialized = json.dumps(payload.prefs, ensure_ascii=False)
    if row:
        row.prefs_json = serialized
    else:
        row = UserPreference(user_id=user.id, category=category, prefs_json=serialized)
        db.add(row)
    db.commit()
    db.refresh(row)
    return PreferenceOut(category=row.category, prefs=payload.prefs)
