from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.schemas.assistant import (
    AssistantAnswer,
    AssistantAskRequest,
    Citation,
    KnowledgeExcerpt,
    RetrievedFact,
)
from app.services.assistant.intent import detector
from app.services.assistant.llm_client import client as llm_client
from app.services.assistant.prompts import SYSTEM_PROMPT, build_user_prompt
from app.services.assistant.retrievers import retrieve_for
from app.services.rag import service as rag_service


def _fallback_answer(intent_label, facts, knowledge, llm_error) -> str:
    lines = [f"[Factual fallback - LLM not used] Intent: {intent_label}."]
    if not facts and not knowledge:
        lines.append("No relevant facts or knowledge excerpts were retrieved.")
    if facts:
        lines.append("Retrieved facts:")
        for f in facts[:8]:
            citation = f" [{f.citation.type}:{f.citation.id}]" if f.citation else ""
            lines.append(f"  - {f.key}: {f.value}{citation}")
    if knowledge:
        lines.append("Knowledge excerpts:")
        for k in knowledge[:4]:
            snippet = k.text if len(k.text) <= 200 else k.text[:200].rstrip() + "..."
            lines.append(f"  - [knowledge:{k.doc_id}] {k.doc_title}: {snippet}")
    if llm_error:
        lines.append(f"(LLM unavailable: {llm_error})")
    return "\n".join(lines)


class AssistantService:
    def ask(self, db: Session, request: AssistantAskRequest) -> AssistantAnswer:
        settings = get_settings()
        intent = detector.classify(request.query)

        facts, citations = retrieve_for(intent.key, db, request.context)

        knowledge: list[KnowledgeExcerpt] = []
        rag_meta = {"used": False, "reason": None}
        if request.include_knowledge:
            if rag_service.is_ready():
                try:
                    chunks = rag_service.search(request.query)
                    for ch in chunks:
                        citation = Citation(
                            type="knowledge",
                            id=ch.doc_id,
                            label=f"{ch.doc_title} ({ch.heading or 'preamble'})",
                        )
                        knowledge.append(KnowledgeExcerpt(
                            doc_id=ch.doc_id,
                            doc_title=ch.doc_title,
                            source_path=ch.source_path,
                            heading=ch.heading,
                            text=ch.text,
                            score=ch.score,
                            citation=citation,
                        ))
                        citations.append(citation)
                    rag_meta = {"used": True, "reason": None, "returned": len(knowledge)}
                except Exception as exc:
                    rag_meta = {"used": False, "reason": f"RAG error: {type(exc).__name__}"}
            else:
                rag_meta = {"used": False, "reason": "Index not ready. Call POST /api/rag/reindex."}

        if not facts and not knowledge:
            return AssistantAnswer(
                answer=(
                    f"I don't have enough data to answer that. "
                    f"Intent detected: {intent.label}. "
                    "Try: 'Why did you recommend this GPU?', "
                    "'Best camera phone under Rs 30,000', or "
                    "'Which monitor for my RTX 4070?'."
                ),
                intent=intent.key,
                llm_used=False,
                llm_provider=llm_client.provider,
                llm_model=None,
                llm_error=None,
                citations=[],
                facts=[],
                knowledge=[],
                meta={"reason": "no_context_retrieved", "rag": rag_meta},
            )

        llm_answer: str | None = None
        llm_error: str | None = None
        if llm_client.is_configured:
            user_prompt = build_user_prompt(request.query, facts, knowledge)
            llm_answer, llm_error = llm_client.complete(SYSTEM_PROMPT, user_prompt)

        if llm_answer:
            answer = llm_answer
            llm_used = True
        else:
            answer = _fallback_answer(intent.label, facts, knowledge, llm_error)
            llm_used = False

        return AssistantAnswer(
            answer=answer,
            intent=intent.key,
            llm_used=llm_used,
            llm_provider=llm_client.provider,
            llm_model=settings.llm_model if llm_used else None,
            llm_error=llm_error,
            citations=citations,
            facts=facts,
            knowledge=knowledge,
            meta={
                "facts_count": len(facts),
                "knowledge_count": len(knowledge),
                "citations_count": len(citations),
                "rag": rag_meta,
            },
        )


service = AssistantService()
