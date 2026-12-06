"""Read-only: compact versions of the retrievers from exercises 10 and 11, so this exercise can focus on
combining them. Both expose `search(query, k) -> [(doc_id, score), ...]`, best first."""
import math
import re
from collections import Counter

from embedder import Embedder, HashingEmbedder

_TOKEN = re.compile(r"[a-z0-9]+")


def tokenize(text: str) -> list[str]:
    return _TOKEN.findall(text.lower())


class BM25:
    def __init__(self, docs: dict[str, str], k1: float = 1.2, b: float = 0.75):
        self.k1, self.b = k1, b
        self.postings: dict[str, dict[str, int]] = {}
        self.doc_len = {}
        for doc_id, text in docs.items():
            tokens = tokenize(text)
            self.doc_len[doc_id] = len(tokens)
            for term, tf in Counter(tokens).items():
                self.postings.setdefault(term, {})[doc_id] = tf
        self.n_docs = len(docs)
        self.avgdl = sum(self.doc_len.values()) / max(self.n_docs, 1)

    def search(self, query: str, k: int = 10) -> list[tuple[str, float]]:
        scores: dict[str, float] = {}
        for t in set(tokenize(query)):
            posting = self.postings.get(t, {})
            idf = math.log(1 + (self.n_docs - len(posting) + 0.5) / (len(posting) + 0.5))
            for doc_id, tf in posting.items():
                norm = 1 - self.b + self.b * self.doc_len[doc_id] / self.avgdl
                scores[doc_id] = scores.get(doc_id, 0.0) + idf * tf * (self.k1 + 1) / (tf + self.k1 * norm)
        return sorted(((d, s) for d, s in scores.items() if s > 0), key=lambda x: (-x[1], x[0]))[:k]


class DenseIndex:
    """Flat (exact) cosine search over embeddings of the documents."""

    def __init__(self, docs: dict[str, str], embedder: Embedder | None = None):
        self.embedder = embedder or HashingEmbedder()
        self.ids = list(docs)
        self.vectors = dict(zip(self.ids, self.embedder.embed(list(docs.values()))))  # unit length

    def embed_query(self, query: str) -> list[float]:
        return self.embedder.embed([query])[0]

    def search(self, query: str, k: int = 10) -> list[tuple[str, float]]:
        q = self.embed_query(query)
        scored = ((i, sum(a * b for a, b in zip(q, v))) for i, v in self.vectors.items())
        return sorted(scored, key=lambda x: (-x[1], x[0]))[:k]
