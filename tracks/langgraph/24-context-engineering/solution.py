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
    parts = [SYSTEM_PROMPT]
    if pinned:
        parts.append("Pinned facts:\n" + "\n".join(f"- {fact}" for fact in pinned))
    if summary:
        parts.append("Summary of the earlier conversation:\n" + summary)
    return SystemMessage("\n\n".join(parts))


def split_window(messages: list, keep_tokens: int) -> tuple[list, list]:
    kept = trim_messages(messages, max_tokens=keep_tokens, token_counter=count, strategy="last",
                         start_on=("human", "ai"))  # never start on an orphaned ToolMessage
    return messages[: len(messages) - len(kept)], kept


def build_graph(model, summarizer, max_tokens: int = 300, keep_tokens: int = 150, checkpointer=None):
    llm = model.bind_tools(TOOLS)

    def compact(state: State) -> dict:
        summary, messages = state.get("summary", ""), state["messages"]
        if count([system_message(summary, state.get("pinned", [])), *messages]) <= max_tokens:
            return {}
        dropped, _ = split_window(messages, keep_tokens)
        new_summary = summarizer.invoke([
            SystemMessage(SUMMARY_PROMPT),
            HumanMessage(f"Current summary:\n{summary or '(none)'}\n\nNew messages:\n{get_buffer_string(dropped)}"),
        ]).text
        return {"summary": new_summary, "messages": [RemoveMessage(id=m.id) for m in dropped]}

    def agent(state: State) -> dict:
        system = system_message(state.get("summary", ""), state.get("pinned", []))
        return {"messages": [llm.invoke([system, *state["messages"]])]}

    builder = StateGraph(State)
    builder.add_node("compact", compact)
    builder.add_node("agent", agent)
    builder.add_node("tools", ToolNode(TOOLS))
    builder.add_edge(START, "compact")
    builder.add_edge("compact", "agent")
    builder.add_conditional_edges("agent", tools_condition)
    builder.add_edge("tools", "compact")
    return builder.compile(checkpointer=checkpointer)
