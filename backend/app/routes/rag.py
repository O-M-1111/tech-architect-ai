from fastapi import APIRouter, Depends, Request
from sqlalchemy.orm import Session

from app.db.deps import get_db
from app.schemas.rag import (
    RagReindexResponse,
    RagSearchRequest,
    RagSearchResponse,
    RagStatusResponse,
)
from app.services.rag import service as rag_service

router = APIRouter()


@router.get("/rag/status")
def status(request: Request) -> dict:
    body = RagStatusResponse(**rag_service.status()).model_dump()
    return {"data": body, "meta": {"request_id": getattr(request.state, "request_id", None)}}


@router.post("/rag/reindex")
def reindex(request: Request, db: Session = Depends(get_db)) -> dict:
    result = rag_service.reindex()
    body = RagReindexResponse(**result).model_dump()
    return {"data": body, "meta": {"request_id": getattr(request.state, "request_id", None)}}


@router.post("/rag/search")
def search(payload: RagSearchRequest, request: Request) -> dict:
    chunks = rag_service.search(payload.query, payload.k)
    body = RagSearchResponse(
        query=payload.query,
        results=chunks,
        meta={
            "returned": len(chunks),
            "index_ready": rag_service.is_ready(),
        },
    ).model_dump()
    return {"data": body, "meta": {"request_id": getattr(request.state, "request_id", None)}}
