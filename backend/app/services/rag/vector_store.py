"""
Thin FAISS wrapper with NumPy fallback.

Both backends store L2-normalized vectors, so inner product == cosine similarity.
"""
import logging
from pathlib import Path

import numpy as np

logger = logging.getLogger(__name__)


def _try_import_faiss():
    try:
        import faiss  # type: ignore
        return faiss
    except ImportError:
        return None


class VectorStore:
    def __init__(self, dim: int, backend: str) -> None:
        self.dim = dim
        self.backend = backend
        self._faiss = _try_import_faiss() if backend == "faiss" else None
        if backend == "faiss" and self._faiss is None:
            self.backend = "numpy"
        if self.backend == "faiss" and self._faiss is not None:
            self.index = self._faiss.IndexFlatIP(dim)
        else:
            self.matrix = np.zeros((0, dim), dtype=np.float32)

    def add(self, vectors: np.ndarray) -> None:
        if vectors.shape[0] == 0:
            return
        if self.backend == "faiss" and self._faiss is not None:
            self.index.add(vectors.astype(np.float32))
        else:
            self.matrix = np.vstack([self.matrix, vectors.astype(np.float32)])

    def reset(self) -> None:
        if self.backend == "faiss" and self._faiss is not None:
            self.index = self._faiss.IndexFlatIP(self.dim)
        else:
            self.matrix = np.zeros((0, self.dim), dtype=np.float32)

    def search(self, q: np.ndarray, k: int) -> tuple[np.ndarray, np.ndarray]:
        if q.ndim == 1:
            q = q.reshape(1, -1)
        q = q.astype(np.float32)

        if self.backend == "faiss" and self._faiss is not None:
            if self.index.ntotal == 0:
                return np.array([]), np.array([], dtype=int)
            scores, idxs = self.index.search(q, k)
            return scores[0], idxs[0]

        if self.matrix.shape[0] == 0:
            return np.array([]), np.array([], dtype=int)
        sims = self.matrix @ q[0]
        k = min(k, sims.shape[0])
        top = np.argpartition(-sims, k - 1)[:k]
        top = top[np.argsort(-sims[top])]
        return sims[top], top

    def save(self, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        np.save(path, self._snapshot())

    def load(self, path: Path) -> bool:
        if not path.exists():
            return False
        try:
            arr = np.load(path, allow_pickle=False)
        except Exception:
            return False
        if arr.shape[1] != self.dim:
            return False
        self.reset()
        self.add(arr)
        return True

    def _snapshot(self) -> np.ndarray:
        if self.backend == "faiss" and self._faiss is not None:
            if self.index.ntotal == 0:
                return np.zeros((0, self.dim), dtype=np.float32)
            return self.index.reconstruct_n(0, self.index.ntotal)
        return self.matrix.copy()

    def size(self) -> int:
        if self.backend == "faiss" and self._faiss is not None:
            return int(self.index.ntotal)
        return int(self.matrix.shape[0])
