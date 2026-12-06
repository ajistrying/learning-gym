def tokenize(text: str) -> list[str]:
    """Lowercase, then the runs of [a-z0-9]."""
    raise NotImplementedError


class BM25:
    def __init__(self, docs: dict[str, str], k1: float = 1.2, b: float = 0.75):
        # build: self.k1, self.b, self.postings (term -> {doc_id: tf}), self.doc_len, self.n_docs, self.avgdl
        raise NotImplementedError

    def idf(self, term: str) -> float:
        raise NotImplementedError

    def score(self, query: str, doc_id: str) -> float:
        raise NotImplementedError

    def search(self, query: str, k: int = 10) -> list[tuple[str, float]]:
        raise NotImplementedError


class TfIdf:
    def __init__(self, docs: dict[str, str]):
        # build: self.idf (term -> weight), plus whatever you need for cosine similarity
        raise NotImplementedError

    def search(self, query: str, k: int = 10) -> list[tuple[str, float]]:
        raise NotImplementedError
