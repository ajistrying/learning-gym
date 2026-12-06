from typing import Literal

from anthropic import transform_schema
from pydantic import BaseModel, Field, ValidationError

DEFAULT_MODEL = "claude-opus-5-5"


class Ticket(BaseModel):
    category: Literal["billing", "bug", "feature_request", "account", "other"]
    priority: int = Field(ge=1, le=5, description="1 = lowest, 5 = service down")
    summary: str = Field(max_length=80, description="one line, at most 80 characters")


class ExtractionError(Exception):
    pass


SYSTEM = "Extract a support ticket from the customer's message."


def build_request(text: str, *, model: str = DEFAULT_MODEL, max_tokens: int = 1024) -> dict:
    return {
        "model": model,
        "max_tokens": max_tokens,
        "system": SYSTEM,
        "messages": [{"role": "user", "content": text}],
        "output_config": {"format": {"type": "json_schema", "schema": transform_schema(Ticket)}},
    }


def _json_text(message) -> str:
    if message.stop_reason != "end_turn":  # refusal or max_tokens: the JSON may be missing or cut off
        raise ExtractionError(f"no usable output: stop_reason={message.stop_reason}")
    return next(b.text for b in message.content if b.type == "text")


def extract_ticket(client, text: str, *, model: str = DEFAULT_MODEL, max_tokens: int = 1024) -> Ticket:
    req = build_request(text, model=model, max_tokens=max_tokens)
    raw = _json_text(client.messages.create(**req))
    try:
        return Ticket.model_validate_json(raw)
    except ValidationError as e:
        errors = "\n".join(f"- {'.'.join(map(str, err['loc']))}: {err['msg']}" for err in e.errors())
    # One bounded repair: show Claude its own output and the exact errors, then validate once more.
    req["messages"] = [
        *req["messages"],
        {"role": "assistant", "content": raw},
        {"role": "user",
         "content": f"Your JSON failed validation:\n{errors}\nReturn corrected JSON that fixes every error."},
    ]
    raw = _json_text(client.messages.create(**req))
    try:
        return Ticket.model_validate_json(raw)
    except ValidationError as e:
        raise ExtractionError(f"still invalid after one repair: {e}") from e
