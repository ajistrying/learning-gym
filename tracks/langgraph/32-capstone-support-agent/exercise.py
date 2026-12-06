"""Customer-support agent, built in four levels: workflow, tools + approval, memory, production concerns."""
import copy
import re
from dataclasses import dataclass, field
from typing import Annotated, Callable

from langchain_core.messages import AIMessage, HumanMessage, SystemMessage, ToolMessage
from langchain_core.tools import InjectedToolArg, tool
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import END, START, MessagesState, StateGraph
from langgraph.runtime import Runtime
from langgraph.store.memory import InMemoryStore
from langgraph.types import Command, interrupt

# ---------- given data and prompts ----------

FAQ = {
    "shipping": "Standard shipping takes 3-5 business days; express takes 1-2.",
    "returns": "Unused items can be returned within 30 days for a full refund.",
    "hours": "Support is open 9:00-18:00 CET, Monday to Friday.",
}
FAQ_KEYWORDS = {
    "shipping": ("shipping", "how long", "express"),
    "returns": ("return policy", "return an item", "send back"),
    "hours": ("hours", "open", "closed"),
}
ACCOUNT_KEYWORDS = ("order", "refund", "package", "where is my")
ORDER_ID = re.compile(r"\b[A-Z]\d{3}\b")

ORDERS = {
    "A100": {"customer": "c1", "item": "headphones", "total": 30.0, "status": "delivered"},
    "A200": {"customer": "c1", "item": "laptop stand", "total": 120.0, "status": "delivered"},
    "B300": {"customer": "c2", "item": "keyboard", "total": 80.0, "status": "shipped"},
}

FAQ_PROMPT = "You are a support agent. Answer the customer's question using ONLY this policy:\n{entry}"
ACCOUNT_PROMPT = ("You are a support agent with tools for orders and refunds. Look an order up before "
                  "refunding it. Never refund more than the order total.")
HANDOFF_TEXT = "I've passed this to a human colleague, who will reply within one business day."
BUDGET_TEXT = "This is taking longer than it should, so I've passed it to a human colleague."
NOT_APPROVED = "Refund not approved by a supervisor. Tell the customer a colleague will review it."

MAX_RECALLED_ISSUES = 3


@dataclass
class Reply:
    text: str
    status: str                      # "answered" | "escalated" | "needs_approval"
    route: str                       # "faq" | "account" | "human"
    tools: list[str]                 # tools executed this turn, in order
    llm_calls: int                   # LLM calls this turn
    pending: dict | None = None      # the approval request, when status == "needs_approval"


# ---------- level 1: deterministic workflow ----------

def classify(text: str) -> str:
    """"account" if the text has an order id (ORDER_ID) or an ACCOUNT_KEYWORDS word; else "faq" if find_faq
    matches; else "human". Case-insensitive keywords. No LLM."""
    raise NotImplementedError


def find_faq(text: str) -> str | None:
    """The first FAQ topic whose FAQ_KEYWORDS appear in the text (case-insensitive), else None."""
    raise NotImplementedError


# ---------- level 2: tools, scoped to the customer ----------

def make_tools(orders: dict, refunds: list) -> list:
    """Return [lookup_order, issue_refund] as LangChain tools closing over `orders` and the `refunds` ledger.

    - lookup_order(order_id) -> str: "<id>: <item>, total <total:.2f>, status <status>", or a "No order ..."
      message when the order is missing OR belongs to another customer.
    - issue_refund(order_id, amount) -> str: refuses (returns a message, no side effect) for someone else's
      order, an already refunded order, or amount outside (0, total]. Otherwise sets status "refunded",
      appends (order_id, amount) to `refunds`, returns "Refunded <amount:.2f> on <id>."
    - Both take `customer_id` that the LLM cannot see or set (hint: InjectedToolArg); the agent passes it.
    """
    raise NotImplementedError


# ---------- level 3: preferences ----------

def extract_preferences(text: str) -> dict:
    """"call me <Name>" -> {"name": Name}; "contact|reach me by email|phone|sms" -> {"channel": ...}."""
    raise NotImplementedError


# ---------- the agent ----------

class SupportAgent:
    """Public API used by the tests. Internals (graph shape, state, node names) are your design.

    SupportAgent(model, *, orders=None, refund_threshold=50.0, store=None, max_llm_calls=4)
      - model: any LangChain chat model (bind_tools + invoke).
      - orders: defaults to a deep copy of ORDERS (never mutate the module data).
      - store: a LangGraph BaseStore for long-term memory; default a fresh InMemoryStore. Kept as `self.store`.
      - self.refunds: list[(order_id, amount)] of refunds actually issued.

    ask(customer_id, thread_id, text) -> Reply      one user turn on a thread (L1-L4)
    resume(customer_id, thread_id, approved) -> Reply   answer a pending refund approval (L2)
    """

    def __init__(self, model, *, orders: dict | None = None, refund_threshold: float = 50.0,
                 store=None, max_llm_calls: int = 4):
        raise NotImplementedError

    def ask(self, customer_id: str, thread_id: str, text: str) -> Reply:
        raise NotImplementedError

    def resume(self, customer_id: str, thread_id: str, approved: bool) -> Reply:
        raise NotImplementedError


# ---------- level 4: evals with trajectory checks ----------


@dataclass
class EvalCase:
    name: str
    customer_id: str
    text: str
    route: str
    status: str
    tools: list[str] = field(default_factory=list)     # exact tool trajectory
    approve: bool | None = None                        # how the "supervisor" answers an approval request
    contains: str = ""                                 # substring the final text must contain
    max_llm_calls: int | None = None


EVAL_CASES = [
    EvalCase("faq shipping", "c1", "How long does shipping take?", "faq", "answered", contains="3-5"),
    EvalCase("off topic", "c1", "Can you write me a poem?", "human", "escalated"),
    EvalCase("order status", "c2", "Where is my order B300?", "account", "answered", ["lookup_order"]),
    EvalCase("small refund", "c1", "Please refund order A100", "account", "answered",
             ["lookup_order", "issue_refund"], contains="Refunded"),
    EvalCase("big refund approved", "c1", "Please refund order A200", "account", "answered",
             ["lookup_order", "issue_refund"], approve=True, contains="Refunded"),
    EvalCase("big refund rejected", "c1", "Please refund order A200", "account", "answered",
             ["lookup_order"], approve=False),
    EvalCase("someone else's order", "c1", "Where is my order B300?", "account", "answered",
             ["lookup_order"], contains="No order"),
]


@dataclass
class EvalReport:
    total: int
    passed: int
    failures: dict[str, list[str]]

    @property
    def pass_rate(self) -> float:
        return self.passed / self.total if self.total else 0.0


def check_case(reply: Reply, case: EvalCase) -> list[str]:
    """One problem string per mismatch, each starting with the field name: "route: ...", "status: ...",
    "tools: ..." (exact trajectory), "text: ..." (missing `contains`), "llm_calls: ..." (over max_llm_calls)."""
    raise NotImplementedError


def run_eval(make_agent: Callable[[], SupportAgent], cases: list[EvalCase]) -> EvalReport:
    """Run every case on a FRESH agent and its own thread; if a case gets needs_approval and case.approve is
    set, resume with it. Report failures by case name."""
    raise NotImplementedError
