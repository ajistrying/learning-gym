import json

import pytest
from anthropic.types import RefusalStopDetails

import replay
from exercise import stream_reply
from replay import FIXTURES, ReplayClient, load

live = pytest.mark.skipif(not replay.LIVE, reason="live API test: set GYM_LIVE=1 (costs money)")
CHUNKS = json.loads((FIXTURES / "story.chunks.json").read_text())  # the real text deltas, as they arrived


class FakeClock:
    def __init__(self):
        self.now = 100.0

    def __call__(self):
        return self.now


def test_streams_each_chunk_to_the_ui_and_accumulates():
    client, seen = ReplayClient("story"), []
    result = stream_reply(client, "Why does streaming feel faster?", seen.append)
    assert seen == CHUNKS, "forward every text delta to the callback, in order, as it arrives"
    final = load("story")
    assert result.text == final.content[0].text
    assert result.stop_reason == "end_turn" and result.output_tokens == final.usage.output_tokens
    assert not (result.cancelled or result.refused or result.truncated)
    req = client.requests[0]
    assert req["messages"] == [{"role": "user", "content": "Why does streaming feel faster?"}]
    assert req["model"] == "claude-haiku-5-5" and req["max_tokens"] > 0


def test_time_to_first_token_uses_the_injected_clock():
    clock, client = FakeClock(), ReplayClient("story")

    def network(i):  # 0.4s until the first chunk, then 20ms between chunks
        clock.now += 0.4 if i == 0 else 0.02
    client.on_chunk = network
    result = stream_reply(client, "q", lambda _: None, clock=clock)
    assert result.ttft == pytest.approx(0.4)
    assert result.total_seconds == pytest.approx(0.4 + 0.02 * (len(CHUNKS) - 1))


def test_max_tokens_is_reported_as_truncated():
    result = stream_reply(ReplayClient("truncated"), "Write 200 words", lambda _: None, max_tokens=30)
    assert result.stop_reason == "max_tokens" and result.truncated
    assert result.text == load("truncated").content[0].text


def test_refusal_discards_the_partial_text():
    # Synthesized from a real message: a refusal can arrive after some text was already streamed.
    refusal = load("story").model_copy(update={
        "stop_reason": "refusal", "stop_details": RefusalStopDetails(type="refusal", category=None, explanation="declined")})
    seen = []
    result = stream_reply(ReplayClient(refusal), "q", seen.append)
    assert seen, "text still streams before the refusal is known"
    assert result.refused and result.stop_reason == "refusal"
    assert result.text == "", "don't keep refused text (the UI should replace what it showed)"


def test_cancel_mid_stream_stops_reading():
    client, seen = ReplayClient("story"), []
    result = stream_reply(client, "q", seen.append, should_cancel=lambda: len(seen) >= 3)
    stream = client.last_stream
    assert len(seen) == 3 and result.text == "".join(CHUNKS[:3])
    assert result.cancelled and result.stop_reason is None
    assert stream.consumed < len(CHUNKS), "stop pulling chunks once cancelled"
    assert stream.closed, "close the stream (leave the `with` block) to free the connection"
    assert not stream.final_message_called, "get_final_message() would read the rest of the stream first"


@live
def test_live_stream():
    seen = []
    result = stream_reply(replay.live_client(), "Count from 1 to 20, comma separated.", seen.append,
                          model=replay.LIVE_MODEL)
    assert result.stop_reason == "end_turn" and len(seen) > 1
    assert "".join(seen) == result.text and "20" in result.text
    assert 0 < result.ttft <= result.total_seconds
