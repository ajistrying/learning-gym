import html
import re

DEFAULT_MODEL = "claude-opus-5-5"
LABELS = ("billing", "bug", "feature_request", "account", "other")
EXAMPLES = [
    ("I was charged twice for my March invoice.", "billing"),
    ("The CSV export button does nothing in Firefox.", "bug"),
    ("Could you add a dark mode to the dashboard?", "feature_request"),
    ("I can't log in after resetting my password.", "account"),
]


def build_system() -> str:
    """Role + <instructions> + <labels> + <examples> (each <example> holds a <ticket> and its <label>)."""
    raise NotImplementedError


def build_request(ticket: str, *, model: str = DEFAULT_MODEL, max_tokens: int = 1024) -> dict:
    """kwargs for client.messages.create: system=build_system(), one user turn with the ESCAPED ticket in <ticket>."""
    raise NotImplementedError


def parse_label(message) -> str:
    """Return the label inside <label></label> (normalized to lower case). ValueError if absent/invalid/not end_turn."""
    raise NotImplementedError


def classify(client, ticket: str, **kwargs) -> str:
    raise NotImplementedError
