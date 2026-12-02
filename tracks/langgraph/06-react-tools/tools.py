"""The research agent's tools. Offline on purpose: a tiny fixed corpus instead of the web."""
from langchain_core.tools import tool

CORPUS = {
    "langgraph": "LangGraph is a library for building stateful, multi-step LLM applications as graphs.",
    "react": "ReAct interleaves reasoning and acting: the model calls tools and reads their results.",
    "python": "Python 3.12 was released in October 2023.",
}


@tool
def search(query: str) -> str:
    """Look up a short fact about a topic in the research corpus."""
    hits = [text for key, text in CORPUS.items() if key in query.lower()]
    return "\n".join(hits) or f"No results for {query!r}."


@tool
def calculator(expression: str) -> str:
    """Evaluate an arithmetic expression such as '2 * (3 + 4)'."""
    if not set(expression) <= set("0123456789+-*/(). "):
        raise ValueError(f"unsupported characters in {expression!r}")
    return str(eval(expression, {"__builtins__": {}}))  # safe: only digits and operators reach here


TOOLS = [search, calculator]
