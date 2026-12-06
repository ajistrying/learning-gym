import re
import time
from dataclasses import dataclass, field

MODEL = "claude-haiku-5-5"
SYSTEM = ("Classify the customer support ticket into exactly one category: billing, shipping, returns or other. "
          "Reply with the category word only.")
CATEGORIES = ("billing", "shipping", "returns", "other")
CUSTOM_ID = re.compile(r"^[a-zA-Z0-9_-]{1,64}$")  # the API's rule for custom_id
PRICES = {  # USD per million tokens, standard (non-batch) rates; check the pricing page
    "claude-opus-5-5": {"input": 4.00, "output": 20.00},
    "claude-sonnet-5-5": {"input": 2.00, "output": 10.00},
    "claude-haiku-5-5": {"input": 0.10, "output": 0.50},
}
BATCH_DISCOUNT = 0.5


@dataclass
class BatchOutcome:
    batch: object  # the final MessageBatch (processing_status "ended")
    messages: dict = field(default_factory=dict)  # custom_id -> Message, for succeeded requests
    retry: list = field(default_factory=list)  # custom_ids worth resubmitting (server error, expired, canceled)
    failed: dict = field(default_factory=dict)  # custom_id -> error message, for invalid requests (don't resubmit)


def build_requests(tickets: list[tuple[str, str]], *, model: str = MODEL, max_tokens: int = 1024) -> list[dict]:
    seen = set()
    requests = []
    for custom_id, text in tickets:
        if not CUSTOM_ID.match(custom_id) or custom_id in seen:
            raise ValueError(f"bad or duplicate custom_id: {custom_id!r}")
        seen.add(custom_id)
        requests.append({"custom_id": custom_id, "params": {
            "model": model, "max_tokens": max_tokens, "output_config": {"effort": "low"},
            "system": SYSTEM, "messages": [{"role": "user", "content": text}]}})
    return requests


def run_batch(client, requests: list[dict], *, poll_interval: float = 30.0, max_polls: int = 2880,
              sleep=time.sleep) -> BatchOutcome:
    batch = client.messages.batches.create(requests=requests)
    polls = 0
    while batch.processing_status != "ended":
        if polls == max_polls:
            raise TimeoutError(f"batch {batch.id} still {batch.processing_status} after {polls} polls")
        sleep(poll_interval)
        polls += 1
        batch = client.messages.batches.retrieve(batch.id)
    outcome = BatchOutcome(batch)
    for item in client.messages.batches.results(batch.id):
        result = item.result
        if result.type == "succeeded":
            outcome.messages[item.custom_id] = result.message
        elif result.type == "errored" and result.error.error.type == "invalid_request_error":
            outcome.failed[item.custom_id] = result.error.error.message
        else:  # server-side error, expired or canceled: the request itself was fine
            outcome.retry.append(item.custom_id)
    return outcome


def parse_label(message) -> str:
    text = "".join(b.text for b in message.content if b.type == "text").strip().lower().rstrip(".")
    return text if text in CATEGORIES else "other"


def requests_to_retry(requests: list[dict], outcome: BatchOutcome) -> list[dict]:
    retry = set(outcome.retry)
    return [r for r in requests if r["custom_id"] in retry]


def report(outcome: BatchOutcome, *, model: str = MODEL) -> dict:
    p = PRICES[model]
    input_tokens = sum(m.usage.input_tokens for m in outcome.messages.values())
    output_tokens = sum(m.usage.output_tokens for m in outcome.messages.values())
    standard = (input_tokens * p["input"] + output_tokens * p["output"]) / 1e6
    return {
        "total": len(outcome.messages) + len(outcome.retry) + len(outcome.failed),
        "succeeded": len(outcome.messages),
        "to_retry": len(outcome.retry),
        "failed": len(outcome.failed),
        "input_tokens": input_tokens,
        "output_tokens": output_tokens,
        "standard_cost_usd": standard,
        "batch_cost_usd": standard * BATCH_DISCOUNT,
        "wall_seconds": (outcome.batch.ended_at - outcome.batch.created_at).total_seconds(),
    }
