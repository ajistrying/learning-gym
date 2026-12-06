import pytest
from anthropic.types import Message

import replay
from exercise import (BATCH_DISCOUNT, PRICES, SYSTEM, build_requests, parse_label, report, requests_to_retry,
                      run_batch)
from fakes import RECORDED_MESSAGES, FakeBatchClient, canceled, errored, expired, succeeded

live = pytest.mark.skipif(not replay.LIVE, reason="live API test: set GYM_LIVE=1 (costs money, takes minutes)")
TICKETS = [("t-001", "I was charged twice for order 5521."),
           ("t-002", "My parcel has said 'in transit' for nine days."),
           ("t-003", "How do I send back a tent that is too small?"),
           ("t-004", "Do you sell gift cards?")]


class TestBuildRequests:
    def test_shape(self):
        reqs = build_requests(TICKETS[:2])
        assert [r["custom_id"] for r in reqs] == ["t-001", "t-002"]
        params = reqs[1]["params"]
        assert params["model"] == "claude-haiku-5-5" and params["max_tokens"] > 0
        assert params["system"] == SYSTEM
        assert params["messages"] == [{"role": "user", "content": TICKETS[1][1]}]
        assert "stream" not in params, "batch requests can't stream"

    @pytest.mark.parametrize("bad", ["", "has space", "x" * 65, "ünïcode", "a/b"])
    def test_rejects_invalid_custom_ids(self, bad):
        with pytest.raises(ValueError):
            build_requests([(bad, "hi")])

    def test_rejects_duplicates(self):
        with pytest.raises(ValueError):
            build_requests([("a", "1"), ("a", "2")])


class TestRunBatch:
    def test_recorded_batch(self):
        """Replays a real batch: 3 classified tickets and 1 request the API rejected (assistant prefill)."""
        client, sleeps = FakeBatchClient.from_recording(), []
        reqs = build_requests(TICKETS)
        outcome = run_batch(client, reqs, poll_interval=20, sleep=sleeps.append)
        assert client.created == reqs
        assert sleeps == [20] * 6, "sleep before every poll; stop polling once processing_status is 'ended'"
        assert outcome.batch.processing_status == "ended"
        assert {cid: parse_label(m) for cid, m in outcome.messages.items()} == {
            "t-001": "billing", "t-002": "shipping", "t-003": "returns"}
        assert all(isinstance(m, Message) for m in outcome.messages.values())
        assert list(outcome.failed) == ["t-004"] and "prefill" in outcome.failed["t-004"]
        assert outcome.retry == []

    def test_hundreds_of_items_with_every_kind_of_result(self):
        def outcome_for(cid):
            i = int(cid.split("-")[1])
            if i % 50 == 0:
                return errored("overloaded_error")  # server side: resubmit
            if i % 75 == 1:
                return expired()  # not processed within 24h: resubmit
            if i == 7:
                return canceled()
            if i % 100 == 2:
                return errored("invalid_request_error", "bad params")  # the request is wrong: don't resubmit
            return succeeded(RECORDED_MESSAGES[i % 3])
        tickets = [(f"t-{i}", f"ticket {i}") for i in range(300)]
        reqs = build_requests(tickets)
        outcome = run_batch(FakeBatchClient(outcome_for), reqs, sleep=lambda s: None)
        assert sorted(outcome.retry) == sorted(["t-0", "t-50", "t-100", "t-150", "t-200", "t-250",
                                                "t-1", "t-76", "t-151", "t-226", "t-7"])
        assert sorted(outcome.failed) == ["t-102", "t-2", "t-202"]
        assert len(outcome.messages) == 300 - 11 - 3
        assert [r["custom_id"] for r in requests_to_retry(reqs, outcome)] == \
            [c for c, _ in tickets if c in set(outcome.retry)], "resubmit the original requests, in order"

    def test_gives_up_after_max_polls(self):
        sleeps = []
        with pytest.raises(TimeoutError):
            run_batch(FakeBatchClient(lambda c: expired(), in_progress_polls=99), build_requests(TICKETS),
                      max_polls=3, sleep=sleeps.append)
        assert len(sleeps) == 3


def test_parse_label_is_forgiving():
    msg = Message.model_validate(RECORDED_MESSAGES[0])
    assert parse_label(msg) == "billing"
    assert parse_label(msg.model_copy(update={"content": [msg.content[0].model_copy(update={"text": " Shipping.\n"})]})) == "shipping"
    assert parse_label(msg.model_copy(update={"content": [msg.content[0].model_copy(update={"text": "I think it's billing"})]})) == "other"


def test_report_on_the_recorded_batch():
    outcome = run_batch(FakeBatchClient.from_recording(), build_requests(TICKETS), sleep=lambda s: None)
    r = report(outcome)
    msgs = [Message.model_validate(m) for m in RECORDED_MESSAGES]
    inp, out = sum(m.usage.input_tokens for m in msgs), sum(m.usage.output_tokens for m in msgs)
    p = PRICES["claude-haiku-5-5"]
    standard = (inp * p["input"] + out * p["output"]) / 1e6
    assert r["total"] == 4 and r["succeeded"] == 3 and r["failed"] == 1 and r["to_retry"] == 0
    assert r["input_tokens"] == inp and r["output_tokens"] == out
    assert r["standard_cost_usd"] == pytest.approx(standard), "errored requests aren't billed"
    assert r["batch_cost_usd"] == pytest.approx(standard * BATCH_DISCOUNT)
    assert r["wall_seconds"] == pytest.approx(103.32, abs=0.01), "ended_at - created_at of the real batch"


@live
def test_live_batch():
    outcome = run_batch(replay.live_client(), build_requests(TICKETS[:2], model=replay.LIVE_MODEL),
                        poll_interval=10, max_polls=180)
    assert set(outcome.messages) | set(outcome.retry) == {"t-001", "t-002"}
    assert report(outcome, model=replay.LIVE_MODEL)["wall_seconds"] > 0
