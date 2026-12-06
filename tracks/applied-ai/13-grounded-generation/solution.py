import re

MODEL = "claude-haiku-5-5"
REFUSAL = "I don't know based on the provided documents."
SYSTEM_PROMPT = (
    "You are the Kestrel help-center assistant. Answer the question using ONLY the documents inside "
    "<documents>. Write plain prose, at most four sentences. End every sentence with the id of the document "
    "that supports it in square brackets, for example [kb-07]. Cite only ids that appear in a "
    "<document id=\"...\"> tag. Do not use outside knowledge and do not guess numbers. "
    f"If the documents do not contain the answer, reply exactly: {REFUSAL}"
)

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
    docs = "\n".join(f'<document id="{c["id"]}" title="{c["title"]}">\n{c["text"]}\n</document>' for c in chunks)
    return f"<documents>\n{docs}\n</documents>"


def build_request(question: str, chunks: list[dict], *, model: str = MODEL, max_tokens: int = 400) -> dict:
    return {
        "model": model,
        "max_tokens": max_tokens,
        "system": SYSTEM_PROMPT,
        "thinking": {"type": "disabled"},
        "messages": [{"role": "user", "content": f"{format_context(chunks)}\n\n<question>{question}</question>"}],
    }


def citations_in(text: str) -> list[str]:
    out = []
    for group in CITATION.findall(text):
        for id_ in re.split(r"\s*,\s*", group):
            if id_ not in out:
                out.append(id_)
    return out


def parse_answer(text: str) -> dict:
    refused = text.strip().replace("’", "'").lower().startswith("i don't know")
    return {"text": text, "citations": citations_in(text), "refused": refused}


def _numbers(text: str) -> set[str]:
    return {n.replace(",", "") for n in NUMBER.findall(text)}


def validate(parsed: dict, chunks: list[dict]) -> list[str]:
    if parsed["refused"]:
        return []
    by_id = {c["id"]: c["text"] for c in chunks}
    issues = [f"unknown_citation:{i}" for i in parsed["citations"] if i not in by_id]
    if not parsed["citations"]:
        issues.append("no_citations")
    for s in sentences(parsed["text"]):
        cited = [i for i in citations_in(s) if i in by_id]
        if not citations_in(s):
            issues.append(f"uncited:{s}")
        support = _numbers(" ".join(by_id[i] for i in cited))
        issues += [f"unsupported_number:{n}" for n in sorted(_numbers(CITATION.sub("", s)) - support)]
    return issues


def answer(client, index, docs: list[dict], question: str, k: int = 3) -> dict:
    by_id = {d["id"]: d for d in docs}
    chunks = [by_id[i] for i, _ in index.search(question, k)]
    msg = client.messages.create(**build_request(question, chunks))
    parsed = parse_answer(text_of(msg))
    return {**parsed, "retrieved": [c["id"] for c in chunks], "issues": validate(parsed, chunks)}


def build_search_result_request(question: str, chunks: list[dict], *, model: str = MODEL,
                                max_tokens: int = 1024) -> dict:
    results = [{"type": "search_result", "source": c["id"], "title": c["title"],
                "content": [{"type": "text", "text": c["text"]}], "citations": {"enabled": True}} for c in chunks]
    return {
        "model": model,
        "max_tokens": max_tokens,
        "thinking": {"type": "disabled"},
        "messages": [{"role": "user", "content": [*results, {"type": "text", "text": question}]}],
    }


def native_citations(message) -> list[tuple[str, list[str]]]:
    out = []
    for b in message.content:
        if b.type == "text":
            sources = [c.source for c in (b.citations or []) if c.type == "search_result_location"]
            out.append((b.text, sources))
    return out
