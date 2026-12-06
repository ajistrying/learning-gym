import operator
from typing import Annotated, Literal, TypedDict

from langgraph.graph import END, START, StateGraph
from langgraph.types import Command

BILLING_WORDS = ("refund", "invoice", "charge")
TECH_WORDS = ("error", "crash", "bug")


class Ticket(TypedDict, total=False):
    text: str
    category: str
    handled_by: str


def _handler(name: str):
    def handle(state: Ticket) -> dict:
        return {"handled_by": name}

    return handle


class Audit(TypedDict, total=False):
    findings: Annotated[list[str], operator.add]
    report: str


def lint(state: Audit) -> dict:
    return {"findings": ["lint: unused import"]}


def scan_deps(state: Audit) -> dict:
    return {"findings": ["deps: outdated requests"]}


def scan_licenses(state: Audit) -> dict:
    return {"findings": ["licenses: GPL in vendor/"]}


def report(state: Audit) -> dict:
    return {"report": f"{len(state['findings'])} findings: " + "; ".join(sorted(state["findings"]))}


def triage(state: Ticket) -> Command[Literal["billing", "tech", "human"]]:
    text = state["text"].lower()
    if any(w in text for w in BILLING_WORDS):
        category = "billing"
    elif any(w in text for w in TECH_WORDS):
        category = "tech"
    else:
        category = "human"
    return Command(update={"category": category}, goto=category)


def build_triage():
    builder = StateGraph(Ticket)
    builder.add_node("triage", triage, destinations=("billing", "tech", "human"))
    for name in ("billing", "tech", "human"):
        builder.add_node(name, _handler(name))
        builder.add_edge(name, END)
    builder.add_edge(START, "triage")
    return builder.compile()


def build_audit():
    builder = StateGraph(Audit)
    builder.add_node("lint", lint)
    builder.add_node("scan_deps", scan_deps)
    builder.add_node("scan_licenses", scan_licenses)
    builder.add_node("report", report, defer=True)
    builder.add_edge(START, "lint")
    builder.add_edge(START, "scan_deps")
    builder.add_edge("scan_deps", "scan_licenses")
    builder.add_edge("lint", "report")
    builder.add_edge("scan_licenses", "report")
    builder.add_edge("report", END)
    return builder.compile()
