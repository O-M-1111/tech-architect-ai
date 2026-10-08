from pydantic import BaseModel, Field


class CompatibilityCheckRequest(BaseModel):
    component_ids: list[int] = Field(min_length=1, max_length=24)


class RuleResult(BaseModel):
    rule_key: str
    status: str
    component_a_type: str
    component_b_type: str
    message: str


class CompatibilityCheckResponse(BaseModel):
    overall_status: str
    results: list[RuleResult]
    summary: dict[str, int]
    meta: dict


class CompatibilityRuleOut(BaseModel):
    rule_key: str
    component_a_type: str
    component_b_type: str
    rule_type: str
    expression: str
    explanation_template: str
    version: int
