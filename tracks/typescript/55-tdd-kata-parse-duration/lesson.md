# TDD kata: parseDuration

Test-driven development is a loop, not a ceremony:

1. **Red**: write one small test for behaviour that doesn't exist yet. Watch it fail (a test you
   never saw fail might not test anything).
2. **Green**: write the least code that makes it pass. Hard-coding is allowed.
3. **Refactor**: tidy the code *and the tests* while everything is green.

The next test should break your shortcut and force a generalization (**triangulation**). By the end
every line of code exists because a test demanded it, and the suite is a readable spec.

## The spec

`parseDuration(text: string): number` turns a compact duration into **milliseconds**, as in config
files (`timeout: 1h30m`).

- A duration is one or more segments `<digits><unit>` with no spaces. Units:
  `d` = 86 400 000, `h` = 3 600 000, `m` = 60 000, `s` = 1 000, `ms` = 1.
- Units appear in that order (largest first), each at most once: `1h30m` is fine, `30m1h` and
  `1h1h` aren't. Any subset is allowed: `1d5ms`.
- Digits are a plain non-negative integer; leading zeros are fine (`05m`). No signs, decimals,
  exponents or separators.
- Examples: `"5s"` is 5 000, `"250ms"` is 250, `"1h30m"` is 5 400 000, `"1s500ms"` is 1 500, `"0s"` is 0.
- Anything else, including the empty string, throws a **`RangeError`**.

## How it's graded (and why the file looks like this)

You write the implementation **and** the tests in `exercise.ts`. To check each half separately,
your tests never call your function directly; they call `subject.parseDuration`, imported from
`subject.ts`. In your workspace `subject.ts` just re-exports `exercise.ts`, so the tests run
against your code while you work. The grader then:

- **(a)** runs a hidden reference suite against *your* implementation (through `subject.ts`, with
  your own tests filtered out by name), and
- **(b)** swaps `subject.ts` for a *reference* implementation (your tests must pass) and for several
  subtly wrong ones (your tests must fail on each).

So (a) checks your code meets the spec, (b) checks your tests pin the spec down: not too loose
(mutants survive) and not too strict (the reference fails them).

## Your task

TDD your way through the spec above, one red-green-refactor cycle at a time: single units, then
combinations, then every rejection rule. At least 8 tests (a test generated in a loop counts once
per case).

## How this connects

- Python 80 is the same kata shape in pytest; the `subject` indirection there is a module-level
  import you can monkeypatch.
- Exercises 52 to 54 graded only your tests; this one grades your code too, the way an interview
  "implement it and show me your tests" round does.
- Swapping the implementation behind a seam (`subject.ts`) is the same move as dependency injection
  in exercise 09: tests that depend on an interface can run against anything that fits it.
