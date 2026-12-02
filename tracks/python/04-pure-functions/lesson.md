# Functions first: pure core, I/O at the edges

**Why this exists.** The hardest code to test is code that reads a file, does maths and prints, all in
one function. To check the maths you need a real file and you have to capture stdout. Change the
output format and the parsing tests break too.

**First principles**
- A **pure function** returns a value that depends only on its arguments and has no side effects
  (no I/O, no global state, no clock, no randomness). Same input, same output, every time.
- Pure functions are trivially testable, safe to reuse, and easy to reason about in isolation.
- Side effects are necessary: the program has to read input and show output. Push them to the
  **edges**. This is "functional core, imperative shell": a thin shell does I/O and calls a core of
  pure functions that do the thinking.
- Pass data in, return data out. Prefer returning a string over printing it; the caller decides
  where it goes.

**Arjan's angle:** you do not need classes for everything. Start with functions; reach for a class
when you actually have state to protect. Splitting I/O from logic is the single refactor that makes
the rest of this track possible.

## Your task (`exercise.py`)
The stub contains `report(path)`, which works but mixes reading, parsing, computing and printing.
Refactor it into these functions (you may delete `report`):

1. `parse_scores(lines: Iterable[str]) -> dict[str, list[int]]`: each line is `name,score`. Skip
   blank lines and lines starting with `#`. Strip whitespace around names and scores.
2. `averages(scores: dict[str, list[int]]) -> list[tuple[str, float]]`: average per name, sorted by
   average descending, then name ascending. Round to 1 decimal.
3. `format_report(rows: list[tuple[str, float]]) -> str`: one line per row `f"{name}: {avg:.1f}"`,
   joined with `"\n"`.
4. `run(path: str | Path) -> str`: the only function that touches the file. Reads it, composes the
   three pure functions, prints the report and returns it.

`parse_scores`, `averages` and `format_report` must not open files or print.
