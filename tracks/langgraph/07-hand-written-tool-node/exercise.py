from langchain_core.messages import AIMessage, SystemMessage, ToolMessage
from langgraph.graph import END, START, MessagesState, StateGraph

from tools import TOOLS

SYSTEM_PROMPT = "You are a research assistant. Use the tools to look things up, then answer concisely."


def make_tool_node(tools):
    raise NotImplementedError


def route(state: MessagesState) -> str:
    raise NotImplementedError


def build_agent(model, tools=TOOLS, system_prompt: str = SYSTEM_PROMPT):
    llm = model.bind_tools(tools)

    def agent(state: MessagesState) -> dict:
        return {"messages": [llm.invoke([SystemMessage(system_prompt), *state["messages"]])]}

    builder = StateGraph(MessagesState)
    builder.add_node("agent", agent)
    builder.add_node("tools", make_tool_node(tools))
    builder.add_edge(START, "agent")
    builder.add_conditional_edges("agent", route, {"tools": "tools", END: END})
    builder.add_edge("tools", "agent")
    return builder.compile()
