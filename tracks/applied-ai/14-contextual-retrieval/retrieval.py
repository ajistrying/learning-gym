"""Read-only support module: a compact, deterministic retrieval toolkit (you built the real versions in 09-12).

- load_docs(name): a JSON corpus next to this file (here guides.json: long Kestrel guides), a list of {"id", "title", "text"}.
- BM25Index(items).search(query, k): lexical ranking, returns [(id, score)] best first.
- TrigramIndex(items).search(query, k): character-trigram TF-IDF cosine, a stand-in for dense retrieval
  (tolerant of typos and word forms, no API calls).
- rrf(rankings, k=60): reciprocal rank fusion of several ranked id lists.
- chunk_words(text, size, overlap): split text into word windows.

`items` are dicts with "id" and "text" (an optional "title" is indexed too; other keys are ignored).
"""
import json
import math
import re
from collections import Counter
from pathlib import Path

HERE = Path(__file__).parent
STOP = set("a an and are as at be by can do does for from has have how i if in is it its my of on or so that the "
           "their them they this to was we what when where which who will with you your".split())


def load_docs(name: str = "guides.json") -> list[dict]:
    return json.loads((HERE / name).read_text())


def _full(item: dict) -> str:
    return f"{item.get('title', '')} {item['text']}"


def tokenize(text: str) -> list[str]:
    words = re.findall(r"[a-z0-9]+", text.lower())
    return [w[:-1] if len(w) > 3 and w.endswith("s") and not w.endswith("ss") else w for w in words if w not in STOP]


class BM25Index:
    def __init__(self, items: list[dict], k1: float = 1.5, b: float = 0.75):
        self.ids = [it["id"] for it in items]
        self.tfs = [Counter(tokenize(_full(it))) for it in items]
        self.lens = [sum(tf.values()) for tf in self.tfs]
        self.avg = sum(self.lens) / max(len(self.lens), 1)
        df = Counter(t for tf in self.tfs for t in tf)
        n = len(items)
        self.idf = {t: math.log(1 + (n - d + 0.5) / (d + 0.5)) for t, d in df.items()}
        self.k1, self.b = k1, b

    def search(self, query: str, k: int = 5) -> list[tuple[str, float]]:
        q = tokenize(query)
        scored = []
        for id_, tf, ln in zip(self.ids, self.tfs, self.lens):
            s = sum(self.idf[t] * tf[t] * (self.k1 + 1) / (tf[t] + self.k1 * (1 - self.b + self.b * ln / self.avg))
                    for t in q if t in tf)
            if s > 0:
                scored.append((id_, round(s, 6)))
        return sorted(scored, key=lambda x: (-x[1], x[0]))[:k]


def _grams(text: str) -> Counter:
    out = Counter()
    for w in tokenize(text):
        w = f" {w} "
        out.update(w[i:i + 3] for i in range(len(w) - 2))
    return out


class TrigramIndex:
    def __init__(self, items: list[dict]):
        self.ids = [it["id"] for it in items]
        grams = [_grams(_full(it)) for it in items]
        df = Counter(g for gs in grams for g in gs)
        n = len(items)
        self.idf = {g: math.log((1 + n) / (1 + d)) + 1 for g, d in df.items()}
        self.vecs = [self._norm({g: c * self.idf[g] for g, c in gs.items()}) for gs in grams]

    @staticmethod
    def _norm(v: dict) -> dict:
        n = math.sqrt(sum(x * x for x in v.values())) or 1.0
        return {g: x / n for g, x in v.items()}

    def search(self, query: str, k: int = 5) -> list[tuple[str, float]]:
        q = self._norm({g: c * self.idf.get(g, 0.0) for g, c in _grams(query).items()})
        scored = [(id_, round(sum(w * v.get(g, 0.0) for g, w in q.items()), 6)) for id_, v in zip(self.ids, self.vecs)]
        return sorted([s for s in scored if s[1] > 0], key=lambda x: (-x[1], x[0]))[:k]


def rrf(rankings: list[list[str]], k: int = 60) -> list[str]:
    scores: dict[str, float] = {}
    for ranking in rankings:
        for rank, id_ in enumerate(ranking, start=1):
            scores[id_] = scores.get(id_, 0.0) + 1 / (k + rank)
    return sorted(scores, key=lambda i: (-scores[i], i))


def chunk_words(text: str, size: int, overlap: int = 0) -> list[str]:
    if size <= 0 or not 0 <= overlap < size:
        raise ValueError("need size > 0 and 0 <= overlap < size")
    words = text.split()
    step = size - overlap
    return [" ".join(words[i:i + size]) for i in range(0, max(len(words) - overlap, 1), step)]
