import time
from dataclasses import dataclass

MODEL = "claude-haiku-5-5"


@dataclass
class StreamResult:
    text: str  # what the UI should keep ("" after a refusal)
    stop_reason: str | None  # None when we cancelled before the end
    ttft: float | None  # seconds from sending the request to the first text chunk
    total_seconds: float
    output_tokens: int | None  # from the final message; None when cancelled
    cancelled: bool = False
    refused: bool = False
    truncated: bool = False


def stream_reply(client, prompt: str, on_text, *, model: str = MODEL, max_tokens: int = 1024,
                 clock=time.monotonic, should_cancel=lambda: False) -> StreamResult:
    """Stream Claude's answer to `prompt`, calling on_text(chunk) for every text delta as it arrives.

    - Measure ttft and total_seconds with `clock` (never call time.* directly: tests inject a fake clock).
    - After the stream ends, use the final message for stop_reason and usage.
    - If should_cancel() turns true mid-stream, stop reading and close the stream; return what was shown.
    """
    raise NotImplementedError
