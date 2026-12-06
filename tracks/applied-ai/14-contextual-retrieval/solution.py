import re

from retrieval import BM25Index, rrf

MODEL = "claude-haiku-5-5"
CONTEXT_SYSTEM = (
    "You help a search engine index the Kestrel help center. Long guides are split into chunks, and a chunk "
    "on its own often loses the subject it is about (a chunk may say 'they' or 'it' where the guide means "
    "guests, API tokens or automation rules). Given the whole guide and one chunk, you write a short context "
    "that names the guide, the subject and the question the chunk answers, so a keyword search for that "
    "subject finds the chunk. Reply with only the context: one or two plain sentences, no preamble."
)
REWRITE_SYSTEM = (
    "You turn the last user message of a support conversation into search queries for the Kestrel help "
    "center. Resolve pronouns and references using the conversation, so each query makes sense on its own. "
    "Reply with one to three queries, each inside its own <query></query> tags, most likely first, and nothing else."
)


# ---------- given ----------

def split_guide(guide: dict) -> list[dict]:
    """Paragraph chunks of one guide: {"id": "g1#0", "doc_id": "g1", "text": ...}. Note: no title."""
    paras = [p.strip() for p in guide["text"].split("\n\n") if p.strip()]
    return [{"id": f"{guide['id']}#{i}", "doc_id": guide["id"], "text": p} for i, p in enumerate(paras)]


def text_of(message) -> str:
    return "".join(b.text for b in message.content if b.type == "text")


# ---------- your task: contextual retrieval ----------

def situate_request(document: str, chunk: str, *, model: str = MODEL, max_tokens: int = 150) -> dict:
    return {
        "model": model,
        "max_tokens": max_tokens,
        "system": CONTEXT_SYSTEM,
        "thinking": {"type": "disabled"},
        "messages": [{"role": "user", "content": [
            {"type": "text", "text": f"<document>\n{document}\n</document>", "cache_control": {"type": "ephemeral"}},
            {"type": "text", "text": f"<chunk>\n{chunk}\n</chunk>"},
        ]}],
    }


def contextualize(client, guide: dict) -> tuple[list[dict], list]:
    """One call per chunk, document block cached. Returns (chunks with a "context" key, the raw messages)."""
    chunks, messages = [], []
    for c in split_guide(guide):
        msg = client.messages.create(**situate_request(guide["text"], c["text"]))
        messages.append(msg)
        chunks.append({**c, "context": text_of(msg).strip()})
    return chunks, messages


def cache_read_share(messages) -> float:
    """Share of all input tokens that were served from the cache."""
    read = sum(m.usage.cache_read_input_tokens or 0 for m in messages)
    total = sum((m.usage.cache_read_input_tokens or 0) + (m.usage.cache_creation_input_tokens or 0)
                + m.usage.input_tokens for m in messages)
    return read / total if total else 0.0


def with_context(chunks: list[dict]) -> list[dict]:
    return [{"id": c["id"], "text": f"{c['context']}\n\n{c['text']}"} for c in chunks]


def recall_at_k(index, labeled: list[dict], k: int) -> float:
    hits = sum(q["gold"] in [i for i, _ in index.search(q["query"], k)] for q in labeled)
    return hits / len(labeled)


def mrr(index, labeled: list[dict], k: int = 10) -> float:
    total = 0.0
    for q in labeled:
        ranked = [i for i, _ in index.search(q["query"], k)]
        total += 1 / (ranked.index(q["gold"]) + 1) if q["gold"] in ranked else 0.0
    return total / len(labeled)


def retrieval_gain(plain: list[dict], contextual: list[dict], labeled: list[dict], k: int = 1) -> dict:
    a, b = BM25Index(plain), BM25Index(contextual)
    before, after = recall_at_k(a, labeled, k), recall_at_k(b, labeled, k)
    return {"recall_before": before, "recall_after": after, "mrr_before": mrr(a, labeled),
            "mrr_after": mrr(b, labeled), "gain": after - before}


# ---------- your task: query rewriting ----------

def rewrite_request(history: list[dict], followup: str, *, model: str = MODEL, max_tokens: int = 120) -> dict:
    convo = "\n".join(f"{m['role']}: {m['content']}" for m in history)
    return {
        "model": model,
        "max_tokens": max_tokens,
        "system": REWRITE_SYSTEM,
        "thinking": {"type": "disabled"},
        "messages": [{"role": "user", "content":
                      f"<conversation>\n{convo}\n</conversation>\n<last_message>{followup}</last_message>"}],
    }


def parse_queries(text: str) -> list[str]:
    return [q.strip() for q in re.findall(r"<query>(.*?)</query>", text, re.S) if q.strip()]


def multi_query_search(index, queries: list[str], k: int = 3) -> list[str]:
    return rrf([[i for i, _ in index.search(q, 10)] for q in queries])[:k]


def rewrite_and_search(client, index, history: list[dict], followup: str, k: int = 3) -> dict:
    msg = client.messages.create(**rewrite_request(history, followup))
    queries = parse_queries(text_of(msg)) or [followup]  # fall back to the raw message rather than fail
    return {"queries": queries, "results": multi_query_search(index, queries, k)}
