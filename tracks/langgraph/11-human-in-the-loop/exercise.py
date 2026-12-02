from langchain_core.messages import AIMessage, SystemMessage, ToolMessage
from langgraph.graph import END, START, MessagesState, StateGraph
from langgraph.prebuilt import ToolNode
from langgraph.types import Command, interrupt

from tools import TOOLS

SYSTEM_PROMPT = "You are a research assistant. Use the tools to look things up, then answer concisely."


def make_agent_node(model, tools=TOOLS):
    llm = model.bind_tools(tools)

    def agent(state: MessagesState) -> dict:
        return {"messages": [llm.invoke([SystemMessage(SYSTEM_PROMPT), *state["messages"]])]}

    return agent


def needs_review(state: MessagesState) -> str:
    last = state["messages"][-1]
    return "review" if isinstance(last, AIMessage) and last.tool_calls else END


def review(state: MessagesState) -> Command:
    raise NotImplementedError


def build_agent(model, checkpointer, tools=TOOLS):
    raise NotImplementedError
