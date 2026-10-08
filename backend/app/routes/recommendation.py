from fastapi import APIRouter, Depends, Request
from sqlalchemy.orm import Session

from app.core.errors import NotFoundError
from app.db.deps import get_db
from app.schemas.recommendation import (
    RecommendationPreferences,
    RecommendationResponse,
)
from app.services.recommendation import engine

router = APIRouter()


@router.get("/recommendation/categories")
def list_recommendation_categories() -> dict:
    cats = engine.categories()
    return {"data": cats, "meta": {"count": len(cats)}}


@router.get("/recommendation/{category}/weights")
def default_weights(
    category: str,
    primary_usage: str | None = None,
) -> dict:
    strategy = engine._strategies.get(category)
    if not strategy:
        raise NotFoundError(
            f"No strategy for '{category}'",
            details=[{"available": engine.categories()}],
        )
    prefs = RecommendationPreferences(
        primary_usage=[u.strip() for u in primary_usage.split(",") if u.strip()] if primary_usage else [],
    )
    weights = strategy.default_weights(prefs)
    return {
        "data": {
            "category": category,
            "dimensions": strategy.dimension_keys,
            "labels": strategy.dimension_labels,
            "weights": {k: round(v, 4) for k, v in weights.items()},
        },
        "meta": {},
    }


@router.post("/recommendation/{category}")
def recommend(
    category: str,
    prefs: RecommendationPreferences,
    request: Request,
    db: Session = Depends(get_db),
) -> dict:
    response: RecommendationResponse = engine.recommend(db, category, prefs)
    body = response.model_dump()
    rid = getattr(request.state, "request_id", None)
    body["meta"]["request_id"] = rid
    return {"data": body, "meta": {"request_id": rid}}
