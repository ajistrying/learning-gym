import json
import math
import random
import time
from pathlib import Path

import pytest

from exercise import BM25, TfIdf, tokenize

CORPUS = json.loads((Path(__file__).parent / "corpus.json").read_text())
DOCS = {a["id"]: a["title"] + "\n" + a["body"] for a in CORPUS}
TOY = {"d1": "the cat sat on the mat", "d2": "the dog sat", "d3": "cat cat cat dog"}  # lengths 6, 3, 4


def ids(results):
    return [d for d, _ in results]


def test_tokenize():
    assert tokenize("Retry-After: 429 Too Many Requests!") == ["retry", "after", "429", "too", "many", "requests"]
    assert tokenize("E1042 customer_currency_mismatch") == ["e1042", "customer", "currency", "mismatch"]
    assert tokenize("  ") == []


def test_inverted_index_shape():
    bm = BM25(TOY)
    assert bm.postings["cat"] == {"d1": 1, "d3": 3}, "postings: term -> {doc_id: term frequency}"
    assert bm.postings["the"] == {"d1": 2, "d2": 1}
    assert bm.doc_len == {"d1": 6, "d2": 3, "d3": 4}
    assert bm.n_docs == 3 and bm.avgdl == pytest.approx(13 / 3)


def test_idf_hand_computed():
    bm = BM25(TOY)
    assert bm.idf("cat") == pytest.approx(math.log(1.6))       # n=2: ln(1 + (3-2+0.5)/(2+0.5))
    assert bm.idf("mat") == pytest.approx(math.log(1 + 2.5 / 1.5))
    assert bm.idf("zebra") == pytest.approx(math.log(1 + 3.5 / 0.5)), "unseen term: n = 0"
    assert bm.idf("the") > 0, "this IDF variant never goes negative, even for very common terms"


def test_bm25_scores_hand_computed():
    bm = BM25(TOY)
    # d1: tf=1, |d|=6 -> 0.4700 * 1*2.2 / (1 + 1.2*(0.25 + 0.75*6/4.333)) = 0.40611
    assert bm.score("cat", "d1") == pytest.approx(0.406106, abs=1e-5)
    assert bm.score("cat", "d3") == pytest.approx(0.750956, abs=1e-5)
    assert bm.score("cat", "d2") == 0
    assert bm.score("cat cat CAT", "d3") == pytest.approx(0.750956, abs=1e-5), "repeated query terms count once"
    assert bm.score("cat dog", "d3") == pytest.approx(bm.score("cat", "d3") + bm.score("dog", "d3"))


def test_search_ranking_and_ties():
    bm = BM25(TOY)
    res = bm.search("cat dog")
    assert ids(res) == ["d3", "d2", "d1"]
    assert res[0][1] == pytest.approx(1.236230, abs=1e-5)
    assert bm.search("sat", k=5) == sorted(bm.search("sat", k=5), key=lambda x: (-x[1], x[0]))
    assert bm.search("cat", k=1) == [("d3", pytest.approx(0.750956, abs=1e-5))]
    assert bm.search("zebra") == [] and bm.search("") == [], "only documents with score > 0"
    tie = BM25({"b": "red fox", "a": "red fox", "c": "blue"})
    assert ids(tie.search("fox")) == ["a", "b"], "equal scores break ties by doc id"


def test_k1_saturation_and_b_length_normalization():
    stuffed = BM25({"x": "refund " * 50, "y": "refund policy", "z": "other words here"})
    bound = stuffed.idf("refund") * (stuffed.k1 + 1)
    assert stuffed.score("refund", "x") < bound, "term frequency saturates: score never exceeds idf*(k1+1)"
    binary = BM25(TOY, k1=0)
    assert binary.score("cat", "d1") == pytest.approx(binary.score("cat", "d3")), "k1=0: only presence matters"
    flat = BM25({"short": "cat", "long": "cat " + "filler " * 30, "o": "dog"}, b=0)
    assert flat.score("cat", "short") == pytest.approx(flat.score("cat", "long")), "b=0: no length normalization"
    normed = BM25({"short": "cat", "long": "cat " + "filler " * 30, "o": "dog"})
    assert normed.score("cat", "short") > normed.score("cat", "long")


def test_tfidf_cosine_hand_computed():
    tf = TfIdf(TOY)
    assert tf.idf["cat"] == pytest.approx(math.log(4 / 3) + 1), "smoothed idf: ln((1+N)/(1+df)) + 1"
    res = tf.search("cat dog")
    assert ids(res) == ["d3", "d2", "d1"]
    assert res[0][1] == pytest.approx(4 / math.sqrt(20)), "cosine of (1,1) and (3,1) when idf(cat) == idf(dog)"
    assert tf.search("zebra") == []


@pytest.mark.parametrize("query, top", [
    ("verify webhook signature", "webhook-signatures"),
    ("how long does a refund take", "refund-a-payment"),
    ("E1042", "api-error-codes"),
    ("429 rate limit retry", "api-rate-limits"),
    ("2FA lost phone", "two-factor-authentication"),
    ("cancel my subscription", "cancel-subscription"),
])
def test_corpus_rankings(query, top):
    assert BM25(DOCS).search(query, k=3)[0][0] == top
    assert TfIdf(DOCS).search(query, k=3)[0][0] == top


def test_bm25_and_tfidf_disagree_on_corpus():
    bm, tf = BM25(DOCS), TfIdf(DOCS)
    q = "customer paid too much"
    assert ids(bm.search(q, 2)) != ids(tf.search(q, 2))
    assert "record-manual-payment" not in ids(bm.search(q, 3)), \
        "the right article says 'overpayments': no shared words, so lexical search misses it"


def test_search_uses_the_inverted_index():
    rng = random.Random(7)
    vocab = [f"w{i}" for i in range(5000)]
    docs = {f"doc{i}": " ".join(rng.choice(vocab) for _ in range(6)) for i in range(40_000)}
    bm = BM25(docs)
    queries = [f"{rng.choice(vocab)} {rng.choice(vocab)}" for _ in range(200)]
    t = time.perf_counter()
    for q in queries:
        bm.search(q, k=5)
    took = time.perf_counter() - t
    assert took < 1.0, f"200 queries over 40k docs took {took:.2f}s: walk the postings, don't score every doc"
