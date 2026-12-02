from langchain_core.messages import SystemMessage
from langgraph.graph import END, START, MessagesState, StateGraph


def build_chatbot(model, system_prompt: str):
    def chatbot(state: MessagesState) -> dict:
        return {"messages": [model.invoke([SystemMessage(system_prompt), *state["messages"]])]}

    builder = StateGraph(MessagesState)
    builder.add_node("chatbot", chatbot)
    builder.add_edge(START, "chatbot")
    builder.add_edge("chatbot", END)
    return builder.compile()


def ask(graph, question: str) -> str:
    return graph.invoke({"messages": [("user", question)]})["messages"][-1].text
