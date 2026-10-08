from typing import Any

from pydantic import BaseModel, ConfigDict, Field


class PerformanceEstimateRequest(BaseModel):
    component_ids: list[int] = Field(min_length=1, max_length=24)
    resolution: str = "1440p"
    primary_usage: list[str] = Field(default_factory=list)


class Contribution(BaseModel):
    key: str
    label: str
    weight: float
    raw: float
    weighted: float
    reason: str


class PerformanceEstimateResponse(BaseModel):
    performance_score: float
    tier: str
    method: str
    resolution: str
    contributions: list[Contribution]
    ml_available: bool
    ml_prediction_fps: float | None = None
    ml_metrics_at_train_time: dict[str, Any] | None = None


class GateStatus(BaseModel):
    required: str
    actual: Any
    passed: bool


class MLStatusResponse(BaseModel):
    model_config = ConfigDict(protected_namespaces=())

    ready: bool
    reason: str
    samples: int
    distinct_sources: list[str]
    distinct_resolutions: list[str]
    gates: dict[str, GateStatus]
    model_path: str
    model_present: bool
    model_metrics: dict[str, Any] | None = None


class MLTrainResponse(BaseModel):
    model_config = ConfigDict(protected_namespaces=())

    trained: bool
    reason: str
    samples_used: int = 0
    feature_importances: dict[str, float] | None = None
    metrics: dict[str, Any] | None = None
    model_path: str
    gates: dict[str, GateStatus]


class MLPredictRequest(BaseModel):
    component_ids: list[int] = Field(min_length=1, max_length=24)
    resolution: str = "1440p"


class MLPredictResponse(BaseModel):
    model_config = ConfigDict(protected_namespaces=())

    available: bool
    reason: str | None = None
    predicted_fps: float | None = None
    resolution: str
    method: str
    metrics_at_train_time: dict[str, Any] | None = None
