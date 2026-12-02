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
    # TODO: compile with the checkpointer
    raise NotImplementedError


def chat(graph, thread_id: str, text: str) -> str:
    raise NotImplementedError


def transcript(graph, thread_id: str) -> list[str]:
    raise NotImplementedError


def fork(graph, thread_id: str, n_messages: int, text: str) -> str:
    raise NotImplementedError
