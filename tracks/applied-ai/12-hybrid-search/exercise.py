Vector = list[float]

# ---------- fusion and filters ----------


def rrf(rankings: list[list[str]], k: int = 60) -> list[tuple[str, float]]:
    """Reciprocal Rank Fusion: sum of 1 / (k + rank) over the rankings (rank starts at 1). Best first, ties by id."""
    raise NotImplementedError


def matches(meta: dict, where: dict) -> bool:
    """Every condition holds: meta[key] == value, or meta[key] in value when value is a list/tuple/set."""
    raise NotImplementedError


def hybrid_search(query: str, retrievers: list, k: int = 10, depth: int = 50,
                  where: dict | None = None, meta: dict[str, dict] | None = None) -> list[str]:
    """Ask each retriever for `depth` results, drop ids whose meta doesn't match `where`, fuse with rrf, top k ids."""
    raise NotImplementedError


# ---------- diversity ----------


def mmr(query_vec: Vector, candidates: list[tuple[str, Vector]], k: int, lambda_: float = 0.7) -> list[str]:
    """Maximal Marginal Relevance: greedily pick lambda*sim(q, d) - (1-lambda)*max sim(d, already picked)."""
    raise NotImplementedError


# ---------- metrics ----------


def recall_at_k(ranked: list[str], relevant: set[str], k: int) -> float:
    raise NotImplementedError


def reciprocal_rank(ranked: list[str], relevant: set[str]) -> float:
    raise NotImplementedError


def ndcg_at_k(ranked: list[str], grades: dict[str, int], k: int) -> float:
    raise NotImplementedError


def evaluate(search, queries: list[dict], k: int = 5) -> dict[str, float]:
    """Mean {"recall@k", "mrr", "ndcg@k"} of search(query) -> ranked ids over [{"query", "relevant": {id: grade}}]."""
    raise NotImplementedError


# ---------- LLM reranking ----------


def llm_rerank(client, query: str, docs: list[tuple[str, str]], model: str = "claude-haiku-5-5") -> list[str]:
    """Ask Claude to order the (id, text) candidates by relevance; return a permutation of their ids."""
    raise NotImplementedError
