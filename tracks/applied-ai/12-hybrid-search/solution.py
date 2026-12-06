import json
import math
import re

Vector = list[float]

# ---------- fusion and filters ----------


def rrf(rankings: list[list[str]], k: int = 60) -> list[tuple[str, float]]:
    scores: dict[str, float] = {}
    for ranking in rankings:
        for rank, doc_id in enumerate(ranking, start=1):
            scores[doc_id] = scores.get(doc_id, 0.0) + 1 / (k + rank)
    return sorted(scores.items(), key=lambda x: (-x[1], x[0]))


def matches(meta: dict, where: dict) -> bool:
    for key, want in where.items():
        have = meta.get(key)
        if isinstance(want, (list, tuple, set, frozenset)):
            if have not in want:
                return False
        elif have != want:
            return False
    return True


def hybrid_search(query: str, retrievers: list, k: int = 10, depth: int = 50,
                  where: dict | None = None, meta: dict[str, dict] | None = None) -> list[str]:
    rankings = []
    for r in retrievers:
        ids = [d for d, _ in r.search(query, depth)]
        if where:
            ids = [d for d in ids if matches(meta[d], where)]
        rankings.append(ids)
    return [d for d, _ in rrf(rankings)][:k]


# ---------- diversity ----------


def _cos(a: Vector, b: Vector) -> float:
    na, nb = math.sqrt(sum(x * x for x in a)), math.sqrt(sum(x * x for x in b))
    return sum(x * y for x, y in zip(a, b)) / (na * nb) if na and nb else 0.0


def mmr(query_vec: Vector, candidates: list[tuple[str, Vector]], k: int, lambda_: float = 0.7) -> list[str]:
    rel = {i: _cos(query_vec, v) for i, v in candidates}
    left = list(candidates)
    picked: list[tuple[str, Vector]] = []
    while left and len(picked) < k:
        def value(c):
            redundancy = max((_cos(c[1], p[1]) for p in picked), default=0.0)
            return lambda_ * rel[c[0]] - (1 - lambda_) * redundancy
        best = max(left, key=value)  # max() keeps the first of equal values: ties go to the earlier candidate
        picked.append(best)
        left.remove(best)
    return [i for i, _ in picked]


# ---------- metrics ----------


def recall_at_k(ranked: list[str], relevant: set[str], k: int) -> float:
    return len(set(ranked[:k]) & relevant) / len(relevant) if relevant else 0.0


def reciprocal_rank(ranked: list[str], relevant: set[str]) -> float:
    return next((1 / r for r, d in enumerate(ranked, start=1) if d in relevant), 0.0)


def ndcg_at_k(ranked: list[str], grades: dict[str, int], k: int) -> float:
    dcg = lambda gs: sum((2 ** g - 1) / math.log2(i + 2) for i, g in enumerate(gs))
    ideal = dcg(sorted(grades.values(), reverse=True)[:k])
    return dcg([grades.get(d, 0) for d in ranked[:k]]) / ideal if ideal else 0.0


def evaluate(search, queries: list[dict], k: int = 5) -> dict[str, float]:
    totals = {f"recall@{k}": 0.0, "mrr": 0.0, f"ndcg@{k}": 0.0}
    for q in queries:
        ranked, grades = search(q["query"]), q["relevant"]
        relevant = {d for d, g in grades.items() if g > 0}
        totals[f"recall@{k}"] += recall_at_k(ranked, relevant, k)
        totals["mrr"] += reciprocal_rank(ranked, relevant)
        totals[f"ndcg@{k}"] += ndcg_at_k(ranked, grades, k)
    return {m: v / len(queries) for m, v in totals.items()}


# ---------- LLM reranking ----------

RERANK_SYSTEM = ("You rank help-center articles by how well they answer a user's question. "
                 "Reply with only a JSON array of the article ids, most relevant first.")


def llm_rerank(client, query: str, docs: list[tuple[str, str]], model: str = "claude-haiku-5-5") -> list[str]:
    listing = "\n".join(f'<doc id="{d}">\n{text}\n</doc>' for d, text in docs)
    msg = client.messages.create(
        model=model, max_tokens=1000, system=RERANK_SYSTEM, output_config={"effort": "low"},
        messages=[{"role": "user", "content": f"<question>{query}</question>\n\n{listing}"}],
    )
    original = [d for d, _ in docs]
    text = "".join(b.text for b in msg.content if b.type == "text")
    try:
        ranked = json.loads(re.search(r"\[.*?\]", text, re.S).group(0))
    except (AttributeError, ValueError):
        return original  # unparseable reply: keep the first-stage order rather than fail the search
    known, out = set(original), []
    for d in ranked:
        if isinstance(d, str) and d in known and d not in out:
            out.append(d)
    return out + [d for d in original if d not in out]
