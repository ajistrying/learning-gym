# Writing tests: characterization and snapshot tests

**Why this exists.** Sooner or later you inherit code with no tests and no spec, and you are asked
to change it. You can't write "correct" assertions because nobody knows what correct is. What you
*can* know is what the code does today. A **characterization test** records that, so you can
refactor and prove nothing moved. When the recorded value is a whole blob of output (a report, an
HTML page, a JSON payload), the test is usually called a **snapshot** or **approval** test.

**First principles**
- A characterization test asserts *current* behaviour, not intended behaviour. If the code does
  something odd, the test pins the oddity and a comment says so. Fixing it is a separate,
  deliberate change with its own failing test. Mixing the two hides regressions.
- The workflow is **run, review, approve**: produce the output, read every line of it, then store
  it as the expected value. Approving output you didn't read just freezes bugs in place.
- Snapshots compare *everything*: every space, every digit, every line. That is their strength
  (one test catches rounding, ordering, layout and missing lines at once) and their weakness
  (a harmless column-width change fails ten tests, and people start re-approving blindly).
- Where to keep snapshots: inline strings (as here; easy to review in the diff) or files under a
  `snapshots/` folder via a plugin such as `syrupy`, which adds `--snapshot-update` to regenerate
  them. Either way the snapshot diff must be reviewed like code.
- Pick inputs like a tester, not like a demo: one representative mix, then each edge (empty,
  everything cancels out, ties, a value exactly at a limit, negative totals). Small inputs give
  short snapshots that a human can actually check.
- Snapshots help when output is large and stable and the alternative is dozens of fiddly asserts.
  They hurt when the output is volatile (timestamps, ids, dict ordering you don't control): scrub
  or inject those first, or the suite fails randomly.

## Your task (`exercise.py`)
`impl.py` (read-only) has `render_report(orders, title=...)`, a legacy text report generator. Read
the code to find the input cases worth pinning. Write at least 5 snapshot tests that compare the
whole output, covering:
1. a representative report with several customers, mixed statuses and a custom title;
2. inputs that produce nothing to report (and what still appears in that case);
3. how orders are grouped into customers and how rows are ordered, including ties;
4. customer names at and past the display width;
5. refunds that outweigh sales.

The stub's `snap()` helper lets you paste output as an indented triple-quoted string. Careful:
some editors strip trailing whitespace on save, which silently changes a pasted snapshot.
`gym check` runs your tests against `impl.py` and several subtly changed variants, and tells you
which variants survived.

## How this connects
- **27-kata-long-method**: that kata started from characterization tests before splitting the
  function. This exercise is the skill on its own: you could now refactor `render_report` safely.
- **69-pytest-parametrize**: several small snapshots for the edge cases fit one parametrized table.
- **79-refactor-brittle-suite**: the other side of the coin. Snapshots are deliberately coupled to
  output format; that is fine for output, and wrong for internals.
