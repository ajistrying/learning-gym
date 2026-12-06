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
    raise NotImplementedError


def build_triage():
    # TODO: "triage" (routes itself with Command; declare its destinations) + "billing"/"tech"/"human" (use _handler)
    raise NotImplementedError


def build_audit():
    # TODO: START -> lint -> report and START -> scan_deps -> scan_licenses -> report; report runs once, last
    raise NotImplementedError
