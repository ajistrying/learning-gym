"""One task, three topologies: single agent, supervisor + specialists, peer handoffs."""
import operator
from dataclasses import dataclass
from typing import Annotated, Literal

from langchain_core.callbacks import BaseCallbackHandler
from langchain_core.messages import AIMessage, HumanMessage, SystemMessage, ToolMessage
from langchain_core.tools import InjectedToolCallId, tool
from langgraph.graph import END, START, MessagesState, StateGraph
from langgraph.prebuilt import InjectedState, ToolNode, tools_condition
from langgraph.types import Command
from pydantic import BaseModel, Field

# ---------- the task: plan a weekend trip (given) ----------

WEATHER = {"lisbon": "sunny, 24C", "oslo": "rain, 9C"}
FLIGHTS = {"lisbon": "EUR 120 return", "oslo": "EUR 210 return"}


@tool
def get_weather(city: str) -> str:
    """Weekend weather forecast for a city."""
    return WEATHER.get(city.lower(), "unknown")


@tool
def get_flight_price(city: str) -> str:
    """Cheapest return flight price to a city."""
    return FLIGHTS.get(city.lower(), "unknown")


SINGLE_PROMPT = "You are a travel assistant. Use your tools to check weather and flights, then answer."
SPECIALIST_PROMPTS = {
    "weather": "You are the weather specialist. Use get_weather and report the forecast in one line.",
    "flights": "You are the flights specialist. Use get_flight_price and report the price in one line.",
}
SUPERVISOR_PROMPT = (
    "You coordinate a travel team: weather (forecasts) and flights (prices). Pick who acts next. "
    "When you have everything, choose FINISH and write the final answer for the user."
)
HANDOFF_PROMPTS = {
    "weather": SPECIALIST_PROMPTS["weather"] + " If the user also needs flights, transfer_to_flights.",
    "flights": SPECIALIST_PROMPTS["flights"] + " If the user also needs weather, transfer_to_weather.",
}


class State(MessagesState):
    hops: Annotated[list[str], operator.add]  # which agent held control, in order


def make_agent(model, name: str, system_prompt: str, tools: list):
    """A ReAct loop (stage 06) as a compiled subgraph: llm <-> tools until the llm stops calling tools. (Given.)"""
    llm = model.bind_tools(tools)

    def call_llm(state: MessagesState) -> dict:
        reply = llm.invoke([SystemMessage(system_prompt), *state["messages"]])
        reply.name = name
        return {"messages": [reply]}

    builder = StateGraph(MessagesState)  # private schema: no `hops`, or the subgraph would hand them back twice
    builder.add_node("llm", call_llm)
    builder.add_node("tools", ToolNode(tools))
    builder.add_edge(START, "llm")
    builder.add_conditional_edges("llm", tools_condition, {"tools": "tools", END: END})
    builder.add_edge("tools", "llm")
    return builder.compile(name=name)


# ---------- topology 1: one agent, all tools ----------

def build_single(model):
    """Parent graph with ONE node, "assistant": run make_agent(...) with both tools on the conversation,
    return its messages and hops=["assistant"]."""
    raise NotImplementedError


# ---------- topology 2: supervisor + specialists with private scratchpads ----------

class Route(BaseModel):
    """Who acts next, or FINISH with the final answer."""

    next: Literal["weather", "flights", "FINISH"] = Field(description="Next specialist, or FINISH")
    answer: str = Field(default="", description="Final answer for the user, only with FINISH")


def make_specialist_node(model, name: str):
    """Node wrapping a specialist agent ("weather" -> get_weather, "flights" -> get_flight_price).
    It sees ONLY the user's first message and returns ONLY its final line as AIMessage(name=name), hops=[name]."""
    raise NotImplementedError


def build_supervisor(model, max_turns: int = 4):
    """supervisor -> specialist -> supervisor ... Routing via model.with_structured_output(Route).
    Each routing decision adds hops=["supervisor"]; FINISH appends AIMessage(route.answer, name="supervisor").
    After `max_turns` routing decisions, end with a fallback AIMessage(name="supervisor") instead of asking again."""
    raise NotImplementedError


# ---------- topology 3: peer handoffs over a shared conversation ----------

def make_handoff_tool(target: str):
    """Tool named f"transfer_to_{target}" taking NO LLM-visible arguments. It returns
    Command(goto=target, graph=Command.PARENT, update=...) carrying the agent's messages, a ToolMessage for
    this call, and hops=[target]."""
    raise NotImplementedError


def build_handoffs(model, entry: str = "weather"):
    """Two peer agents as subgraph nodes: weather has [get_weather, transfer_to_flights], flights has
    [get_flight_price, transfer_to_weather], prompts from HANDOFF_PROMPTS. START -> entry. No supervisor."""
    raise NotImplementedError


# ---------- one interface ----------

class CountLLMCalls(BaseCallbackHandler):
    """Counts chat-model calls anywhere in the run, subgraphs included. (Given.)"""

    def __init__(self):
        self.calls = 0

    def on_chat_model_start(self, serialized, messages, **kwargs):
        self.calls += 1


@dataclass
class Result:
    answer: str
    llm_calls: int
    hops: list[str]


def run(topology: str, model, question: str) -> Result:
    """topology in {"single", "supervisor", "handoffs"} (else ValueError). Build the graph, invoke it with the
    question and a CountLLMCalls callback, return the last message's text, the call count and the hops.
    For "handoffs", start hops at ["weather"] (the entry agent holds control before any handoff)."""
    raise NotImplementedError
