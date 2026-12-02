from langchain_core.messages import SystemMessage
from langgraph.graph import END, START, MessagesState, StateGraph


def build_chatbot(model, system_prompt: str):
    raise NotImplementedError


def ask(graph, question: str) -> str:
    raise NotImplementedError
