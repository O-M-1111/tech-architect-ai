"""
Embeddings with two backends:

    deterministic (default) - hash-based, no API key, reproducible.
        Not semantically strong. Only ensures the pipeline runs offline.

    openai - real semantic embeddings via text-embedding-3-small.
"""
import hashlib
import logging

import numpy as np

from app.core.config import get_settings

logger = logging.getLogger(__name__)


def _l2_normalize(v: np.ndarray) -> np.ndarray:
    n = np.linalg.norm(v)
    if n <= 0:
        return v
    return v / n


def _tokenize(text: str) -> list[str]:
    return [t for t in "".join(c.lower() if c.isalnum() else " " for c in text).split() if t]


def _deterministic_vector(text: str, dim: int) -> np.ndarray:
    vec = np.zeros(dim, dtype=np.float32)
    tokens = [t for t in _tokenize(text) if t]
    if not tokens:
        return _l2_normalize(vec)
    for tok in tokens:
        h = int(hashlib.blake2b(tok.encode(), digest_size=8).hexdigest(), 16)
        idx = h % dim
        sign = 1.0 if (h >> 8) % 2 == 0 else -1.0
        vec[idx] += sign
    return _l2_normalize(vec)


class EmbeddingProvider:
    @property
    def provider_name(self) -> str:
        return get_settings().embedding_provider.strip().lower()

    def dim(self) -> int:
        s = get_settings()
        if self.provider_name == "openai":
            return 1536
        return s.embedding_dim

    def embed_one(self, text: str) -> np.ndarray:
        if self.provider_name == "openai":
            return self._openai([text])[0]
        return _deterministic_vector(text, self.dim())

    def embed_many(self, texts: list[str]) -> np.ndarray:
        if not texts:
            return np.zeros((0, self.dim()), dtype=np.float32)
        if self.provider_name == "openai":
            return self._openai(texts)
        return np.vstack([_deterministic_vector(t, self.dim()) for t in texts])

    def _openai(self, texts: list[str]) -> np.ndarray:
        try:
            import httpx
        except ImportError:
            raise RuntimeError("httpx is not installed; cannot use openai embeddings.")

        s = get_settings()
        if not s.llm_api_key:
            raise RuntimeError("EMBEDDING_PROVIDER=openai requires LLM_API_KEY to be set.")
        headers = {
            "Authorization": f"Bearer {s.llm_api_key}",
            "Content-Type": "application/json",
        }
        payload = {"model": s.embedding_model, "input": texts}
        with httpx.Client(timeout=s.llm_timeout_seconds) as client:
            r = client.post("https://api.openai.com/v1/embeddings", headers=headers, json=payload)
        if r.status_code >= 400:
            raise RuntimeError(f"OpenAI embeddings returned status {r.status_code}.")
        body = r.json()
        data = sorted(body["data"], key=lambda d: d["index"])
        arr = np.array([d["embedding"] for d in data], dtype=np.float32)
        return np.vstack([_l2_normalize(v) for v in arr])


provider = EmbeddingProvider()
