# Writing tests: TDD kata (password policy)

**Why this exists.** Test-driven development is the habit of letting a failing test pull each
piece of code into existence. Done well, it gives you a suite you trust (every test has been
seen to fail), small steps you can always back out of, and a design shaped by how the code is
*used*. Many interview loops include a "write it test-first" pairing round. Here you get only a
spec, as in real work, and write both halves.

**First principles**
- **Red, green, refactor.** Red: write one small test for the next behaviour and watch it fail
  (a test you never saw fail might be testing nothing). Green: the simplest code that passes,
  even if it's silly. Refactor: clean up code *and* tests while everything is green.
- **Pick the next test deliberately.** Start with the degenerate case, then one rule at a time,
  then boundaries, then combinations. Each test should force a small, specific change.
- **Triangulate.** If a hard-coded answer passes, add a second example that it can't satisfy.
  Generalise only when a test forces you to.
- **Tests are a spec others read.** Name them after rules (`test_three_repeats_are_allowed`), use
  parametrized tables for boundaries, keep each test about one idea.
- **Test through the public interface.** Your tests here call `check_password` and nothing else,
  so the implementation can be rewritten freely during refactor steps.

## The spec
`check_password(password: str, username: str = "") -> list[str]` returns the codes of every rule
the password breaks, **in the order listed below**. An empty list means the password is accepted.

1. `"too_short"`: fewer than 12 characters.
2. `"too_long"`: more than 64 characters.
3. `"edge_whitespace"`: the first or last character is whitespace (spaces, tabs, newlines...).
4. `"repeated"`: the same character appears 4 or more times in a row (any character).
5. `"contains_username"`: the username is at least 3 characters long and appears anywhere in the
   password, ignoring case. Shorter usernames (including the default `""`) never trigger it.
6. `"common"`: the password, ignoring case, is in `COMMON_PASSWORDS` (given in the stub).

## Your task (`exercise.py`)
Write the implementation and at least 6 tests in the same file, test-first. Cover each rule on
both sides of its limit, the case-insensitive rules with mixed case, and passwords that break
several rules at once.

**How it is graded** (both halves count):
1. Your `check_password` must pass a hidden spec suite.
2. Your tests are run three ways, with a `conftest.py` that swaps the name `check_password` in your
   module: against your own implementation and against the reference implementation (both must
   pass: so assert only what the spec promises), then against several planted buggy versions
   (each must fail). Call `check_password` directly in your tests, never through a helper copy.

`mutants/` holds the grader's answer key; reading it skips the kata.

## How this connects
- **69-pytest-parametrize**: boundaries as tables, here written before the code exists.
- **72-exceptions-and-properties**: a property such as "the result is always in rule order and has
  no duplicates" is a good final test once the examples pass.
- **79-refactor-brittle-suite**: TDD tests written against the public interface are the kind that
  survive refactoring.
