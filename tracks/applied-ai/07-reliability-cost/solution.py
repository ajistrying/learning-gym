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

# Worth retrying: 429 rate limit, 5xx incl. 529 overloaded (OverloadedError subclasses InternalServerError),
# and connection errors incl. timeouts (APITimeoutError subclasses APIConnectionError).
RETRYABLE = (anthropic.RateLimitError, anthropic.InternalServerError, anthropic.APIConnectionError)


def make_client(**kwargs) -> anthropic.Anthropic:
    return anthropic.Anthropic(max_retries=0, timeout=anthropic.Timeout(30.0, connect=5.0), **kwargs)


def backoff_delay(attempt: int, error: Exception | None = None, *, base: float = 0.5, cap: float = 8.0,
                  jitter=random.random) -> float:
    response = getattr(error, "response", None)
    if response is not None and (retry_after := response.headers.get("retry-after")):
        return float(retry_after)
    return min(cap, base * 2 ** attempt) * jitter()


def call_with_retries(fn, *, max_attempts: int = 4, sleep=time.sleep, jitter=random.random):
    for attempt in range(max_attempts):
        try:
            return fn()
        except RETRYABLE as e:
            if attempt == max_attempts - 1:
                raise
            sleep(backoff_delay(attempt, e, jitter=jitter))


def create_with_fallback(client, models: list[str], *, max_attempts: int = 4, sleep=time.sleep,
                         jitter=random.random, **params):
    for i, model in enumerate(models):
        try:
            return call_with_retries(lambda: client.messages.create(model=model, **params),
                                     max_attempts=max_attempts, sleep=sleep, jitter=jitter)
        except RETRYABLE:
            if i == len(models) - 1:
                raise


def cached_system(text: str) -> list[dict]:
    return [{"type": "text", "text": text, "cache_control": {"type": "ephemeral"}}]


def ask_support(client, question: str, *, model: str = MODEL, max_tokens: int = 512):
    return client.messages.create(model=model, max_tokens=max_tokens, system=cached_system(HANDBOOK),
                                  messages=[{"role": "user", "content": question}])


def cost_usd(usage, model: str) -> float:
    p = PRICES[model]
    return (usage.input_tokens * p["input"] + (usage.cache_creation_input_tokens or 0) * p["cache_write"]
            + (usage.cache_read_input_tokens or 0) * p["cache_read"] + usage.output_tokens * p["output"]) / 1e6


def cache_savings(usage, model: str) -> float:
    p = PRICES[model]
    all_input = usage.input_tokens + (usage.cache_creation_input_tokens or 0) + (usage.cache_read_input_tokens or 0)
    uncached = (all_input * p["input"] + usage.output_tokens * p["output"]) / 1e6
    return uncached - cost_usd(usage, model)


@dataclass
class ModelOption:
    model: str
    quality: float  # your eval score on THIS task, 0..1
    p50_latency_s: float  # measured on this task


def choose_model(options: list[ModelOption], *, min_quality: float, max_latency_s: float,
                 input_tokens: int, output_tokens: int) -> str:
    def cost(o):
        p = PRICES[o.model]
        return input_tokens * p["input"] + output_tokens * p["output"]
    ok = [o for o in options if o.quality >= min_quality and o.p50_latency_s <= max_latency_s]
    if not ok:
        raise ValueError("no model meets the quality and latency bar")
    return min(ok, key=cost).model
