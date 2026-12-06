# Structured output you can trust

**Why this exists.** Most applied-AI features end with code consuming the model's answer: a ticket into a
queue, fields into a database. "Please reply in JSON" plus `json.loads` fails in production on fences,
preambles, truncation and invented fields. The modern stack is: **constrain** the output with the API,
**validate** with your own types, **repair once**, then fail loudly.

**First principles**
- **Structured outputs** (`output_config={"format": {"type": "json_schema", "schema": ...}}`) compile your
  JSON schema into a grammar that constrains sampling. The reply's text block is valid JSON with your required
  keys, types and enums. (This replaces the old prefill-`{` trick, which current models reject with a 400, and
  the forced-tool trick: `tool_choice` `any`/`tool` 400s on Opus 5.5 and Sonnet 5.5.)
- **The grammar supports a JSON Schema subset.** No `minLength`/`maxLength`, no `minimum`/`maximum`, no
  `oneOf`, `additionalProperties` must be `false`. Send an unsupported keyword and you get a 400.
  `anthropic.transform_schema(Model)` strips them into the field description (`{maxLength: 80}`), which is a
  *hint*, not a guarantee.
- **So validate anyway.** Pydantic is the source of truth for business rules (ranges, lengths, cross-field
  checks). The fixture `summary_too_long` is a real Haiku reply: valid JSON, right types, 82-character summary.
- **The guarantee has holes.** `stop_reason: "refusal"` (the refusal wins over the schema) and
  `"max_tokens"` (JSON cut off) can break it. Check the stop reason first; neither is fixed by "repair".
- **Repair once, with the errors.** Append Claude's bad JSON as an assistant turn and a user turn listing the
  exact validation errors, then ask again. One bounded retry; a second failure is an error you surface (the
  `repair_still_too_long` fixture is a real 81-character "repair").

## Your task (`exercise.py`)
`Ticket` (Pydantic) is given: `category` (closed set), `priority` 1-5, `summary` at most 80 chars.
1. `build_request(text, *, model=DEFAULT_MODEL, max_tokens=1024) -> dict`: `system=SYSTEM`, one user turn
   with `text`, and `output_config.format` = `{"type": "json_schema", "schema": transform_schema(Ticket)}`.
2. `extract_ticket(client, text, *, model=DEFAULT_MODEL, max_tokens=1024) -> Ticket`:
   - call; if `stop_reason != "end_turn"` raise `ExtractionError` (no repair);
   - `Ticket.model_validate_json(first_text_block)`; on success return it (one call total);
   - on `ValidationError`, make exactly one repair call: the same request with messages
     `[original user turn, {"role": "assistant", "content": bad_json}, {"role": "user", "content": <errors>}]`,
     where the feedback names each failing field and the validator's message (e.g.
     `- summary: String should have at most 80 characters`);
   - validate the repaired reply; failure (or a bad stop reason) raises `ExtractionError`.

## In production
- **Latency:** the first request with a new schema pays grammar compilation; compiled grammars are cached for
  24h. Changing the schema (or the tool set) invalidates that cache, and changing `output_config.format`
  invalidates your *prompt* cache too.
- **Cost:** the API injects a short format prompt (a few extra input tokens). Each repair is a full extra
  call; track repair rate as a metric: if it climbs, fix the prompt/schema rather than paying for retries.
- **Enum casing** isn't guaranteed (`"Feature_request"`); compare case-insensitively or keep enums lowercase
  and simple.
- **Property order:** required properties come first; don't rely on key order.
- The SDK's `client.messages.parse(output_format=Ticket)` does transform + validate in one call; knowing the
  raw mechanism lets you add the repair step and handle stop reasons yourself.

## What an interviewer would probe
- "Structured outputs guarantee JSON. Why validate?" (unsupported constraints, business rules, refusals,
  truncation.)
- "Why not loop until valid?" (unbounded cost and latency; identical failures; hides systemic prompt bugs.)
- "Structured outputs vs strict tool use?" (format = the final answer's shape; strict tools = schema-valid
  arguments when Claude decides to call a tool. You can use both.)
- "What would you log?" (request id, schema version, validation errors, repair outcome, tokens.)

## How this connects
- **01**'s stop-reason discipline is what keeps the repair from firing on refusals and cut-offs; **02**'s
  regex label parse is the pre-structured-outputs way to do the same thing.
- In the LangGraph track, **08 structured planner** and **15 supervisor** use `with_structured_output`, which wraps
  this mechanism; routing on model output depends on exactly this validate-then-repair contract.
