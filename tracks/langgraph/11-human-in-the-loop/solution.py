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
    ai = state["messages"][-1]
    decision = interrupt({"tool_calls": ai.tool_calls})
    action = decision["action"]
    if action == "approve":
        return Command(goto="tools")
    if action == "edit":
        calls = [dict(c) for c in ai.tool_calls]
        calls[0]["args"] = decision["args"]
        return Command(goto="tools", update={"messages": [AIMessage(ai.content, tool_calls=calls, id=ai.id)]})
    reason = decision.get("reason", "")
    return Command(goto="agent", update={"messages": [
        ToolMessage(f"Rejected by human: {reason}", tool_call_id=c["id"], name=c["name"], status="error")
        for c in ai.tool_calls]})


def build_agent(model, checkpointer, tools=TOOLS):
    builder = StateGraph(MessagesState)
    builder.add_node("agent", make_agent_node(model, tools))
    builder.add_node("review", review)
    builder.add_node("tools", ToolNode(tools))
    builder.add_edge(START, "agent")
    builder.add_conditional_edges("agent", needs_review, {"review": "review", END: END})
    builder.add_edge("tools", "agent")
    return builder.compile(checkpointer=checkpointer)
