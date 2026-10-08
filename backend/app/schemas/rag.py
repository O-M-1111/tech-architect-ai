from pydantic import BaseModel, Field


class RagChunk(BaseModel):
    chunk_id: str
    doc_id: str
    doc_title: str
    source_path: str
    heading: str | None = None
    text: str
    score: float


class RagSearchRequest(BaseModel):
    query: str = Field(min_length=3, max_length=500)
    k: int | None = Field(None, ge=1, le=20)


class RagSearchResponse(BaseModel):
    query: str
    results: list[RagChunk]
    meta: dict


class RagReindexResponse(BaseModel):
    indexed: bool
    reason: str
    documents: int
    chunks: int
    embedding_provider: str
    embedding_dim: int
    vector_backend: str
    index_path: str
    duration_ms: float


class RagStatusResponse(BaseModel):
    ready: bool
    reason: str
    documents: int
    chunks: int
    embedding_provider: str
    embedding_dim: int
    vector_backend: str
    index_path: str
    index_present: bool
    knowledge_dir: str
    knowledge_dir_present: bool
    files: list[str]
