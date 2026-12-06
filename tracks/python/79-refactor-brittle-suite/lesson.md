# Writing tests: refactoring a brittle test suite

**Why this exists.** The most common bad test suite isn't missing tests; it has plenty, and they
fail every time someone refactors, while real bugs slip through. Teams then learn to "fix the
tests" mechanically after each change, and the suite stops meaning anything. Knowing how to spot
and repair this is a senior skill, and "what makes a test brittle?" is a classic interview question.

**First principles**
- **Test behaviour, not implementation.** A good test fails when the *observable result* is wrong
  and survives any change that keeps the result. Private methods, call order between internal
  helpers and private attributes are implementation; the return value, raised errors and effects
  on collaborators the outside world can see are behaviour.
- **Refactoring is the litmus test.** If a behaviour-preserving refactor breaks a test, that test
  was coupled to the structure. `impl_refactored.py` is that refactor, ready-made.
- **Mock roles, not internals.** Replace the *ports* a class talks to (here `TaxRates`) with a
  small fake you own. Never patch the class under test (`patch.object(Checkout, "_tax")`): you
  end up testing your mock.
- **Don't mock what you don't own.** Patching `impl.Decimal`, `requests.get` or `datetime` ties
  the test to how a library is called. Put an interface you own in front of the library, fake
  that, and cover the real adapter with a few integration tests.
- **Mocks are for outgoing commands** whose call *is* the behaviour (send this email). For queries
  you only read from (look up a tax rate), a stub or fake that returns data is enough; asserting
  that it was called adds coupling and no safety.
- **Where tests sit.** The test pyramid says: many fast unit tests, fewer integration tests, few
  end-to-end tests. The testing trophy argues for more integration-style tests that exercise
  real collaborators together, because they survive refactors and catch wiring bugs. Both agree
  on the point here: a "unit" is a unit of *behaviour*, not one method.
- **Remove duplication with fixtures**, and replace repeated near-identical tests with a
  parametrized table, so each rule is visible in one place.

## Your task (`exercise.py`)
The stub is a working but brittle suite for `impl.Checkout` (read-only; the docstring in
`impl.py` is the spec). Run it: it passes. Then rewrite it into at least 5 behaviour-focused tests
that use only `Checkout(...).price(...)` and the returned `Receipt`, with a fake `TaxRates`.
Cover:
1. subtotal, tax and total for a normal cart, and the empty cart;
2. carts that must be rejected;
3. each coupon, including its limits and how the code may be written;
4. coupons that must be rejected;
5. how tax interacts with discounts, and how tax is rounded.

`gym check` runs your suite against `impl.py` and `impl_refactored.py` (both must pass) and against
several buggy variants (each must fail). The stub fails that check: find out why before you start.

## How this connects
- **71-fakes-vs-mocks**: when a mock is the right double and when a fake is. This exercise is what
  happens when mocks are used everywhere.
- **31-ports-and-adapters**: `TaxRates` is a port; faking a port you own is the safe seam.
- **77-characterization-snapshots**: pinning behaviour before a refactor; here the refactor exposes
  tests that pinned structure instead.
