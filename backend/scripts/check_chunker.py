import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.services.rag.loader import load_documents
from app.services.rag.chunker import chunk_document
from app.core.config import get_settings

s = get_settings()
docs = load_documents()
print(f"Loaded {len(docs)} documents")
for d in docs:
    print(f"  - {d.doc_id}: {d.doc_title}")

total = 0
for d in docs:
    chunks = chunk_document(
        doc_id=d.doc_id, doc_title=d.doc_title, source_path=d.source_path,
        text=d.text, chunk_size=s.chunk_size, chunk_overlap=s.chunk_overlap,
    )
    total += len(chunks)
    print(f"  {d.doc_id}: {len(chunks)} chunks")

print(f"Total chunks: {total}")
