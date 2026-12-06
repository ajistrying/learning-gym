import json
import math
from pathlib import Path

import pytest
from anthropic.types import Message

from exercise import (evaluate, hybrid_search, llm_rerank, matches, mmr, ndcg_at_k, recall_at_k, reciprocal_rank,
                      rrf)
from replay import LIVE, LIVE_MODEL, ReplayClient, live_client
from retrieval import BM25, DenseIndex

HERE = Path(__file__).parent
CORPUS = json.loads((HERE / "corpus.json").read_text())
QUERIES = json.loads((HERE / "queries.json").read_text())
DOCS = {a["id"]: a["title"] + "\n" + a["body"] for a in CORPUS}
META = {a["id"]: {"category": a["category"], "updated": a["updated"]} for a in CORPUS}
HAIKU = "claude-haiku-5-5"  # the fixtures were recorded on Haiku 5.5
live = pytest.mark.skipif(not LIVE, reason="live API test: set GYM_LIVE=1 (costs money)")


@pytest.fixture(scope="module")
def retrievers():
    return [BM25(DOCS), DenseIndex(DOCS)]


def fake_message(text: str) -> Message:
    return Message.model_validate({
        "id": "msg_fake", "type": "message", "role": "assistant", "model": HAIKU, "stop_reason": "end_turn",
        "stop_sequence": None, "content": [{"type": "text", "text": text}],
        "usage": {"input_tokens": 10, "output_tokens": 10}})


class Fixed:
    """A retriever that returns a fixed ranking and remembers the k it was asked for."""

    def __init__(self, ids):
        self.ids, self.asked = ids, []

    def search(self, query, k=10):
        self.asked.append(k)
        return [(d, 1.0 / (i + 1)) for i, d in enumerate(self.ids[:k])]


# ---------- RRF ----------

def test_rrf_hand_computed():
    res = rrf([["a", "b", "c"], ["b", "c", "d"]])
    assert [d for d, _ in res] == ["b", "c", "a", "d"]
    scores = dict(res)
    assert scores["b"] == pytest.approx(1 / 62 + 1 / 61)
    assert scores["c"] == pytest.approx(1 / 63 + 1 / 62)
    assert scores["a"] == pytest.approx(1 / 61) and scores["d"] == pytest.approx(1 / 63)


def test_rrf_k_and_ties():
    assert [d for d, _ in rrf([["x", "y"], ["y", "x"]])] == ["x", "y"], "equal fused scores break ties by id"
    small_k = dict(rrf([["a", "b"]], k=1))
    assert small_k["a"] == pytest.approx(1 / 2) and small_k["b"] == pytest.approx(1 / 3)
    assert rrf([]) == [] and rrf([[], []]) == []


# ---------- filters + hybrid ----------

def test_matches():
    m = {"category": "payments", "updated": "2026-05-11"}
    assert matches(m, {"category": "payments"})
    assert not matches(m, {"category": "billing"})
    assert matches(m, {"category": ["billing", "payments"]}), "a list means 'any of these'"
    assert not matches(m, {"category": "payments", "updated": "2026-01-01"}), "all conditions must hold"
    assert not matches(m, {"owner": "ana"}), "a missing field never matches"
    assert matches(m, {})


def test_hybrid_fuses_with_rrf_and_respects_depth():
    a, b = Fixed(["d1", "d2", "d3", "d4"]), Fixed(["d3", "d1", "d9"])
    assert hybrid_search("q", [a, b], k=3, depth=20) == ["d1", "d3", "d2"]
    assert a.asked == [20] and b.asked == [20], "ask each retriever for `depth` results, then cut to k after fusion"
    assert hybrid_search("q", [a, b], k=2, depth=1) == ["d1", "d3"]


def test_hybrid_filters_before_fusion():
    a, b = Fixed(["d1", "d2", "d3"]), Fixed(["d3", "d2", "d1"])
    meta = {"d1": {"lang": "en"}, "d2": {"lang": "de"}, "d3": {"lang": "en"}}
    assert hybrid_search("q", [a, b], where={"lang": "en"}, meta=meta) == ["d1", "d3"]


def test_hybrid_filter_on_corpus(retrievers):
    res = hybrid_search("how do refunds work", retrievers, k=5, where={"category": "billing"}, meta=META)
    assert res and all(META[d]["category"] == "billing" for d in res)
    assert res[0] == "cancel-subscription"


# ---------- MMR ----------

def test_mmr_trades_relevance_for_diversity():
    q = [1.0, 0.0, 0.0]
    cands = [("a", [1.0, 0.10, 0.0]), ("a_dup", [1.0, 0.11, 0.0]), ("b", [0.8, 0.0, 0.6]), ("c", [0.0, 1.0, 0.0])]
    assert mmr(q, cands, k=3, lambda_=1.0) == ["a", "a_dup", "b"], "lambda=1: pure relevance"
    # step 2 at lambda=0.5: a_dup = 0.5*0.995 - 0.5*1.000 = -0.003, b = 0.5*0.8 - 0.5*0.796 = +0.002
    assert mmr(q, cands, k=3, lambda_=0.5) == ["a", "b", "a_dup"], "the diverse result jumps over the near-duplicate"
    assert mmr(q, cands, k=4, lambda_=0.3)[1] == "c", "too little weight on relevance pulls in off-topic results"
    assert len(mmr(q, cands, k=10)) == 4 and mmr(q, [], k=3) == []


# ---------- metrics ----------

def test_recall_and_reciprocal_rank():
    ranked = ["x", "a", "y", "b"]
    assert recall_at_k(ranked, {"a", "b"}, 2) == 0.5
    assert recall_at_k(ranked, {"a", "b"}, 4) == 1.0
    assert recall_at_k(ranked, set(), 4) == 0.0
    assert reciprocal_rank(ranked, {"a", "b"}) == 0.5, "1 / rank of the FIRST relevant result"
    assert reciprocal_rank(ranked, {"z"}) == 0.0


def test_ndcg_hand_computed():
    grades = {"a": 2, "b": 1}
    # DCG = (2^1-1)/log2(2) + (2^2-1)/log2(3) = 1 + 1.8928; ideal = 3/1 + 1/log2(3) = 3.6309
    assert ndcg_at_k(["b", "a"], grades, 2) == pytest.approx((1 + 3 / math.log2(3)) / (3 + 1 / math.log2(3)))
    assert ndcg_at_k(["a", "b"], grades, 2) == pytest.approx(1.0)
    assert ndcg_at_k(["x", "a"], grades, 1) == 0.0
    assert ndcg_at_k(["a"], {}, 5) == 0.0
    assert ndcg_at_k(["a", "x", "b"], grades, 5) < 1.0, "a gap before 'b' costs something"


def test_evaluate_averages_over_queries():
    qs = [{"query": "q1", "relevant": {"a": 2}}, {"query": "q2", "relevant": {"b": 1, "z": 0}}]
    runs = {"q1": ["a", "x"], "q2": ["x", "b"]}
    m = evaluate(lambda q: runs[q], qs, k=5)
    assert m["recall@5"] == 1.0, "grade 0 means 'not relevant'"
    assert m["mrr"] == pytest.approx((1 + 0.5) / 2)
    assert m["ndcg@5"] == pytest.approx((1 + 1 / math.log2(3)) / 2)


def test_hybrid_beats_each_retriever_on_ranking_quality(retrievers):
    bm, dense = retrievers
    lex = evaluate(lambda q: [d for d, _ in bm.search(q, 10)], QUERIES, k=5)
    den = evaluate(lambda q: [d for d, _ in dense.search(q, 10)], QUERIES, k=5)
    hyb = evaluate(lambda q: hybrid_search(q, retrievers, k=10), QUERIES, k=5)
    assert hyb["mrr"] > max(lex["mrr"], den["mrr"])
    assert hyb["ndcg@5"] > max(lex["ndcg@5"], den["ndcg@5"])
    assert hyb["mrr"] == pytest.approx(0.931, abs=1e-3) and hyb["ndcg@5"] == pytest.approx(0.831, abs=1e-3)


# ---------- LLM reranking ----------

RERANK_CASES = [
    ("rerank_rate_limit", "too many requests error from the API", "api-rate-limits"),
    ("rerank_translated", "translated invoices", "invoice-pdf-language"),
    ("rerank_accounting", "sync payments to my accounting software", "quickbooks-integration"),
]


def candidates(retrievers, query):
    return [(d, DOCS[d][:500]) for d in hybrid_search(query, retrievers, k=8)]


@pytest.mark.parametrize("fixture, query, best", RERANK_CASES)
def test_llm_rerank_moves_best_answer_to_top(retrievers, fixture, query, best):
    cands = candidates(retrievers, query)
    assert [d for d, _ in cands].index(best) > 0, "first stage did not rank it first"
    client = ReplayClient(fixture)
    out = llm_rerank(client, query, cands)
    assert out[0] == best
    assert sorted(out) == sorted(d for d, _ in cands), "a permutation of the candidates: nothing added or lost"
    (req,) = client.requests
    assert req["model"] == HAIKU and req["max_tokens"] <= 2000
    prompt = json.dumps(req["messages"])
    assert query in prompt and all(d in prompt for d, _ in cands), "Claude must see the query and every id"


def test_llm_rerank_ignores_thinking_blocks(retrievers):
    out = llm_rerank(ReplayClient("rerank_translated"), "translated invoices",
                     candidates(retrievers, "translated invoices"))
    assert out[0] == "invoice-pdf-language", "real response: a thinking block comes before the text"


def test_llm_rerank_is_robust_to_messy_replies():
    cands = [("a", "A"), ("b", "B"), ("c", "C")]
    out = llm_rerank(ReplayClient(fake_message('Here you go:\n["b", "zzz", "b", 7]')), "q", cands)
    assert out == ["b", "a", "c"], "drop unknown ids and duplicates, then append the missing ones in input order"
    assert llm_rerank(ReplayClient(fake_message("I think b is best.")), "q", cands) == ["a", "b", "c"], \
        "no parseable list: fall back to the first-stage order instead of crashing"


@live
def test_live_rerank(retrievers):
    _, query, best = RERANK_CASES[0]
    assert llm_rerank(live_client(), query, candidates(retrievers, query), model=LIVE_MODEL)[0] == best
