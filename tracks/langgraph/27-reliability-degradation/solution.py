from typing import TypedDict

from langchain_core.messages import HumanMessage, SystemMessage
from langgraph.errors import NodeError, NodeTimeoutError
from langgraph.graph import END, START, StateGraph
from langgraph.types import Command, RetryPolicy

ANSWER_PROMPT = "Answer the question using only the provided documents. Cite nothing you were not given."
DEGRADED_PROMPT = (
    "Search is unavailable right now. Answer briefly from general knowledge, and say that the answer "
    "could not be checked against sources."
)
DEGRADED_NOTE = "[degraded: search unavailable] "


class TransientError(Exception):
    """A failure worth retrying: rate limit (429), overloaded (529), 5xx, dropped connection."""


class State(TypedDict, total=False):
    request_id: str
    question: str
    docs: list[str]
    degraded: bool
    answer: str


def is_transient(exc: BaseException) -> bool:
    return isinstance(exc, (TransientError, NodeTimeoutError, ConnectionError, TimeoutError))


def with_fallback(primary, fallback):
    return primary.with_fallbacks([fallback])


def degrade(state: State, error: NodeError) -> Command:
    return Command(update={"docs": [], "degraded": True}, goto="answer")


def build_graph(primary, fallback, search, provider, *, checkpointer=None, tool_timeout: float = 1.0,
                max_attempts: int = 3):
    llm = with_fallback(primary, fallback)

    async def retrieve(state: State) -> dict:
        return {"docs": await search(state["question"]), "degraded": False}

    def answer(state: State) -> dict:
        if state.get("degraded"):
            reply = llm.invoke([SystemMessage(DEGRADED_PROMPT), HumanMessage(state["question"])])
            return {"answer": DEGRADED_NOTE + reply.text}
        docs = "\n".join(state["docs"])
        reply = llm.invoke([SystemMessage(ANSWER_PROMPT), HumanMessage(f"{state['question']}\n\nDocuments:\n{docs}")])
        return {"answer": reply.text}

    def deliver(state: State) -> dict:
        # The key comes from durable state, so a re-run after a crash sends the same key and the provider dedups.
        provider.send(state["answer"], idempotency_key=f"deliver:{state['request_id']}")
        return {}

    builder = StateGraph(State)
    builder.add_node(
        "retrieve", retrieve, timeout=tool_timeout, error_handler=degrade,
        retry_policy=RetryPolicy(max_attempts=max_attempts, initial_interval=0.01, jitter=False, retry_on=is_transient),
    )
    builder.add_node("answer", answer)
    builder.add_node("deliver", deliver)
    builder.add_edge(START, "retrieve")
    builder.add_edge("retrieve", "answer")
    builder.add_edge("answer", "deliver")
    builder.add_edge("deliver", END)
    return builder.compile(checkpointer=checkpointer)
