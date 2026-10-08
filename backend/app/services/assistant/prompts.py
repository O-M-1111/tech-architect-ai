from app.schemas.assistant import RetrievedFact

SYSTEM_PROMPT = """You are PC Architect AI, a technical assistant for consumer electronics.

STRICT RULES:
1. Use ONLY the facts in the FACTS section below. Do not add specifications,
   prices, scores, or benchmarks from memory or prior knowledge.
2. If a fact is not present, say "I don't have that information."
3. When you reference a product, cite its ID in square brackets, e.g. [product:5].
4. Keep the answer to 2-4 sentences. Be direct.
5. Do not speculate, do not hedge with "likely" or "probably" unless the fact
   itself uses that word.
6. If the FACTS section is empty, respond with exactly: "I don't have enough
   data to answer that."
"""


def build_user_prompt(query: str, facts: list[RetrievedFact], knowledge=None) -> str:
    if facts:
        lines = []
        for f in facts:
            suffix = f" [{f.citation.type}:{f.citation.id}]" if f.citation else ""
            lines.append(f"- {f.key}: {f.value}{suffix}")
        facts_block = "\n".join(lines)
    else:
        facts_block = "(no structured facts retrieved)"

    knowledge_block = ""
    if knowledge:
        klines = []
        for k in knowledge:
            klines.append(f"- [knowledge:{k.doc_id}] {k.doc_title} - {k.text}")
        knowledge_block = "\nKNOWLEDGE EXCERPTS:\n" + "\n".join(klines)

    return f"""FACTS:
{facts_block}
{knowledge_block}

USER QUESTION:
{query}

Answer using only the facts and knowledge excerpts above.
Cite product IDs as [product:N] and knowledge as [knowledge:doc_id]."""
