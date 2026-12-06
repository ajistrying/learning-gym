# Writing tests: node:test fundamentals

**Why this exists.** "How would you test this?" follows almost every interview problem, and on the job
a suite is only worth its maintenance if it **fails when the code is wrong**. Here the roles flip: the
code in `impl.ts` is given and correct, and you write the tests. The grader then swaps in small planted
bugs ("mutants") and checks that your tests notice each one. That's *mutation testing*: coverage tells
you a line ran, a killed mutant tells you a test would have caught a mistake on it.

**First principles**
- `node:test` is built into Node: no Jest, no config. `test(name, fn)` is one test; `describe(name, fn)`
  groups tests (`it` is an alias of `test`). A test fails when `fn` throws or its promise rejects.
- `import assert from "node:assert/strict"`: `assert.equal(actual, expected)` compares with `===`
  semantics (`Object.is`), `assert.deepEqual` compares structure, `assert.match(str, /re/)` checks text,
  and `assert.throws(fn, RangeError)` or `assert.throws(fn, { message: /unknown/ })` checks that `fn`
  throws the *right* error. A bare `assert.throws(fn)` passes for any error, including a typo's TypeError.
- **Bugs live at boundaries.** For `x >= 5000` test 4999 and 5000. Also test special cases (zero, empty)
  and inputs that must be **rejected**.
- **Table-driven tests**: an array of cases and a `for..of` that calls `test()` once per case. Each row is
  reported separately with its own name, and adding a case is one line.
- **Hooks**: `beforeEach(() => { cart = new Cart() })` inside a `describe` gives every test a fresh
  object, so tests can't leak state into each other or depend on their order.
- **Name tests as behaviour**: `"shipping is charged on the discounted subtotal"` reads like a spec line
  when it fails. `"test total 2"` tells you nothing.

## Your task (`exercise.ts`)
`impl.ts` (read-only) exports `shippingCents`, `discountCents` and a `Cart` class; the doc comments are
the spec. Write at least 5 `test()`/`it()` calls in `exercise.ts` covering:
1. shipping on both sides of every boundary, special cases included;
2. the SAVE10 coupon: when it applies and when it doesn't, how it rounds, and what unknown codes do
   (check the error, not just that something was thrown);
3. which items `Cart.add` rejects;
4. how `Cart.total` combines discount and shipping.

Use at least one `for..of` table and a `beforeEach`. `gym check` runs your tests against `impl.ts` (they
must pass) and against several buggy variants (each must make at least one of your tests fail), and
names the rough area of any variant that survived.

## How this connects
- **python/69-pytest-parametrize** is the same exercise in pytest: `@pytest.mark.parametrize` is the
  `for..of` table. **python/70** (fixtures) is what `beforeEach` does here, and **python/72**
  (`pytest.raises`, edge cases) is `assert.throws` and the "must reject" cases.
- **TS 49** adds test doubles for code with side effects; **TS 50** async code and fake time; **TS 51**
  tests the *types* themselves.
- Every bug hunt (TS 38-42) is a mutant someone shipped: the test that would have caught it is a boundary
  or a "must reject" case like the ones you write here.
