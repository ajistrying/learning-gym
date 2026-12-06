# Message Batches: hundreds of items at half price

**Why this exists.** "Classify these 40,000 support tickets", "summarise every contract", "score 2,000 eval
cases": nobody is waiting on any single answer. Sending them one by one costs full price and fights your rate
limits. The **Message Batches API** takes up to 100,000 requests in one call, processes them asynchronously
(most batches finish within an hour; the hard limit is 24 hours) and bills every token at **50%**.

**First principles**
- A batch is a list of `{"custom_id": ..., "params": {...}}`. `params` is exactly what you would pass to
  `messages.create` (no `stream`). `custom_id` must be unique in the batch and match `^[a-zA-Z0-9_-]{1,64}$`.
  It is your join key: **results come back in any order**, so never match them by position.
- Lifecycle: `client.messages.batches.create(requests=[...])` returns a `MessageBatch` with
  `processing_status: "in_progress"` and `request_counts` (processing / succeeded / errored / canceled /
  expired). Poll `client.messages.batches.retrieve(batch_id)` until `processing_status == "ended"`, then iterate
  `client.messages.batches.results(batch_id)`: one `MessageBatchIndividualResponse` per request, with
  `.custom_id` and `.result`.
- `result.type` is one of:
  - `succeeded`: `result.message` is a normal `Message` (content, stop_reason, usage).
  - `errored`: `result.error.error.type` says why. `invalid_request_error` means the params are wrong and
    resubmitting won't help; a server error (`api_error`, `overloaded_error`, ...) is worth resubmitting.
    Errored requests are not billed.
  - `expired`: the batch hit 24 hours before this request ran. Resubmit. Not billed.
  - `canceled`: you cancelled the batch before it ran. Resubmit if you still want it.
- **Validation is asynchronous.** A malformed request doesn't fail `create()`; it comes back `errored` when the
  whole batch ends. The recorded fixture shows it: `t-004` sent an assistant-prefilled conversation, which this
  model rejects, and its error only appeared in the results. Test one request with `messages.create` before
  you submit 40,000.

The fixtures are a real batch of 4 requests against `claude-haiku-5-5` (it took 103 seconds and 6 polls).
`fakes.py` replays it, and can also invent hundreds of results of every kind, using the SDK's real types.

## Your task (`exercise.py`)
1. `build_requests(tickets) -> list[dict]`: `tickets` is a list of `(custom_id, text)`; validate the ids.
2. `run_batch(client, requests, *, poll_interval, max_polls, sleep) -> BatchOutcome`: create, then
   `sleep(poll_interval)` + `retrieve` until ended (`TimeoutError` after `max_polls` polls), then sort the results
   into `messages` (succeeded), `failed` (invalid requests: custom_id -> error message) and `retry` (everything
   else).
3. `parse_label(message)`: tolerate case, whitespace and a trailing period; anything unexpected is `"other"`.
4. `requests_to_retry(requests, outcome)`: the original requests to resubmit, in order.
5. `report(outcome, *, model)`: counts, token totals, standard vs batch cost, and wall-clock seconds from
   `created_at` to `ended_at`.

`GYM_LIVE=1` runs a real 2-request batch. It takes a few minutes and costs a fraction of a cent.

## In production
- **Decide batch vs online per traffic class.** Batch when the result can wait an hour or more (nightly jobs,
  backfills, evals, enrichment). Never for a user-facing request.
- **Persist the batch id** the moment `create()` returns. Your poller will crash at some point; the batch keeps
  running and its results stay downloadable for 29 days.
- **Poll gently** (every 30-60 s or slower). Polling faster doesn't make it finish faster, and batch HTTP calls
  have their own rate limits.
- **Make it idempotent:** derive `custom_id` from your record id, write results keyed by it, and resubmit only
  the `retry` set. Then a re-run after a crash doesn't double-process.
- **Large jobs:** split above 100,000 requests or 256 MB. Results are JSONL; stream them (the SDK iterator
  does) rather than loading the whole file.
- **Stack the discounts:** prompt caching works in batches too (best effort, since requests run concurrently);
  a shared cached system prompt plus 50% off is the cheapest way to run a big classification job.
- A batch is single-shot: no tool loop inside it. Agents that need tools stay on the online API.

## What an interviewer would probe
- "You have 200k documents to classify by tomorrow. Walk me through it." (Chunk into batches, persist ids, poll,
  join by custom_id, resubmit retryable failures, spot-check quality, report cost.)
- "Some results are `errored`. Which do you resubmit?" (Server-side errors and expired: yes. Invalid requests:
  fix the request first.)
- "Why can't you match results to inputs by index?"
- "Batch is 50% cheaper. When is it the wrong choice?" (Someone is waiting; you need tool loops; you need the
  answer to decide the next request.)
- "How do you know the cheap model's labels are good enough?" (Score a labelled sample first; see exercise 07's
  model choice.)

## How this connects
- **07 reliability & cost:** batching and caching are the two "free" cost levers; `report` reuses the same
  token-price arithmetic.
- **langgraph 30 (observability & cost):** the run summary and budget there are the online version of this
  report.
- **langgraph 21 / 27 (reliability):** transient vs permanent failures and idempotent resume are the same
  ideas: here they decide what goes into `requests_to_retry`.
- **05 tool loop:** what a batch can't do. If each item needs tool calls, flatten them (fetch the inputs up
  front, then send one request per item) or stay online.
