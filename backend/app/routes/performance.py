from fastapi import APIRouter, Depends, Request
from sqlalchemy.orm import Session

from app.db.deps import get_db
from app.schemas.performance import (
    MLPredictRequest,
    MLPredictResponse,
    MLStatusResponse,
    MLTrainResponse,
    PerformanceEstimateRequest,
    PerformanceEstimateResponse,
)
from app.services.ml import predictor
from app.services.performance_engine import engine as performance_engine

router = APIRouter()


@router.post("/performance/estimate")
def estimate(
    payload: PerformanceEstimateRequest,
    request: Request,
    db: Session = Depends(get_db),
) -> dict:
    heuristic = performance_engine.estimate(
        db,
        component_ids=payload.component_ids,
        resolution=payload.resolution,
        primary_usage=payload.primary_usage,
    )

    ml_prediction = None
    ml_metrics = None
    ml_available = False
    try:
        ml_result = predictor.predict(db, payload.component_ids, payload.resolution)
        if ml_result.get("available"):
            ml_available = True
            ml_prediction = ml_result.get("predicted_fps")
            ml_metrics = ml_result.get("metrics_at_train_time")
    except Exception:
        ml_available = False

    body = PerformanceEstimateResponse(
        performance_score=heuristic["performance_score"],
        tier=heuristic["tier"],
        method=heuristic["method"],
        resolution=heuristic["resolution"],
        contributions=heuristic.get("contributions", []),
        ml_available=ml_available,
        ml_prediction_fps=ml_prediction,
        ml_metrics_at_train_time=ml_metrics,
    ).model_dump()

    rid = getattr(request.state, "request_id", None)
    return {"data": body, "meta": {"request_id": rid}}


@router.get("/performance/ml/status")
def ml_status(request: Request, db: Session = Depends(get_db)) -> dict:
    status = predictor.status(db)
    body = MLStatusResponse(**status).model_dump()
    rid = getattr(request.state, "request_id", None)
    return {"data": body, "meta": {"request_id": rid}}


@router.post("/performance/ml/train")
def ml_train(request: Request, db: Session = Depends(get_db)) -> dict:
    result = predictor.train(db)
    body = MLTrainResponse(**result).model_dump()
    rid = getattr(request.state, "request_id", None)
    return {"data": body, "meta": {"request_id": rid}}


@router.post("/performance/ml/predict")
def ml_predict(
    payload: MLPredictRequest,
    request: Request,
    db: Session = Depends(get_db),
) -> dict:
    result = predictor.predict(db, payload.component_ids, payload.resolution)
    body = MLPredictResponse(**result).model_dump()
    rid = getattr(request.state, "request_id", None)
    return {"data": body, "meta": {"request_id": rid}}
