from typing import Any

from pydantic import BaseModel, Field


class AssistantContext(BaseModel):
    component_ids: list[int] = Field(default_factory=list)
    resolution: str | None = None
    primary_usage: list[str] = Field(default_factory=list)
    budget: float | None = None
    gpu_component_id: int | None = None
    category: str | None = None


class AssistantAskRequest(BaseModel):
    query: str = Field(min_length=3, max_length=500)
    context: AssistantContext = Field(default_factory=AssistantContext)
    include_knowledge: bool = True


class Citation(BaseModel):
    type: str
    id: str
    label: str


class RetrievedFact(BaseModel):
    key: str
    value: str
    citation: Citation | None = None


class KnowledgeExcerpt(BaseModel):
    doc_id: str
    doc_title: str
    source_path: str
    heading: str | None = None
    text: str
    score: float
    citation: Citation


class AssistantAnswer(BaseModel):
    answer: str
    intent: str
    llm_used: bool
    llm_provider: str
    llm_model: str | None = None
    llm_error: str | None = None
    citations: list[Citation]
    facts: list[RetrievedFact]
    knowledge: list[KnowledgeExcerpt] = Field(default_factory=list)
    meta: dict[str, Any] = Field(default_factory=dict)
