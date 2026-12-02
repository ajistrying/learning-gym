from langchain_core.messages import AIMessage, SystemMessage, ToolMessage
from langgraph.graph import END, START, MessagesState, StateGraph

from tools import TOOLS

SYSTEM_PROMPT = "You are a research assistant. Use the tools to look things up, then answer concisely."


def make_tool_node(tools):
    by_name = {t.name: t for t in tools}

    def run_tools(state: MessagesState) -> dict:
        results = []
        for call in state["messages"][-1].tool_calls:
            name, cid = call["name"], call["id"]
            tool = by_name.get(name)
            if tool is None:
                results.append(ToolMessage(f"Error: unknown tool {name}", tool_call_id=cid, name=name, status="error"))
                continue
            try:
                results.append(ToolMessage(str(tool.invoke(call["args"])), tool_call_id=cid, name=name))
            except Exception as exc:
                results.append(ToolMessage(f"Error: {exc}", tool_call_id=cid, name=name, status="error"))
        return {"messages": results}

    return run_tools


def route(state: MessagesState) -> str:
    last = state["messages"][-1]
    return "tools" if isinstance(last, AIMessage) and last.tool_calls else END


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
