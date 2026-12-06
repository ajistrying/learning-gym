import time
from dataclasses import dataclass, field

from langchain_core.messages import HumanMessage, SystemMessage
from langgraph.graph import END, START, MessagesState, StateGraph
from langgraph.runtime import Runtime
from pydantic import BaseModel, Field

SYSTEM_PROMPT = "You are a friendly cooking assistant."
EXTRACT_PROMPT = (
    "Extract durable facts and preferences the user states about themselves. Reuse an existing key to "
    "update it; set value to null to forget it; set ttl_days for temporary facts. Return no facts for small talk."
)
DAY = 86_400


@dataclass
class Context:
    user_id: str
    now: float = field(default_factory=time.time)


class Fact(BaseModel):
    key: str = Field(description="Short snake_case slot, e.g. 'diet', 'name', 'allergies'. Reuse existing keys.")
    value: str | None = Field(description="The fact, or null to forget this key.")
    ttl_days: int | None = Field(default=None, description="Days until it expires, for temporary facts.")


class Extraction(BaseModel):
    """Facts worth remembering from the user's message."""

    facts: list[Fact] = Field(default_factory=list)


def namespace(user_id: str) -> tuple[str, ...]:
    raise NotImplementedError


def remember(store, user_id: str, facts: list[Fact], now: float) -> None:
    raise NotImplementedError


def recall(store, user_id: str, now: float) -> dict[str, str]:
    raise NotImplementedError


def render(memories: dict[str, str]) -> str:
    return "\n".join(f"- {k}: {v}" for k, v in sorted(memories.items())) or "(none)"


def build_graph(model, extractor, checkpointer, store):
    raise NotImplementedError
