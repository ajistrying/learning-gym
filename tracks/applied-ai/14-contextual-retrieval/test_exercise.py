import json
from pathlib import Path

import pytest

from exercise import (CONTEXT_SYSTEM, REWRITE_SYSTEM, cache_read_share, contextualize, mrr, multi_query_search,
                      parse_queries, recall_at_k, retrieval_gain, rewrite_and_search, rewrite_request,
                      situate_request, split_guide, with_context)
from replay import LIVE, LIVE_MODEL, ReplayClient, live_client
from retrieval import BM25Index, load_docs

GUIDES = load_docs()
LABELED = json.loads((Path(__file__).parent / "labeled_queries.json").read_text())
PLAIN = [c for g in GUIDES for c in split_guide(g)]
live = pytest.mark.skipif(not LIVE, reason="set GYM_LIVE=1 to call the real API (costs money)")

GUESTS = ([{"role": "user", "content": "How do I invite a client to one of our boards?"},
           {"role": "assistant", "content": "Open the board, choose Share, enter their email address and pick Guest as the role."}],
          "How many of them can we have?")
TOKENS = ([{"role": "user", "content": "I need to call the Kestrel API from our billing script. How do I authenticate?"},
           {"role": "assistant", "content": "Create a personal access token in Profile > API tokens and send it as a Bearer token in the Authorization header."}],
          "What if one gets leaked?")


def fixtures_for(guide):
    return [f"ctx_{c['id'].replace('#', '_')}" for c in split_guide(guide)]


def contextualize_all():
    chunks, messages = [], []
    for g in GUIDES:
        c, m = contextualize(ReplayClient(*fixtures_for(g)), g)
        chunks += c
        messages += m
    return chunks, messages


class TestSituate:
    def test_document_block_is_cached_and_chunk_follows(self):
        req = situate_request("DOC", "CHUNK")
        assert req["model"] == "claude-haiku-5-5" and req["max_tokens"] == 150
        assert req["system"] == CONTEXT_SYSTEM
        [msg] = req["messages"]
        assert msg["role"] == "user"
        assert msg["content"] == [
            {"type": "text", "text": "<document>\nDOC\n</document>", "cache_control": {"type": "ephemeral"}},
            {"type": "text", "text": "<chunk>\nCHUNK\n</chunk>"},
        ]

    def test_contextualize_one_call_per_chunk_with_identical_prefix(self):
        guide = GUIDES[0]
        client = ReplayClient(*fixtures_for(guide))
        chunks, messages = contextualize(client, guide)
        assert [c["id"] for c in chunks] == ["g1#0", "g1#1", "g1#2", "g1#3"]
        assert len(client.requests) == 4 and len(messages) == 4
        prefixes = {json.dumps([r["system"], r["messages"][0]["content"][0]]) for r in client.requests}
        assert len(prefixes) == 1, "every call must share the exact same cached prefix"
        assert [r["messages"][0]["content"][1]["text"] for r in client.requests] == [
            f"<chunk>\n{c['text']}\n</chunk>" for c in split_guide(guide)]
        assert chunks[3]["context"].startswith("This chunk is from the Kestrel help center guide on guest accounts")
        assert chunks[3]["text"] == split_guide(guide)[3]["text"] and chunks[3]["doc_id"] == "g1"

    def test_recorded_usage_shows_cache_reads_after_the_first_call(self):
        _, messages = contextualize(ReplayClient(*fixtures_for(GUIDES[0])), GUIDES[0])
        assert messages[0].usage.cache_creation_input_tokens > 0
        assert all(m.usage.cache_read_input_tokens > 0 for m in messages[1:])
        assert cache_read_share(messages) == pytest.approx(2004 / (2004 + 668 + 151 + 149 + 118 + 141))

    def test_cache_read_share_of_nothing_is_zero(self):
        assert cache_read_share([]) == 0.0


class TestRetrievalGain:
    def test_with_context_prepends_context(self):
        out = with_context([{"id": "g9#0", "doc_id": "g9", "text": "body", "context": "ctx"}])
        assert out == [{"id": "g9#0", "text": "ctx\n\nbody"}]

    def test_recall_and_mrr_on_plain_chunks(self):
        index = BM25Index(PLAIN)
        assert recall_at_k(index, LABELED, 1) == pytest.approx(2 / 9)
        assert recall_at_k(index, LABELED, 3) == pytest.approx(8 / 9)
        assert mrr(index, LABELED) == pytest.approx(0.5)

    def test_mrr_counts_a_miss_as_zero(self):
        index = BM25Index(PLAIN)
        assert mrr(index, [{"query": "zebra", "gold": "g1#0"}]) == 0.0

    def test_contextual_chunks_lift_recall_at_1(self):
        chunks, _ = contextualize_all()
        gain = retrieval_gain(PLAIN, with_context(chunks), LABELED, k=1)
        assert gain["recall_before"] == pytest.approx(2 / 9)
        assert gain["recall_after"] == pytest.approx(7 / 9)
        assert gain["gain"] == pytest.approx(5 / 9)
        assert gain["mrr_before"] == pytest.approx(0.5) and gain["mrr_after"] == pytest.approx(31 / 36)


class TestQueryRewriting:
    def test_rewrite_request_shows_the_conversation(self):
        history, followup = GUESTS
        req = rewrite_request(history, followup)
        assert req["system"] == REWRITE_SYSTEM and req["max_tokens"] == 120
        content = req["messages"][0]["content"]
        assert content == (
            "<conversation>\nuser: How do I invite a client to one of our boards?\n"
            "assistant: Open the board, choose Share, enter their email address and pick Guest as the role.\n"
            "</conversation>\n<last_message>How many of them can we have?</last_message>"
        )

    def test_parse_queries(self):
        assert parse_queries("<query> a </query>\n<query>b</query><query> </query>") == ["a", "b"]
        assert parse_queries("no tags") == []

    def test_multi_query_search_fuses_rankings(self):
        index = BM25Index(PLAIN)
        assert multi_query_search(index, ["API token leaked in a public repository"], 2) == ["g2#3", "g2#0"]
        fused = multi_query_search(index, ["guest limit", "remove a guest from the workspace"], 3)
        assert fused[0] in {"g1#0", "g1#3"} and len(fused) == 3

    def test_rewritten_follow_up_finds_what_the_raw_one_misses(self):
        index = BM25Index(with_context(contextualize_all()[0]))
        for (history, followup), name, gold in [(GUESTS, "rewrite_guests", "g1#3"), (TOKENS, "rewrite_tokens", "g2#3")]:
            assert gold not in multi_query_search(index, [followup], 3)
            client = ReplayClient(name)
            out = rewrite_and_search(client, index, history, followup, k=3)
            assert client.requests == [rewrite_request(history, followup)]
            assert len(out["queries"]) == 3 and gold in out["results"]

    def test_falls_back_to_the_raw_message_without_tags(self):
        from anthropic.types import Message
        msg = Message.model_validate({"id": "m", "type": "message", "role": "assistant", "model": "x",
                                      "content": [{"type": "text", "text": "Sorry"}], "stop_reason": "end_turn",
                                      "stop_sequence": None, "usage": {"input_tokens": 1, "output_tokens": 1}})
        out = rewrite_and_search(ReplayClient(msg), BM25Index(PLAIN), [], "API token leaked", k=1)
        assert out["queries"] == ["API token leaked"] and out["results"] == ["g2#0"]


@live
def test_live_situate_one_chunk():
    guide = GUIDES[1]
    chunk = split_guide(guide)[2]
    msg = live_client().messages.create(**{**situate_request(guide["text"], chunk["text"]), "model": LIVE_MODEL})
    text = "".join(b.text for b in msg.content if b.type == "text").lower()
    assert "token" in text
