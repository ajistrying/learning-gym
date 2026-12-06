# Reliability and cost: retries, fallbacks, prompt caching, model choice

**Why this exists.** The demo works; production gets 429s at peak, 529s during an incident, a call that hangs,
and a bill that grows with every turn. This is the layer every customer deployment needs and few prototypes
have. Three parts, each small.

## Part 1: retries, timeouts, fallback
- **Transient vs permanent.** Retry `429 rate_limit_error`, `5xx` (`500 api_error`, `529 overloaded_error`),
  connection errors and timeouts. Never retry `400`/`401`/`403`/`404`/`413`: the same request fails the same way.
  In the SDK: `RateLimitError`, `InternalServerError` (whose subclass `OverloadedError` is the 529), and
  `APIConnectionError` (whose subclass `APITimeoutError` is the timeout). Exception: a 429 from a monthly spend
  cap has no `retry-after` and won't clear by waiting.
- **Exponential backoff with jitter:** wait `min(cap, base * 2**attempt)`, scaled by a random factor, so a fleet
  of clients doesn't retry in lockstep. If the server sent `retry-after`, use it.
- **The SDK already retries** (408, 409, 429, 5xx and connection errors; `max_retries=2` by default, with
  backoff). That is often enough. Write your own when you need control: more attempts for a batch job, a
  fallback model, logging per attempt, or a deadline. Then set `max_retries=0`, or every one of your attempts
  hides up to 3 SDK attempts.
- **Timeouts:** the default request timeout is 10 minutes. Set one that matches the call:
  `anthropic.Timeout(30.0, connect=5.0)`. Streaming long outputs is the way around long timeouts, not a bigger
  number.
- **Fallback model:** if the primary stays overloaded after its retries, try another model. Different models
  have separate capacity and rate limits. Costs: quality may differ (evaluate the fallback too), and prompt
  caches are per model, so the fallback starts cold.

## Part 2: prompt caching
- Caching is a **prefix match** over the request rendered as `tools` -> `system` -> `messages`. Put a
  `cache_control: {"type": "ephemeral"}` breakpoint at the end of the stable part; the next request whose prefix
  is byte-identical up to that point reads it from cache (default TTL 5 minutes, refreshed on every hit).
- Read it in `usage`: `cache_creation_input_tokens` (written now, billed at **1.25x** input for the 5-minute TTL),
  `cache_read_input_tokens` (read, billed at a small fraction of input, about **0.1x**, lower on some models),
  `input_tokens` (the uncached rest, full price). The fixtures show it for real: the first request wrote 2108
  tokens of handbook, the second read the same 2108.
- Break-even with a 5-minute TTL is the second request. Below a model-specific minimum prefix length
  (512 tokens on the newest models, more on some older ones) nothing is cached and nothing errors:
  `cache_creation_input_tokens` is just 0.
- **Silent invalidators:** a timestamp or user id in the system prompt, `json.dumps` without `sort_keys`, a tool
  list that changes per user, switching model. Anything dynamic goes after the last breakpoint.

## Part 3: choosing a model per task
Pick by **cost per completed task** on your own eval, not by list price. Measure quality and latency per task,
then take the cheapest model that clears both bars. A cheaper model that fails costs the retry plus whatever the
failure costs downstream. Typical shape: Haiku for high-volume classification, routing and extraction; Sonnet
for most production work; Opus for hard reasoning and long agentic tasks.

`PRICES` in `exercise.py` holds per-million-token rates. They change: check the pricing page before quoting one.

## Your task (`exercise.py`)
1. `make_client(**kwargs)`: SDK retries off, `Timeout(30.0, connect=5.0)`.
2. `backoff_delay(attempt, error=None, *, base, cap, jitter)`: `retry-after` header if present, else
   `min(cap, base * 2**attempt) * jitter()`.
3. `call_with_retries(fn, *, max_attempts, sleep, jitter)`: retry transient errors only; no sleep after the last.
4. `create_with_fallback(client, models, *, max_attempts, sleep, jitter, **params)`.
5. `cached_system(text)`, `ask_support(client, question, ...)` (system = the cached `HANDBOOK`).
6. `cost_usd(usage, model)` and `cache_savings(usage, model)`.
7. `choose_model(options, *, min_quality, max_latency_s, input_tokens, output_tokens)`.

`sleep` and `jitter` are injected so the tests run instantly and deterministically. With `GYM_LIVE=1` a live
test makes two real calls and checks the second one reads the cache.

## In production
- Put a **deadline** on the whole operation, not only per attempt: 4 attempts x 30 s is two minutes the user
  may not have.
- Retries multiply load during an incident. Cap attempts, and consider a circuit breaker that fails fast (or
  goes straight to the fallback) when the error rate is high.
- Log `message._request_id` (or the exception's request id) with every failure; it's what Anthropic support
  asks for.
- Watch the **cache hit rate** in production (`cache_read / total input`). A drop after a deploy means someone
  put something dynamic in the prefix.
- For long conversations put a breakpoint on the latest turn as well (or use top-level automatic caching) so
  the history is read from cache too; up to 4 breakpoints per request.

## What an interviewer would probe
- "Which errors do you retry, and which do you never retry? Why?"
- "You added retries and the incident got worse. Why?" (Retry storm: no jitter, too many attempts, SDK retries
  stacked on yours.)
- "Your cache hit rate is 0 even though every request has the same system prompt." (Under the minimum length,
  a timestamp in the prompt, different tool order, different model, more than 5 minutes between requests.)
- "Compute the saving: 2,000-token system prompt, 10,000 requests a day, 5-minute bursts." (Reads at ~0.1x
  instead of 1x on all but the first request of each burst.)
- "How would you decide between Haiku and Sonnet for this classifier?" (Eval set, quality bar, p50/p95
  latency, cost per correct answer.)

## How this connects
- **langgraph 21 (node reliability)**: `RetryPolicy`, timeouts and `CachePolicy` are this, as graph config.
  Note that LangGraph's node cache skips the call entirely; prompt caching still calls the model but bills the
  prefix cheaply.
- **langgraph 27 (reliability & degradation)**: `with_fallbacks` and transient-vs-permanent errors, same rules.
- **langgraph 30 (observability & cost)**: cost from token prices and run budgets; `cost_usd` here is that
  calculation with the cache fields included.
- **05 tool loop**: an agent resends tools + system every turn, so it's the best place for a breakpoint.
- Next: **08 batches**, the other half-price lever, for work nobody waits on.
