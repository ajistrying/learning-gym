import time
from dataclasses import dataclass
from typing import Annotated

from langchain_core.messages import AIMessage, SystemMessage, ToolMessage
from langgraph.config import get_stream_writer
from langgraph.graph import END, START, MessagesState, StateGraph
from langgraph.prebuilt import ToolNode

SYSTEM_PROMPT = "You are a research assistant. Use the tools to look things up, then answer concisely."
PRICES = (3.0, 15.0)  # USD per million (input, output) tokens


@dataclass(frozen=True)
class Budget:
    max_tokens: int | None = None
    max_cost: float | None = None
    max_steps: int | None = None  # model calls


def merge_usage(left: dict, right: dict) -> dict:
    out = {node: dict(stats) for node, stats in left.items()}
    for node, stats in right.items():
        cur = out.setdefault(node, {})
        for k, v in stats.items():
            cur[k] = cur.get(k, 0) + v
    return out


class State(MessagesState):
    usage: Annotated[dict, merge_usage]
    stopped: str


def cost_of(usage_metadata: dict, prices: tuple[float, float] = PRICES) -> float:
    return (usage_metadata.get("input_tokens", 0) * prices[0] + usage_metadata.get("output_tokens", 0) * prices[1]) / 1e6


def totals(usage: dict) -> dict:
    def total(k):
        return sum(s.get(k, 0) for s in usage.values())

    return {
        "input_tokens": total("input_tokens"),
        "output_tokens": total("output_tokens"),
        "total_tokens": total("input_tokens") + total("output_tokens"),
        "cost": total("cost"),
        "steps": usage.get("agent", {}).get("calls", 0),
    }


def over_budget(usage: dict, budget: Budget) -> str | None:
    t = totals(usage)
    if budget.max_steps is not None and t["steps"] >= budget.max_steps:
        return "steps"
    if budget.max_tokens is not None and t["total_tokens"] >= budget.max_tokens:
        return "tokens"
    if budget.max_cost is not None and t["cost"] >= budget.max_cost:
        return "cost"
    return None


def summarize_run(state: dict) -> dict:
    usage = state.get("usage", {})
    t = totals(usage)
    return {
        "total_tokens": t["total_tokens"],
        "cost": t["cost"],
        "steps": t["steps"],
        "latency_by_node": {node: s.get("seconds", 0) for node, s in usage.items()},
        "stopped": state.get("stopped"),
    }


def build_graph(model, tools, *, budget: Budget = Budget(), prices: tuple[float, float] = PRICES,
                clock=time.perf_counter):
    llm = model.bind_tools(tools)
    tool_node = ToolNode(tools)

    def agent(state: State) -> dict:
        start = clock()
        reply = llm.invoke([SystemMessage(SYSTEM_PROMPT), *state["messages"]])
        meta = reply.usage_metadata or {}
        stats = {"calls": 1, "input_tokens": meta.get("input_tokens", 0), "output_tokens": meta.get("output_tokens", 0),
                 "cost": cost_of(meta, prices), "seconds": clock() - start}
        get_stream_writer()({"event": "llm_call", "node": "agent", **stats})
        return {"messages": [reply], "usage": {"agent": stats}}

    def run_tools(state: State) -> dict:
        start = clock()
        out = tool_node.invoke(state)
        stats = {"calls": 1, "seconds": clock() - start}
        get_stream_writer()({"event": "tool_call", "node": "tools", "tools": [m.name for m in out["messages"]], **stats})
        return {**out, "usage": {"tools": stats}}

    def finish(state: State) -> dict:
        reason = over_budget(state["usage"], budget)
        findings = "\n".join(m.content for m in state["messages"] if isinstance(m, ToolMessage)) or "nothing yet"
        get_stream_writer()({"event": "budget_stop", "reason": reason, **totals(state["usage"])})
        text = f"[stopped: {reason} budget exhausted] Partial answer from what I found so far:\n{findings}"
        return {"messages": [AIMessage(text)], "stopped": reason}

    def after_agent(state: State) -> str:
        return "tools" if state["messages"][-1].tool_calls else END

    def after_tools(state: State) -> str:
        return "finish" if over_budget(state["usage"], budget) else "agent"

    builder = StateGraph(State)
    builder.add_node("agent", agent)
    builder.add_node("tools", run_tools)
    builder.add_node("finish", finish)
    builder.add_edge(START, "agent")
    builder.add_conditional_edges("agent", after_agent, ["tools", END])
    builder.add_conditional_edges("tools", after_tools, ["finish", "agent"])
    builder.add_edge("finish", END)
    return builder.compile()
