"""Simple RAG module: ingest documents and retrieve best matches.

Behavior:
- If LangChain + OpenAI embeddings are available and `OPENAI_API_KEY` is set, uses them.
- Otherwise falls back to a simple token-overlap retriever.

API:
- `index_documents(docs: list[str])`
- `query_documents(q: str, k: int=3) -> list[str]`
"""
import os
from typing import List, Tuple

_docs: List[str] = []
_doc_tokens: List[set] = []

# Try to use vector store if available
try:
    from .vector_store import index as vs_index, query as vs_query
    _HAS_VS = True
except Exception:
    _HAS_VS = False


def index_documents(docs: List[str]):
    """Index a list of documents for retrieval."""
    global _docs, _doc_tokens
    _docs = docs[:]
    _doc_tokens = [set(d.lower().split()) for d in _docs]
    if _HAS_VS:
        try:
            vs_index(_docs)
        except Exception:
            pass


def _fallback_query(q: str, k: int = 3) -> List[Tuple[float, str]]:
    q_tokens = set(q.lower().split())
    scores = []
    for doc, tokens in zip(_docs, _doc_tokens):
        overlap = len(q_tokens & tokens)
        scores.append((float(overlap), doc))
    scores.sort(key=lambda x: x[0], reverse=True)
    return scores[:k]


def query_documents(q: str, k: int = 3) -> List[str]:
    """Return top-k retrieved documents (strings).

    For now, this uses a simple overlap-based retriever. If you have
    OpenAI/Embeddings available, this can be swapped in.
    """
    if not _docs:
        return []
    # If vector store available, use it
    if _HAS_VS:
        try:
            vs_res = vs_query(q, k)
            # vs_query returns list of (doc, score)
            return [d for d, s in vs_res]
        except Exception:
            pass
    # Simple fallback
    top = _fallback_query(q, k)
    return [doc for score, doc in top if score > 0]
