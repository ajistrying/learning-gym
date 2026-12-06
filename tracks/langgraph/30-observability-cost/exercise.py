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
    """Reducer: {node: {stat: number}}, summed per node and stat. Must not mutate its inputs."""
    raise NotImplementedError


class State(MessagesState):
    usage: Annotated[dict, merge_usage]
    stopped: str


def cost_of(usage_metadata: dict, prices: tuple[float, float] = PRICES) -> float:
    raise NotImplementedError


def totals(usage: dict) -> dict:
    """Helper (not tested directly): run-wide input/output/total tokens, cost, and steps (agent calls)."""
    raise NotImplementedError


def over_budget(usage: dict, budget: Budget) -> str | None:
    raise NotImplementedError


def summarize_run(state: dict) -> dict:
    raise NotImplementedError


def build_graph(model, tools, *, budget: Budget = Budget(), prices: tuple[float, float] = PRICES,
                clock=time.perf_counter):
    raise NotImplementedError
