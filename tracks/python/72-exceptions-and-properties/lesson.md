# Writing tests: exceptions, edge cases and properties

**Why this exists.** Happy-path tests are the easy 20%. The bugs that reach production live in
the edges (zero, empty, negative, exactly-on-the-boundary) and in error handling that raises the
wrong thing or nothing at all. And a handful of examples can't cover a function with millions of
inputs; a *property* checked over thousands of generated inputs can.

**First principles**
- `with pytest.raises(ValueError, match="empty"):` fails the test if no exception is raised or the
  type is wrong. `match` is a regex searched in the message; use it whenever two different errors
  share a type. `as excinfo` gives you the exception for further asserts.
- Edge-case checklist for a number: 0, 1, the last value before each threshold, the threshold
  itself, a "gap" (a zero component in the middle), very large, negative. For text: empty,
  whitespace, wrong order, repeated parts, unknown symbols.
- A **property** is a rule that holds for *every* input. A classic one is the round trip:
  `decode(encode(x)) == x`. Others: output always sorted, length preserved, idempotence.
- Without a library, generate inputs with `range(...)` or `random.Random(seed)`. A fixed seed means a
  failure reproduces on the next run. Put the failing input in the assert message.

## Your task (`exercise.py`)
`impl.py` (read-only) has `format_duration(seconds) -> str` and `parse_duration(text) -> int`.
Their docstrings are the spec. Write at least 5 tests covering:
1. formatting examples, including the edge cases (zero, unit boundaries, gaps, large values);
2. parsing examples;
3. every way each function must refuse input, checking the error message, not just the type;
4. one property test over thousands of inputs.

`gym check` runs your tests against `impl.py` and against several buggy variants, and tells you
which variants survived.
