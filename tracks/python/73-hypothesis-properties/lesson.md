# Writing tests: property-based testing with Hypothesis

**Why this exists.** Example tests check the inputs you thought of. The bugs that escape are in the
inputs you didn't: the empty string, a value that appears twice, a run of 40 identical characters,
an emoji. Property-based testing flips the job: you state a rule that holds for *every* input, and
a library generates hundreds of inputs trying to break it. In 72 you hand-rolled this with a seeded
loop; Hypothesis is the real tool, and "what properties would you test?" is a strong interview answer.

**First principles**
- `@given(st.text())` turns a test into "for all strings". Hypothesis calls it many times (100 by
  default) with generated values, biased towards edges: `""`, `0`, huge numbers, odd unicode.
- Four kinds of property cover most code:
  - **round trip**: `decode(encode(x)) == x` (serialisers, parsers, compressors);
  - **invariants**: facts about every output ("all counts >= 1", "sorted", "no chunk is empty");
  - **oracle / model**: compare against a slow but obviously-correct version
    (`itertools.groupby`, `sorted`, `dict.fromkeys`). The strongest property, when you have one;
  - **idempotence / metamorphic**: `f(f(x)) == f(x)`, or "adding an element can't shrink the result".
- **A property is only as good as the inputs that reach it.** A round trip can pass on a broken
  encoder (if decode forgives the same mistake), and `st.text()` almost never generates 30 identical
  characters in a row. Shape the data: `st.integers(0, 5)` for lots of duplicates, `.map(...)` to
  build structured values, `st.one_of(a, b)` (or `a | b`) to mix strategies.
- Constrain inputs in the strategy when you can (`st.integers(min_value=1)`). `assume(cond)` throws
  away an example that doesn't fit; fine for rare cases, but if most examples are discarded
  Hypothesis gives up with a health-check error.
- **Shrinking**: when a property fails, Hypothesis simplifies the input step by step and reports the
  smallest one that still fails ("Falsifying example: s='\x80'"), not the 300-character mess it
  first found. That minimal example usually *is* the bug report.
- `@example("")` pins a specific input so it runs every time. `@settings(max_examples=...)` trades
  thoroughness for speed; `derandomize=True` makes runs repeatable (the grader turns this on).
- Hypothesis does not replace example tests: one or two concrete examples still document intent.

## Your task (`exercise.py`)
`impl.py` (read-only) has `rle_encode` / `rle_decode`, `dedupe` and `chunk`. Their docstrings state
the rules. Write at least 4 `@given` tests covering:
1. the run-length encoding round trip, and the invariants of the encoded pairs;
2. `rle_encode` against an oracle, with inputs that actually contain long runs;
3. `dedupe` against an oracle, with inputs that actually contain duplicates (adjacent and not);
4. `chunk`: concatenation, chunk sizes, the remainder, the empty input, and the sizes it rejects.

`gym check` runs your tests against `impl.py` and against several buggy variants, and tells you
which variants survived and roughly where. The stub's round-trip test already kills one of them.

## How this connects
- **72-exceptions-and-properties**: the hand-rolled seeded loop; here a library generates, targets
  edges and shrinks for you.
- **76-stateful-testing**: properties over *sequences of operations* instead of single inputs.
- **69-pytest-parametrize**: example tables still belong next to properties, for the cases you
  want spelled out.
