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
    return ("memories", user_id)


def remember(store, user_id: str, facts: list[Fact], now: float) -> None:
    for fact in facts:
        if fact.value is None:
            store.delete(namespace(user_id), fact.key)
        else:
            expires_at = now + fact.ttl_days * DAY if fact.ttl_days else None
            store.put(namespace(user_id), fact.key, {"value": fact.value, "expires_at": expires_at})


def recall(store, user_id: str, now: float) -> dict[str, str]:
    memories = {}
    # shortcut: loads every memory of the user; switch to store.search(query=...) with an index when there are many
    for item in store.search(namespace(user_id), limit=100):
        expires_at = item.value.get("expires_at")
        if expires_at is not None and expires_at <= now:
            store.delete(namespace(user_id), item.key)
        else:
            memories[item.key] = item.value["value"]
    return memories


def render(memories: dict[str, str]) -> str:
    return "\n".join(f"- {k}: {v}" for k, v in sorted(memories.items())) or "(none)"


def build_graph(model, extractor, checkpointer, store):
    extract_llm = extractor.with_structured_output(Extraction)

    def agent(state: MessagesState, runtime: Runtime[Context]) -> dict:
        memories = recall(runtime.store, runtime.context.user_id, runtime.context.now)
        system = SystemMessage(f"{SYSTEM_PROMPT}\n\nWhat you know about this user:\n{render(memories)}")
        return {"messages": [model.invoke([system, *state["messages"]])]}

    def extract(state: MessagesState, runtime: Runtime[Context]) -> dict:
        user_id, now = runtime.context.user_id, runtime.context.now
        last_user = next(m for m in reversed(state["messages"]) if isinstance(m, HumanMessage))
        current = render(recall(runtime.store, user_id, now))
        result = extract_llm.invoke([SystemMessage(f"{EXTRACT_PROMPT}\n\nCurrent memories:\n{current}"), last_user])
        remember(runtime.store, user_id, result.facts, now)
        return {}

    builder = StateGraph(MessagesState, context_schema=Context)
    builder.add_node("agent", agent)
    builder.add_node("extract", extract)
    builder.add_edge(START, "agent")
    builder.add_edge("agent", "extract")
    builder.add_edge("extract", END)
    return builder.compile(checkpointer=checkpointer, store=store)
