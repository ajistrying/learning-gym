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
    agent = make_agent(model, "assistant", SINGLE_PROMPT, [get_weather, get_flight_price])

    def assistant(state: State) -> dict:
        out = agent.invoke({"messages": state["messages"]})
        return {"messages": out["messages"], "hops": ["assistant"]}

    builder = StateGraph(State)
    builder.add_node("assistant", assistant)
    builder.add_edge(START, "assistant")
    return builder.compile()


# ---------- topology 2: supervisor + specialists with private scratchpads ----------

class Route(BaseModel):
    """Who acts next, or FINISH with the final answer."""

    next: Literal["weather", "flights", "FINISH"] = Field(description="Next specialist, or FINISH")
    answer: str = Field(default="", description="Final answer for the user, only with FINISH")


def make_specialist_node(model, name: str):
    agent = make_agent(model, name, SPECIALIST_PROMPTS[name], [get_weather if name == "weather" else get_flight_price])

    def specialist(state: State) -> dict:
        # private state: the specialist sees only the user's request, and only its final line goes back
        out = agent.invoke({"messages": [state["messages"][0]]})
        return {"messages": [AIMessage(out["messages"][-1].text, name=name)], "hops": [name]}

    return specialist


def build_supervisor(model, max_turns: int = 4):
    router = model.with_structured_output(Route)

    def supervisor(state: State) -> Command:
        if state["hops"].count("supervisor") >= max_turns:  # a supervisor that keeps delegating is a loop
            return Command(goto=END, update={"messages": [AIMessage("Sorry, I could not finish that.", name="supervisor")]})
        route = router.invoke([SystemMessage(SUPERVISOR_PROMPT), *state["messages"]])
        if route.next == "FINISH":
            return Command(goto=END, update={"messages": [AIMessage(route.answer, name="supervisor")],
                                             "hops": ["supervisor"]})
        return Command(goto=route.next, update={"hops": ["supervisor"]})

    builder = StateGraph(State)
    builder.add_node("supervisor", supervisor, destinations=("weather", "flights", END))
    for name in SPECIALIST_PROMPTS:
        builder.add_node(name, make_specialist_node(model, name))
        builder.add_edge(name, "supervisor")
    builder.add_edge(START, "supervisor")
    return builder.compile()


# ---------- topology 3: peer handoffs over a shared conversation ----------

def make_handoff_tool(target: str):
    @tool(f"transfer_to_{target}", description=f"Hand the conversation to the {target} agent.")
    def handoff(state: Annotated[dict, InjectedState], tool_call_id: Annotated[str, InjectedToolCallId]) -> Command:
        done = ToolMessage(f"Transferred to {target}", tool_call_id=tool_call_id)
        # the subgraph's own messages (incl. the AIMessage that called this tool) must travel with the handoff
        return Command(goto=target, graph=Command.PARENT,
                       update={"messages": [*state["messages"], done], "hops": [target]})

    return handoff


def build_handoffs(model, entry: str = "weather"):
    peers = {"weather": [get_weather, make_handoff_tool("flights")],
             "flights": [get_flight_price, make_handoff_tool("weather")]}
    builder = StateGraph(State)
    for name, tools in peers.items():
        other = "flights" if name == "weather" else "weather"
        builder.add_node(name, make_agent(model, name, HANDOFF_PROMPTS[name], tools), destinations=(other,))
    builder.add_edge(START, entry)
    return builder.compile()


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


BUILDERS = {"single": build_single, "supervisor": build_supervisor, "handoffs": build_handoffs}


def run(topology: str, model, question: str) -> Result:
    if topology not in BUILDERS:
        raise ValueError(f"unknown topology {topology!r}; pick one of {sorted(BUILDERS)}")
    graph = BUILDERS[topology](model)
    counter = CountLLMCalls()
    start_hops = ["weather"] if topology == "handoffs" else []
    out = graph.invoke({"messages": [HumanMessage(question)], "hops": start_hops},
                       {"callbacks": [counter], "recursion_limit": 25})
    return Result(out["messages"][-1].text, counter.calls, out["hops"])
