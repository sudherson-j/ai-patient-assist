"""Optional vector store using sentence-transformers for embeddings.
Falls back to a simple in-memory embedding using whitespace token counts.
"""
from typing import List, Optional
import numpy as np

try:
    from sentence_transformers import SentenceTransformer
    _MODEL = SentenceTransformer("all-MiniLM-L6-v2")
except Exception:
    _MODEL = None

_embeddings: Optional[np.ndarray] = None
_docs: List[str] = []


def index(docs: List[str]):
    global _docs, _embeddings
    _docs = docs[:]
    if _MODEL:
        embs = _MODEL.encode(_docs, convert_to_numpy=True)
        _embeddings = embs.astype(float)
    else:
        # simple bag-of-words count vector (vocab limited to words in docs)
        vocab = {}
        rows = []
        for d in _docs:
            row = {}
            for w in d.lower().split():
                vocab[w] = vocab.get(w, len(vocab))
                row[vocab[w]] = row.get(vocab[w], 0) + 1
            rows.append(row)
        mat = np.zeros((len(_docs), max(vocab.values()) + 1 if vocab else 0), dtype=float)
        for i, row in enumerate(rows):
            for idx, cnt in row.items():
                mat[i, idx] = cnt
        _embeddings = mat


def query(q: str, k: int = 3) -> List[str]:
    if not _docs or _embeddings is None:
        return []
    if _MODEL:
        qv = _MODEL.encode([q], convert_to_numpy=True)[0].astype(float)
    else:
        # convert to same vocab space — naive: split and count words present in docs
        qv = np.zeros(_embeddings.shape[1], dtype=float)
        for w in q.lower().split():
            # find index by checking first doc vocabulary (approx)
            for i, d in enumerate(_docs):
                words = d.lower().split()
                if w in words:
                    # increment position of first occurrence to approximate
                    idx = words.index(w)
                    if idx < qv.shape[0]:
                        qv[idx] += 1
                        break
    # cosine similarity
    emb = _embeddings
    dot = emb @ qv
    qnorm = np.linalg.norm(qv) + 1e-9
    norms = np.linalg.norm(emb, axis=1) + 1e-9
    sims = dot / (norms * qnorm)
    idxs = np.argsort(-sims)[:k]
    return [(_docs[i], float(sims[i])) for i in idxs if sims[i] > 0]
