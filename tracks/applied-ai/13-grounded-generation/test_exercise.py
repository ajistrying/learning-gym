import pytest

from exercise import (REFUSAL, SYSTEM_PROMPT, answer, build_request, build_search_result_request, citations_in,
                      format_context, native_citations, parse_answer, text_of, validate)
from replay import LIVE, LIVE_MODEL, ReplayClient, live_client, load
from retrieval import BM25Index, load_docs

DOCS = load_docs()
BY_ID = {d["id"]: d for d in DOCS}
INDEX = BM25Index(DOCS)
live = pytest.mark.skipif(not LIVE, reason="set GYM_LIVE=1 to call the real API (costs money)")


def chunks(*ids):
    return [BY_ID[i] for i in ids]


class TestRequest:
    def test_format_context_wraps_each_chunk_with_its_id(self):
        out = format_context(chunks("kb-11", "kb-09"))
        assert out == (
            "<documents>\n"
            f'<document id="kb-11" title="Refund policy">\n{BY_ID["kb-11"]["text"]}\n</document>\n'
            f'<document id="kb-09" title="Payment methods">\n{BY_ID["kb-09"]["text"]}\n</document>\n'
            "</documents>"
        )

    def test_system_prompt_sets_the_rules(self):
        assert REFUSAL in SYSTEM_PROMPT, "tell the model the exact refusal sentence"
        assert "[kb-" in SYSTEM_PROMPT, "show the citation format with an example id"
        assert "only" in SYSTEM_PROMPT.lower()

    def test_build_request_documents_first_then_question(self):
        req = build_request("Can I get a refund?", chunks("kb-11", "kb-07"))
        assert req["model"] == "claude-haiku-5-5" and req["max_tokens"] == 400
        assert req["system"] == SYSTEM_PROMPT
        [msg] = req["messages"]
        assert msg["role"] == "user"
        content = msg["content"]
        assert content.startswith(format_context(chunks("kb-11", "kb-07")))
        assert content.endswith("<question>Can I get a refund?</question>")

    def test_build_request_overrides(self):
        req = build_request("q", [], model="m", max_tokens=50)
        assert (req["model"], req["max_tokens"]) == ("m", 50)


class TestParse:
    def test_citations_in_order_without_duplicates(self):
        assert citations_in("A [kb-02]. B [kb-05, kb-02]. C [kb-16#1].") == ["kb-02", "kb-05", "kb-16#1"]
        assert citations_in("no citations here") == []

    def test_parse_good_answer(self):
        p = parse_answer(text_of(load("good")))
        assert p == {"text": "Monthly plans are not refundable. [kb-11]", "citations": ["kb-11"], "refused": False}

    def test_parse_refusal(self):
        p = parse_answer(text_of(load("refused")))
        assert p["refused"] is True and p["citations"] == []
        assert parse_answer("I don’t know based on the provided documents.")["refused"] is True


class TestValidate:
    def test_good_answer_has_no_issues(self):
        assert validate(parse_answer(text_of(load("good"))), chunks("kb-11", "kb-37", "kb-20")) == []

    def test_refusal_is_not_an_issue(self):
        assert validate(parse_answer(REFUSAL), chunks("kb-18")) == []

    def test_recorded_answer_citing_a_document_it_never_saw(self):
        # Naive prompt, k=1: only kb-12 was retrieved; kb-12's text mentions kb-31 and the model cited it.
        issues = validate(parse_answer(text_of(load("naive_crossref"))), chunks("kb-12"))
        assert "unknown_citation:kb-31" in issues
        assert any(i.startswith("uncited:To cancel your paid subscription") for i in issues)

    def test_recorded_answer_using_outside_knowledge(self):
        # Naive prompt that demanded "concrete steps": the Slack setup steps come from the model, not kb-26.
        issues = validate(parse_answer(text_of(load("naive_outside_knowledge"))), chunks("kb-26"))
        assert not any(i.startswith("unknown_citation") for i in issues)
        assert "uncited:Slack accepts incoming webhooks at a URL it generates for a channel." in issues

    def test_number_not_in_the_cited_document_is_flagged(self):
        text = "The Team plan allows 600 requests per minute [kb-25]. Free allows 60 [kb-25]."
        assert validate(parse_answer(text), chunks("kb-25")) == ["unsupported_number:600"]

    def test_numbers_are_checked_against_the_cited_document_only(self):
        text = "Monthly plans are not refundable, but annual ones are within 14 days [kb-06]."
        assert validate(parse_answer(text), chunks("kb-06", "kb-11")) == ["unsupported_number:14"]

    def test_thousands_separators_and_citation_ids_are_not_numbers(self):
        assert validate(parse_answer("Team includes 5000 runs per month [kb-19]."), chunks("kb-19")) == []

    def test_answer_without_any_citation(self):
        issues = validate(parse_answer("You can export to CSV."), chunks("kb-22"))
        assert issues == ["no_citations", "uncited:You can export to CSV."]


class TestAnswer:
    def test_end_to_end_with_recorded_response(self):
        client = ReplayClient("good")
        out = answer(client, INDEX, DOCS, "Can I get a refund on a monthly plan?", k=3)
        assert out["retrieved"] == ["kb-11", "kb-37", "kb-20"]
        assert out["citations"] == ["kb-11"] and out["issues"] == [] and out["refused"] is False
        [req] = client.requests
        assert req == build_request("Can I get a refund on a monthly plan?", chunks("kb-11", "kb-37", "kb-20"))

    def test_end_to_end_refusal(self):
        out = answer(ReplayClient("refused"), INDEX, DOCS, "Does Kestrel offer a discount for nonprofits?", k=3)
        assert out["refused"] is True and out["issues"] == []


class TestNativeCitations:
    def test_search_result_blocks_then_question(self):
        req = build_search_result_request("Can I pay with PayPal?", chunks("kb-09"))
        assert req["model"] == "claude-haiku-5-5" and req["max_tokens"] == 1024
        [msg] = req["messages"]
        assert msg["content"] == [
            {"type": "search_result", "source": "kb-09", "title": "Payment methods",
             "content": [{"type": "text", "text": BY_ID["kb-09"]["text"]}], "citations": {"enabled": True}},
            {"type": "text", "text": "Can I pay with PayPal?"},
        ]

    def test_native_citations_from_recorded_response(self):
        out = native_citations(load("native"))
        assert [s for _, s in out] == [[], ["kb-09"], [], ["kb-09"]]
        assert out[3][0] == "Kestrel does not accept PayPal or cryptocurrency."


@live
def test_live_grounded_answer():
    question = "How long do I have to restore a deleted card?"
    out = answer(_LiveClient(), INDEX, DOCS, question, k=3)
    assert out["refused"] or ("kb-17" in out["citations"] and not any("unknown" in i for i in out["issues"]))


class _LiveClient:
    def __init__(self):
        self._c = live_client()
        self.messages = self

    def create(self, **kwargs):
        return self._c.messages.create(**{**kwargs, "model": LIVE_MODEL})
