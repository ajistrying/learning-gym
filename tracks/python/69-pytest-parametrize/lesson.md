# Writing tests: pytest basics and parametrize

**Why this exists.** In interviews "how would you test this?" is a standard follow-up, and on the job
a test suite is only worth something if it fails when the code is wrong. Here you flip roles: the
code is given and correct, and you write the tests. The grader then plants small bugs ("mutants")
in the code and checks that your tests catch each one. That is *mutation testing*, the honest way
to measure a suite: coverage says a line ran, a killed mutant says a test noticed it was wrong.

**First principles**
- A pytest test is a function named `test_*` that uses plain `assert`. No classes needed.
- Bugs live at **boundaries**. For `if age < 13`, the interesting inputs are 12 and 13, not 8 and 40.
  Test the last value of each band and the first value of the next.
- `@pytest.mark.parametrize(("age", "expected"), [(12, 800), (13, 1400)])` runs one test body per
  row, and each row is reported separately. A table of cases is easier to read and extend than
  ten copy-pasted functions.
- Test what must **not** happen too: inputs that must be rejected (`with pytest.raises(ValueError):`)
  and flags that must have no effect in some cases.
- Name tests after the behaviour (`test_students_get_the_adult_discount`), so a failure reads like a
  sentence.

## Your task (`exercise.py`)
`impl.py` (read-only) has `ticket_price(age, *, student=False)`; its docstring is the spec. Write at
least 3 test functions in `exercise.py` that cover:
1. every price band, including both edges of each band;
2. the student discount where it applies, and that it changes nothing in the other bands;
3. ages that must be rejected with `ValueError`.

Use `@pytest.mark.parametrize` for the tables. `gym check` runs your tests against `impl.py` (they
must pass) and against several buggy variants (each must make at least one test fail). It tells you
which variants survived and roughly where to look.
