from langchain_core.messages import AIMessage, HumanMessage, RemoveMessage
from langgraph.graph import END, START, MessagesState, StateGraph

KEEP = 4


def redact(state: MessagesState) -> dict:
    raise NotImplementedError


def respond(state: MessagesState) -> dict:
    raise NotImplementedError


def trim(state: MessagesState) -> dict:
    raise NotImplementedError


def build_graph():
    raise NotImplementedError
