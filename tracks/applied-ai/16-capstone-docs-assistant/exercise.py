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
        """Keep the client and config (default Config()), copy docs into your own {id: doc} store, and build the
        chunks and indexes. self.chunks: [{"id": "kb-01#0", "doc_id", "title", "text"}] via chunk_words."""
        raise NotImplementedError

    def retrieve(self, query: str) -> list[dict]:
        """Top config.k chunk dicts. BM25 by default; with config.hybrid, rrf over BM25 and TrigramIndex top-20s."""
        raise NotImplementedError

    # ---------- level 2: hybrid (in retrieve) and freshness ----------

    def upsert_document(self, doc: dict) -> None:
        """Add or replace a document; retrieval must reflect it immediately."""
        raise NotImplementedError

    def remove_document(self, doc_id: str) -> bool:
        """Drop a document and its chunks; False if it wasn't there."""
        raise NotImplementedError

    # ---------- level 3: grounded answer with citations and cost ----------

    def build_request(self, question: str, chunks: list[dict]) -> dict:
        """Stage 13's request, with chunk ids and config.model / config.max_tokens."""
        raise NotImplementedError

    def ask(self, question: str) -> Answer:
        """Retrieve, one API call, parse citations, detect refusal, list issues (unknown_citation:<id>,
        no_citations, unsupported_number:<n> over the whole answer vs the cited chunks, then truncated),
        usage dict and estimated cost. A refusal has no issues except truncation."""
        raise NotImplementedError

    # ---------- level 4: evaluate ----------

    def evaluate(self, cases: list[dict]) -> dict:
        """ask() each case in order. Per case: id, recall (gold DOC ids found among retrieved chunks' docs,
        None without gold), refusal_ok, grounded (no issues), cost_usd. Aggregate: recall (skip None),
        refusal_accuracy, grounded_rate, mean_cost_usd."""
        raise NotImplementedError


def estimate_cost(model: str, usage: dict) -> float:
    """USD from a usage dict: input, cache writes (x CACHE_WRITE) and cache reads (x CACHE_READ) at the input
    price, output at the output price. Unknown model -> KeyError."""
    raise NotImplementedError
