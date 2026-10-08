from fastapi import APIRouter, Depends, Request
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.errors import AuthRequiredError, BadRequestError, NotFoundError
from app.db.deps import get_current_user_optional, get_db
from app.models import Build, PCComponent, User
from app.schemas.upgrade import UpgradeAnalysisRequest, UpgradeAnalysisResponse
from app.services.upgrade_engine import engine as upgrade_engine

router = APIRouter()


@router.post("/upgrade/analyze")
def analyze(
    payload: UpgradeAnalysisRequest,
    request: Request,
    db: Session = Depends(get_db),
    user: User | None = Depends(get_current_user_optional),
) -> dict:
    component_ids = payload.component_ids

    if payload.build_id is not None:
        if user is None:
            raise AuthRequiredError("Analyzing a saved build requires authentication.")
        build = db.scalar(
            select(Build).where(Build.id == payload.build_id, Build.user_id == user.id)
        )
        if not build:
            raise NotFoundError(f"Build {payload.build_id} not found")

        product_ids = [bc.product_id for bc in build.components]
        if not product_ids:
            raise BadRequestError("Saved build has no components")

        comps = db.scalars(
            select(PCComponent).where(PCComponent.product_id.in_(product_ids))
        ).all()
        component_ids = [c.id for c in comps]
        if not component_ids:
            raise BadRequestError("Saved build components could not be resolved to PC components")

    if not component_ids:
        raise BadRequestError("Provide either component_ids or build_id.")

    resolved = UpgradeAnalysisRequest(
        component_ids=component_ids,
        build_id=None,
        resolution=payload.resolution,
        primary_usage=payload.primary_usage,
        upgrade_budget=payload.upgrade_budget,
        max_candidates_per_slot=payload.max_candidates_per_slot,
        include_slots=payload.include_slots,
    )

    response: UpgradeAnalysisResponse = upgrade_engine.analyze(db, resolved)
    body = response.model_dump()
    rid = getattr(request.state, "request_id", None)
    body["meta"]["request_id"] = rid
    body["meta"]["source"] = "saved_build" if payload.build_id is not None else "component_ids"
    return {"data": body, "meta": {"request_id": rid}}
