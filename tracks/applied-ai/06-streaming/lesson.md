# Streaming: tokens to the UI, the final message after

**Why this exists.** A 600-token answer takes several seconds to generate. Without streaming, the user stares
at a spinner for all of it. With streaming, the first words show up in well under a second and the total time
is the same. **Time to first token (TTFT)** is the number users feel, and the one you will be asked to measure.

**First principles**
- Streaming is server-sent events: `message_start`, then per block `content_block_start` /
  `content_block_delta`... / `content_block_stop`, then `message_delta` (carries `stop_reason` and final
  output `usage`) and `message_stop`.
- The SDK's helper does the bookkeeping:
  ```python
  with client.messages.stream(model=..., max_tokens=..., messages=...) as stream:
      for text in stream.text_stream:      # just the text deltas, as they arrive
          ...
      final = stream.get_final_message()   # the accumulated Message, same shape as messages.create()
  ```
  `text_stream` skips thinking and tool-input deltas; iterate `stream` itself for every event.
- **The stop reason only exists at the end.** You have already shown the text by the time you learn it was
  `max_tokens` (truncated: tell the user, offer "continue") or `refusal` (a safety classifier stopped the reply:
  replace the partial text, don't store it as an answer). Check it on the final message, always.
- **Cancelling** is closing the connection: break out of the loop and leave the `with` block (it calls
  `close()`). Don't call `get_final_message()` after a cancel: it reads the rest of the stream first, which is
  the opposite of cancelling. Output tokens generated before the cancel are still billed.
- **Measure with an injected clock.** `clock=time.monotonic` as a parameter lets tests drive time exactly, and
  `monotonic` (not `time.time`) never jumps when the system clock is adjusted.

The fixtures are a real stream: `story.chunks.json` holds the text deltas exactly as they arrived from
`claude-haiku-5-5` (note how they split mid-word), `story.json` the final message. The local `replay.py` adds a
`stream()` that replays them, and `client.on_chunk` lets the tests advance a fake clock per chunk.

## Your task (`exercise.py`)
`stream_reply(client, prompt, on_text, *, model, max_tokens, clock, should_cancel) -> StreamResult`
1. Open `client.messages.stream(...)` with one user message. Take `start = clock()` before opening it.
2. For each text chunk: if `should_cancel()` is true, stop and return
   `StreamResult(text_so_far, None, ttft, elapsed, None, cancelled=True)` without reading further. Otherwise
   record TTFT on the first chunk, keep the chunk, and call `on_text(chunk)`.
3. After the loop, read the final message: `stop_reason`, `usage.output_tokens`, `total_seconds`,
   `truncated` (`max_tokens`) and `refused` (`refusal`, and then `text` is `""`).

Run with `GYM_LIVE=1` to stream from the real API and measure a real TTFT.

## In production
- **Stream by default for user-facing calls.** It's also how you avoid HTTP timeouts on long outputs: the SDK
  refuses non-streaming requests it estimates will take over ~10 minutes.
- **Errors can arrive mid-stream** (an `overloaded_error` event after some text). You can't silently retry
  without the user seeing duplicate text: either restart the message in the UI or continue from what you have.
- **Server to browser:** your backend re-emits deltas over SSE or a WebSocket. Flush per chunk, and make the
  browser's "stop" button cancel the upstream request too, or you pay for tokens nobody reads.
- **Tool use while streaming:** tool inputs stream as `input_json` deltas; run the tool only after the final
  message, when the input is complete and validated.
- **What to log:** TTFT, total time, output tokens, stop reason, and the request id (`stream.request_id`).
  Tokens per second after the first token tells you whether slowness is queueing (TTFT) or generation.

## What an interviewer would probe
- "TTFT went from 400 ms to 3 s after a prompt change. Total time barely moved. What happened?" (Usually more
  input to process before the first token, or thinking before text: look at input tokens and thinking.)
- "How do you show a partial answer and still handle a refusal or truncation correctly?"
- "User clicks stop. What do you do on the server, and are those tokens billed?"
- "Why test with an injected clock instead of `time.sleep` in a fake?" (Deterministic, instant tests.)

## How this connects
- **05 tool loop:** each turn of an agent can stream; the loop runs on `get_final_message()`.
- **langgraph 30 (observability)** uses an injected clock and `get_stream_writer` custom events; the same
  TTFT/total measurements belong in that run summary.
- **langgraph 21 / 27 (reliability):** a mid-stream failure is the hardest retry case: decide whether to
  restart or resume, and make the UI honest about it.
- Next: **07 reliability & cost** (retries, timeouts, caching), the other half of "fast and cheap".
