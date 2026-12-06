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


# ---------- level 1: deterministic classify + FAQ lookup ----------

def classify(text: str) -> str:
    low = text.lower()
    if ORDER_ID.search(text) or any(k in low for k in ACCOUNT_KEYWORDS):
        return "account"
    return "faq" if find_faq(text) else "human"


def find_faq(text: str) -> str | None:
    low = text.lower()
    return next((topic for topic, words in FAQ_KEYWORDS.items() if any(w in low for w in words)), None)


# ---------- level 2: tools, scoped to the customer ----------

def make_tools(orders: dict, refunds: list) -> list:
    """Tools close over the order data and the refund ledger. `customer_id` is injected, never chosen by the LLM."""

    @tool
    def lookup_order(order_id: str, customer_id: Annotated[str, InjectedToolArg]) -> str:
        """Look up one of the customer's orders by id (like A100)."""
        order = orders.get(order_id)
        if not order or order["customer"] != customer_id:
            return f"No order {order_id} on this account."  # same answer for "missing" and "not yours"
        return f"{order_id}: {order['item']}, total {order['total']:.2f}, status {order['status']}"

    @tool
    def issue_refund(order_id: str, amount: float, customer_id: Annotated[str, InjectedToolArg]) -> str:
        """Refund `amount` on one of the customer's orders."""
        order = orders.get(order_id)
        if not order or order["customer"] != customer_id:
            return f"No order {order_id} on this account."
        if order["status"] == "refunded":
            return f"Order {order_id} was already refunded."
        if not 0 < amount <= order["total"]:
            return f"Refund must be between 0 and {order['total']:.2f}."
        order["status"] = "refunded"
        refunds.append((order_id, amount))
        return f"Refunded {amount:.2f} on {order_id}."

    return [lookup_order, issue_refund]


# ---------- level 3: preferences ----------

def extract_preferences(text: str) -> dict:
    prefs = {}
    if m := re.search(r"\bcall me (\w+)", text, re.IGNORECASE):
        prefs["name"] = m.group(1)
    if m := re.search(r"\b(?:contact|reach) me by (email|phone|sms)\b", text, re.IGNORECASE):
        prefs["channel"] = m.group(1).lower()
    return prefs


# ---------- the graph ----------

class State(MessagesState):
    customer_id: str
    route: str
    memory: str
    llm_calls: int
    tools_run: list[str]
    status: str


class SupportAgent:
    def __init__(self, model, *, orders: dict | None = None, refund_threshold: float = 50.0,
                 store=None, max_llm_calls: int = 4):
        self.model = model
        self.orders = copy.deepcopy(ORDERS if orders is None else orders)
        self.refunds: list[tuple[str, float]] = []
        self.refund_threshold = refund_threshold
        self.max_llm_calls = max_llm_calls
        self.store = store if store is not None else InMemoryStore()
        self.tools = {t.name: t for t in make_tools(self.orders, self.refunds)}
        self.llm = model.bind_tools(list(self.tools.values()))
        self.graph = self._build()

    # --- nodes ---

    def _memory(self, state: State, runtime: Runtime) -> dict:
        """Recall what we know about this customer, then remember this request. Namespaced per customer."""
        ns = ("customers", state["customer_id"])
        question = state["messages"][-1].text
        profile = (runtime.store.get(ns, "profile") or None)
        profile = dict(profile.value) if profile else {}
        issues = sorted(runtime.store.search((*ns, "issues"), limit=1000), key=lambda it: it.key)
        recalled = []
        if profile:
            recalled.append("Preferences: " + ", ".join(f"{k}={v}" for k, v in sorted(profile.items())))
        recalled += [f"Past issue ({it.value['route']}): {it.value['summary']}" for it in issues[-MAX_RECALLED_ISSUES:]]
        if prefs := extract_preferences(question):
            runtime.store.put(ns, "profile", {**profile, **prefs})
        route = classify(question)
        runtime.store.put((*ns, "issues"), f"{len(issues):06d}", {"route": route, "summary": question[:100]})
        return {"memory": "\n".join(recalled), "route": route}

    def _system(self, state: State, prompt: str) -> SystemMessage:
        if state.get("memory"):
            prompt += f"\n\nWhat we know about this customer:\n{state['memory']}"
        return SystemMessage(prompt)

    def _route(self, state: State) -> str:
        return state["route"]

    def _faq(self, state: State) -> dict:
        question = state["messages"][-1]
        entry = FAQ[find_faq(question.text)]
        if state["llm_calls"] >= self.max_llm_calls:  # degrade: the policy text itself is still a useful answer
            return {"messages": [AIMessage(entry)], "status": "answered"}
        reply = self.model.invoke([self._system(state, FAQ_PROMPT.format(entry=entry)), question])
        return {"messages": [AIMessage(reply.text)], "llm_calls": state["llm_calls"] + 1, "status": "answered"}

    def _human(self, state: State) -> dict:
        return {"messages": [AIMessage(HANDOFF_TEXT)], "status": "escalated"}

    def _agent(self, state: State) -> Command:
        if state["llm_calls"] >= self.max_llm_calls:
            return Command(goto=END, update={"messages": [AIMessage(BUDGET_TEXT)], "status": "escalated"})
        reply = self.llm.invoke([self._system(state, ACCOUNT_PROMPT), *state["messages"]])
        update = {"messages": [reply], "llm_calls": state["llm_calls"] + 1}
        if reply.tool_calls:
            return Command(goto="tools", update=update)
        return Command(goto=END, update={**update, "status": "answered"})

    def _tools(self, state: State) -> dict:
        calls = state["messages"][-1].tool_calls
        risky = [c for c in calls if c["name"] == "issue_refund" and c["args"].get("amount", 0) > self.refund_threshold]
        # interrupt BEFORE any side effect: on resume this node runs again from the top
        approved = interrupt({"refunds": [c["args"] for c in risky]}) if risky else True
        results, ran = [], list(state["tools_run"])
        for c in calls:
            if c in risky and not approved:
                results.append(ToolMessage(NOT_APPROVED, tool_call_id=c["id"]))
                continue
            t = self.tools.get(c["name"])
            out = t.invoke({**c["args"], "customer_id": state["customer_id"]}) if t else f"Unknown tool {c['name']}"
            results.append(ToolMessage(out, tool_call_id=c["id"]))
            ran.append(c["name"])
        return {"messages": results, "tools_run": ran}

    def _build(self):
        b = StateGraph(State)
        b.add_node("memory", self._memory)
        b.add_node("faq", self._faq)
        b.add_node("human", self._human)
        b.add_node("agent", self._agent, destinations=("tools", END))
        b.add_node("tools", self._tools)
        b.add_edge(START, "memory")
        b.add_conditional_edges("memory", self._route, {"faq": "faq", "human": "human", "account": "agent"})
        b.add_edge("tools", "agent")
        b.add_edge("faq", END)
        b.add_edge("human", END)
        return b.compile(checkpointer=InMemorySaver(), store=self.store)

    # --- public API ---

    def _reply(self, out: dict) -> Reply:
        if "__interrupt__" in out:
            return Reply("Waiting for a supervisor to approve the refund.", "needs_approval", out["route"],
                         out["tools_run"], out["llm_calls"], out["__interrupt__"][0].value)
        return Reply(out["messages"][-1].text, out["status"], out["route"], out["tools_run"], out["llm_calls"])

    def ask(self, customer_id: str, thread_id: str, text: str) -> Reply:
        turn = {"messages": [HumanMessage(text)], "customer_id": customer_id, "llm_calls": 0, "tools_run": [],
                "status": "", "memory": ""}
        return self._reply(self.graph.invoke(turn, {"configurable": {"thread_id": thread_id}}))

    def resume(self, customer_id: str, thread_id: str, approved: bool) -> Reply:
        return self._reply(self.graph.invoke(Command(resume=approved), {"configurable": {"thread_id": thread_id}}))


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
    problems = []
    for name in ("route", "status", "tools"):
        if getattr(reply, name) != getattr(case, name):
            problems.append(f"{name}: expected {getattr(case, name)!r}, got {getattr(reply, name)!r}")
    if case.contains and case.contains not in reply.text:
        problems.append(f"text: missing {case.contains!r}")
    if case.max_llm_calls is not None and reply.llm_calls > case.max_llm_calls:
        problems.append(f"llm_calls: {reply.llm_calls} > {case.max_llm_calls}")
    return problems


def run_eval(make_agent: Callable[[], SupportAgent], cases: list[EvalCase]) -> EvalReport:
    failures = {}
    for i, case in enumerate(cases):
        agent = make_agent()  # fresh agent per case: no state leaks between cases
        reply = agent.ask(case.customer_id, f"eval-{i}", case.text)
        if reply.status == "needs_approval" and case.approve is not None:
            reply = agent.resume(case.customer_id, f"eval-{i}", case.approve)
        if problems := check_case(reply, case):
            failures[case.name] = problems
    return EvalReport(len(cases), len(cases) - len(failures), failures)
