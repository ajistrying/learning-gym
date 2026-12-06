from langchain_core.messages import HumanMessage, RemoveMessage, SystemMessage, get_buffer_string, trim_messages
from langchain_core.messages.utils import count_tokens_approximately
from langchain_core.tools import tool
from langgraph.graph import START, MessagesState, StateGraph
from langgraph.prebuilt import ToolNode, tools_condition

SYSTEM_PROMPT = "You are a support assistant for an online shop. Be concise."
SUMMARY_PROMPT = "Update the running summary of a support conversation. Keep names, ids, decisions and open questions."


@tool
def lookup_order(order_id: str) -> str:
    """Look up an order's status by id."""
    return f"Order {order_id}: shipped on 2026-11-02, carrier DHL, tracking DH{order_id}000."


TOOLS = [lookup_order]


class State(MessagesState):
    summary: str
    pinned: list[str]


def count(messages) -> int:
    return count_tokens_approximately(messages)


def system_message(summary: str, pinned: list[str]) -> SystemMessage:
    raise NotImplementedError


def split_window(messages: list, keep_tokens: int) -> tuple[list, list]:
    """Return (dropped, kept): kept is the newest suffix within keep_tokens that starts on a valid message."""
    raise NotImplementedError


def build_graph(model, summarizer, max_tokens: int = 300, keep_tokens: int = 150, checkpointer=None):
    raise NotImplementedError
