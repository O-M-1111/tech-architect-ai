"""
RAG service - indexing + retrieval.

Deterministic pipeline:
    files -> chunks -> embeddings -> vector store

FAISS is used for fast cosine similarity. If unavailable, a NumPy fallback
is used and the status endpoint reports that honestly.
"""
import logging
import time
from pathlib import Path

from app.core.config import get_settings
from app.schemas.rag import RagChunk
from app.services.rag.chunker import Chunk, chunk_document
from app.services.rag.embeddings import provider as embedding_provider
from app.services.rag.loader import list_files, load_documents
from app.services.rag.vector_store import VectorStore

logger = logging.getLogger(__name__)


class RagService:
    def __init__(self) -> None:
        self._chunks: list[Chunk] = []
        self._store: VectorStore | None = None
        self._last_reason: str = "Index has not been built."

    def _index_path(self) -> Path:
        s = get_settings()
        p = Path(s.rag_artifacts_dir)
        if not p.is_absolute():
            p = (Path.cwd() / p).resolve()
        return p / "index.npy"

    def status(self) -> dict:
        s = get_settings()
        kdir = Path(s.knowledge_base_dir)
        if not kdir.is_absolute():
            kdir = (Path.cwd() / kdir).resolve()
        files = [p.name for p in list_files()]
        idx_present = self._index_path().exists()
        backend = self._store.backend if self._store else self._detect_backend()
        ready = bool(self._chunks) and (self._store is not None)
        reason = (
            f"Indexed {len(self._chunks)} chunks from {len(files)} file(s)."
            if ready
            else self._last_reason
        )
        return {
            "ready": ready,
            "reason": reason,
            "documents": len(files),
            "chunks": len(self._chunks),
            "embedding_provider": embedding_provider.provider_name,
            "embedding_dim": embedding_provider.dim(),
            "vector_backend": backend,
            "index_path": str(self._index_path()),
            "index_present": idx_present,
            "knowledge_dir": str(kdir),
            "knowledge_dir_present": kdir.exists(),
            "files": files,
        }

    def _detect_backend(self) -> str:
        try:
            import faiss  # noqa: F401
            return "faiss"
        except ImportError:
            return "numpy"

    def reindex(self) -> dict:
        started = time.perf_counter()
        s = get_settings()

        docs = load_documents()
        if not docs:
            self._chunks = []
            self._store = None
            self._last_reason = "No .md files found in knowledge base."
            return {
                "indexed": False,
                "reason": self._last_reason,
                "documents": 0,
                "chunks": 0,
                "embedding_provider": embedding_provider.provider_name,
                "embedding_dim": embedding_provider.dim(),
                "vector_backend": self._detect_backend(),
                "index_path": str(self._index_path()),
                "duration_ms": round((time.perf_counter() - started) * 1000, 2),
            }

        chunks: list[Chunk] = []
        for doc in docs:
            chunks.extend(
                chunk_document(
                    doc_id=doc.doc_id,
                    doc_title=doc.doc_title,
                    source_path=doc.source_path,
                    text=doc.text,
                    chunk_size=s.chunk_size,
                    chunk_overlap=s.chunk_overlap,
                )
            )

        if not chunks:
            self._chunks = []
            self._store = None
            self._last_reason = "Documents loaded but no chunks produced."
            return {
                "indexed": False,
                "reason": self._last_reason,
                "documents": len(docs),
                "chunks": 0,
                "embedding_provider": embedding_provider.provider_name,
                "embedding_dim": embedding_provider.dim(),
                "vector_backend": self._detect_backend(),
                "index_path": str(self._index_path()),
                "duration_ms": round((time.perf_counter() - started) * 1000, 2),
            }

        vectors = embedding_provider.embed_many([c.text for c in chunks])
        dim = vectors.shape[1]
        store = VectorStore(dim=dim, backend=self._detect_backend())
        store.add(vectors)
        store.save(self._index_path())

        self._chunks = chunks
        self._store = store
        self._last_reason = f"Indexed {len(chunks)} chunks from {len(docs)} file(s)."

        return {
            "indexed": True,
            "reason": self._last_reason,
            "documents": len(docs),
            "chunks": len(chunks),
            "embedding_provider": embedding_provider.provider_name,
            "embedding_dim": dim,
            "vector_backend": store.backend,
            "index_path": str(self._index_path()),
            "duration_ms": round((time.perf_counter() - started) * 1000, 2),
        }

    def search(self, query: str, k: int | None = None) -> list[RagChunk]:
        s = get_settings()
        if self._store is None or not self._chunks:
            return []
        top_k = k or s.retrieval_top_k
        q = embedding_provider.embed_one(query)
        scores, indices = self._store.search(q, top_k)

        out: list[RagChunk] = []
        for score, idx in zip(scores.tolist(), indices.tolist()):
            if idx < 0 or idx >= len(self._chunks):
                continue
            if float(score) < s.retrieval_min_score:
                continue
            c = self._chunks[idx]
            out.append(
                RagChunk(
                    chunk_id=c.chunk_id,
                    doc_id=c.doc_id,
                    doc_title=c.doc_title,
                    source_path=c.source_path,
                    heading=c.heading,
                    text=c.text,
                    score=round(float(score), 4),
                )
            )
        seen: set[str] = set()
        deduped: list[RagChunk] = []
        for r in out:
            if r.doc_id in seen:
                continue
            seen.add(r.doc_id)
            deduped.append(r)
        return deduped

    def is_ready(self) -> bool:
        return bool(self._chunks) and self._store is not None


service = RagService()
