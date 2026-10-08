from fastapi import APIRouter, Depends, Request
from sqlalchemy.orm import Session

from app.db.deps import get_db
from app.schemas.assistant import AssistantAskRequest, AssistantAnswer
from app.services.assistant import service

router = APIRouter()


@router.post("/assistant/ask")
def ask(
    payload: AssistantAskRequest,
    request: Request,
    db: Session = Depends(get_db),
) -> dict:
    result: AssistantAnswer = service.ask(db, payload)
    body = result.model_dump()
    body["meta"]["request_id"] = getattr(request.state, "request_id", None)
    return {"data": body, "meta": {"request_id": body["meta"]["request_id"]}}


@router.get("/assistant/health")
def health(request: Request) -> dict:
    from app.core.config import get_settings
    settings = get_settings()
    from app.services.assistant.llm_client import client as llm_client
    return {
        "data": {
            "llm_configured": llm_client.is_configured,
            "llm_provider": llm_client.provider,
            "llm_model": settings.llm_model,
            "fallback_mode": not llm_client.is_configured,
        },
        "meta": {"request_id": getattr(request.state, "request_id", None)},
    }
