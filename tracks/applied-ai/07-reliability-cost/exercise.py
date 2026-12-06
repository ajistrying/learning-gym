import random
import time
from dataclasses import dataclass
from pathlib import Path

import anthropic

MODEL = "claude-haiku-5-5"
HANDBOOK = (Path(__file__).parent / "handbook.md").read_text()  # large and stable: the thing worth caching

# USD per million tokens. cache_write is the 5-minute TTL write (1.25x input). Check the pricing page before
# trusting these: rates change, and cache-read multipliers differ by model.
# shortcut: Haiku 5.5 prices every token kind 5x higher past 100K prompt tokens; ignored here, add a tier if you go there.
PRICES = {
    "claude-opus-5-5": {"input": 4.00, "output": 20.00, "cache_write": 5.00, "cache_read": 0.20},
    "claude-sonnet-5-5": {"input": 2.00, "output": 10.00, "cache_write": 2.50, "cache_read": 0.10},
    "claude-haiku-5-5": {"input": 0.10, "output": 0.50, "cache_write": 0.125, "cache_read": 0.01},
}


# --- Part 1: retries, timeouts, fallback -------------------------------------------------------------

def make_client(**kwargs) -> anthropic.Anthropic:
    """A client whose SDK-level retries are OFF (you own retries) with a 30s request / 5s connect timeout.
    Pass **kwargs through to anthropic.Anthropic (tests pass a fake api_key)."""
    raise NotImplementedError


def backoff_delay(attempt: int, error: Exception | None = None, *, base: float = 0.5, cap: float = 8.0,
                  jitter=random.random) -> float:
    """Seconds to wait before retry number `attempt` (0-based): min(cap, base * 2**attempt) * jitter().
    If the error's HTTP response has a `retry-after` header, use that value instead."""
    raise NotImplementedError


def call_with_retries(fn, *, max_attempts: int = 4, sleep=time.sleep, jitter=random.random):
    """Call fn() up to max_attempts times. Retry only transient failures (429, 5xx incl. 529 overloaded,
    connection errors and timeouts), sleeping backoff_delay() between attempts; re-raise anything else at once,
    and re-raise the last error when attempts run out."""
    raise NotImplementedError


def create_with_fallback(client, models: list[str], *, max_attempts: int = 4, sleep=time.sleep,
                         jitter=random.random, **params):
    """client.messages.create(model=m, **params) for each model in order, each with retries; move to the next
    model only when the current one still fails transiently. Non-transient errors propagate immediately."""
    raise NotImplementedError


# --- Part 2: prompt caching and cost --------------------------------------------------------------------

def cached_system(text: str) -> list[dict]:
    """The system prompt as one text block with an ephemeral cache_control breakpoint."""
    raise NotImplementedError


def ask_support(client, question: str, *, model: str = MODEL, max_tokens: int = 512):
    """One support question, answered against the cached HANDBOOK system prompt. Returns the Message."""
    raise NotImplementedError


def cost_usd(usage, model: str) -> float:
    """Dollar cost of one response: uncached input + cache writes + cache reads + output, at PRICES[model]."""
    raise NotImplementedError


def cache_savings(usage, model: str) -> float:
    """What this request would have cost with no caching (every input token at the input rate) minus what
    it actually cost. Negative on a cache write, positive on a cache read."""
    raise NotImplementedError


# --- Part 3: choosing a model -----------------------------------------------------------------------

@dataclass
class ModelOption:
    model: str
    quality: float  # your eval score on THIS task, 0..1
    p50_latency_s: float  # measured on this task


def choose_model(options: list[ModelOption], *, min_quality: float, max_latency_s: float,
                 input_tokens: int, output_tokens: int) -> str:
    """The cheapest option (for this many tokens, at PRICES) that meets both the quality and latency bar.
    Raise ValueError if none does."""
    raise NotImplementedError
