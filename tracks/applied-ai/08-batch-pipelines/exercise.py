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
    """One batch request per (custom_id, ticket_text): {"custom_id": ..., "params": <messages.create kwargs>}
    with SYSTEM as the system prompt and the ticket as the user message. Raise ValueError for a custom_id that
    doesn't match CUSTOM_ID or appears twice."""
    raise NotImplementedError


def run_batch(client, requests: list[dict], *, poll_interval: float = 30.0, max_polls: int = 2880,
              sleep=time.sleep) -> BatchOutcome:
    """Create the batch, poll (sleep, then retrieve) until processing_status == "ended", then sort every result
    by its custom_id into messages / failed / retry. Raise TimeoutError after max_polls polls."""
    raise NotImplementedError


def parse_label(message) -> str:
    """The category in the message's text (trimmed, case-insensitive, trailing period ok), else "other"."""
    raise NotImplementedError


def requests_to_retry(requests: list[dict], outcome: BatchOutcome) -> list[dict]:
    """The original requests whose custom_id is in outcome.retry, in their original order."""
    raise NotImplementedError


def report(outcome: BatchOutcome, *, model: str = MODEL) -> dict:
    """Keys: total, succeeded, to_retry, failed, input_tokens, output_tokens (succeeded messages only),
    standard_cost_usd (at PRICES), batch_cost_usd (with BATCH_DISCOUNT), wall_seconds (batch ended_at - created_at)."""
    raise NotImplementedError
