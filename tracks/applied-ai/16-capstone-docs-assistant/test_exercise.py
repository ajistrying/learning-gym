import pytest

from exercise import PRICES, SYSTEM_PROMPT, Answer, Config, DocsAssistant, estimate_cost
from replay import LIVE, LIVE_MODEL, ReplayClient, live_client, load
from retrieval import load_docs

DOCS = load_docs()
live = pytest.mark.skipif(not LIVE, reason="set GYM_LIVE=1 to call the real API (costs money)")
CASES = [
    {"id": "refund", "question": "Can I get a refund on a monthly plan?", "gold_doc_ids": ["kb-11"]},
    {"id": "invites", "question": "How long do invitations stay valid?", "gold_doc_ids": ["kb-03"]},
    {"id": "nonprofit", "question": "Does Kestrel offer a discount for nonprofits?", "gold_doc_ids": []},
]


def assistant(*fixtures, **config):
    return DocsAssistant(ReplayClient(*fixtures), DOCS, Config(**config))


class TestLevel1:
    def test_chunks_have_ids_doc_ids_and_titles(self):
        a = assistant()
        assert len(a.chunks) == 56
        first = a.chunks[0]
        assert first["id"] == "kb-01#0" and first["doc_id"] == "kb-01" and first["title"] == "Creating a workspace"
        assert first["text"].split() == DOCS[0]["text"].split()[:40]
        assert a.chunks[1]["text"].split()[:10] == DOCS[0]["text"].split()[30:40], "chunks overlap by 10 words"

    def test_chunk_size_is_a_knob(self):
        assert len(assistant(chunk_size=200, overlap=0).chunks) == len(DOCS)
        assert len(assistant(chunk_size=20, overlap=5).chunks) > 56

    def test_retrieve_returns_top_k_chunks(self):
        hits = assistant().retrieve("Can I get a refund on a monthly plan?")
        assert [c["id"] for c in hits] == ["kb-11#1", "kb-11#0", "kb-37#0"]
        assert set(hits[0]) >= {"id", "doc_id", "title", "text"}

    def test_k_is_a_knob(self):
        assert [c["id"] for c in assistant(k=1).retrieve("How long do invitations stay valid?")] == ["kb-22#1"]


class TestLevel2:
    def test_hybrid_fixes_the_lexical_near_miss(self):
        q = "How long do invitations stay valid?"
        assert assistant(k=1, hybrid=True).retrieve(q)[0]["id"] == "kb-03#0"

    def test_hybrid_survives_a_typo_that_bm25_cannot_match(self):
        assert assistant(hybrid=False).retrieve("invitaton expiry") == []
        assert assistant(hybrid=True).retrieve("invitaton expiry")[0]["doc_id"] == "kb-03"

    def test_upsert_adds_and_replaces_documents(self):
        a = assistant()
        a.upsert_document({"id": "kb-99", "title": "Nonprofit discount",
                           "text": "Registered nonprofits get 50% off the Team plan. Apply from Settings > Billing."})
        assert a.retrieve("nonprofit discount")[0]["doc_id"] == "kb-99"
        a.upsert_document({"id": "kb-99", "title": "Nonprofit discount", "text": "The nonprofit program has ended."})
        assert [c["text"] for c in a.chunks if c["doc_id"] == "kb-99"] == ["The nonprofit program has ended."]

    def test_remove_document(self):
        a = assistant()
        assert a.remove_document("kb-11") is True
        assert all(c["doc_id"] != "kb-11" for c in a.retrieve("refund monthly plan"))
        assert a.remove_document("kb-11") is False

    def test_does_not_mutate_the_callers_docs(self):
        docs = [dict(d) for d in DOCS[:3]]
        a = DocsAssistant(None, docs)
        a.remove_document(docs[0]["id"])
        assert len(docs) == 3


class TestLevel3:
    def test_ask_builds_a_grounded_request(self):
        a = assistant("ask_refund")
        a.ask("Can I get a refund on a monthly plan?")
        [req] = a.client.requests
        assert req["model"] == "claude-haiku-5-5" and req["max_tokens"] == 400 and req["system"] == SYSTEM_PROMPT
        content = req["messages"][0]["content"]
        assert content.startswith('<documents>\n<document id="kb-11#1" title="Refund policy">\n')
        assert content.endswith("</documents>\n\n<question>Can I get a refund on a monthly plan?</question>")
        assert content.count("<document id=") == 3

    def test_answer_with_citations(self):
        ans = assistant("ask_refund").ask("Can I get a refund on a monthly plan?")
        assert isinstance(ans, Answer)
        assert ans.citations == ["kb-11#0", "kb-11#1"] and ans.refused is False and ans.issues == []
        assert ans.retrieved_ids == ["kb-11#1", "kb-11#0", "kb-37#0"]
        assert ans.usage == {"input_tokens": 434, "output_tokens": 50, "cache_creation_input_tokens": 0,
                             "cache_read_input_tokens": 0}
        assert ans.cost_usd == pytest.approx((434 * 0.10 + 50 * 0.50) / 1e6)

    def test_refusal(self):
        ans = assistant("ask_nonprofit").ask("Does Kestrel offer a discount for nonprofits?")
        assert ans.refused is True and ans.citations == [] and ans.issues == []

    def test_flags_unknown_citations_and_unsupported_numbers(self):
        msg = load("ask_invites").model_copy(deep=True)
        msg.content[0].text = "Invitations expire after 14 days [kb-03#0]. See also [kb-31#0]."
        ans = DocsAssistant(ReplayClient(msg), DOCS).ask("How long do invitations stay valid?")
        assert ans.issues == ["unknown_citation:kb-31#0", "unsupported_number:14"]

    def test_truncation_is_an_issue(self):
        msg = load("ask_invites").model_copy(update={"stop_reason": "max_tokens"})
        ans = DocsAssistant(ReplayClient(msg), DOCS).ask("How long do invitations stay valid?")
        assert ans.issues == ["truncated"]

    def test_estimate_cost_prices_cache_tokens(self):
        usage = {"input_tokens": 1000, "output_tokens": 200, "cache_creation_input_tokens": 2000,
                 "cache_read_input_tokens": 10000}
        inp, out = PRICES["claude-haiku-5-5"]
        expected = (1000 * inp + 2000 * inp * 1.25 + 10000 * inp * 0.10 + 200 * out) / 1e6
        assert estimate_cost("claude-haiku-5-5", usage) == pytest.approx(expected)
        with pytest.raises(KeyError):
            estimate_cost("unknown-model", usage)


class TestLevel4:
    def test_evaluate_end_to_end(self):
        a = assistant("ask_refund", "ask_invites", "ask_nonprofit")
        rep = a.evaluate(CASES)
        assert len(a.client.requests) == 3
        assert [r["id"] for r in rep["results"]] == ["refund", "invites", "nonprofit"]
        assert rep["results"][2]["recall"] is None
        assert rep["recall"] == 1.0 and rep["refusal_accuracy"] == 1.0 and rep["grounded_rate"] == 1.0
        costs = [(434 * 0.10 + 50 * 0.50) / 1e6, (423 * 0.10 + 82 * 0.50) / 1e6, (493 * 0.10 + 14 * 0.50) / 1e6]
        assert rep["mean_cost_usd"] == pytest.approx(sum(costs) / 3)

    def test_recall_is_measured_on_documents_not_chunks(self):
        a = assistant("ask_invites", k=1)
        rep = a.evaluate([CASES[1]])
        assert rep["results"][0]["recall"] == 0.0 and rep["recall"] == 0.0  # k=1 BM25 picks kb-22#1

    def test_wrong_refusal_counts_against_refusal_accuracy(self):
        rep = assistant("ask_nonprofit").evaluate([{**CASES[1], "id": "x"}])
        assert rep["refusal_accuracy"] == 0.0 and rep["grounded_rate"] == 1.0


@live
def test_live_ask():
    a = DocsAssistant(live_client(), DOCS, Config(model=LIVE_MODEL, hybrid=True))
    ans = a.ask("How many backup codes do I get when I enable two-factor authentication?")
    assert ans.refused or any(c.startswith("kb-29") for c in ans.citations)
    assert ans.cost_usd > 0
