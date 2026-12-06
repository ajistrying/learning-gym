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
    """kwargs for messages.create: SYSTEM, one user turn, and output_config.format with Ticket's JSON schema
    (made API-compatible with anthropic.transform_schema)."""
    raise NotImplementedError


def extract_ticket(client, text: str, *, model: str = DEFAULT_MODEL, max_tokens: int = 1024) -> Ticket:
    """Call, check stop_reason, validate with Pydantic. On ValidationError make ONE repair call (see lesson.md);
    if that also fails, or the call didn't end with end_turn, raise ExtractionError."""
    raise NotImplementedError
