# Functional core, imperative shell

**Why this exists.** Scripts grow by accretion: read a file, loop, count, format, write, print.
Every rule is now tangled with I/O, so testing "alert above 5%" means creating temp files, capturing
stdout, and fighting `datetime.now()`. Most job take-home exercises are exactly this kind of script,
and the reviewer looks at whether you separated the logic from the plumbing.

**First principles**
- Split the program into two layers:
  - the **functional core**: pure functions over plain values (`str -> Request`,
    `list[Request] -> Summary`, `Summary -> str`). All decisions live here.
  - the **imperative shell**: a thin function that *gathers* inputs (files, clock, env), *calls*
    the core, and *performs* effects (write, print). It has almost no branches.
- The core gets the outside world as **arguments**: the report takes `generated_at: datetime`
  instead of calling `datetime.now()`. That is dependency injection with the simplest possible
  "dependency": a value.
- Decisions become **data**. `alerts(summary, threshold)` *returns* the messages; the shell prints
  them. Returning instead of doing is what makes the decision testable.
- Result: most tests are one-liners on values; one or two integration tests cover the shell.
- Small immutable types (`Request`, `Summary`) are the contract between the steps.

**Arjan's angle:** he keeps pushing side effects "to the edges" of the program. This is that idea
taken to its conclusion: the edge is one function, and everything inside is boring, pure Python.

## Your task (`exercise.py`)
Keep `main(log_path, report_path, threshold_pct=5)` behaving the same (end-to-end tests pin it),
and build underneath it:

**Core (no file access, no `print`, no clock):**
1. `Request`: frozen dataclass `path: str, status: int, ms: int`.
2. `parse_line(line: str) -> Request | None`: `None` for any line that isn't 5 fields ending in
   `<int>ms` with an int status.
3. `Summary`: frozen dataclass `total: int, errors: int, slowest: tuple[str, int] | None`
   (`errors` = status >= 500; `slowest` = `(path, ms)` of the max latency, the **first** one on
   ties; `None` when there are no requests).
4. `summarize(requests: Iterable[Request]) -> Summary`.
5. `render_report(summary: Summary, generated_at: datetime) -> str`: the exact report text the
   legacy script wrote (timestamp format `%Y-%m-%d %H:%M`, error rate `0.0%` when empty).
6. `alerts(summary: Summary, threshold_pct: int) -> list[str]`: one message when the error rate is
   **strictly** above the threshold, else `[]`.

**Shell:**
7. `main(log_path, report_path, threshold_pct=5, *, clock=datetime.now) -> None`: read, call the
   core, write the report, print each alert. At most 10 non-blank lines.

## How this connects
- **04-pure-functions**: the core is nothing but pure functions.
- **12-dependency-injection**: `clock` is injected into the shell; the core receives a plain value.
- **15-kata-god-class**: there, `save_report` was the only I/O; here the whole I/O layer is one
  function.
- **27-kata-long-method**: same "characterization first, then restructure" workflow.
- **31-ports-and-adapters** scales this idea up: the shell becomes adapters behind ports.
