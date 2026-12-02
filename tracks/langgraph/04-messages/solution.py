from langchain_core.messages import AIMessage, HumanMessage, RemoveMessage
from langgraph.graph import END, START, MessagesState, StateGraph

KEEP = 4


def redact(state: MessagesState) -> dict:
    return {"messages": [HumanMessage("[redacted]", id=m.id) for m in state["messages"]
                         if isinstance(m, HumanMessage) and "password" in m.content.lower()]}


def respond(state: MessagesState) -> dict:
    last = next(m for m in reversed(state["messages"]) if isinstance(m, HumanMessage))
    return {"messages": [AIMessage(f"You said: {last.content}")]}


def trim(state: MessagesState) -> dict:
    return {"messages": [RemoveMessage(id=m.id) for m in state["messages"][:-KEEP]]}


def build_graph():
    builder = StateGraph(MessagesState)
    builder.add_node("redact", redact)
    builder.add_node("respond", respond)
    builder.add_node("trim", trim)
    builder.add_edge(START, "redact")
    builder.add_edge("redact", "respond")
    builder.add_edge("respond", "trim")
    builder.add_edge("trim", END)
    return builder.compile()
