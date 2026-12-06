import re
from dataclasses import dataclass, field

from retrieval import BM25Index, TrigramIndex, chunk_words, rrf

MODEL = "claude-haiku-5-5"
REFUSAL = "I don't know based on the provided documents."
SYSTEM_PROMPT = (
    "You are the Kestrel help-center assistant. Answer the question using ONLY the documents inside "
    "<documents>. Write plain prose, at most four sentences. End every sentence with the id of the document "
    "that supports it in square brackets, for example [kb-07#0]. Cite only ids that appear in a "
    "<document id=\"...\"> tag. Do not use outside knowledge and do not guess numbers. "
    f"If the documents do not contain the answer, reply exactly: {REFUSAL}"
)
CITATION = re.compile(r"\[([\w#-]+(?:\s*,\s*[\w#-]+)*)\]")
NUMBER = re.compile(r"\d+(?:[.,]\d+)*")
# USD per million tokens (input, output) for prompts up to 100K tokens. Check the pricing page before trusting.
PRICES = {"claude-haiku-5-5": (0.10, 0.50)}
CACHE_WRITE, CACHE_READ = 1.25, 0.10  # multipliers on the input price (5-minute cache)


@dataclass
class Config:
    k: int = 3
    chunk_size: int = 40      # words
    overlap: int = 10         # words
    hybrid: bool = False
    model: str = MODEL
    max_tokens: int = 400


@dataclass
class Answer:
    text: str
    citations: list[str]
    refused: bool
    issues: list[str]
    retrieved_ids: list[str]
    cost_usd: float
    usage: dict = field(default_factory=dict)


def text_of(message) -> str:
    return "".join(b.text for b in message.content if b.type == "text")


class DocsAssistant:
    # ---------- level 1: ingest, chunk, index, retrieve ----------

    def __init__(self, client, docs: list[dict], config: Config | None = None):
        self.client = client
        self.config = config or Config()
        self.docs = {d["id"]: d for d in docs}
        self._reindex()

    def _reindex(self) -> None:
        c = self.config
        self.chunks = [{"id": f"{d['id']}#{i}", "doc_id": d["id"], "title": d["title"], "text": t}
                       for d in self.docs.values() for i, t in enumerate(chunk_words(d["text"], c.chunk_size, c.overlap))]
        self._by_id = {ch["id"]: ch for ch in self.chunks}
        self._bm25 = BM25Index(self.chunks)
        self._dense = TrigramIndex(self.chunks)

    def retrieve(self, query: str) -> list[dict]:
        k = self.config.k
        if self.config.hybrid:
            ids = rrf([[i for i, _ in self._bm25.search(query, 20)], [i for i, _ in self._dense.search(query, 20)]])[:k]
        else:
            ids = [i for i, _ in self._bm25.search(query, k)]
        return [self._by_id[i] for i in ids]

    # ---------- level 2: hybrid (above) and freshness ----------

    def upsert_document(self, doc: dict) -> None:
        self.docs[doc["id"]] = doc
        self._reindex()

    def remove_document(self, doc_id: str) -> bool:
        if self.docs.pop(doc_id, None) is None:
            return False
        self._reindex()
        return True

    # ---------- level 3: grounded answer with citations and cost ----------

    def build_request(self, question: str, chunks: list[dict]) -> dict:
        docs = "\n".join(f'<document id="{c["id"]}" title="{c["title"]}">\n{c["text"]}\n</document>' for c in chunks)
        return {
            "model": self.config.model,
            "max_tokens": self.config.max_tokens,
            "system": SYSTEM_PROMPT,
            "thinking": {"type": "disabled"},
            "messages": [{"role": "user",
                          "content": f"<documents>\n{docs}\n</documents>\n\n<question>{question}</question>"}],
        }

    def ask(self, question: str) -> Answer:
        chunks = self.retrieve(question)
        msg = self.client.messages.create(**self.build_request(question, chunks))
        text = text_of(msg)
        citations = list(dict.fromkeys(i for g in CITATION.findall(text) for i in re.split(r"\s*,\s*", g)))
        refused = text.strip().replace("’", "'").lower().startswith("i don't know")
        issues = [] if refused else self._issues(text, citations, chunks)
        if msg.stop_reason == "max_tokens":
            issues.append("truncated")
        u = msg.usage
        usage = {"input_tokens": u.input_tokens, "output_tokens": u.output_tokens,
                 "cache_creation_input_tokens": u.cache_creation_input_tokens or 0,
                 "cache_read_input_tokens": u.cache_read_input_tokens or 0}
        return Answer(text, citations, refused, issues, [c["id"] for c in chunks],
                      estimate_cost(self.config.model, usage), usage)

    @staticmethod
    def _issues(text: str, citations: list[str], chunks: list[dict]) -> list[str]:
        by_id = {c["id"]: c["text"] for c in chunks}
        issues = [f"unknown_citation:{i}" for i in citations if i not in by_id]
        if not citations:
            issues.append("no_citations")
        support = {n.replace(",", "") for i in citations if i in by_id for n in NUMBER.findall(by_id[i])}
        claimed = {n.replace(",", "") for n in NUMBER.findall(CITATION.sub("", text))}
        return issues + [f"unsupported_number:{n}" for n in sorted(claimed - support)]

    # ---------- level 4: evaluate ----------

    def evaluate(self, cases: list[dict]) -> dict:
        results = []
        for case in cases:
            ans = self.ask(case["question"])
            docs = {i.split("#")[0] for i in ans.retrieved_ids}
            gold = case["gold_doc_ids"]
            results.append({
                "id": case["id"],
                "recall": sum(g in docs for g in gold) / len(gold) if gold else None,
                "refusal_ok": ans.refused == (not gold),
                "grounded": not ans.issues,
                "cost_usd": ans.cost_usd,
            })
        recalls = [r["recall"] for r in results if r["recall"] is not None]
        n = len(results)
        return {
            "results": results,
            "recall": sum(recalls) / len(recalls) if recalls else 0.0,
            "refusal_accuracy": sum(r["refusal_ok"] for r in results) / n,
            "grounded_rate": sum(r["grounded"] for r in results) / n,
            "mean_cost_usd": sum(r["cost_usd"] for r in results) / n,
        }


def estimate_cost(model: str, usage: dict) -> float:
    inp, out = PRICES[model]
    return (usage["input_tokens"] * inp
            + usage.get("cache_creation_input_tokens", 0) * inp * CACHE_WRITE
            + usage.get("cache_read_input_tokens", 0) * inp * CACHE_READ
            + usage["output_tokens"] * out) / 1_000_000
