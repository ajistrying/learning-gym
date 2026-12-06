import json
import math
import random
import time
from pathlib import Path

import pytest

from embedder import Embedder, HashingEmbedder
from exercise import FlatIndex, LSHIndex, cosine, normalize, recall_at_k

CORPUS = json.loads((Path(__file__).parent / "corpus.json").read_text())


def clustered(seed=1, n=3000, dim=32, clusters=60, spread=0.35, n_queries=30):
    """Realistic-ish embeddings: points scattered around topic centers (uniform random vectors have no neighbours)."""
    rng = random.Random(seed)
    centers = [[rng.gauss(0, 1) for _ in range(dim)] for _ in range(clusters)]

    def point():
        c = rng.choice(centers)
        return [x + rng.gauss(0, spread) for x in c]

    vecs = [point() for _ in range(n)]
    return [f"v{i}" for i in range(n)], vecs, [point() for _ in range(n_queries)]


IDS, VECS, QUERIES = clustered()


@pytest.fixture(scope="module")
def flat():
    f = FlatIndex()
    f.add(IDS, VECS)
    return f


@pytest.fixture(scope="module")
def exact(flat):
    return [[i for i, _ in flat.search(q, 10)] for q in QUERIES]


def lsh_quality(n_bits, n_tables, exact, seed=0):
    idx = LSHIndex(dim=32, n_bits=n_bits, n_tables=n_tables, seed=seed)
    idx.add(IDS, VECS)
    recalls, cands = [], []
    for q, e in zip(QUERIES, exact):
        recalls.append(recall_at_k([i for i, _ in idx.search(q, 10)], e))
        cands.append(idx.last_candidates)
    return sum(recalls) / len(recalls), sum(cands) / len(cands) / len(IDS)


# ---------- basics ----------

def test_normalize_and_cosine():
    assert normalize([3, 4]) == pytest.approx([0.6, 0.8])
    assert cosine([1, 0], [0, 5]) == pytest.approx(0)
    assert cosine([1, 2], [2, 4]) == pytest.approx(1), "cosine ignores length"
    assert cosine([1, 0], [-1, 0]) == pytest.approx(-1)
    with pytest.raises(ValueError):
        normalize([0, 0])


def test_flat_index_exact_search():
    f = FlatIndex()
    f.add(["east", "north", "northeast", "west"], [[1, 0], [0, 1], [3, 3], [-2, 0]])
    assert len(f) == 4
    res = f.search([10, 1], k=2)
    assert [i for i, _ in res] == ["east", "northeast"]
    assert res[0][1] == pytest.approx(cosine([10, 1], [1, 0])), "scores are cosine similarities"
    assert [i for i, _ in f.search([0, 1], k=10)] == ["north", "northeast", "east", "west"]
    assert f.vectors[2] == pytest.approx([math.sqrt(0.5)] * 2), "store vectors normalized: dot product == cosine"
    with pytest.raises(ValueError):
        f.add(["a"], [[1, 0], [0, 1]])


def test_flat_ties_break_by_id():
    f = FlatIndex()
    f.add(["b", "a", "c"], [[1, 0], [2, 0], [0, 1]])
    assert [i for i, _ in f.search([1, 0], k=2)] == ["a", "b"]


def test_recall_at_k():
    assert recall_at_k(["a", "b", "x"], ["a", "b", "c"]) == pytest.approx(2 / 3)
    assert recall_at_k(["c", "b", "a"], ["a", "b", "c"]) == 1.0, "order doesn't matter for recall"
    assert recall_at_k([], ["a"]) == 0.0
    assert recall_at_k([], []) == 1.0


# ---------- embedder + corpus ----------

def test_hashing_embedder_satisfies_protocol():
    e: Embedder = HashingEmbedder(dim=64)
    v1, v2 = e.embed(["refund", "refund"])
    assert len(v1) == 64 and v1 == v2 and math.isclose(sum(x * x for x in v1), 1.0)


@pytest.mark.parametrize("query, top", [
    ("how long until a refund shows up on my card", "refund-a-payment"),
    ("verify webhook signatures", "webhook-signatures"),
    ("invoice numbering restarts each year", "invoice-numbering"),
    ("refunds", "refund-a-payment"),
    ("reset two factor", "two-factor-authentication"),
])
def test_dense_search_over_corpus(query, top):
    emb = HashingEmbedder()
    f = FlatIndex()
    f.add([a["id"] for a in CORPUS], emb.embed([a["title"] + "\n" + a["body"] for a in CORPUS]))
    assert f.search(emb.embed([query])[0], k=3)[0][0] == top


# ---------- LSH ----------

def test_lsh_returns_true_cosines_of_its_candidates():
    idx = LSHIndex(dim=32, n_bits=4, n_tables=4, seed=0)
    idx.add(IDS[:200], VECS[:200])
    assert len(idx) == 200
    q = QUERIES[0]
    res = idx.search(q, k=5)
    assert 0 < len(res) <= 5 and idx.last_candidates >= len(res)
    by_id = dict(zip(IDS, VECS))
    for i, s in res:
        assert s == pytest.approx(cosine(q, by_id[i])), "rerank candidates with the exact cosine"
    assert [s for _, s in res] == sorted((s for _, s in res), reverse=True)


def test_lsh_is_deterministic_for_a_seed():
    a, b = LSHIndex(32, 8, 4, seed=3), LSHIndex(32, 8, 4, seed=3)
    a.add(IDS[:500], VECS[:500])
    b.add(IDS[:500], VECS[:500])
    assert a.search(QUERIES[1], 10) == b.search(QUERIES[1], 10)


def test_lsh_recall_and_work_saved(exact):
    recall, frac = lsh_quality(n_bits=8, n_tables=8, exact=exact)
    assert recall >= 0.85, f"mean recall@10 {recall:.2f}: expected >= 0.85 with 8 bits x 8 tables"
    assert frac <= 0.2, f"scanned {frac:.0%} of the index per query: LSH should look at a small fraction"


def test_lsh_knobs_trade_recall_for_speed(exact):
    one_table, _ = lsh_quality(8, 1, exact)
    eight_tables, frac_8 = lsh_quality(8, 8, exact)
    assert one_table < eight_tables, "more tables = more chances to collide with true neighbours = higher recall"
    _, frac_12 = lsh_quality(12, 8, exact)
    assert frac_12 < frac_8, "more bits = smaller buckets = fewer candidates"


def test_lsh_queries_faster_than_brute_force(flat):
    idx = LSHIndex(32, 8, 8, seed=0)
    idx.add(IDS, VECS)
    t = time.perf_counter()
    for q in QUERIES:
        flat.search(q, 10)
    brute = time.perf_counter() - t
    t = time.perf_counter()
    for q in QUERIES:
        idx.search(q, 10)
    approx = time.perf_counter() - t
    assert approx < brute / 2, f"LSH {approx * 1000:.0f}ms vs brute force {brute * 1000:.0f}ms"
