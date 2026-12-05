# Refactoring rep: one loop doing everything → split phase

**The smell.** A single loop that parses raw lines, filters bots, counts hits, tracks maxima and
counts errors, followed (in the same function) by text formatting. Four jobs share one set of
local variables, so you can't use, test or change one without the others.

**Why it hurts.** Ops wants the numbers as JSON. The numbers exist only as locals inside a function
that returns text, so the options are copy-paste the loop or parse your own report. Testing the
formatting needs realistic log lines; testing the counting needs exact text. A bug in parsing
looks like a bug in counting.

**The move: split phase (and split loop)**
1. Name the phases and the data that flows between them:
   `lines --parse_hits--> list[Hit] --summarize--> summary dict --render_report--> str`.
2. **Introduce the intermediate data structures** first: a `Hit` dataclass for a parsed line, and
   a plain summary dict. They are the contract between phases.
3. **Extract the first phase**: `parse_hits` turns text into `Hit`s and knows nothing about bots
   or counting. Malformed lines die here.
4. **Extract the middle phase**: `summarize` works on `Hit`s only. If one loop does several
   unrelated accumulations, *split the loop*; walking a list twice is almost never your
   bottleneck, and each pass becomes one readable line.
5. **Extract the last phase**: `render_report` takes the summary and only formats.
6. The original function becomes the composition of the three. Now a second output format is a
   second last phase, reusing the first two.

## Your task (`exercise.py`)
`traffic_report(lines)` returns exactly today's text, and:

1. `Hit` is a dataclass with fields `method: str, path: str, status: int, ms: int, agent: str`.
2. `parse_hits(lines) -> list[Hit]`: one `Hit` per well-formed line (exactly 5 whitespace-separated
   fields), in order; other lines are dropped. Bots are **not** filtered here.
3. `summarize(hits) -> dict` returns
   `{"paths": {path: (hits, slowest_ms)}, "errors": <5xx count>, "bots": <bot hits>}`, ignoring
   bots (agent containing "bot", any case) for `paths` and `errors`.
4. `render_report(summary) -> str` produces the text from such a dict and never calls `.split`.
5. `traffic_report` contains no loops or comprehensions and calls `parse_hits`, `summarize` and
   `render_report`.
6. **New requirement:** `traffic_json(lines) -> str`: the summary as JSON (tuples become lists).

## How this connects
- **07-generators**: a lazy pipeline is the streaming form of split phase.
- **29-functional-core-shell**: `summarize` is a pure core; parsing and rendering are the edges.
- **48-rep-names-over-comments**: each phase needs a name that says what it produces.
