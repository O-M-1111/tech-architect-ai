from pydantic import BaseModel, Field


class BottleneckRequest(BaseModel):
    component_ids: list[int] = Field(min_length=1, max_length=24)
    resolution: str = "1440p"
    primary_usage: list[str] = Field(default_factory=list)


class Factor(BaseModel):
    key: str
    label: str
    score: float
    reason: str


class BottleneckResponse(BaseModel):
    verdict: str
    severity: str
    summary: str
    resolution: str
    workload: str
    gpu_score: float | None
    cpu_score: float | None
    gpu_cpu_ratio: float | None
    expected_ratio: float
    deviation_pct: float | None
    factors: list[Factor]
    notes: list[str]
