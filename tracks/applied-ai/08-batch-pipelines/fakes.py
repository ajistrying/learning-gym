"""An in-memory stand-in for `client.messages.batches` that returns the SDK's real types.

A real batch takes minutes to hours, so tests can't wait on one. The shapes below match the API docs and the
recorded fixtures (`fixtures/batch_*.json`, `batch_results.jsonl`: a real 4-request batch, one of them invalid).
"""
import json
from pathlib import Path

from anthropic.types.messages import MessageBatch, MessageBatchIndividualResponse

FIXTURES = Path(__file__).parent / "fixtures"
RECORDED = [json.loads(line) for line in (FIXTURES / "batch_results.jsonl").read_text().splitlines() if line]
RECORDED_MESSAGES = [r["result"]["message"] for r in RECORDED if r["result"]["type"] == "succeeded"]


def succeeded(message: dict) -> dict:
    return {"type": "succeeded", "message": message}


def errored(error_type: str, message: str = "error") -> dict:
    """error_type: "invalid_request_error" (fix the request), "api_error" / "overloaded_error" (retry), ..."""
    return {"type": "errored", "error": {"type": "error", "error": {"type": error_type, "message": message}}}


def expired() -> dict:
    return {"type": "expired"}


def canceled() -> dict:
    return {"type": "canceled"}


class _Batches:
    def __init__(self, fake: "FakeBatchClient"):
        self._f = fake

    def create(self, *, requests: list[dict]) -> MessageBatch:
        if self._f.created is not None:
            raise AssertionError("this fake holds one batch: create() was called twice")
        self._f.created = requests
        return self._f._batch("in_progress")

    def retrieve(self, batch_id: str) -> MessageBatch:
        assert batch_id == self._f.batch_id, f"unknown batch id {batch_id!r}"
        self._f.retrieves += 1
        return self._f._batch("ended" if self._f.retrieves > self._f.in_progress_polls else "in_progress")

    def results(self, batch_id: str):
        assert batch_id == self._f.batch_id, f"unknown batch id {batch_id!r}"
        if self._f.retrieves <= self._f.in_progress_polls:
            raise AssertionError("results() before the batch ended (the real API returns an error)")
        for req in reversed(self._f.created):  # results are NOT in request order
            yield MessageBatchIndividualResponse.model_validate(
                {"custom_id": req["custom_id"], "result": self._f.outcome(req["custom_id"])})


class _Messages:
    def __init__(self, fake):
        self.batches = _Batches(fake)


class FakeBatchClient:
    """`outcome(custom_id) -> result dict` (use succeeded/errored/expired/canceled). The batch reports
    "in_progress" for the first `in_progress_polls` retrieve() calls, then "ended"."""

    batch_id = "msgbatch_01AWzynCuhfDPLEKWn5FqsQb"

    def __init__(self, outcome, in_progress_polls: int = 2):
        self.outcome = outcome
        self.in_progress_polls = in_progress_polls
        self.created: list[dict] | None = None
        self.retrieves = 0
        self.messages = _Messages(self)

    @classmethod
    def from_recording(cls) -> "FakeBatchClient":
        """Replays the real batch: same per-request results, same number of polls before it ended."""
        by_id = {r["custom_id"]: r["result"] for r in RECORDED}
        return cls(lambda cid: by_id[cid], in_progress_polls=5)

    def _batch(self, status: str) -> MessageBatch:
        data = json.loads((FIXTURES / ("batch_ended.json" if status == "ended" else "batch_created.json")).read_text())
        n = len(self.created)
        if status == "ended":
            counts = {"processing": 0, "succeeded": 0, "errored": 0, "canceled": 0, "expired": 0}
            for req in self.created:
                counts[self.outcome(req["custom_id"])["type"]] += 1
        else:
            counts = {"processing": n, "succeeded": 0, "errored": 0, "canceled": 0, "expired": 0}
        return MessageBatch.model_validate({**data, "processing_status": status, "request_counts": counts})
