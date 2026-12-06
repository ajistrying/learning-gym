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
    start = clock()
    ttft = None
    parts = []
    with client.messages.stream(model=model, max_tokens=max_tokens,
                                messages=[{"role": "user", "content": prompt}]) as stream:
        for chunk in stream.text_stream:
            if should_cancel():
                # leaving the `with` closes the connection; get_final_message() would read the rest first
                return StreamResult("".join(parts), None, ttft, clock() - start, None, cancelled=True)
            if ttft is None:
                ttft = clock() - start
            parts.append(chunk)
            on_text(chunk)
        final = stream.get_final_message()
    total = clock() - start
    refused = final.stop_reason == "refusal"
    return StreamResult("" if refused else "".join(parts), final.stop_reason, ttft, total,
                        final.usage.output_tokens, refused=refused, truncated=final.stop_reason == "max_tokens")
