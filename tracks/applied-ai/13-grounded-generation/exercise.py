import re

MODEL = "claude-haiku-5-5"
REFUSAL = "I don't know based on the provided documents."
# TODO: write the grounding rules: answer ONLY from <documents>, cite after every sentence in square brackets
# (show an example like [kb-07]), cite only ids you were given, no outside knowledge, and reply exactly REFUSAL
# when the documents don't contain the answer.
SYSTEM_PROMPT = ""

CITATION = re.compile(r"\[([\w#-]+(?:\s*,\s*[\w#-]+)*)\]")
NUMBER = re.compile(r"\d+(?:[.,]\d+)*")


# ---------- given helpers ----------

def text_of(message) -> str:
    return "".join(b.text for b in message.content if b.type == "text")


def sentences(text: str) -> list[str]:
    """Split an answer into sentences; a citation right after a full stop stays with its sentence."""
    parts = re.split(r"(?<=[.!?\]])\s+(?=[A-Z])|\n+", text.strip())
    return [p.strip() for p in parts if re.search(r"[A-Za-z]", CITATION.sub("", p))]


# ---------- your task ----------

def format_context(chunks: list[dict]) -> str:
    """<documents>, then one <document id="..." title="..."> per chunk (text on its own line), then </documents>,
    all joined by newlines."""
    raise NotImplementedError


def build_request(question: str, chunks: list[dict], *, model: str = MODEL, max_tokens: int = 400) -> dict:
    """kwargs for client.messages.create: system=SYSTEM_PROMPT, thinking disabled, one user message whose content
    is format_context(chunks), a blank line, then <question>...</question>."""
    raise NotImplementedError


def citations_in(text: str) -> list[str]:
    """Ids cited as [id] or [id1, id2], in order of first appearance, no duplicates. Use CITATION."""
    raise NotImplementedError


def parse_answer(text: str) -> dict:
    """{"text", "citations", "refused"}; refused = the answer starts with "I don't know" (any case, either apostrophe)."""
    raise NotImplementedError


def validate(parsed: dict, chunks: list[dict]) -> list[str]:
    """Issues, in this order: unknown_citation:<id> per cited id not retrieved; no_citations; then per sentence:
    uncited:<sentence>, and unsupported_number:<n> (sorted) for numbers not in the text of that sentence's cited
    chunks. A refusal has no issues."""
    raise NotImplementedError


def answer(client, index, docs: list[dict], question: str, k: int = 3) -> dict:
    """Retrieve top-k with index.search, call the API once, parse and validate.
    Returns parse_answer(...) plus "retrieved" (ids) and "issues"."""
    raise NotImplementedError


def build_search_result_request(question: str, chunks: list[dict], *, model: str = MODEL,
                                max_tokens: int = 1024) -> dict:
    """Same job with the API's native citations: one search_result block per chunk (source=id, title, a single
    text block, citations enabled), then the question as a text block. Thinking disabled, no system prompt."""
    raise NotImplementedError


def native_citations(message) -> list[tuple[str, list[str]]]:
    """For every text block: (text, [source of each search_result_location citation])."""
    raise NotImplementedError
