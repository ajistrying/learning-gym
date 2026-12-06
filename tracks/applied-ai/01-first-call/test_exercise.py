import pytest
from anthropic.types import RefusalStopDetails, ToolUseBlock

from exercise import PRICES, Refused, Reply, Truncated, UnexpectedStop, ask, cost_usd, text_of
from replay import LIVE, LIVE_MODEL, ReplayClient, live_client, load

HAIKU = "claude-haiku-5-5"  # the fixtures were recorded on Haiku 5.5
live = pytest.mark.skipif(not LIVE, reason="live API test: set GYM_LIVE=1 (costs money)")


def test_request_anatomy():
    client = ReplayClient("capital")
    ask(client, "What is the capital of Australia?", system="Answer in one short sentence.", model=HAIKU,
        max_tokens=200)
    (req,) = client.requests
    assert req["model"] == HAIKU and req["max_tokens"] == 200
    assert req["system"] == "Answer in one short sentence.", "system prompt goes in the top-level `system` param"
    assert req["messages"] == [{"role": "user", "content": "What is the capital of Australia?"}]


def test_no_system_key_when_none():
    client = ReplayClient("capital")
    ask(client, "What is the capital of Australia?", model=HAIKU)
    assert "system" not in client.requests[0], "omit `system` entirely; don't send system=None"
    assert client.requests[0]["model"] == HAIKU


def test_default_model_is_opus():
    client = ReplayClient("capital")
    ask(client, "hi")
    assert client.requests[0]["model"] == "claude-opus-5-5"


def test_reply_end_turn():
    r = ask(ReplayClient("capital"), "What is the capital of Australia?", model=HAIKU)
    assert isinstance(r, Reply)
    assert r.text == "The capital of Australia is Canberra."
    assert (r.stop_reason, r.input_tokens, r.output_tokens) == ("end_turn", 29, 15)
    assert r.cost_usd == pytest.approx((29 * 0.10 + 15 * 0.50) / 1e6)


def test_text_of_skips_thinking_block():
    msg = load("thinking")
    assert msg.content[0].type == "thinking", "real response: the first block is NOT text"
    assert text_of(msg) == "$0.05"


def test_thinking_tokens_are_billed_as_output():
    msg = load("thinking")
    assert cost_usd(HAIKU, msg.usage) == pytest.approx((57 * 0.10 + 59 * 0.50) / 1e6)


def test_cost_per_model_and_unknown_model():
    usage = load("capital").usage
    assert cost_usd("claude-opus-5-5", usage) == pytest.approx((29 * 4 + 15 * 20) / 1e6)
    assert set(PRICES) >= {"claude-opus-5-5", "claude-sonnet-5-5", "claude-haiku-5-5"}
    with pytest.raises(KeyError):
        cost_usd("gpt-4o", usage)


def test_max_tokens_raises_truncated_with_partial():
    with pytest.raises(Truncated) as e:
        ask(ReplayClient("truncated"), "Name ten European capitals, comma separated.", model=HAIKU, max_tokens=12)
    assert e.value.partial == "London, Paris, Berlin,"


def test_refusal_raises_with_category():
    # Synthetic: a real response with the refusal fields swapped in (we don't try to trigger safety classifiers).
    refused = load("capital").model_copy(update={
        "stop_reason": "refusal", "content": [],
        "stop_details": RefusalStopDetails(type="refusal", category="cyber", explanation=None)})
    with pytest.raises(Refused) as e:
        ask(ReplayClient(refused), "...", model=HAIKU)
    assert e.value.category == "cyber"


def test_refusal_without_details():
    refused = load("capital").model_copy(update={"stop_reason": "refusal", "content": [], "stop_details": None})
    with pytest.raises(Refused) as e:
        ask(ReplayClient(refused), "...", model=HAIKU)
    assert e.value.category is None


def test_tool_use_is_unexpected_here():
    msg = load("capital").model_copy(update={
        "stop_reason": "tool_use",
        "content": [ToolUseBlock(type="tool_use", id="toolu_01", name="search", input={"q": "x"})]})
    with pytest.raises(UnexpectedStop) as e:
        ask(ReplayClient(msg), "...", model=HAIKU)
    assert e.value.stop_reason == "tool_use"


def test_stop_sequence_is_a_normal_finish():
    msg = load("capital").model_copy(update={"stop_reason": "stop_sequence", "stop_sequence": "###"})
    assert ask(ReplayClient(msg), "...", model=HAIKU).text == "The capital of Australia is Canberra."


@live
def test_live_round_trip():
    r = ask(live_client(), "What is 2 + 2? Reply with just the number.", model=LIVE_MODEL, max_tokens=200)
    assert "4" in r.text and r.stop_reason == "end_turn"
    assert r.input_tokens > 0 and r.cost_usd > 0
