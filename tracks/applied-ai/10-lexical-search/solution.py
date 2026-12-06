import math
import re
from collections import Counter

_TOKEN = re.compile(r"[a-z0-9]+")


def tokenize(text: str) -> list[str]:
    return _TOKEN.findall(text.lower())


def _top(scores: dict[str, float], k: int) -> list[tuple[str, float]]:
    return sorted(((d, s) for d, s in scores.items() if s > 0), key=lambda x: (-x[1], x[0]))[:k]


class BM25:
    def __init__(self, docs: dict[str, str], k1: float = 1.2, b: float = 0.75):
        self.k1, self.b = k1, b
        self.postings: dict[str, dict[str, int]] = {}
        self.doc_len: dict[str, int] = {}
        for doc_id, text in docs.items():
            tokens = tokenize(text)
            self.doc_len[doc_id] = len(tokens)
            for term, tf in Counter(tokens).items():
                self.postings.setdefault(term, {})[doc_id] = tf
        self.n_docs = len(docs)
        self.avgdl = sum(self.doc_len.values()) / self.n_docs if self.n_docs else 0.0

    def idf(self, term: str) -> float:
        n = len(self.postings.get(term, {}))
        return math.log(1 + (self.n_docs - n + 0.5) / (n + 0.5))

    def _term_score(self, term: str, doc_id: str, tf: int) -> float:
        norm = 1 - self.b + self.b * self.doc_len[doc_id] / self.avgdl
        return self.idf(term) * tf * (self.k1 + 1) / (tf + self.k1 * norm)

    def score(self, query: str, doc_id: str) -> float:
        return sum(self._term_score(t, doc_id, self.postings[t][doc_id])
                   for t in set(tokenize(query)) if doc_id in self.postings.get(t, {}))

    def search(self, query: str, k: int = 10) -> list[tuple[str, float]]:
        scores: dict[str, float] = {}
        for t in set(tokenize(query)):
            for doc_id, tf in self.postings.get(t, {}).items():
                scores[doc_id] = scores.get(doc_id, 0.0) + self._term_score(t, doc_id, tf)
        return _top(scores, k)


class TfIdf:
    def __init__(self, docs: dict[str, str]):
        counts = {d: Counter(tokenize(t)) for d, t in docs.items()}
        df = Counter(t for c in counts.values() for t in c)
        n = len(docs)
        self.idf = {t: math.log((1 + n) / (1 + f)) + 1 for t, f in df.items()}
        self.vectors = {d: {t: tf * self.idf[t] for t, tf in c.items()} for d, c in counts.items()}
        self.norms = {d: math.sqrt(sum(w * w for w in v.values())) for d, v in self.vectors.items()}

    def search(self, query: str, k: int = 10) -> list[tuple[str, float]]:
        q = {t: tf * self.idf[t] for t, tf in Counter(tokenize(query)).items() if t in self.idf}
        qn = math.sqrt(sum(w * w for w in q.values()))
        if not qn:
            return []
        scores = {d: sum(w * v.get(t, 0.0) for t, w in q.items()) / (qn * self.norms[d])
                  for d, v in self.vectors.items() if self.norms[d]}
        return _top(scores, k)
