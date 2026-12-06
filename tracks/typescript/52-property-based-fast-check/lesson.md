# Property-based testing with fast-check

An example test checks one input you thought of. A **property** states something that must hold for
*every* input, and a generator (an **arbitrary**) throws hundreds of inputs at it, including the
ones you didn't think of: `0`, `-1`, `2147483647`, empty strings, `NaN`.

```ts
import fc from "fast-check"

test("reverse twice is the identity", () => {
  fc.assert(fc.property(fc.array(fc.integer()), (xs) => {
    assert.deepEqual([...xs].reverse().reverse(), xs)
  }))
})
```

`fc.property(arb1, arb2, ..., predicate)` pairs arbitraries with a check; the predicate passes by
returning `true`/nothing and fails by returning `false` or throwing. `fc.assert` runs it (100 times
by default) and throws on the first failure, so it fits inside any `node:test` test.

## Finding properties

You rarely know "the answer" for a random input, so you test *relationships* instead:

- **Round trip**: `decode(encode(x)) === x`. Serializers, parsers, formatters, codecs.
- **Oracle**: compare against a slower or trusted implementation that does the same job: a naive
  loop, the old version (characterization), or the platform (`Intl`, `Array.prototype.sort`).
- **Invariant**: something always true of the output or of bad input: "length never grows",
  "result is sorted", "non-integers always throw".

## Shrinking

When a property fails on some big random value, fast-check **shrinks** it: it tries simpler values
derived from the failure and keeps any that still fail. The report shows the minimal case plus the
**seed** and **path** to replay it. Minimal cases point straight at the edge where the bug lives.

## Determinism

Random tests that pass on Tuesday and fail on Wednesday are a pain in CI. Every run prints its
seed; you can pin one with `fc.assert(prop, { seed: 42 })` or for the whole process with
`fc.configureGlobal({ seed: 42 })`. The grader here pins a seed, so your verdict is repeatable.

## Your task

`impl.ts` formats integer cents as dollars and parses them back (read its doc comments). Write
tests in `exercise.ts` that pass on it and fail on each of several subtly broken versions. Every
broken version works for "normal" amounts like `$12.34`; each only goes wrong on an edge. Cover:

- `formatCents` / `parseCents` round-trip for any integer.
- `formatCents` output matches what `Intl.NumberFormat` produces for US dollars.
- Fractions, `NaN`, `Infinity` and unsafe integers are rejected with a `RangeError`.
- `parseCents` accepts only the exact shape `formatCents` produces.

At least 4 tests and 3 `fc.property` calls. When a property fails, read the shrunk counterexample
before you read the code.

## How this connects

- The Python track's Hypothesis exercise (72) is the same idea; `@given(st.integers())` is
  `fc.property(fc.integer(), ...)`.
- An oracle property against the *old* implementation is a characterization test at scale (Python
  77): pin today's behaviour across thousands of inputs before you refactor.
- Exercises 53 to 55 reuse the same grading: your tests against a real implementation and planted
  mutants.
