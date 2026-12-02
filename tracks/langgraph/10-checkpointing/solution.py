from langchain_core.messages import SystemMessage
from langgraph.graph import END, START, MessagesState, StateGraph

SYSTEM_PROMPT = "You are a helpful research assistant."


def build_chatbot(model, checkpointer):
    def chatbot(state: MessagesState) -> dict:
        return {"messages": [model.invoke([SystemMessage(SYSTEM_PROMPT), *state["messages"]])]}

    builder = StateGraph(MessagesState)
    builder.add_node("chatbot", chatbot)
    builder.add_edge(START, "chatbot")
    builder.add_edge("chatbot", END)
    return builder.compile(checkpointer=checkpointer)


def _config(thread_id: str) -> dict:
    return {"configurable": {"thread_id": thread_id}}


def chat(graph, thread_id: str, text: str) -> str:
    return graph.invoke({"messages": [("user", text)]}, _config(thread_id))["messages"][-1].text


def transcript(graph, thread_id: str) -> list[str]:
    return [m.text for m in graph.get_state(_config(thread_id)).values.get("messages", [])]


def fork(graph, thread_id: str, n_messages: int, text: str) -> str:
    for snap in graph.get_state_history(_config(thread_id)):
        if not snap.next and len(snap.values.get("messages", [])) == n_messages:
            return graph.invoke({"messages": [("user", text)]}, snap.config)["messages"][-1].text
    raise ValueError(f"no finished checkpoint with {n_messages} messages in thread {thread_id!r}")
